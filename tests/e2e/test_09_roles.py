from __future__ import annotations

import pytest

from apps.accounts.models import PermissionCode, Role, User, UserRole
from tests.e2e.helpers.base import VinovaE2EBase

pytestmark = pytest.mark.e2e


class TestRoleAndPermissionBoundaries(VinovaE2EBase):
    def test_09_role_and_permission_boundaries(self):
        permission = PermissionCode.objects.create(module="sales", code="sales.quote", name="Cotizar")
        dashboard_permission = PermissionCode.objects.create(module="dashboard", code="dashboard.view", name="Dashboard")
        role = Role.objects.create(code="vendedor-e2e", name="Vendedor E2E")
        role.permissions.add(permission, dashboard_permission)
        seller = User.objects.create_user(
            username="seller-e2e",
            email="seller.e2e@example.com",
            password=self.password,
            branch=self.branch,
        )
        UserRole.objects.create(user=seller, role=role, branch=self.branch)
        self.login(seller)
        response = self.page.goto(f"{self.live_server_url}/dashboard/sales/")
        assert response is not None and response.status == 200
        response = self.page.goto(f"{self.live_server_url}/dashboard/security/")
        assert response is not None and response.status == 403
        response = self.page.goto(f"{self.live_server_url}/dashboard/quality/")
        assert response is not None and response.status == 403
