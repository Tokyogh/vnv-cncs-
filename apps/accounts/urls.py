from django.urls import path

from apps.accounts.views import (
    AvatarDeleteView,
    AvatarUpdateView,
    UserAdminPasswordView,
    UserAssignRoleView,
    UserCreateView,
    UserDetailView,
    UserListView,
    UserProfileView,
    UserRemoveRoleView,
    UserToggleActiveView,
    UserUpdateView,
    VinovaLoginView,
    VinovaLogoutView,
)

app_name = "accounts"

urlpatterns = [
    path("login/", VinovaLoginView.as_view(), name="login"),
    path("logout/", VinovaLogoutView.as_view(), name="logout"),
    path("profile/", UserProfileView.as_view(), name="profile"),
    path("profile/avatar/", AvatarUpdateView.as_view(), name="avatar_update"),
    path("profile/avatar/delete/", AvatarDeleteView.as_view(), name="avatar_delete"),
    path("users/", UserListView.as_view(), name="user_list"),
    path("users/new/", UserCreateView.as_view(), name="user_create"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="user_detail"),
    path("users/<int:pk>/edit/", UserUpdateView.as_view(), name="user_update"),
    path("users/<int:pk>/toggle-active/", UserToggleActiveView.as_view(), name="user_toggle_active"),
    path("users/<int:pk>/password/", UserAdminPasswordView.as_view(), name="user_admin_password"),
    path("users/<int:pk>/roles/add/", UserAssignRoleView.as_view(), name="user_assign_role"),
    path("users/<int:pk>/roles/<int:user_role_pk>/remove/", UserRemoveRoleView.as_view(), name="user_remove_role"),
]
