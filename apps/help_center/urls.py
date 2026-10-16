"""ES: Este módulo declara el enrutamiento URL para el dominio de ayuda.

EN: This module declares URL routing for the help center domain.

Contexto existente / Existing context:
URL routing for the help center domain.
"""

from django.urls import path

from apps.help_center.views import (
    HelpArticleDetailView,
    HelpArticlePrintView,
    HelpChecklistDetailView,
    HelpHomeView,
    HelpSearchView,
    ToggleChecklistItemView,
    ToggleTrainingModeView,
)

app_name = "help_center"

urlpatterns = [
    path("", HelpHomeView.as_view(), name="home"),
    path("search/", HelpSearchView.as_view(), name="search"),
    path("articles/<slug:slug>/", HelpArticleDetailView.as_view(), name="article"),
    path("articles/<slug:slug>/print/", HelpArticlePrintView.as_view(), name="article_print"),
    path("checklists/<slug:slug>/", HelpChecklistDetailView.as_view(), name="checklist"),
    path("checklists/items/<int:item_id>/toggle/", ToggleChecklistItemView.as_view(), name="toggle_item"),
    path("training-mode/", ToggleTrainingModeView.as_view(), name="training_mode"),
]
