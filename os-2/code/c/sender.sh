#!/bin/sh
# sender.sh PORT: play a sensor that sends one short line every 0.1 s for 3 s.
port=${1:-/tmp/port}
[ -p "$port" ] || mkfifo "$port"
for i in $(seq 30); do echo "range $i"; sleep 0.1; done > "$port"
