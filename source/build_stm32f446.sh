#!/usr/bin/env bash
rm -rf ./build_stm32f446
cmake --preset stm32f446
cmake --build ./build_stm32f446 --verbose
