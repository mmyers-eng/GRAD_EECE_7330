#!/usr/bin/env bash
set -euo pipefail

HOST_UID="${SUDO_UID:-$(id -u)}"
HOST_GID="${SUDO_GID:-$(id -g)}"

echo "Building Docker image with:"
echo "UID = ${HOST_UID}"
echo "GID = ${HOST_GID}"

docker build \
    --build-arg USER_UID="${HOST_UID}" \
    --build-arg USER_GID="${HOST_GID}" \
    -f Dockerfile \
    -t stm32-env ..
