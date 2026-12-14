"""ES: Verifica periodos, granularidad y comparativos seguros de BI en R7.

EN: Verifies R7 BI periods, granularity, and safe comparisons.
"""

from datetime import date, datetime
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.accounts.models import PermissionCode, Role, UserRole
from apps.analytics.forms import CommercialAnalyticsFilterForm
from apps.analytics.permissions import AnalyticsVisibility, restrict_analytics_payload
from apps.analytics.selectors import commercial_dashboard_data
from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.sales.models import SaleRecord


class AnalyticsTemporalFilterTests(TestCase):
    def setUp(self):
        company = Company.objects.create(
            legal_name="Temporal R7 S.A.", commercial_name="Temporal R7", ruc="1799999999043"
        )
        self.branch = Branch.objects.create(
            company=company,
            name="Temporal Quito",
            code="temporal-r7",
            city="Quito",
        )
        permission, _ = PermissionCode.objects.get_or_create(
            module="analytics",
            code="analytics.view",
            defaults={"name": "Ver BI"},
        )
        role = Role.objects.create(code="temporal_r7", name="Temporal R7")
        role.permissions.add(permission)
        self.user = get_user_model().objects.create_user(
            username="temporal-r7",
            email="temporal-r7@example.com",
            password="x",
        )
        UserRole.objects.create(user=self.user, role=role, branch=self.branch)
        customer = Customer.objects.create(
            first_name="Cliente",
            last_name="Temporal",
            email="temporal-customer@example.com",
            assigned_branch=self.branch,
        )
        self.sales = [
            SaleRecord.objects.create(
                number=f"TEMP-R7-{index}",
                kind=SaleRecord.Kind.SALE,
                status=SaleRecord.Status.SOLD,
                customer=customer,
                branch=self.branch,
                total=amount,
            )
            for index, amount in enumerate(
                (
                    Decimal("5.00"),
                    Decimal("7.00"),
                    Decimal("10.00"),
                    Decimal("20.00"),
                    Decimal("40.00"),
                ),
                start=1,
            )
        ]
        timestamps = (
            datetime(2026, 10, 31, 18, 0),
            datetime(2026, 11, 24, 12, 0),
            datetime(2026, 11, 25, 0, 0),
            datetime(2026, 11, 25, 23, 59, 59),
            datetime(2026, 11, 26, 0, 0),
        )
        for sale, timestamp in zip(self.sales, timestamps, strict=True):
            SaleRecord.objects.filter(pk=sale.pk).update(
                created_at=timezone.make_aware(timestamp, timezone.get_current_timezone())
            )

    @patch("apps.analytics.forms.timezone.localdate", return_value=date(2026, 11, 25))
    def test_calendar_presets_resolve_complete_and_to_date_ranges(self, _localdate):
        current = CommercialAnalyticsFilterForm(data={}, user=self.user)
        self.assertTrue(current.is_valid(), current.errors)
        self.assertEqual(current.cleaned_data["period"], "current_month")
        self.assertEqual(current.cleaned_data["start_date"], date(2026, 11, 1))
        self.assertEqual(current.cleaned_data["end_date"], date(2026, 11, 25))

        previous_quarter = CommercialAnalyticsFilterForm(
            data={"period": "previous_quarter", "granularity": "quarter"},
            user=self.user,
        )
        self.assertTrue(previous_quarter.is_valid(), previous_quarter.errors)
        self.assertEqual(previous_quarter.cleaned_data["start_date"], date(2026, 7, 1))
        self.assertEqual(previous_quarter.cleaned_data["end_date"], date(2026, 9, 30))

    def test_custom_range_requires_both_ordered_boundaries(self):
        incomplete = CommercialAnalyticsFilterForm(
            data={"period": "custom", "start_date": "2026-11-01"},
            user=self.user,
        )
        self.assertFalse(incomplete.is_valid())
        self.assertIn("end_date", incomplete.errors)

        reversed_range = CommercialAnalyticsFilterForm(
            data={
                "period": "custom",
                "start_date": "2026-11-26",
                "end_date": "2026-11-25",
            },
            user=self.user,
        )
        self.assertFalse(reversed_range.is_valid())
        self.assertIn("end_date", reversed_range.errors)

    def test_day_boundaries_are_inclusive_and_month_buckets_are_stable(self):
        daily = commercial_dashboard_data(
            self.user,
            {
                "start_date": date(2026, 11, 25),
                "end_date": date(2026, 11, 25),
                "granularity": "day",
            },
        )
        self.assertEqual(daily["metrics"]["sales_count"], 2)
        self.assertEqual(daily["metrics"]["sales_total"], Decimal("30.00"))
        self.assertEqual(daily["metrics"]["previous_sales_total"], Decimal("7.00"))
        self.assertEqual(daily["sales_trend"][0]["period_label"], "25/11/2026")

        monthly = commercial_dashboard_data(
            self.user,
            {
                "start_date": date(2026, 10, 1),
                "end_date": date(2026, 11, 30),
                "granularity": "month",
            },
        )
        self.assertEqual(monthly["trend_granularity"], "month")
        self.assertEqual(
            [row["period_label"] for row in monthly["sales_trend"]],
            ["10/2026", "11/2026"],
        )
        self.assertEqual(
            [row["total"] for row in monthly["sales_trend"]],
            [Decimal("5.00"), Decimal("77.00")],
        )
        self.assertEqual(max(row["chart_percent"] for row in monthly["sales_trend"]), 100)
        self.assertTrue(all(isinstance(row["chart_percent"], int) for row in monthly["sales_trend"]))
        self.assertEqual(
            [row["period_label"] for row in monthly["monthly_sales_trend"]],
            ["10/2026", "11/2026"],
        )
        self.assertEqual(
            [row["total"] for row in monthly["monthly_sales_trend"]],
            [Decimal("5.00"), Decimal("77.00")],
        )

        quarterly = commercial_dashboard_data(
            self.user,
            {
                "start_date": date(2026, 10, 1),
                "end_date": date(2026, 12, 31),
                "granularity": "quarter",
            },
        )
        self.assertEqual(quarterly["sales_trend"][0]["period_label"], "T4 2026")

        yearly = commercial_dashboard_data(
            self.user,
            {"start_date": date(2020, 1, 1), "end_date": date(2026, 12, 31)},
        )
        self.assertEqual(yearly["trend_granularity"], "year")
        self.assertEqual(yearly["sales_trend"][0]["period_label"], "2026")

    def test_html_renders_filter_errors_and_api_rejects_invalid_range(self):
        self.client.force_login(self.user)
        params = {
            "period": "custom",
            "start_date": "2026-11-26",
            "end_date": "2026-11-25",
        }
        page = self.client.get("/dashboard/analytics/", params)
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "La fecha final debe ser posterior a la inicial.")
        api = self.client.get("/api/commercial-analytics/summary/", params)
        self.assertEqual(api.status_code, 400)

    @patch("apps.analytics.forms.timezone.localdate", return_value=date(2026, 11, 25))
    def test_html5_date_filters_render_iso_and_parse_browser_payloads(self, _localdate):
        form = CommercialAnalyticsFilterForm(user=self.user)
        start_html = str(form["start_date"])
        end_html = str(form["end_date"])
        self.assertIn('type="date"', start_html)
        self.assertIn('value="2026-11-01"', start_html)
        self.assertIn('value="2026-11-25"', end_html)
        self.assertNotIn("01/11/2026", start_html)
        self.assertNotIn("25/11/2026", end_html)
        for name in ("start_date", "end_date"):
            field = form.fields[name]
            self.assertFalse(field.localize)
            self.assertEqual(field.widget.format, "%Y-%m-%d")
            self.assertEqual(field.input_formats[0], "%Y-%m-%d")

        self.client.force_login(self.user)
        page = self.client.get("/dashboard/analytics/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, 'name="start_date"')
        self.assertContains(page, 'value="2026-11-01"')
        self.assertNotContains(page, 'value="01/11/2026"')

        custom = CommercialAnalyticsFilterForm(
            data={"period": "custom", "start_date": "2026-11-01", "end_date": "2026-11-25"},
            user=self.user,
        )
        self.assertTrue(custom.is_valid(), custom.errors)
        self.assertEqual(custom.cleaned_data["start_date"], date(2026, 11, 1))
        self.assertEqual(custom.cleaned_data["end_date"], date(2026, 11, 25))

        localized = CommercialAnalyticsFilterForm(
            data={"period": "custom", "start_date": "01/11/2026", "end_date": "25/11/2026"},
            user=self.user,
        )
        self.assertTrue(localized.is_valid(), localized.errors)

        invalid = CommercialAnalyticsFilterForm(
            data={"period": "custom", "start_date": "2026-13-40", "end_date": "2026-11-25"},
            user=self.user,
        )
        self.assertFalse(invalid.is_valid())
        self.assertIn("start_date", invalid.errors)


def test_hidden_revenue_cannot_leak_branch_ranking():
    payload = {
        "metrics": {},
        "sales_trend": [],
        "trend_granularity": "month",
        "trend_granularity_label": "mensual",
        "branch_performance": [
            {"branch_id": 1, "branch__name": "Sucursal A", "sales": 1, "total": Decimal("999.00")},
            {"branch_id": 2, "branch__name": "Sucursal B", "sales": 3, "total": Decimal("1.00")},
        ],
    }

    result = restrict_analytics_payload(
        payload,
        AnalyticsVisibility(sales=True, global_branches=True),
    )

    assert [row["branch_id"] for row in result["branch_performance"]] == [2, 1]
    assert all("total" not in row for row in result["branch_performance"])
