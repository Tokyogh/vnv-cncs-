# ES: Mailpit local fijado por digest, actualizado y ejecutado sin privilegios.
# EN: Digest-pinned local Mailpit, upgraded and run without privileges.
FROM axllent/mailpit:latest@sha256:1c0beb8db617aa61841cfcbb166529a6c246f606059038e3b0bf08d609fbfb3d

ARG VCS_REF="unknown"
ARG BUILD_DATE="unknown"
ARG VINOVA_BUILD_FINGERPRINT="unknown"

# ES: Alpine retira revisiones parcheadas; el digest conserva la base y el
# artefacto final queda fijado por ID/SHA-256 en el manifiesto portable.
# EN: Alpine retires patched revisions; the digest preserves the base and the
# final artifact is pinned by ID/SHA-256 in the portable manifest.
RUN apk upgrade --no-cache

LABEL org.opencontainers.image.revision="${VCS_REF}" \
      org.opencontainers.image.created="${BUILD_DATE}" \
      io.vinova.build.fingerprint="${VINOVA_BUILD_FINGERPRINT}"

USER 65532:65532
