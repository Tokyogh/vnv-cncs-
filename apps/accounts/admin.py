from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from apps.accounts.models import PermissionCode, Role, User, UserRole
class UserRoleInline(admin.TabularInline):
    model = UserRole
    fk_name = 'user'
    extra = 0
    autocomplete_fields = ['role', 'branch', 'assigned_by']
@admin.register(User)
class VinovaUserAdmin(UserAdmin):
    inlines = [UserRoleInline]
    list_display = ['username','email','first_name','last_name','branch','is_active','is_staff']
    search_fields = ['username','email','first_name','last_name']
    fieldsets = UserAdmin.fieldsets + (('Vinova Pro', {'fields': ('phone','branch','must_change_password','locked_until')}),)
@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name','code','role_type','level','is_active']; search_fields = ['name','code']; filter_horizontal = ['permissions']
@admin.register(PermissionCode)
class PermissionCodeAdmin(admin.ModelAdmin):
    list_display = ['module','code','name']; search_fields = ['module','code','name']; list_filter = ['module']
