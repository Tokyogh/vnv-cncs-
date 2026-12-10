# NGINX estable, no privilegiado y fijado por digest para builds reproducibles.
# Tag: 1.30.8-alpine3.24
# Digest OCI (GHCR): sha256:637c35e46af7bc0dd3d3bcf7162e004e13ab3b370fde7cd416e2ac410b5a985a
# ES: Rebuild estable compatible con paquetes Alpine corregidos, validado por Trivy.
# EN: Compatible stable rebuild with fixed Alpine packages, validated by Trivy.
FROM ghcr.io/nginx/nginx-unprivileged:1.30.8-alpine3.24@sha256:637c35e46af7bc0dd3d3bcf7162e004e13ab3b370fde7cd416e2ac410b5a985a

ARG VCS_REF=unknown
ARG BUILD_DATE=unknown
ARG VINOVA_BUILD_VERSION=R14.3.1
ARG VINOVA_BUILD_REPOSITORY=https://github.com/Tokyogh/vnv-cncs-
ARG VINOVA_BUILD_FINGERPRINT=unknown
LABEL org.opencontainers.image.title="Vinova Pro NGINX" \
      org.opencontainers.image.version="${VINOVA_BUILD_VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.created="${BUILD_DATE}" \
      org.opencontainers.image.description="Reverse proxy NGINX no privilegiado para Vinova Pro" \
      org.opencontainers.image.source="${VINOVA_BUILD_REPOSITORY}" \
      io.vinova.build.fingerprint="${VINOVA_BUILD_FINGERPRINT}"

USER root

COPY --chown=101:101 templates /opt/vinova/templates
COPY --chown=101:101 entrypoint.sh /usr/local/bin/vinova-nginx-entrypoint

# ES: Actualiza la rama Alpine fijada por digest sin depender de revisiones APK
# retiradas del índice; el paquete portable fija la imagen resultante por hash.
# EN: Update the digest-pinned Alpine branch without relying on APK revisions
# removed from the index; the portable package pins the resulting image by hash.
# ES: Normaliza además el script para que un contexto de Windows conserve un shebang Linux válido.
# EN: Also normalize the script so a Windows context keeps a valid Linux shebang.
RUN apk upgrade --no-cache \
    && apk add --no-cache --upgrade \
        libexpat \
        libcrypto3 \
        libssl3 \
        libxml2 \
        pcre2 \
        tiff \
        zlib \
    && rm -f /etc/nginx/conf.d/default.conf \
    && sed -i 's/\r$//' /usr/local/bin/vinova-nginx-entrypoint \
    && chmod 0755 /usr/local/bin/vinova-nginx-entrypoint \
    && chown -R 101:101 \
        /etc/nginx/conf.d \
        /opt/vinova/templates \
        /usr/local/bin/vinova-nginx-entrypoint

USER 101:101

EXPOSE 8080 8443

ENTRYPOINT ["/usr/local/bin/vinova-nginx-entrypoint"]
CMD ["nginx", "-g", "daemon off;"]
