#!/bin/bash
set -eu
umask 077
cd -- "$(dirname -- "$(readlink -f -- "$0")")"
if [ -d "$PWD/loader" ]; then
 export LD_LIBRARY_PATH="$PWD/loader${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
iso=${1:-"$PWD/Burnout-USA.iso"}
mode=${2:---play}
case "$mode" in
 --report) exec python3 -I -B -u frame.py --iso "$iso" --report ;;
 --play) ;;
 *) echo "Use ./play.sh /absolute/path/to/disc.iso [--report]" >&2; exit 2 ;;
esac
mkdir -p reports
exec 9>session.lock
flock -n 9 || { echo "Session already active"; exit 1; }
log="reports/$(date -u +%Y%m%dT%H%M%SZ)-$$.log"
echo "Starting Steam Frame beta. Log: $log"
exec python3 -I -B -u frame.py --iso "$iso" --play >>"$log" 2>&1
