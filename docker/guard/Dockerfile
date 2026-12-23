# Keep the deployed Python version and dependency set during the guarded rollout.
FROM ghcr.io/jovalle/external-dns@sha256:0297e2d2c6a3c367856703b9c959671a579544fac44caae5ad31e85ba21e8e24
COPY src/external_dns/*.py /app/src/external_dns/
COPY src/external_dns/*.py /usr/local/lib/python3.12/site-packages/external_dns/
