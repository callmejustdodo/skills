#!/bin/sh
# Stop a recording safely: sh stop.sh <service>
# Closing the window by hand leaves the video empty; this sends SIGINT so record.mjs saves the trace, HAR and video.
[ -n "$1" ] || { echo "usage: sh stop.sh <service>"; exit 1; }
pkill -INT -f "record.mjs $1 " && echo "stopping $1" || echo "no recording for $1"
