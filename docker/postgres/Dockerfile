# ES: Endurece PostgreSQL 16.16 Alpine sin cambiar de versión mayor ni datos.
# EN: Hardens PostgreSQL 16.16 Alpine without changing the major version or data.
FROM postgres:16-alpine@sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d

ARG VCS_REF=unknown
ARG BUILD_DATE=unknown
ARG VINOVA_BUILD_FINGERPRINT=unknown

LABEL org.opencontainers.image.title="Vinova Pro PostgreSQL" \
      org.opencontainers.image.version="16.16-r11" \
      org.opencontainers.image.description="PostgreSQL 16 con revisiones de seguridad fijadas para Vinova Pro" \
      org.opencontainers.image.source="https://github.com/Tokyogh/vnv-cncs-" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.created="${BUILD_DATE}" \
      io.vinova.build.fingerprint="${VINOVA_BUILD_FINGERPRINT}"

# ES: Reemplaza el binario gosu compilado con Go vulnerable y aplica las
# revisiones compatibles disponibles para la rama Alpine fijada por el digest.
# Las revisiones APK no se fijan porque Alpine retira la revisión anterior al
# publicar una nueva; el artefacto distribuible se fija por ID y SHA-256.
# EN: Replace the gosu binary built with vulnerable Go and apply compatible
# revisions from the Alpine branch pinned by digest. APK revisions remain
# unpinned because Alpine removes older revisions when publishing a new one;
# the distributable artifact is pinned by image ID and SHA-256 instead.
RUN rm -f /usr/local/bin/gosu \
    && apk upgrade --no-cache \
    && apk add --no-cache --upgrade gosu libcrypto3 libssl3 libxml2 \
    && gosu --version
