#!/usr/bin/env bash
# Note: this script must be launched within the docker environment see README.md for details
exec "$(dirname "$0")/launch_emu.sh" -gdb tcp:127.0.0.1:1234 -S
