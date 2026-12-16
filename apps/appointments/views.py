"""ES: Orquestación HTTP pública, cliente y Staff para citas comerciales.

EN: Public, customer, and Staff HTTP orchestration for commercial appointments.
"""

from __future__ import annotations

from urllib.parse import urlencode

from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, FormView, ListView, TemplateView, UpdateView

from apps.accounts.scopes import accessible_branch_ids, accessible_branches_queryset, has_global_permission
from apps.accounts.contact_verification import contact_status
from apps.accounts.views import PermissionCodeRequiredMixin
from apps.appointments.forms import (
    AppointmentAvailabilityForm,
    AppointmentBranchAssignmentForm,
    AppointmentContactForm,
    AppointmentReasonForm,
    AppointmentRescheduleForm,
    AppointmentSearchForm,
    AppointmentStatusForm,
    AppointmentTypeForm,
    CustomerAppointmentRequestForm,
    StaffAppointmentCreateForm,
)
from apps.appointments.models import AppointmentAvailability, AppointmentType
from apps.appointments.selectors import (
    ATTENTION_STATUS,
    appointment_metrics,
    availability_rules_queryset,
    customer_appointments_queryset,
    public_appointment_branches_queryset,
    staff_appointment_detail_queryset,
    staff_appointments_queryset,
)
from apps.appointments.business_hours import DEFAULT_HOURS_TEXT, branch_hours_text
from apps.appointments.services import (
    assign_appointment_branch,
    cancel_customer_appointment,
    confirm_appointment,
    create_customer_appointment,
    create_staff_appointment,
    propose_reschedule,
    register_contact_attempt,
    reject_reschedule,
    transition_appointment,
)
from apps.audit.services import audit_log
from apps.branches.models import Branch
from apps.enterprise.selectors import get_primary_company, get_public_settings
from apps.portal.views import PortalCustomerRequiredMixin
from apps.vehicles.models import Vehicle


def _context_query(request) -> dict:
    """ES: Conserva solo identificadores públicos permitidos, nunca datos personales.

    EN: Preserves only allowlisted public identifiers, never personal data.
    """

    result = {}
    type_code = (request.GET.get("type") or "")[:60]
    branch_id = request.GET.get("branch")
    vehicle_slug = (request.GET.get("vehicle") or "")[:180]
    if type_code and AppointmentType.objects.filter(code=type_code, is_active=True).exists():
        result["type"] = type_code
    if branch_id and branch_id.isdigit() and Branch.objects.filter(pk=branch_id, is_active=True, is_public=True).exists():
        result["branch"] = branch_id
    if vehicle_slug and Vehicle.objects.filter(public_slug=vehicle_slug, published_at__isnull=False, is_deleted=False).exists():
        result["vehicle"] = vehicle_slug
    return result


def _portal_create_url(context: dict) -> str:
    base = reverse("appointments_portal:create")
    return f"{base}?{urlencode(context)}" if context else base


class PublicAppointmentDiscoveryView(TemplateView):
    template_name = "appointments/public/discover.html"

    def dispatch(self, request, *args, **kwargs):
        self.appointment_context = _context_query(request)
        if request.user.is_authenticated and any(
            request.user.has_perm_code(code)
            for code in ("appointments.view", "appointments.manage", "appointments.approve")
        ):
            return redirect("appointments_internal:list")
        if request.user.is_authenticated and request.user.has_perm_code("portal.access"):
            return redirect(_portal_create_url(self.appointment_context))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        next_url = _portal_create_url(self.appointment_context)
        context["login_url"] = f"{reverse('accounts:login')}?{urlencode({'next': next_url})}"
        context["register_url"] = f"{reverse('accounts:client_registration')}?{urlencode({'next': next_url})}"
        company = get_primary_company()
        context["registration_enabled"] = bool(
            company and get_public_settings(company).allow_client_registration
        )
        context["appointment_context"] = self.appointment_context
        return context


class PortalAppointmentListView(PortalCustomerRequiredMixin, ListView):
    template_name = "appointments/portal/list.html"
    context_object_name = "appointments"
    paginate_by = 20

    def get_queryset(self):
        return customer_appointments_queryset(self.customer)


class PortalAppointmentCreateView(PortalCustomerRequiredMixin, FormView):
    template_name = "appointments/portal/form.html"
    form_class = CustomerAppointmentRequestForm

    def _initial_context(self):
        query = _context_query(self.request)
        initial = {
            "province": self.customer.province,
            "city": self.customer.city,
        }
        if query.get("type"):
            initial["appointment_type"] = AppointmentType.objects.filter(code=query["type"], is_active=True).first()
        if query.get("branch"):
            initial["branch"] = public_appointment_branches_queryset().filter(pk=query["branch"]).first()
        if query.get("vehicle"):
            vehicle = Vehicle.objects.filter(
                public_slug=query["vehicle"],
                published_at__isnull=False,
                is_deleted=False,
            ).first()
            initial["vehicle"] = vehicle
            if vehicle and vehicle.branch_id and not initial.get("branch"):
                initial["branch"] = vehicle.branch
        if not initial.get("branch"):
            branches = public_appointment_branches_queryset()
            province = (self.customer.province or "").strip()
            city = (self.customer.city or "").strip()
            if province and city:
                initial["branch"] = branches.filter(
                    province__iexact=province,
                    city__iexact=city,
                ).first()
            if not initial.get("branch") and city:
                initial["branch"] = branches.filter(city__iexact=city).first()
            if not initial.get("branch") and province:
                initial["branch"] = branches.filter(province__iexact=province).first()
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["initial_context"] = self._initial_context()
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["has_appointment_types"] = AppointmentType.objects.filter(is_active=True).exists()
        # ES: Sin ventanas publicadas se informa y se aplica el horario de atención por defecto.
        # EN: Without published windows, tell the user and apply the default business hours.
        context["has_published_availability"] = AppointmentAvailability.objects.filter(
            is_active=True,
            appointment_type__is_active=True,
        ).exists()
        context["default_hours_text"] = DEFAULT_HOURS_TEXT
        context["has_appointment_branches"] = public_appointment_branches_queryset().exists()
        context["contact_verification"] = contact_status(self.request.user)
        return context

    def form_valid(self, form):
        try:
            appointment = create_customer_appointment(
                actor=self.request.user,
                customer=self.customer,
                cleaned_data=form.cleaned_data,
            )
        except (PermissionDenied, ValidationError) as exc:
            form.add_error(None, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
            return self.form_invalid(form)
        messages.success(self.request, "Solicitud recibida. Todavía está pendiente de confirmación por el equipo.")
        return redirect("appointments_portal:detail", public_id=appointment.public_id)


class PortalAppointmentDetailView(PortalCustomerRequiredMixin, DetailView):
    template_name = "appointments/portal/detail.html"
    context_object_name = "appointment"
    slug_field = "public_id"
    slug_url_kwarg = "public_id"

    def get_queryset(self):
        return customer_appointments_queryset(self.customer)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["reason_form"] = AppointmentReasonForm()
        return context


class PortalAppointmentCancelView(PortalCustomerRequiredMixin, View):
    def post(self, request, public_id):
        appointment = get_object_or_404(customer_appointments_queryset(self.customer), public_id=public_id)
        form = AppointmentReasonForm(request.POST)
        if form.is_valid():
            try:
                cancel_customer_appointment(
                    appointment_id=appointment.pk,
                    actor=request.user,
                    reason=form.cleaned_data["reason"],
                )
            except ValidationError as exc:
                messages.error(request, "; ".join(exc.messages))
            else:
                messages.success(request, "La solicitud fue cancelada.")
        else:
            messages.error(request, "Indica un motivo válido.")
        return redirect("appointments_portal:detail", public_id=appointment.public_id)


class PortalAppointmentAcceptProposalView(PortalCustomerRequiredMixin, View):
    def post(self, request, public_id):
        appointment = get_object_or_404(customer_appointments_queryset(self.customer), public_id=public_id)
        try:
            confirm_appointment(
                appointment_id=appointment.pk,
                actor=request.user,
                customer_acceptance=True,
            )
        except ValidationError as exc:
            messages.error(request, "; ".join(exc.messages))
        else:
            messages.success(request, "Aceptaste la propuesta y la cita quedó confirmada.")
        return redirect("appointments_portal:detail", public_id=appointment.public_id)


class PortalAppointmentRejectProposalView(PortalCustomerRequiredMixin, View):
    def post(self, request, public_id):
        appointment = get_object_or_404(customer_appointments_queryset(self.customer), public_id=public_id)
        form = AppointmentReasonForm(request.POST)
        if form.is_valid():
            try:
                reject_reschedule(
                    appointment_id=appointment.pk,
                    actor=request.user,
                    note=form.cleaned_data["reason"],
                )
            except ValidationError as exc:
                messages.error(request, "; ".join(exc.messages))
            else:
                messages.success(request, "Rechazaste la propuesta. El equipo podrá contactarte nuevamente.")
        else:
            messages.error(request, "Indica una observación válida.")
        return redirect("appointments_portal:detail", public_id=appointment.public_id)


class StaffAppointmentListView(PermissionCodeRequiredMixin, ListView):
    permission_code = "appointments.view"
    template_name = "appointments/internal/list.html"
    context_object_name = "appointments"
    paginate_by = 25

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and (
            request.user.has_perm_code("appointments.manage")
            or request.user.has_perm_code("appointments.approve")
        ):
            self.permission_code = None
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        self.search_form = AppointmentSearchForm(self.request.GET, user=self.request.user)
        self.search_form.is_valid()
        data = self.search_form.cleaned_data
        branch = data.get("branch")
        return staff_appointments_queryset(
            self.request.user,
            status=data.get("status", ""),
            branch_id=branch.pk if branch else None,
            query=data.get("q", ""),
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        context["metrics"] = appointment_metrics(self.request.user)
        preserved = self.request.GET.copy()
        preserved.pop("page", None)
        metric_urls = {}
        for key, status in (
            ("total", ""),
            ("pending", ATTENTION_STATUS),
            ("confirmed", "confirmed"),
            ("completed", "completed"),
        ):
            if status:
                preserved["status"] = status
            else:
                preserved.pop("status", None)
            query = preserved.urlencode()
            metric_urls[key] = f"{reverse('appointments_internal:list')}?{query}" if query else reverse(
                "appointments_internal:list"
            )
        context["metric_urls"] = metric_urls
        return context


class StaffAppointmentDetailView(PermissionCodeRequiredMixin, DetailView):
    permission_code = "appointments.view"
    template_name = "appointments/internal/detail.html"
    context_object_name = "appointment"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and (
            request.user.has_perm_code("appointments.manage")
            or request.user.has_perm_code("appointments.approve")
        ):
            self.permission_code = None
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return staff_appointment_detail_queryset(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        branch = self.object.branch
        reschedule_form = AppointmentRescheduleForm()
        if branch is not None:
            reschedule_form.fields["starts_at"].help_text = (
                f"Horario de la sede: {branch_hours_text(branch, self.object.appointment_type)}."
            )
        context.update(
            status_form=AppointmentStatusForm(current_status=self.object.status),
            contact_form=AppointmentContactForm(),
            reschedule_form=reschedule_form,
            branch_form=AppointmentBranchAssignmentForm(
                user=self.request.user,
                initial={"branch": branch},
            ),
            can_manage=_has_staff_appointment_permission(self.request.user, "appointments.manage", branch),
            can_contact=_has_staff_appointment_permission(self.request.user, "appointments.contact", branch),
            can_approve=_has_staff_appointment_permission(self.request.user, "appointments.approve", branch),
        )
        return context


class StaffAppointmentCreateView(PermissionCodeRequiredMixin, FormView):
    permission_code = "appointments.manage"
    template_name = "appointments/internal/form.html"
    form_class = StaffAppointmentCreateForm

    def get_initial(self):
        """ES: Preselecciona únicamente una sede que el actor puede administrar.

        EN: Preselects only a branch the actor is authorized to manage.
        """

        initial = super().get_initial()
        branches = accessible_branches_queryset(
            self.request.user,
            permission_codes=("appointments.manage",),
        )
        preferred = getattr(self.request.user, "branch", None)
        if preferred and branches.filter(pk=preferred.pk).exists():
            initial["branch"] = preferred
        elif branches.count() == 1:
            initial["branch"] = branches.first()
        return initial

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        try:
            appointment = create_staff_appointment(actor=self.request.user, cleaned_data=form.cleaned_data)
        except (PermissionDenied, ValidationError) as exc:
            form.add_error(None, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
            return self.form_invalid(form)
        messages.success(self.request, "Solicitud registrada; aún requiere confirmación humana.")
        return redirect("appointments_internal:detail", pk=appointment.pk)


def _staff_scoped_appointment(request, pk):
    return get_object_or_404(staff_appointment_detail_queryset(request.user), pk=pk)


def _has_staff_appointment_permission(user, permission_code, branch):
    """ES: Exige alcance global cuando una solicitud aún no tiene sucursal.

    EN: Requires global scope while a request does not have an assigned branch.
    """

    if branch is None:
        return has_global_permission(user, permission_code)
    return user.has_perm_code(permission_code, branch)


class StaffAppointmentBranchView(PermissionCodeRequiredMixin, View):
    permission_code = "appointments.manage"

    def post(self, request, pk):
        appointment = _staff_scoped_appointment(request, pk)
        form = AppointmentBranchAssignmentForm(request.POST, user=request.user)
        if form.is_valid():
            try:
                assign_appointment_branch(
                    appointment_id=appointment.pk,
                    actor=request.user,
                    branch=form.cleaned_data["branch"],
                    note=form.cleaned_data["note"],
                )
            except (PermissionDenied, ValidationError) as exc:
                messages.error(request, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
            else:
                messages.success(request, "Sucursal acordada registrada. La cita todavía requiere confirmación.")
        else:
            messages.error(request, "Selecciona una sucursal dentro de tu alcance.")
        return redirect("appointments_internal:detail", pk=appointment.pk)


class StaffAppointmentContactView(PermissionCodeRequiredMixin, View):
    permission_code = "appointments.contact"

    def post(self, request, pk):
        appointment = _staff_scoped_appointment(request, pk)
        form = AppointmentContactForm(request.POST)
        if form.is_valid():
            try:
                register_contact_attempt(appointment_id=appointment.pk, actor=request.user, **form.cleaned_data)
            except (PermissionDenied, ValidationError) as exc:
                messages.error(request, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
            else:
                messages.success(request, "Gestión de contacto registrada.")
        else:
            messages.error(request, "Revisa el canal y el resultado del contacto.")
        return redirect("appointments_internal:detail", pk=appointment.pk)


class StaffAppointmentConfirmView(PermissionCodeRequiredMixin, View):
    permission_code = "appointments.approve"

    def post(self, request, pk):
        appointment = _staff_scoped_appointment(request, pk)
        try:
            confirm_appointment(appointment_id=appointment.pk, actor=request.user)
        except (PermissionDenied, ValidationError) as exc:
            messages.error(request, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
        else:
            messages.success(request, "Cita confirmada con disponibilidad validada.")
        return redirect("appointments_internal:detail", pk=appointment.pk)


class StaffAppointmentStatusView(PermissionCodeRequiredMixin, View):
    permission_code = "appointments.manage"

    def post(self, request, pk):
        appointment = _staff_scoped_appointment(request, pk)
        form = AppointmentStatusForm(request.POST, current_status=appointment.status)
        if form.is_valid():
            try:
                transition_appointment(
                    appointment_id=appointment.pk,
                    actor=request.user,
                    new_status=form.cleaned_data["status"],
                    note=form.cleaned_data["note"],
                )
            except (PermissionDenied, ValidationError) as exc:
                messages.error(request, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
            else:
                messages.success(request, "Estado actualizado.")
        else:
            messages.error(request, "Revisa el estado y el motivo.")
        return redirect("appointments_internal:detail", pk=appointment.pk)


class StaffAppointmentRescheduleView(PermissionCodeRequiredMixin, View):
    permission_code = "appointments.manage"

    def post(self, request, pk):
        appointment = _staff_scoped_appointment(request, pk)
        form = AppointmentRescheduleForm(request.POST)
        if form.is_valid():
            try:
                propose_reschedule(
                    appointment_id=appointment.pk,
                    actor=request.user,
                    starts_at=form.cleaned_data["starts_at"],
                    note=form.cleaned_data["note"],
                )
            except (PermissionDenied, ValidationError) as exc:
                messages.error(request, "; ".join(exc.messages) if hasattr(exc, "messages") else str(exc))
            else:
                messages.success(request, "Propuesta enviada; requiere respuesta del cliente.")
        else:
            messages.error(request, "Selecciona un horario futuro válido.")
        return redirect("appointments_internal:detail", pk=appointment.pk)


class AppointmentConfigureMixin(PermissionCodeRequiredMixin):
    permission_code = "appointments.configure"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and accessible_branch_ids(
            request.user,
            permission_codes=(self.permission_code,),
        ) is not None and self.__class__.__name__.startswith("AppointmentType"):
            raise PermissionDenied("La configuración global de tipos requiere alcance global.")
        return super().dispatch(request, *args, **kwargs)


class AppointmentConfigView(AppointmentConfigureMixin, TemplateView):
    template_name = "appointments/internal/config.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        branch_ids = accessible_branch_ids(self.request.user, permission_codes=("appointments.configure",))
        availability = availability_rules_queryset()
        if branch_ids is not None:
            availability = availability.filter(branch_id__in=branch_ids)
        context["appointment_types"] = AppointmentType.objects.order_by("name")
        context["availability_rules"] = availability
        context["can_manage_global_types"] = branch_ids is None
        return context


class AppointmentTypeCreateView(AppointmentConfigureMixin, CreateView):
    model = AppointmentType
    form_class = AppointmentTypeForm
    template_name = "appointments/internal/config_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        audit_log(user=self.request.user, action="appointments.type.create", target=self.object)
        messages.success(self.request, "Tipo de cita creado.")
        return response

    def get_success_url(self):
        return reverse("appointments_internal:config")


class AppointmentTypeUpdateView(AppointmentConfigureMixin, UpdateView):
    model = AppointmentType
    form_class = AppointmentTypeForm
    template_name = "appointments/internal/config_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        audit_log(user=self.request.user, action="appointments.type.update", target=self.object)
        messages.success(self.request, "Tipo de cita actualizado.")
        return response

    def get_success_url(self):
        return reverse("appointments_internal:config")


class AppointmentAvailabilityCreateView(AppointmentConfigureMixin, CreateView):
    model = AppointmentAvailability
    form_class = AppointmentAvailabilityForm
    template_name = "appointments/internal/config_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        audit_log(
            user=self.request.user,
            action="appointments.availability.create",
            target=self.object,
            branch=self.object.branch,
        )
        messages.success(self.request, "Disponibilidad creada.")
        return response

    def get_success_url(self):
        return reverse("appointments_internal:config")


class AppointmentAvailabilityUpdateView(AppointmentConfigureMixin, UpdateView):
    model = AppointmentAvailability
    form_class = AppointmentAvailabilityForm
    template_name = "appointments/internal/config_form.html"

    def get_queryset(self):
        queryset = AppointmentAvailability.objects.all()
        branch_ids = accessible_branch_ids(self.request.user, permission_codes=("appointments.configure",))
        if branch_ids is not None:
            queryset = queryset.filter(branch_id__in=branch_ids)
        return queryset

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        response = super().form_valid(form)
        audit_log(
            user=self.request.user,
            action="appointments.availability.update",
            target=self.object,
            branch=self.object.branch,
        )
        messages.success(self.request, "Disponibilidad actualizada.")
        return response

    def get_success_url(self):
        return reverse("appointments_internal:config")
