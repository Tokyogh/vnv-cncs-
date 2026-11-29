# ES: Endurece PostgreSQL 16.16 Alpine sin cambiar de versión mayor ni datos.
# EN: Hardens PostgreSQL 16.16 Alpine without changing the major version or data.
FROM postgres:16-alpine@sha256:f2f98726820d0342055351c6e9d36e705f5bfffb3dd53ff556325114b08afb6d

ARG VCS_REF=unknown
ARG BUILD_DATE=unknown

LABEL org.opencontainers.image.title="Vinova Pro PostgreSQL" \
      org.opencontainers.image.version="16.16-r11" \
      org.opencontainers.image.description="PostgreSQL 16 con revisiones de seguridad fijadas para Vinova Pro" \
      org.opencontainers.image.source="https://github.com/Tokyogh/vnv-cncs-" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.created="${BUILD_DATE}"

# ES: Reemplaza el binario gosu compilado con Go vulnerable y actualiza solo
# las bibliotecas con correcciones publicadas en el repositorio Alpine 3.24.
# EN: Replace the gosu binary built with vulnerable Go and update only the
# libraries with fixes published in the Alpine 3.24 repository.
RUN rm -f /usr/local/bin/gosu \
    && apk add --no-cache --upgrade \
        gosu=1.19-r6 \
        libcrypto3=3.5.9-r1 \
        libssl3=3.5.9-r1 \
        libxml2=2.13.9-r5 \
    && gosu --version
