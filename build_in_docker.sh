#!/bin/bash

# Exit immediately if any command fails
set -e

# Configuration
echo "=== Launching Docker Container for Compilation ==="

# Run the container, mount your source code, run make, and auto-remove (--rm)
#docker run --rm \
#    -v "$HOST_SRC_DIR:$CONTAINER_WORK_DIR" \
#    -w "$CONTAINER_WORK_DIR" \
#    "$IMAGE_NAME" \
#    make clean && make -j$(nproc)
docker run --rm -it --network host --user $(id -u) -v $(pwd):/workspace -w /workspace stm32-env bash -c "cd ./source && ./clean.sh && ./build_emu.sh"


echo "=== Compilation Complete. Container closed and removed. ==="

