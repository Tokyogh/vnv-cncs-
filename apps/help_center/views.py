"""ES: Este módulo orquesta solicitudes HTTP, permisos y respuestas para el dominio de ayuda.

EN: This module orchestrates HTTP requests, permissions, and responses for the help center domain.

Contexto existente / Existing context:
HTTP views and request orchestration for the help center domain.
"""

from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import TemplateView

from apps.help_center.forms import HelpSearchForm
from apps.help_center.models import HelpChecklistItem
from apps.help_center.selectors import (
    checklist_progress,
    resource_visible_to_user,
    visible_articles_for_user,
    visible_checklists_for_user,
)
from apps.help_center.services import set_training_mode, toggle_checklist_item


class HelpAccessMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.can_view_help:
            raise PermissionDenied("No tienes acceso al centro de ayuda.")
        return super().dispatch(request, *args, **kwargs)


class HelpHomeView(HelpAccessMixin, TemplateView):
    template_name = "help_center/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        articles = visible_articles_for_user(self.request.user)
        checklists = visible_checklists_for_user(self.request.user)
        categories = {}
        for article in articles:
            categories.setdefault(article.category, []).append(article)
        context.update(
            {
                "featured_articles": [article for article in articles if article.is_featured][:6],
                "article_categories": list(categories.items()),
                "checklist_cards": [checklist_progress(checklist, self.request.user) for checklist in checklists],
                "search_form": HelpSearchForm(),
            }
        )
        return context


class HelpSearchView(HelpAccessMixin, TemplateView):
    template_name = "help_center/search.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        form = HelpSearchForm(self.request.GET)
        query = ""
        results = []
        if form.is_valid():
            query = form.cleaned_data["q"].strip()
            if query:
                results = visible_articles_for_user(self.request.user, query=query)
        context.update({"form": form, "query": query, "results": results})
        return context


class ArticleMixin(HelpAccessMixin):
    def get_article(self):
        slug = self.kwargs["slug"]
        article = next(
            (item for item in visible_articles_for_user(self.request.user) if item.slug == slug),
            None,
        )
        if not article:
            raise Http404("Artículo no encontrado.")
        return article


class HelpArticleDetailView(ArticleMixin, TemplateView):
    template_name = "help_center/article_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["article"] = self.get_article()
        return context


class HelpArticlePrintView(ArticleMixin, TemplateView):
    template_name = "help_center/article_print.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["article"] = self.get_article()
        return context


class HelpChecklistDetailView(HelpAccessMixin, TemplateView):
    template_name = "help_center/checklist_detail.html"

    def get_checklist(self):
        slug = self.kwargs["slug"]
        checklist = next(
            (item for item in visible_checklists_for_user(self.request.user) if item.slug == slug),
            None,
        )
        if not checklist:
            raise Http404("Checklist no encontrado.")
        return checklist

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(checklist_progress(self.get_checklist(), self.request.user))
        return context


class ToggleChecklistItemView(HelpAccessMixin, View):
    def post(self, request, item_id, *args, **kwargs):
        item = HelpChecklistItem.objects.select_related("checklist").filter(pk=item_id).first()
        if not item or not item.checklist.is_published or not resource_visible_to_user(item.checklist, request.user):
            raise Http404("Paso de checklist no encontrado.")
        completed = toggle_checklist_item(user=request.user, item=item)
        messages.success(request, "Paso marcado como completado." if completed else "Paso marcado como pendiente.")
        return redirect(reverse("help_center:checklist", kwargs={"slug": item.checklist.slug}))


class ToggleTrainingModeView(HelpAccessMixin, View):
    def post(self, request, *args, **kwargs):
        enabled = request.POST.get("enabled") == "1"
        set_training_mode(user=request.user, enabled=enabled)
        messages.success(
            request,
            "Modo capacitación activado." if enabled else "Modo capacitación desactivado.",
        )
        next_url = request.POST.get("next", "")
        if not url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            next_url = reverse("help_center:home")
        return redirect(next_url)
