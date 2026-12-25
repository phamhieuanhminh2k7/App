# waits until no model works in my copy, then starts it again with the code as it is now; videos go on where they stood.   bash quiet.sh <video> <video> ...
R="research/inside the app/user/run.py"; export PYTHONIOENCODING=utf-8
for i in $(seq 1 100); do B=0; for v in "$@"; do python "$R" state projects/$v | grep working | grep -q -E "animator|checker|subtitles|fx_maker|reviewer|set_builder|planner|speaker|watchers|writer" && B=1; done; [ $B = 0 ] && break; sleep 4; done
for v in "$@"; do python "$R" call flow/video/stop "{\"video\":\"projects/$v\"}" > /dev/null; done; sleep 3; python "$R" end; sleep 2; (python "$R" serve > "cache/inside the app/user serve.txt" 2>&1 &); sleep 9
for v in "$@"; do python "$R" call flow/video/run "{\"video\":\"projects/$v\"}" > /dev/null; done; date +%H:%M; echo "started again"
