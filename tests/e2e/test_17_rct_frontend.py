"""ES: Evidencia RCT reproducible para multimedia, frontend y métricas de laboratorio.

EN: Reproducible RCT evidence for media, frontend, and lab metrics.
"""

from __future__ import annotations

import json
import os
import re
from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from apps.vehicles.images import ensure_public_vehicle_image
from apps.vehicles.models import VehicleMedia, VehicleResource
from tests.e2e.helpers.assertions import assert_no_document_overflow
from tests.e2e.helpers.base import VinovaE2EBase


pytestmark = pytest.mark.e2e


def _env_enabled(name: str) -> bool:
    return os.getenv(name, "False").strip().lower() in {"1", "true", "yes"}


def _photo(name: str, color: tuple[int, int, int]):
    output = BytesIO()
    image = Image.new("RGB", (1600, 900), color=color)
    image.save(output, format="JPEG", quality=90)
    image.close()
    return SimpleUploadedFile(name, output.getvalue(), content_type="image/jpeg")


class TestRctFrontend(VinovaE2EBase):
    def setUp(self):
        super().setUp()
        self.image_resources = []
        for order, (name, color) in enumerate(
            (("front-view.jpg", (22, 88, 145)), ("side-view.jpg", (116, 145, 168)))
        ):
            resource = VehicleResource.objects.create(
                title=f"Vista {order + 1}",
                resource_type=VehicleResource.ResourceType.IMAGE,
                original_file=_photo(name, color),
            )
            ensure_public_vehicle_image(resource)
            VehicleMedia.objects.create(
                vehicle=self.vehicle,
                resource=resource,
                media_type=VehicleMedia.MediaType.HERO if order == 0 else VehicleMedia.MediaType.IMAGE,
                title=f"Vista {order + 1}",
                alt_text=f"Vista {order + 1} del vehículo QA",
                order=order,
                is_public=True,
            )
            self.image_resources.append(resource)

        self.context.add_init_script(
            """
            (() => {
              window.__vinovaRctPerformance = {lcp: 0, cls: 0, longTasks: []};
              const supported = PerformanceObserver.supportedEntryTypes || [];
              if (supported.includes('largest-contentful-paint')) {
                new PerformanceObserver(list => {
                  const entries = list.getEntries();
                  if (entries.length) window.__vinovaRctPerformance.lcp = entries.at(-1).startTime;
                }).observe({type: 'largest-contentful-paint', buffered: true});
              }
              if (supported.includes('layout-shift')) {
                new PerformanceObserver(list => {
                  for (const entry of list.getEntries()) {
                    if (!entry.hadRecentInput) window.__vinovaRctPerformance.cls += entry.value;
                  }
                }).observe({type: 'layout-shift', buffered: true});
              }
              if (supported.includes('longtask')) {
                new PerformanceObserver(list => {
                  window.__vinovaRctPerformance.longTasks.push(
                    ...list.getEntries().map(entry => entry.duration)
                  );
                }).observe({type: 'longtask', buffered: true});
              }
            })();
            """
        )

    def tearDown(self):
        try:
            super().tearDown()
        finally:
            for resource in getattr(self, "image_resources", []):
                for variant in resource.image_variants.all():
                    variant.file.delete(save=False)
                resource.original_file.delete(save=False)

    def _metrics(self):
        return self.page.evaluate(
            """
            () => {
              const resources = performance.getEntriesByType('resource');
              const navigation = performance.getEntriesByType('navigation')[0];
              const byType = type => resources.filter(item => item.initiatorType === type);
              const encoded = entries => entries.reduce((total, item) => total + (item.encodedBodySize || 0), 0);
              const transferred = entries => entries.reduce((total, item) => total + (item.transferSize || 0), 0);
              const values = window.__vinovaRctPerformance || {lcp: 0, cls: 0, longTasks: []};
              const supported = PerformanceObserver.supportedEntryTypes || [];
              return {
                supports_lcp: supported.includes('largest-contentful-paint'),
                supports_cls: supported.includes('layout-shift'),
                supports_longtask: supported.includes('longtask'),
                lcp_ms: Math.round(values.lcp || 0),
                cls: Number((values.cls || 0).toFixed(4)),
                tbt_ms: Math.round((values.longTasks || []).reduce(
                  (total, duration) => total + Math.max(0, duration - 50), 0
                )),
                resource_count: resources.length,
                official_logo_count: resources.filter(
                  item => new URL(item.name).pathname === '/static/img/branding/VINOVA.svg'
                ).length,
                // ES: Conserva rutas y tipos para explicar variaciones del presupuesto sin registrar hosts ni consultas.
                // EN: Keeps paths and types to explain budget changes without recording hosts or query strings.
                resources: resources.map(item => ({
                  path: new URL(item.name).pathname,
                  type: item.initiatorType,
                })),
                css_count: byType('link').filter(item => item.name.includes('.css')).length,
                script_count: byType('script').length,
                encoded_bytes: encoded(resources) + (navigation?.encodedBodySize || 0),
                transfer_bytes: transferred(resources) + (navigation?.transferSize || 0),
              };
            }
            """
        )

    def test_17_rct_frontend_metrics_and_responsive_gallery(self):
        console_errors = []
        self.page.on("console", lambda message: self.record_console_error(console_errors, message))
        routes = ("/", "/vehicles/", f"/vehicles/{self.vehicle.public_slug}/")
        results = []
        label = re.sub(r"[^a-z0-9_-]+", "-", os.getenv("VINOVA_RCT_FRONTEND_LABEL", "candidate").lower())
        destination = self.artifact_root / f"rct-frontend-metrics-{label}.json"
        record_video = _env_enabled("VINOVA_E2E_RECORD_VIDEO")
        for width, height in ((390, 844), (1440, 900)):
            viewport = {"width": width, "height": height}
            self.page.set_viewport_size(viewport)
            for route in routes:
                response = self.page.goto(f"{self.live_server_url}{route}", wait_until="networkidle")
                assert response is not None and response.status == 200
                self.page.wait_for_timeout(750)
                assert_no_document_overflow(self.page, route, viewport)
                metrics = self._metrics()
                metrics.update(
                    {
                        "route": route,
                        "viewport": f"{width}x{height}",
                        # ES: La grabación contamina LCP, pero no los presupuestos de recursos.
                        # EN: Video recording contaminates LCP, but not resource budgets.
                        "video_recording": record_video,
                        "performance_budget_enforced": not record_video,
                    }
                )
                results.append(metrics)
                destination.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
                evidence = json.dumps(metrics, ensure_ascii=False, sort_keys=True)
                assert metrics["encoded_bytes"] > 0, evidence
                assert metrics["css_count"] <= 32, evidence
                # ES: R12 añade el SVG como imagen/favicon y escritorio suma la variante AVIF de 1440 px; ambas reutilizan caché.
                # EN: R12 adds the SVG as image/favicon and desktop adds the 1440 px AVIF variant; both reuse cache.
                assert metrics["official_logo_count"] <= 2, evidence
                assert metrics["resource_count"] <= 44, evidence
                if metrics["supports_lcp"] and metrics["performance_budget_enforced"]:
                    assert 0 < metrics["lcp_ms"] <= 4_000, evidence
                if metrics["supports_cls"]:
                    assert metrics["cls"] <= 0.1, evidence
                if metrics["supports_longtask"]:
                    assert metrics["tbt_ms"] <= 500, evidence

        detail_url = f"{self.live_server_url}/vehicles/{self.vehicle.public_slug}/"
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.goto(detail_url, wait_until="networkidle")
        pictures = self.page.locator(".vehicle-stage picture")
        assert pictures.count() == 2
        first = pictures.nth(0).locator("img")
        second = pictures.nth(1).locator("img")
        assert first.get_attribute("loading") == "eager"
        assert first.get_attribute("fetchpriority") == "high"
        assert second.get_attribute("loading") == "lazy"
        assert second.is_hidden()
        assert self.page.locator('.vehicle-stage source[type="image/webp"]').count() >= 2
        assert "vehicles/originals" not in self.page.content()

        thumbs = self.page.locator("[data-gallery-thumb]")
        stage_box = self.page.locator(".vehicle-stage").bounding_box()
        thumbs_box = self.page.locator(".vehicle-gallery-thumbs").bounding_box()
        assert stage_box and thumbs_box and stage_box["y"] < thumbs_box["y"]
        thumbs.nth(1).click()
        assert first.is_hidden()
        assert second.is_visible()
        assert thumbs.nth(1).get_attribute("aria-current") == "true"
        assert not console_errors, console_errors

        destination.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
