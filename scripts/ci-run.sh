#!/usr/bin/env bash
# Run a command inside a throwaway container that holds a copy of the repo.
# Usage: scripts/ci-run.sh <image> <workdir> <command...>
set -euo pipefail
IMAGE="$1"
WORKDIR="$2"
shift 2
CID=$(docker create "$IMAGE" sh -c "cd /work/$WORKDIR && $*")
trap 'docker rm -f "$CID" >/dev/null' EXIT
docker cp . "$CID":/work
docker start -a "$CID" || true
exit "$(docker inspect -f '{{.State.ExitCode}}' "$CID")"
