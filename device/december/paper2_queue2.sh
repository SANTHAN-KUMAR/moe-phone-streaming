#!/system/bin/sh
# paper2_queue2.sh — runs on the phone by itself: the two smaller sets, while the battery allows. Each set is its own session. Progress: paper2_queue.log
H=/data/local/tmp/moe-stream; cd $H; L=$H/paper2_queue.log
say() { echo "$(date +%Y-%m-%dT%H:%M:%S) batt=$(dumpsys battery | grep -m1 ' level:' | tr -dc 0-9)% $*" >> $L; }
batt() { dumpsys battery | grep -m1 ' level:' | tr -dc 0-9; }
say "queue 2: prompts and long"
one() {  # mode wait_s ; a refusal (rc 3, e.g. low memory) is retried, a finished or interrupted session never is
  for try in 1 2 3 4 5 6; do
    P2_WAIT=$2 sh bmoe_paper2.sh $1 > paper2_nohup_$1_$try.log 2>&1; rc=$?
    say "$1 try=$try rc=$rc $(grep -h REFUSED paper2_nohup_$1_$try.log | tail -1)"
    [ $rc = 3 ] || return 0; sleep 240
  done
}
if [ "$(batt)" -ge 38 ]; then one prompts 60; else say "prompts not started: battery"; fi
if [ "$(batt)" -ge 30 ]; then one long 60; else say "long not started: battery"; fi
say "queue finished"
