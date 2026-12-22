#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
# Only the Dockerfile and package sources enter the build context.
set -- docker/guard/Dockerfile src/external_dns/*.py
revision=$(cat "$@" | shasum -a 256 | cut -c 1-20)
image="local/external-dns:guard-$revision"
context=$(mktemp -d)
trap 'rm -rf "$context"' EXIT
mkdir -p "$context/src/external_dns"
cp docker/guard/Dockerfile "$context/"
cp src/external_dns/*.py "$context/src/external_dns/"
docker build --network none --pull=false -t "$image" "$context" >&2
printf '%s\n' "$image"
