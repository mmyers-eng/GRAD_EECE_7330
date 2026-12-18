#!/usr/bin/env bash
# Run on the Linux host. The virtual environment stays local to scripts/.
set -euo pipefail
cd "$(dirname "$0")"

if ! python3 -m venv .venv; then
    echo "Could not create .venv. For missing ensurepip on Debian/Ubuntu, install python3-venv or the matching version (e.g. sudo apt install python3.12-venv), then rerun this script." >&2
    exit 1
fi
.venv/bin/python -m pip install -r requirements.txt

dataset=cifar-10-batches-py
if [[ ! -s "$dataset/batches.meta" || ! -s "$dataset/data_batch_1" ]]; then
    archive=cifar-10-python.tar.gz
    if ! tar -tzf "$archive" >/dev/null 2>&1; then
        echo "Downloading CIFAR-10. This can take up to 30 minutes."
        curl -fL --retry 3 -o "$archive" "https://cave.cs.toronto.edu/kriz/$archive"
    fi
    tar -xzf "$archive"
fi
echo "Setup complete. From scripts/ on the host, run .venv/bin/python test_02_tcp.py"
