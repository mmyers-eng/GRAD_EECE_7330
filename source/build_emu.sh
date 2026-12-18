#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
rm -rf ./build_stm32_qemu
cmake --preset stm32_qemu
cmake --build ./build_stm32_qemu --verbose
