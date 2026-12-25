# waits (at most 9 minutes) until the follower's log ($1) has a new line
n=$(wc -l < "$1"); e=$((SECONDS+${2:-110})); while [ "$(wc -l < "$1")" -eq "$n" ] && [ $SECONDS -lt $e ]; do sleep 3; done; tail -4 "$1"; date
