#!/usr/bin/env bash
exec "$(dirname "$0")/launch_emu.sh" -serial tcp:127.0.0.1:4444,server,wait=off
