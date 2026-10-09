from __future__ import annotations

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, ListView, TemplateView, UpdateView

from apps.accounts.forms import (
    AdminPasswordSetForm,
    AvatarUploadForm,
    InternalUserCreateForm,
    InternalUserUpdateForm,
    UserRoleAssignForm,
    UserSearchForm,
    VinovaLoginForm,
)
from apps.accounts.models import User, UserRole
from apps.accounts.selectors import active_user_roles_for, manageable_users_queryset, user_detail_queryset, user_list_queryset, visible_user_roles_for
from apps.accounts.services import (
    assign_role_to_user,
    create_internal_user,
    remove_user_role,
    set_user_password_by_admin,
    toggle_user_active_state,
    update_internal_user,
)
from apps.accounts.storage import resolved_avatar_provider
from apps.common.http import safe_next_url


class VinovaLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = VinovaLoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        self.request.session["vinova_2fa_verified"] = False
        return response

    def get_success_url(self):
        user = self.request.user
        if getattr(user, "can_access_internal_panel", False):
            return reverse("dashboard:staff_home")
        return reverse("accounts:profile")

    def form_invalid(self, form):
        messages.error(self.request, "No se pudo iniciar sesión. Revisa el usuario/correo y contraseña.")
        return super().form_invalid(form)


class VinovaLogoutView(LogoutView):
    next_page = reverse_lazy("accounts:login")




class UserProfileView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/profile.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["active_roles"] = active_user_roles_for(self.request.user)
        ctx["avatar_form"] = AvatarUploadForm()
        return ctx


class AvatarUpdateView(LoginRequiredMixin, View):
    """Subida, sustitución y edición del avatar del propio usuario."""

    def post(self, request):
        form = AvatarUploadForm(request.POST, request.FILES)
        if not form.is_valid():
            errors = " ".join(error for field_errors in form.errors.values() for error in field_errors)
            messages.error(request, f"No se pudo actualizar la fotografía. {errors}".strip())
            return redirect("accounts:profile")

        user = request.user
        old_name = user.avatar.name if user.avatar else None
        old_storage = user.avatar.storage if user.avatar else None

        user.avatar = form.cleaned_data["avatar"]
        user.avatar_provider = resolved_avatar_provider()
        user.save(update_fields=["avatar", "avatar_provider"])

        if old_name and old_name != user.avatar.name:
            old_storage.delete(old_name)

        messages.success(request, "Fotografía de perfil actualizada.")
        return redirect("accounts:profile")


class AvatarDeleteView(LoginRequiredMixin, View):
    def post(self, request):
        user = request.user
        if not user.avatar:
            messages.info(request, "No tienes una fotografía de perfil registrada.")
            return redirect("accounts:profile")

        user.delete_avatar()
        user.save(update_fields=["avatar", "avatar_provider"])
        messages.success(request, "Fotografía de perfil eliminada.")
        return redirect("accounts:profile")


class PermissionCodeRequiredMixin(LoginRequiredMixin):
    permission_code: str | None = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if self.permission_code and not request.user.has_perm_code(self.permission_code):
            raise PermissionDenied("No tienes permisos para acceder a este módulo.")
        return super().dispatch(request, *args, **kwargs)


class UserListView(PermissionCodeRequiredMixin, ListView):
    permission_code = "accounts.manage_users"
    template_name = "accounts/user_list.html"
    context_object_name = "users"
    paginate_by = 20

    def get_queryset(self):
        self.search_form = UserSearchForm(self.request.GET)
        query = ""
        if self.search_form.is_valid():
            query = self.search_form.cleaned_data.get("q", "")
        return user_list_queryset(self.request.user, query=query)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search_form"] = self.search_form
        ctx["query"] = self.request.GET.get("q", "")
        ctx["total_users"] = self.object_list.count()
        return ctx


class UserCreateView(PermissionCodeRequiredMixin, CreateView):
    permission_code = "accounts.manage_users"
    template_name = "accounts/user_form.html"
    form_class = InternalUserCreateForm
    model = User

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        self.object = create_internal_user(actor=self.request.user, form=form)
        messages.success(self.request, "Usuario creado correctamente.")
        return redirect("accounts:user_detail", pk=self.object.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["mode"] = "create"
        ctx["page_heading"] = "Crear usuario interno"
        return ctx


class UserDetailView(PermissionCodeRequiredMixin, DetailView):
    permission_code = "accounts.manage_users"
    template_name = "accounts/user_detail.html"
    context_object_name = "managed_user"

    def get_queryset(self):
        return user_detail_queryset(self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["role_form"] = UserRoleAssignForm(user=self.request.user)
        ctx["password_form"] = AdminPasswordSetForm(user=self.object)
        ctx["active_roles"] = visible_user_roles_for(self.request.user, self.object)
        return ctx


class UserUpdateView(PermissionCodeRequiredMixin, UpdateView):
    permission_code = "accounts.manage_users"
    template_name = "accounts/user_form.html"
    form_class = InternalUserUpdateForm
    context_object_name = "managed_user"

    def get_queryset(self):
        return user_detail_queryset(self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        self.object = update_internal_user(actor=self.request.user, user=self.object, form=form)
        messages.success(self.request, "Usuario actualizado correctamente.")
        return redirect("accounts:user_detail", pk=self.object.pk)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["mode"] = "update"
        ctx["page_heading"] = "Editar usuario"
        return ctx


class UserAssignRoleView(PermissionCodeRequiredMixin, View):
    permission_code = "accounts.assign_roles"

    def post(self, request, pk):
        user = get_object_or_404(manageable_users_queryset(request.user, active_only=False), pk=pk)
        form = UserRoleAssignForm(request.POST, user=request.user)
        if form.is_valid():
            try:
                assign_role_to_user(
                    actor=request.user,
                    user=user,
                    role=form.cleaned_data["role"],
                    branch=form.cleaned_data.get("branch"),
                    starts_at=form.cleaned_data.get("starts_at"),
                    expires_at=form.cleaned_data.get("expires_at"),
                )
            except (PermissionDenied, ValueError) as exc:
                messages.error(request, str(exc))
                return redirect("accounts:user_detail", pk=user.pk)
            messages.success(request, "Rol asignado correctamente.")
        else:
            errors = []
            for field, field_errors in form.errors.items():
                label = form.fields[field].label if field in form.fields else "Formulario"
                for error in field_errors:
                    errors.append(f"{label}: {error}")
            messages.error(request, "No se pudo asignar el rol. " + " ".join(errors))
        return redirect("accounts:user_detail", pk=user.pk)


class UserRemoveRoleView(PermissionCodeRequiredMixin, View):
    permission_code = "accounts.assign_roles"

    def post(self, request, pk, user_role_pk):
        user_role = get_object_or_404(
            UserRole.objects.select_related("user", "role", "branch"),
            pk=user_role_pk,
            user_id=pk,
            user__in=manageable_users_queryset(request.user, active_only=False),
        )
        try:
            remove_user_role(actor=request.user, user_role=user_role)
            messages.success(request, "Rol retirado correctamente.")
        except PermissionDenied as exc:
            messages.error(request, str(exc))
        return redirect("accounts:user_detail", pk=pk)


class UserToggleActiveView(PermissionCodeRequiredMixin, View):
    permission_code = "accounts.manage_users"

    def post(self, request, pk):
        user = get_object_or_404(manageable_users_queryset(request.user, active_only=False), pk=pk)
        if user.pk == request.user.pk:
            messages.error(request, "No puedes desactivar tu propio usuario desde esta acción.")
            return redirect("accounts:user_detail", pk=user.pk)
        toggle_user_active_state(actor=request.user, user=user)
        state = "activado" if user.is_active else "desactivado"
        messages.success(request, f"Usuario {state} correctamente.")
        fallback = reverse("accounts:user_detail", kwargs={"pk": user.pk})
        return redirect(safe_next_url(request, request.POST.get("next"), fallback))


class UserAdminPasswordView(PermissionCodeRequiredMixin, View):
    permission_code = "accounts.manage_users"

    def post(self, request, pk):
        user = get_object_or_404(manageable_users_queryset(request.user, active_only=False), pk=pk)
        form = AdminPasswordSetForm(request.POST, user=user)
        if form.is_valid():
            set_user_password_by_admin(
                actor=request.user,
                user=user,
                password=form.cleaned_data["password2"],
                must_change_password=form.cleaned_data.get("must_change_password", True),
            )
            messages.success(request, "Contraseña actualizada correctamente.")
        else:
            messages.error(request, "No se pudo cambiar la contraseña. Revisa la seguridad y coincidencia.")
        return redirect("accounts:user_detail", pk=user.pk)
