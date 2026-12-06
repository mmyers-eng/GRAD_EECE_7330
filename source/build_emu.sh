#!/usr/bin/env bash
rm -rf ./build_stm32_qemu
cmake --preset stm32_qemu
cmake --build ./build_stm32_qemu --verbose
