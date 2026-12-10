#!/bin/sh
# TuxoRovás indító – a projekt mappájából vagy bárhonnan: ./tuxorovas.sh [--fullscreen] [--mute]
cd "$(dirname "$0")" && exec python3 -m tuxorovas "$@"
