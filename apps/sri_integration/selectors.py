from __future__ import annotations

from apps.sri_integration.models import SriConfiguration, SriEstablishment, SriSequence


def get_or_create_sri_configuration(company):
    config, _ = SriConfiguration.objects.get_or_create(
        company=company,
        defaults={
            "ruc": company.ruc,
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
