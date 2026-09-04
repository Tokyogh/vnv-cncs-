# NGINX estable, no privilegiado y fijado por digest para builds reproducibles.
# Tag: 1.30.4-alpine3.24
# Digest OCI (GHCR): sha256:9b87ad3dd9f431c733f19dfb278c7eb3dba9dca381942c79818bb42f1a566a83
# Rebuild que incorpora openssl 3.5.8-r0 y libexpat 2.8.4-r0 (cierra CVE-2026-14456, CVE-2026-66046, CVE-2026-76641).
FROM ghcr.io/nginx/nginx-unprivileged:1.30.4-alpine3.24@sha256:9b87ad3dd9f431c733f19dfb278c7eb3dba9dca381942c79818bb42f1a566a83

LABEL org.opencontainers.image.title="Vinova Pro NGINX" \
      org.opencontainers.image.version="1.0.1" \
      org.opencontainers.image.description="Reverse proxy NGINX no privilegiado para Vinova Pro" \
      org.opencontainers.image.source="https://github.com/nginx/docker-nginx-unprivileged"

USER root

COPY --chown=101:101 templates /opt/vinova/templates
COPY --chown=101:101 entrypoint.sh /usr/local/bin/vinova-nginx-entrypoint

RUN rm -f /etc/nginx/conf.d/default.conf \
    && chmod 0755 /usr/local/bin/vinova-nginx-entrypoint \
    && chown -R 101:101 \
        /etc/nginx/conf.d \
        /opt/vinova/templates \
        /usr/local/bin/vinova-nginx-entrypoint

USER 101:101

EXPOSE 8080 8443

ENTRYPOINT ["/usr/local/bin/vinova-nginx-entrypoint"]
CMD ["nginx", "-g", "daemon off;"]
