#!/bin/sh
# busy.sh N CPU: start N loops that never sleep, all on CPU number CPU. Stop them with: pkill busy.sh
n=${1:-3}; cpu=${2:-3}
for i in $(seq "$n"); do taskset -c "$cpu" sh -c 'while :; do :; done' & done
wait
