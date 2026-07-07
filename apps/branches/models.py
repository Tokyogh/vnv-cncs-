from django.db import models

from apps.common.models import TimeStampedModel


class Branch(TimeStampedModel):
    class BranchType(models.TextChoices):
        DEALERSHIP = "dealership", "Concesionaria"
        SERVICE_CENTER = "service_center", "Centro de atención"
        WAREHOUSE = "warehouse", "Bodega"
        OFFICE = "office", "Oficina"

    company = models.ForeignKey("companies.Company", on_delete=models.CASCADE, related_name="branches")
    name = models.CharField(max_length=140, db_index=True)
    code = models.SlugField(max_length=60, db_index=True)
    branch_type = models.CharField(max_length=40, choices=BranchType.choices, default=BranchType.DEALERSHIP, db_index=True)
    city = models.CharField(max_length=80, db_index=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    is_public = models.BooleanField(default=True, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["company", "code"], name="unique_branch_code_per_company")]
        indexes = [models.Index(fields=["city", "branch_type", "is_active"])]
        verbose_name = "Sucursal"
        verbose_name_plural = "Sucursales"

    def __str__(self):
        return f"{self.name} - {self.city}"
