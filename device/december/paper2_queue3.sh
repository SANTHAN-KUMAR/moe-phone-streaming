#!/system/bin/sh
# paper2_queue3.sh — the full long-prompt set as one fresh session (the first one stopped at the battery guard after 6 of 12).
# Waits up to an hour for the cable to come out. A refusal (rc 3, e.g. low memory) is retried.
H=/data/local/tmp/moe-stream; cd $H; L=$H/paper2_queue.log
say() { echo "$(date +%Y-%m-%dT%H:%M:%S) batt=$(dumpsys battery | grep -m1 ' level:' | tr -dc 0-9)% $*" >> $L; }
say "queue 3: long prompts, full set"
for try in 1 2 3 4 5 6; do
  P2_WAIT=3600 sh bmoe_paper2.sh long > paper2_nohup_long2_$try.log 2>&1; rc=$?
  say "long try=$try rc=$rc $(grep -h REFUSED paper2_nohup_long2_$try.log | tail -1)"
  [ $rc = 3 ] || break; sleep 120
done
say "queue 3 finished"
