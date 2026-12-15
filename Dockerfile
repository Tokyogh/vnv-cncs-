# ES: Imagen productiva multietapa; verifica hashes, construye wheels y ejecuta sin privilegios.
# EN: Multi-stage production image; verifies hashes, builds wheels and runs unprivileged.
FROM python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS builder

ARG REQUIREMENTS_FILE=production.lock
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

# ES: Actualiza revisiones de seguridad disponibles en la base fijada.
# EN: Upgrade security revisions available for the pinned base image.
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY requirements ./requirements
RUN python -m pip wheel --require-hashes --wheel-dir /wheels -r "requirements/${REQUIREMENTS_FILE}"

# ES: La etapa siguiente separa dependencias, artefactos y privilegios del runtime.
# EN: The following stage separates dependencies, artifacts, and runtime privileges.
FROM python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS runtime

ARG APP_UID=10001
ARG APP_GID=10001
ARG VCS_REF=unknown
ARG BUILD_DATE=unknown
ARG VINOVA_BUILD_VERSION=2.0.1-lite-pro
ARG VINOVA_BUILD_REPOSITORY=https://github.com/Tokyogh/vnv-cncs-
ARG VINOVA_BUILD_FINGERPRINT=unknown
LABEL org.opencontainers.image.title="VINOVA PRO Web" \
      org.opencontainers.image.description="Aplicación Django de VINOVA PRO para despliegue local y productivo" \
      org.opencontainers.image.version="${VINOVA_BUILD_VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.created="${BUILD_DATE}" \
      org.opencontainers.image.source="${VINOVA_BUILD_REPOSITORY}" \
      io.vinova.build.fingerprint="${VINOVA_BUILD_FINGERPRINT}"
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=config.settings.production \
    VINOVA_SHARED_ASSETS_GID=101 \
    PATH="/home/vinova/.local/bin:${PATH}"

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl \
    && install -d /usr/share/postgresql-common/pgdg \
    && curl --fail --silent --show-error \
        -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc \
        https://www.postgresql.org/media/keys/ACCC4CF8.asc \
    && . /etc/os-release \
    && printf '%s\n' \
        'Types: deb' \
        'URIs: https://apt.postgresql.org/pub/repos/apt' \
        "Suites: ${VERSION_CODENAME}-pgdg" \
        "Architectures: $(dpkg --print-architecture)" \
        'Components: main' \
        'Signed-By: /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc' \
        > /etc/apt/sources.list.d/pgdg.sources \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        libjpeg62-turbo \
        libzstd1 \
        passwd \
        postgresql-client-16 \
        zlib1g \
    && apt-get purge -y --auto-remove curl \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid "${APP_GID}" vinova \
    && useradd --uid "${APP_UID}" --gid vinova --create-home --shell /usr/sbin/nologin vinova

COPY --from=builder /wheels /wheels
RUN python -m pip install --no-cache-dir /wheels/* \
    && python -m pip check \
    && python -m pip uninstall --yes pip \
    && rm -rf /wheels

WORKDIR /app
COPY --chown=vinova:vinova . /app
COPY --chown=root:root docker/entrypoint.sh /usr/local/bin/vinova-entrypoint
COPY --chown=root:root docker/healthcheck.py /usr/local/bin/vinova-healthcheck
RUN sed -i 's/\r$//' /usr/local/bin/vinova-entrypoint \
    && chmod 0755 /usr/local/bin/vinova-entrypoint /usr/local/bin/vinova-healthcheck \
    && mkdir -p /app/staticfiles /app/media /app/private /app/logs /app/run \
    && chown -R "${APP_UID}:101" /app/staticfiles /app/media \
    && chmod 2750 /app/staticfiles /app/media \
    && chown -R vinova:vinova /app/private /app/logs /app/run \
    && chmod 0700 /app/private /app/logs /app/run

USER vinova
EXPOSE 8000
ENTRYPOINT ["/usr/local/bin/vinova-entrypoint"]
CMD ["gunicorn", "-c", "config/gunicorn.conf.py", "config.wsgi:application"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "/usr/local/bin/vinova-healthcheck", "/health/live/"]
