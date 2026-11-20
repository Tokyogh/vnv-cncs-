"""ES: Este módulo orquesta solicitudes HTTP, permisos y respuestas para el dominio de configuración SRI heredada.

EN: This module orchestrates HTTP requests, permissions, and responses for the sri integration domain.

Contexto existente / Existing context:
HTTP views and request orchestration for the sri integration domain.
"""

from __future__ import annotations

from pathlib import Path

from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView

from apps.accounts.scopes import has_global_permission
from apps.accounts.views import PermissionCodeRequiredMixin
from apps.audit.services import audit_log
from apps.common.modules import OptionalModuleRequiredMixin, is_module_enabled
from apps.documents.downloads import open_private_file_or_404
from apps.enterprise.selectors import get_primary_company, get_public_settings
from apps.enterprise.services import ensure_default_approval_policies
from apps.sri_integration.forms import SriConfigurationForm, SriDocumentSearchForm, SriEstablishmentForm, SriSequenceForm
from apps.sri_integration.models import SriDocumentArtifact, SriEstablishment, SriSequence
from apps.sri_integration.selectors import (
    get_or_create_sri_configuration,
    sri_document_detail_queryset,
    sri_document_queryset,
    sri_establishment_queryset,
    sri_sequence_queryset,
)
from apps.sri_integration.services import create_or_update_establishment, create_or_update_sequence, update_sri_configuration


class SriManageMixin(OptionalModuleRequiredMixin, PermissionCodeRequiredMixin):
    module_code = "sri"
    permission_code = "sri.manage"

    def dispatch(self, request, *args, **kwargs):
        if not is_module_enabled(self.module_code):
            raise Http404("Módulo no disponible.")
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not has_global_permission(request.user, self.permission_code):
            raise PermissionDenied("Solo el rango más alto puede administrar configuración SRI.")
        self.company = get_primary_company()
        if not self.company:
            messages.warning(request, "Primero debes crear la empresa principal de esta instalación.")
            return redirect("companies:create")
        self.public_settings = get_public_settings(self.company)
        self.sri_configuration = get_or_create_sri_configuration(self.company)
        ensure_default_approval_policies(company=self.company)
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["company"] = self.company
        ctx["public_settings"] = self.public_settings
        ctx["sri_configuration"] = self.sri_configuration
        ctx["enterprise_nav"] = [
            ("Resumen", reverse("enterprise:home")),
            ("Empresa", reverse("enterprise:profile")),
            ("Portada pública", reverse("enterprise:public_site")),
            ("Contacto", reverse("enterprise:contact")),
            ("Legal y datos", reverse("enterprise:legal")),
            ("Documentos SRI", reverse("sri_integration:documents")),
            ("SRI base", reverse("sri_integration:configuration")),
            ("Establecimientos SRI", reverse("sri_integration:establishments")),
            ("Secuenciales", reverse("sri_integration:sequences")),
            ("Aprobaciones", reverse("enterprise:approval_policies")),
        ]
        return ctx


class SriDocumentListView(SriManageMixin, ListView):
    template_name = "sri_integration/internal/document_list.html"
    context_object_name = "documents"
    paginate_by = 20

    def get_queryset(self):
        self.search_form = SriDocumentSearchForm(self.request.GET)
        filters = {}
        if self.search_form.is_valid():
            filters = {
                "query": self.search_form.cleaned_data.get("q", ""),
                "status": self.search_form.cleaned_data.get("status", ""),
                "date_from": self.search_form.cleaned_data.get("date_from"),
                "date_to": self.search_form.cleaned_data.get("date_to"),
            }
        return sri_document_queryset(self.sri_configuration, **filters)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class SriDocumentDetailView(SriManageMixin, DetailView):
    template_name = "sri_integration/internal/document_detail.html"
    context_object_name = "document"

    def get_queryset(self):
        return sri_document_detail_queryset(self.sri_configuration)


class SriArtifactDownloadView(SriManageMixin, View):
    """ES: Entrega artefactos privados sin revelar rutas de almacenamiento.

    EN: Delivers private artifacts without exposing storage paths.
    """

    def get(self, request, pk, artifact_pk):
        document = get_object_or_404(sri_document_detail_queryset(self.sri_configuration), pk=pk)
        artifact = get_object_or_404(SriDocumentArtifact, document=document, pk=artifact_pk)
        handle = open_private_file_or_404(artifact.file, context="artefacto tributario SRI")
        audit_log(
            user=request.user,
            action="sri.artifact.download",
            target=document,
            metadata={"artifact_id": artifact.pk, "kind": artifact.kind, "sha256": artifact.sha256},
        )
        extension = Path(artifact.file.name).suffix
        filename = f"sri-{document.access_key}-{artifact.kind}{extension}"
        response = FileResponse(handle, as_attachment=True, filename=filename)
        if artifact.content_type:
            response["Content-Type"] = artifact.content_type
        response["Cache-Control"] = "private, no-store"
        response["X-Content-Type-Options"] = "nosniff"
        return response


class SriConfigurationUpdateView(SriManageMixin, UpdateView):
    form_class = SriConfigurationForm
    template_name = "sri_integration/internal/configuration_form.html"

    def get_object(self):
        return self.sri_configuration

    def form_valid(self, form):
        self.object = update_sri_configuration(actor=self.request.user, config=self.sri_configuration, form=form)
        messages.success(self.request, "Configuración SRI base actualizada correctamente.")
        return redirect("sri_integration:configuration")


class SriEstablishmentListView(SriManageMixin, TemplateView):
    template_name = "sri_integration/internal/establishment_list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["establishments"] = sri_establishment_queryset(self.sri_configuration)
        return ctx


class SriEstablishmentCreateView(SriManageMixin, CreateView):
    form_class = SriEstablishmentForm
    template_name = "sri_integration/internal/establishment_form.html"

    def form_valid(self, form):
        self.object = create_or_update_establishment(actor=self.request.user, configuration=self.sri_configuration, form=form)
        messages.success(self.request, "Establecimiento SRI creado correctamente.")
        return redirect("sri_integration:establishments")


class SriEstablishmentUpdateView(SriManageMixin, UpdateView):
    form_class = SriEstablishmentForm
    template_name = "sri_integration/internal/establishment_form.html"
    context_object_name = "establishment"

    def get_object(self):
        return get_object_or_404(SriEstablishment, configuration=self.sri_configuration, pk=self.kwargs["pk"])

    def form_valid(self, form):
        self.object = create_or_update_establishment(actor=self.request.user, configuration=self.sri_configuration, form=form)
        messages.success(self.request, "Establecimiento SRI actualizado correctamente.")
        return redirect("sri_integration:establishments")


class SriSequenceListView(SriManageMixin, TemplateView):
    template_name = "sri_integration/internal/sequence_list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["sequences"] = sri_sequence_queryset(self.sri_configuration)
        return ctx


class SriSequenceCreateView(SriManageMixin, CreateView):
    form_class = SriSequenceForm
    template_name = "sri_integration/internal/sequence_form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["configuration"] = self.sri_configuration
        return kwargs

    def form_valid(self, form):
        self.object = create_or_update_sequence(actor=self.request.user, form=form)
        messages.success(self.request, "Secuencia SRI creada correctamente.")
        return redirect("sri_integration:sequences")


class SriSequenceUpdateView(SriManageMixin, UpdateView):
    form_class = SriSequenceForm
    template_name = "sri_integration/internal/sequence_form.html"
    context_object_name = "sequence"

    def get_object(self):
        return get_object_or_404(SriSequence, establishment__configuration=self.sri_configuration, pk=self.kwargs["pk"])

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["configuration"] = self.sri_configuration
        return kwargs

    def form_valid(self, form):
        self.object = create_or_update_sequence(actor=self.request.user, form=form)
        messages.success(self.request, "Secuencia SRI actualizada correctamente.")
        return redirect("sri_integration:sequences")
