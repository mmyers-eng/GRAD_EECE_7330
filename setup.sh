#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

git submodule update --init --recursive

cd "$ROOT_DIR/source/tests"

GTESTNAME="gtest.tar.gz"
#get gtest 1.18 and decompress the folder.
curl -L -o "${GTESTNAME}" "https://github.com/google/googletest/releases/download/v1.18.0/googletest-1.18.0.tar.gz"
tar -xzf "${GTESTNAME}"
rm -rf "${GTESTNAME}"
#rename the googletest folder
mv "googletest-1.18.0" "googletest"

cd "$ROOT_DIR/docker"
sudo ./build_docker.sh
