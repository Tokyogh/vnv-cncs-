# ES: Endurece Redis 7.4.12 Alpine conservando el formato de datos y comandos.
# EN: Hardens Redis 7.4.12 Alpine while preserving data format and commands.
FROM redis:7-alpine@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe

ARG VCS_REF=unknown
ARG BUILD_DATE=unknown
ARG VINOVA_BUILD_FINGERPRINT=unknown

LABEL org.opencontainers.image.title="Vinova Pro Redis" \
      org.opencontainers.image.version="7.4.12-r11" \
      org.opencontainers.image.description="Redis 7 con revisiones de seguridad fijadas para Vinova Pro" \
      org.opencontainers.image.source="https://github.com/Tokyogh/vnv-cncs-" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.created="${BUILD_DATE}" \
      io.vinova.build.fingerprint="${VINOVA_BUILD_FINGERPRINT}"

# ES: Conserva la rama Alpine de la base fijada por digest y adopta sus últimas
# revisiones compatibles. Alpine no conserva revisiones antiguas en el índice.
# EN: Keep the Alpine branch from the digest-pinned base and adopt its latest
# compatible revisions. Alpine does not retain old revisions in its index.
RUN apk upgrade --no-cache \
    && apk add --no-cache --upgrade libcrypto3 libssl3 zlib
