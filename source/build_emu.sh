#!/usr/bin/env bash
mkdir build
cd ./build
cmake -DCMAKE_TOOLCHAIN_FILE=./stm32-ml.cmake ..
cmake --build . --verbose

#qemu-system-arm -M netduinoplus2 -cpu cortex-m4 -nographic -kernel qemu_app
