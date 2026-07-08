from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from apps.accounts.views import PermissionCodeRequiredMixin
from apps.companies.forms import CompanyForm, CompanySearchForm
from apps.companies.models import Company
from apps.companies.selectors import company_detail_queryset, company_list_queryset
from apps.companies.services import create_company, update_company


class CompanyListView(PermissionCodeRequiredMixin, ListView):
    permission_code = "companies.manage"
    template_name = "companies/company_list.html"
    context_object_name = "companies"
    paginate_by = 20

    def get_queryset(self):
        self.search_form = CompanySearchForm(self.request.GET)
        query = ""
        if self.search_form.is_valid():
            query = self.search_form.cleaned_data.get("q", "")
        return company_list_queryset(query=query)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search_form"] = self.search_form
        ctx["query"] = self.request.GET.get("q", "")
        return ctx


class CompanyCreateView(PermissionCodeRequiredMixin, CreateView):
    permission_code = "companies.manage"
    template_name = "companies/company_form.html"
    form_class = CompanyForm
    model = Company

    def form_valid(self, form):
        self.object = create_company(actor=self.request.user, form=form)
        messages.success(self.request, "Empresa creada correctamente.")
        return redirect("companies:detail", pk=self.object.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["mode"] = "create"
        ctx["page_heading"] = "Crear empresa"
        return ctx


class CompanyDetailView(PermissionCodeRequiredMixin, DetailView):
    permission_code = "companies.manage"
    template_name = "companies/company_detail.html"
    context_object_name = "company"

    def get_queryset(self):
        return company_detail_queryset()


class CompanyUpdateView(PermissionCodeRequiredMixin, UpdateView):
    permission_code = "companies.manage"
    template_name = "companies/company_form.html"
    form_class = CompanyForm
    context_object_name = "company"

    def get_queryset(self):
        return company_detail_queryset()

    def form_valid(self, form):
        self.object = update_company(actor=self.request.user, company=self.object, form=form)
        messages.success(self.request, "Empresa actualizada correctamente.")
        return redirect("companies:detail", pk=self.object.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["mode"] = "update"
        ctx["page_heading"] = "Editar empresa"
        return ctx
