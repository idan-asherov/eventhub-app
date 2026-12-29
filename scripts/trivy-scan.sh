#!/usr/bin/env bash
# Scan a local docker image with Trivy without mounting docker.sock.
# The image is saved to a tar file and copied into a stopped Trivy container,
# the same pattern that scripts/ci-run.sh uses for the test containers.
# Usage: scripts/trivy-scan.sh <image> <severity-list> <exit-code-on-findings>
set -euo pipefail

IMAGE="${1:?image is required}"
SEVERITY="${2:?severity list is required}"
EXIT_CODE="${3:?exit code is required}"
TRIVY_IMAGE="${TRIVY_IMAGE:-aquasec/trivy:0.58.0}"

TAR="$(mktemp --suffix=.tar)"
CID=""
cleanup() {
    rm -f "$TAR"
    if [ -n "$CID" ]; then
        docker rm -f "$CID" > /dev/null 2>&1 || true
    fi
}
trap cleanup EXIT

docker save "$IMAGE" -o "$TAR"
CID="$(docker create -v trivy-cache:/root/.cache "$TRIVY_IMAGE" image \
    --input /tmp/image.tar --severity "$SEVERITY" --ignore-unfixed \
    --no-progress --exit-code "$EXIT_CODE")"
docker cp "$TAR" "$CID:/tmp/image.tar"

set +e
docker start -a "$CID"
RC=$?
set -e
exit "$RC"
