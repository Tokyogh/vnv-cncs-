from __future__ import annotations

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, ListView

from apps.accounts.views import PermissionCodeRequiredMixin
from apps.analytics.models import VehicleInteraction
from apps.analytics.services import record_vehicle_interaction
from apps.common.http import safe_next_url
from apps.vehicles.forms import VehicleBrandForm, VehicleForm, VehicleMediaUploadForm, VehicleModelForm, VehicleSearchForm
from apps.vehicles.models import Vehicle
from apps.vehicles.selectors import (
    accessible_vehicle_queryset,
    brand_list_queryset,
    internal_vehicle_queryset,
    model_list_queryset,
    public_vehicle_queryset,
    vehicle_detail_queryset,
)
from apps.vehicles.services import archive_vehicle, create_brand, create_model, create_vehicle, hide_vehicle, publish_vehicle, update_vehicle, upload_vehicle_media


class VehicleCatalogView(View):
    """Catálogo público de vehículos.

    No requiere login y no muestra información de staff. La administración de
    vehículos vive en /dashboard/vehicles/.
    """

    template_name = "vehicles/catalog.html"

    def get(self, request):
        qs = public_vehicle_queryset()
        query = request.GET.get("q", "").strip()
        if query:
            qs = qs.filter(
                Q(model__name__icontains=query)
                | Q(brand__name__icontains=query)
                | Q(model__segment__icontains=query)
                | Q(version__icontains=query)
                | Q(color__icontains=query)
                | Q(branch__city__icontains=query)
            )
        page = Paginator(qs, 12).get_page(request.GET.get("page"))
        return render(request, self.template_name, {"page": page, "query": query})


class VehicleDetailModalView(View):
    template_name = "vehicles/partials/vehicle_detail_modal.html"

    def get(self, request, pk):
        vehicle = get_object_or_404(public_vehicle_queryset(), pk=pk)
        record_vehicle_interaction(request=request, event_type=VehicleInteraction.EventType.DETAIL_VIEW, vehicle=vehicle)
        return render(request, self.template_name, {"vehicle": vehicle})


class InternalVehicleListView(PermissionCodeRequiredMixin, ListView):
    permission_code = "vehicles.view"
    template_name = "vehicles/internal/vehicle_list.html"
    context_object_name = "vehicles"
    paginate_by = 20

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.has_perm_code("vehicles.view") and request.user.has_perm_code("vehicles.manage"):
            self.permission_code = "vehicles.manage"
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        self.search_form = VehicleSearchForm(self.request.GET, user=self.request.user)
        query = status = ""
        branch = None
        if self.search_form.is_valid():
            query = self.search_form.cleaned_data.get("q", "")
            status = self.search_form.cleaned_data.get("status", "")
            branch = self.search_form.cleaned_data.get("branch")
        return internal_vehicle_queryset(user=self.request.user, query=query, status=status, branch=branch)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search_form"] = self.search_form
        metrics = accessible_vehicle_queryset(self.request.user).aggregate(
            available=Count("id", filter=Q(status=Vehicle.Status.AVAILABLE)),
            reserved=Count("id", filter=Q(status=Vehicle.Status.RESERVED)),
            sold=Count("id", filter=Q(status=Vehicle.Status.SOLD)),
            hidden=Count("id", filter=Q(status=Vehicle.Status.HIDDEN)),
            archived=Count("id", filter=Q(status=Vehicle.Status.ARCHIVED)),
        )
        ctx["status_counts"] = {
            status: metrics[status]
            for status in ("available", "reserved", "sold", "hidden", "archived")
        }
        return ctx


class InternalVehicleCreateView(PermissionCodeRequiredMixin, CreateView):
    permission_code = "vehicles.manage"
    model = Vehicle
    form_class = VehicleForm
    template_name = "vehicles/internal/vehicle_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        try:
            self.object = create_vehicle(actor=self.request.user, form=form)
        except ValidationError as exc:
            form.add_error(None, exc.message if hasattr(exc, "message") else exc)
            return self.form_invalid(form)
        messages.success(self.request, "Vehículo creado correctamente.")
        return redirect("vehicles_internal:detail", pk=self.object.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["mode"] = "create"
        ctx["page_heading"] = "Crear vehículo"
        return ctx


class InternalVehicleDetailView(PermissionCodeRequiredMixin, DetailView):
    permission_code = "vehicles.view"
    template_name = "vehicles/internal/vehicle_detail.html"
    context_object_name = "vehicle"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.has_perm_code("vehicles.view") and request.user.has_perm_code("vehicles.manage"):
            self.permission_code = "vehicles.manage"
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return vehicle_detail_queryset(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["media_upload_form"] = VehicleMediaUploadForm()
        return ctx


class InternalVehicleUpdateView(PermissionCodeRequiredMixin, DetailView):
    permission_code = "vehicles.manage"
    template_name = "vehicles/internal/vehicle_form.html"
    context_object_name = "vehicle"

    def get_queryset(self):
        return vehicle_detail_queryset(self.request.user, permission_codes=("vehicles.manage",))

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = VehicleForm(instance=self.object, user=request.user)
        return self.render_to_response(self.get_context_data(form=form, mode="update", page_heading="Editar vehículo"))

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = VehicleForm(request.POST, instance=self.object, user=request.user)
        if form.is_valid():
            try:
                self.object = update_vehicle(actor=request.user, vehicle=self.object, form=form)
            except ValidationError as exc:
                form.add_error(None, exc.message if hasattr(exc, "message") else exc)
                return self.render_to_response(
                    self.get_context_data(form=form, mode="update", page_heading="Editar vehículo")
                )
            messages.success(request, "Vehículo actualizado correctamente.")
            return redirect("vehicles_internal:detail", pk=self.object.pk)
        return self.render_to_response(self.get_context_data(form=form, mode="update", page_heading="Editar vehículo"))


class InternalVehicleStatusView(PermissionCodeRequiredMixin, View):
    permission_code = "vehicles.publish"

    def post(self, request, pk, action):
        vehicle = get_object_or_404(
            vehicle_detail_queryset(request.user, permission_codes=("vehicles.publish",)),
            pk=pk,
        )
        try:
            if action == "publish":
                publish_vehicle(vehicle=vehicle, actor=request.user)
                messages.success(request, "Vehículo publicado en el catálogo.")
            elif action == "hide":
                hide_vehicle(vehicle=vehicle, actor=request.user)
                messages.success(request, "Vehículo ocultado del catálogo público.")
            elif action == "archive":
                archive_vehicle(vehicle=vehicle, actor=request.user)
                messages.success(request, "Vehículo archivado correctamente.")
            else:
                messages.error(request, "Acción no válida.")
        except ValidationError as exc:
            messages.error(request, exc.message if hasattr(exc, "message") else str(exc))
        fallback = reverse("vehicles_internal:detail", kwargs={"pk": vehicle.pk})
        return redirect(safe_next_url(request, request.POST.get("next"), fallback))


class InternalVehicleMediaUploadView(PermissionCodeRequiredMixin, View):
    permission_code = "vehicles.manage"

    def post(self, request, pk):
        vehicle = get_object_or_404(
            vehicle_detail_queryset(request.user, permission_codes=("vehicles.manage",)),
            pk=pk,
        )
        form = VehicleMediaUploadForm(request.POST, request.FILES)
        if form.is_valid():
            upload_vehicle_media(actor=request.user, vehicle=vehicle, form=form)
            messages.success(request, "Multimedia cargada correctamente.")
        else:
            messages.error(request, "No se pudo cargar el archivo. Revisa extensión, tamaño y datos.")
        return redirect("vehicles_internal:detail", pk=vehicle.pk)


class VehicleCatalogDataView(PermissionCodeRequiredMixin, View):
    permission_code = "vehicles.manage"
    template_name = "vehicles/internal/catalog_data.html"

    def get(self, request):
        return render(
            request,
            self.template_name,
            {
                "brand_form": VehicleBrandForm(),
                "model_form": VehicleModelForm(),
                "brands": brand_list_queryset(),
                "models": model_list_queryset(),
            },
        )


class VehicleBrandCreateView(PermissionCodeRequiredMixin, View):
    permission_code = "vehicles.manage"

    def post(self, request):
        form = VehicleBrandForm(request.POST, request.FILES)
        if form.is_valid():
            create_brand(actor=request.user, form=form)
            messages.success(request, "Marca creada correctamente.")
        else:
            messages.error(request, "No se pudo crear la marca. Revisa los datos.")
        return redirect("vehicles_internal:catalog_data")


class VehicleModelCreateView(PermissionCodeRequiredMixin, View):
    permission_code = "vehicles.manage"

    def post(self, request):
        form = VehicleModelForm(request.POST)
        if form.is_valid():
            create_model(actor=request.user, form=form)
            messages.success(request, "Modelo creado correctamente.")
        else:
            messages.error(request, "No se pudo crear el modelo. Revisa los datos.")
        return redirect("vehicles_internal:catalog_data")
