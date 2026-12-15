#!/usr/bin/env bash
python3 -m venv .venv
source .venv/bin/activate
pip install requirements.txt
echo "Getting cifar-10 data set, this can take up to 30 minutes"
curl -L -O https://cave.cs.toronto.edu/kriz/cifar-10-python.tar.gz
tar -xzvf cifar-10-python.tar.gz
echo "Setup complete"
