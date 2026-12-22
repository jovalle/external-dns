# Keep the deployed Python version and dependency set during the guarded rollout.
FROM ghcr.io/jovalle/external-dns@sha256:cfe6330238f318de565f11fda13271eac9aa0006f419242c598cdd540af32d79
COPY src/external_dns/*.py /app/src/external_dns/
COPY src/external_dns/*.py /usr/local/lib/python3.12/site-packages/external_dns/
