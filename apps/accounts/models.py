from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

from apps.common.models import TimeStampedModel


class PermissionCode(TimeStampedModel):
    module = models.CharField(max_length=80, db_index=True)
    code = models.CharField(max_length=120, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["module", "code"]
        verbose_name = "Permiso"
        verbose_name_plural = "Permisos"

    def __str__(self):
        return self.code


class Role(TimeStampedModel):
    class RoleType(models.TextChoices):
        SYSTEM = "system", "Sistema"
        BUSINESS = "business", "Negocio"
        CUSTOM = "custom", "Personalizado"

    code = models.SlugField(max_length=80, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    role_type = models.CharField(max_length=20, choices=RoleType.choices, default=RoleType.BUSINESS)
    level = models.PositiveSmallIntegerField(default=50, help_text="Menor número = mayor autoridad")
    permissions = models.ManyToManyField(PermissionCode, blank=True, related_name="roles")
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["level", "name"]
        verbose_name = "Rol"
        verbose_name_plural = "Roles"

    def __str__(self):
        return self.name


class User(AbstractUser):
    email = models.EmailField(unique=True, db_index=True)
    phone = models.CharField(max_length=30, blank=True)
    branch = models.ForeignKey("branches.Branch", null=True, blank=True, on_delete=models.SET_NULL, related_name="users")
    must_change_password = models.BooleanField(default=False)
    failed_login_count = models.PositiveSmallIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_password_change_at = models.DateTimeField(null=True, blank=True)
    REQUIRED_FIELDS = ["email"]

    class Meta:
        indexes = [models.Index(fields=["email"]), models.Index(fields=["username"]), models.Index(fields=["is_active"])]
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

    @property
    def is_locked(self):
        return bool(self.locked_until and self.locked_until > timezone.now())

    def role_codes(self):
        return list(self.user_roles.filter(is_active=True, role__is_active=True).values_list("role__code", flat=True))

    def has_role(self, code):
        return code in self.role_codes()

    def has_perm_code(self, code, branch=None):
        if self.is_superuser:
            return True
        qs = self.user_roles.filter(is_active=True, role__is_active=True, role__permissions__code=code)
        if branch is not None:
            qs = qs.filter(models.Q(branch=branch) | models.Q(branch__isnull=True))
        return qs.exists()


class UserRole(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.PROTECT, related_name="user_roles")
    branch = models.ForeignKey("branches.Branch", null=True, blank=True, on_delete=models.CASCADE, related_name="user_roles")
    is_active = models.BooleanField(default=True, db_index=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    assigned_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_roles")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "role", "branch"], name="unique_user_role_per_branch")]
        indexes = [models.Index(fields=["user", "is_active"]), models.Index(fields=["role", "is_active"])]
        verbose_name = "Rol asignado"
        verbose_name_plural = "Roles asignados"

    def __str__(self):
        return f"{self.user} - {self.role}"
