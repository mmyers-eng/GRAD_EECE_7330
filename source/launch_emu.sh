#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v qemu-system-arm >/dev/null; then
    echo "qemu-system-arm missing. Run ./launch_docker.sh from the host repo root, then cd /workspace/source inside Docker." >&2
    exit 1
fi

kernel=./build_stm32_qemu/embedded_app.elf
if [[ ! -s "$kernel" ]]; then
    echo "Missing $kernel. Run ./build_emu.sh in /workspace/source inside Docker first." >&2
    exit 1
fi

exec qemu-system-arm -M netduinoplus2 -cpu cortex-m4 -nographic -kernel "$kernel" "$@"
