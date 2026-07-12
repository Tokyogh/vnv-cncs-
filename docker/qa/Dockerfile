FROM python:3.12-slim-bookworm AS builder

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /build
COPY requirements ./requirements
RUN python -m pip install --upgrade pip \
    && python -m pip wheel --wheel-dir /wheels -r requirements/local.txt

FROM mcr.microsoft.com/playwright:v1.60.0-noble AS runtime

ARG QA_UID=10002
ARG QA_GID=10002
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=config.settings.test \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl gettext-base nginx nodejs postgresql-client-16 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid "${QA_GID}" vinovaqa \
    && useradd --uid "${QA_UID}" --gid vinovaqa --create-home --shell /usr/sbin/nologin vinovaqa

COPY --from=builder /wheels /wheels
RUN python -m pip install --no-cache-dir /wheels/* && rm -rf /wheels

WORKDIR /app
COPY --chown=vinovaqa:vinovaqa . /app
RUN mkdir -p /app/private/qa_reports /app/run/qa/e2e \
    && chown -R vinovaqa:vinovaqa /app/private/qa_reports /app/run/qa

USER vinovaqa
CMD ["python", "manage.py", "run_quality_checks", "--profile", "quick"]
