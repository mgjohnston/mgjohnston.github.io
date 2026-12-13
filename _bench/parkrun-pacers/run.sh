#!/bin/sh
# Rows against packed arrays, on dummy parkrun results in a throwaway Postgres 16.
#   sh run.sh [events] [container]      (860 events is about the size of the real archive)
set -e
EVENTS=${1:-860}
NAME=${2:-pacers-bench}
PCT=$(awk "BEGIN { print (86000 / $EVENTS > 100) ? 100 : 86000 / $EVENTS / 10 }")
cd "$(dirname "$0")"
docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" --shm-size=1g -e POSTGRES_PASSWORD=bench -e POSTGRES_DB=bench postgres:16-alpine >/dev/null
until docker exec "$NAME" psql -U postgres -d bench -c 'select 1' >/dev/null 2>&1; do sleep 1; done; sleep 2
docker exec "$NAME" mkdir -p /bench
for f in *.sql; do docker cp "$f" "$NAME:/bench/$f" >/dev/null; done
P="docker exec $NAME psql -U postgres -d bench -v ON_ERROR_STOP=1"
$P -q -v events="$EVENTS" -v sample_pct="$PCT" -f /bench/setup.sql
$P -f /bench/sizes.sql
for q in q1_rows q1_packed q1_packed_unnest q2_rows q2_packed; do
  echo "== $q"
  docker exec "$NAME" pgbench -U postgres -n -M prepared -r -T ${SECS:-15} -D events="$EVENTS" -f "/bench/$q.sql" bench \
    | grep -E 'latency average|tps|^ +[0-9.]+ +[0-9.]+ +SELECT'
done
$P -f /bench/scans.sql
# The memory-limited figures (capped.txt): docker update --memory 768m --memory-swap 768m <container>,
# docker restart it, then the same pgbench lines for 30 seconds each, twice over.
