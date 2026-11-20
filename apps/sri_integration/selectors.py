"""ES: Este módulo implementa consultas de lectura conscientes de autorización para el dominio de configuración SRI heredada.

EN: This module implements authorization-aware read queries for the sri integration domain.

Contexto existente / Existing context:
Read queries and authorization-aware selectors for the sri integration domain.
"""

from __future__ import annotations

from django.db.models import Q

from apps.sri_integration.models import SriConfiguration, SriElectronicDocument, SriEstablishment, SriSequence


def sri_document_queryset(configuration, *, query="", status="", date_from=None, date_to=None):
    """ES: Limita expedientes tributarios a la empresa configurada.

    EN: Restricts tax dossiers to the configured company.
    """

    queryset = SriElectronicDocument.objects.filter(configuration=configuration).select_related(
        "invoice", "invoice__sale", "invoice__customer", "invoice__branch", "establishment", "created_by"
    )
    if query:
        queryset = queryset.filter(
            Q(invoice__number__icontains=query)
            | Q(invoice__sale__number__icontains=query)
            | Q(invoice__customer_name__icontains=query)
            | Q(invoice__customer_document__icontains=query)
            | Q(access_key__icontains=query)
            | Q(authorization_number__icontains=query)
        )
    if status:
        queryset = queryset.filter(status=status)
    if date_from:
        queryset = queryset.filter(invoice__issue_date__gte=date_from)
    if date_to:
        queryset = queryset.filter(invoice__issue_date__lte=date_to)
    return queryset.order_by("-created_at", "-pk")


def sri_document_detail_queryset(configuration):
    return sri_document_queryset(configuration).prefetch_related("artifacts")


def _initial_ruc(company) -> str:
    ruc = (company.ruc or "").strip()
    return ruc if len(ruc) == 13 and ruc.isdigit() else ""


def get_or_create_sri_configuration(company):
    config, _ = SriConfiguration.objects.get_or_create(
        company=company,
        defaults={
            "ruc": _initial_ruc(company),
            "legal_name": company.legal_name,
            "commercial_name": company.commercial_name,
            "matrix_address": company.address,
        },
    )
    return config


def sri_establishment_queryset(configuration):
    return SriEstablishment.objects.filter(configuration=configuration).select_related("branch")


def sri_sequence_queryset(configuration):
    return SriSequence.objects.filter(establishment__configuration=configuration).select_related("establishment")
