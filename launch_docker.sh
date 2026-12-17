#!/usr/bin/env bash
set -euo pipefail

sudo docker run --rm -it \
    --network host \
    -v "$(pwd):/workspace" \
    -w /workspace \
    stm32-env
