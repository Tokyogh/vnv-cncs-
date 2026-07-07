import pytest
from apps.accounts.models import PermissionCode, Role, UserRole
@pytest.mark.django_db
def test_user_can_have_multiple_roles(django_user_model):
    user = django_user_model.objects.create_user(username='ana', email='ana@example.com', password='x')
    p1 = PermissionCode.objects.create(module='vehicles', code='vehicles.view', name='Ver vehículos')
    p2 = PermissionCode.objects.create(module='sales', code='sales.quote', name='Cotizar')
    r1 = Role.objects.create(code='vendedor', name='Vendedor'); r1.permissions.add(p1)
    r2 = Role.objects.create(code='facturacion', name='Facturación'); r2.permissions.add(p2)
    UserRole.objects.create(user=user, role=r1); UserRole.objects.create(user=user, role=r2)
    assert user.has_perm_code('vehicles.view')
    assert user.has_perm_code('sales.quote')
