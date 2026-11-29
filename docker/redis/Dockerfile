# ES: Endurece Redis 7.4.12 Alpine conservando el formato de datos y comandos.
# EN: Hardens Redis 7.4.12 Alpine while preserving data format and commands.
FROM redis:7-alpine@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe

ARG VCS_REF=unknown
ARG BUILD_DATE=unknown

LABEL org.opencontainers.image.title="Vinova Pro Redis" \
      org.opencontainers.image.version="7.4.12-r11" \
      org.opencontainers.image.description="Redis 7 con revisiones de seguridad fijadas para Vinova Pro" \
      org.opencontainers.image.source="https://github.com/Tokyogh/vnv-cncs-" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.created="${BUILD_DATE}"

# ES: Instala las revisiones exactas que corrigen OpenSSL y zlib en Alpine 3.22.
# EN: Install the exact revisions that fix OpenSSL and zlib in Alpine 3.22.
RUN apk add --no-cache --upgrade \
        libcrypto3=3.5.9-r2 \
        libssl3=3.5.9-r2 \
        zlib=1.4-r0
