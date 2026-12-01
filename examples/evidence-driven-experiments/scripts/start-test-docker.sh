#!/bin/sh
# Optional project-local test engine. Install official Docker binaries separately.
set -eu
: "${EDMA_DOCKER_BIN:?Set EDMA_DOCKER_BIN to the directory containing official docker/dockerd binaries}"
: "${EDMA_ENGINE_ROOT:?Set EDMA_ENGINE_ROOT to a private directory on the Linux filesystem}"
mkdir -p "$EDMA_ENGINE_ROOT"
export PATH="$EDMA_DOCKER_BIN:/usr/sbin:/usr/bin:/sbin:/bin"
# Private Unix socket only; this engine has no bridge and does not alter iptables.
# Build trusted dependency images with --network=host; candidates always use none.
exec dockerd --host="unix://$EDMA_ENGINE_ROOT/engine.sock" \
  --data-root="$EDMA_ENGINE_ROOT/data" --exec-root="$EDMA_ENGINE_ROOT/exec" \
  --pidfile="$EDMA_ENGINE_ROOT/engine.pid" --bridge=none --iptables=false --ip6tables=false
