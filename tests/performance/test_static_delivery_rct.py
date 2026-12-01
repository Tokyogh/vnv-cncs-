"""ES: Regresiones de versionado, caché y compresión de estáticos productivos.

EN: Production static versioning, caching, and compression regressions.
"""

from pathlib import Path

from django.conf import settings

from tests.security.production_settings_probe import production_security_settings


def test_production_static_assets_use_manifest_hashes():
    production = production_security_settings()

    assert production["staticfiles_backend"] == (
        "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"
    )


def test_nginx_compresses_only_static_text_and_versions_immutable_cache():
    templates = Path(settings.BASE_DIR) / "docker" / "nginx" / "templates"

    for name in ("http.conf.template", "https.conf.template"):
        content = (templates / name).read_text(encoding="utf-8")
        static_block = content.split("location /static/ {", maxsplit=1)[1].split("}", maxsplit=1)[0]
        media_block = content.split("location /media/ {", maxsplit=1)[1].split("}", maxsplit=1)[0]

        assert "server_tokens off;" in content
        assert "etag on;" in static_block
        assert "add_header Cross-Origin-Resource-Policy same-origin always;" in static_block
        assert "add_header Cross-Origin-Resource-Policy same-origin always;" in media_block
        assert "gzip on;" in static_block
        assert "gzip_min_length 1024;" in static_block
        assert "image/webp" not in static_block
        assert "image/avif" not in static_block
        assert 'default "public, max-age=3600, must-revalidate";' in content
        assert '"public, max-age=31536000, immutable";' in content
        assert content.count("proxy_http_version 1.1;") == 3
        assert content.count('proxy_set_header Connection "";') == 3
        assert content.count("proxy_read_timeout ${NGINX_PROXY_READ_TIMEOUT};") == 3
        assert content.count("proxy_send_timeout ${NGINX_PROXY_READ_TIMEOUT};") == 3
