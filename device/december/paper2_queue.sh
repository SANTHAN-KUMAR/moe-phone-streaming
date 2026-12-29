#!/system/bin/sh
# paper2_queue.sh SMOKE_DIR — runs on the phone by itself: wait for the smoke test to pass, then ablation on battery,
# then the two smaller sets while the battery allows. Each set is its own session. Progress: paper2_queue.log
H=/data/local/tmp/moe-stream; cd $H; L=$H/paper2_queue.log; S=$1
say() { echo "$(date +%Y-%m-%dT%H:%M:%S) batt=$(dumpsys battery | grep -m1 ' level:' | tr -dc 0-9)% $*" >> $L; }
batt() { dumpsys battery | grep -m1 ' level:' | tr -dc 0-9; }
say "queued, waiting for smoke $S"
w=0; while [ ! -e $S/DONE ] || [ -e $H/.phone_busy ]; do
  [ $w -ge 1800 ] && { say "smoke never finished; nothing started"; exit 1; }; sleep 5; w=$((w + 5)); done
ok=$(grep -c '^exit=0' $S/log.txt); [ "$ok" = 5 ] || { say "smoke had $ok/5 good runs; nothing started"; exit 1; }
say "smoke passed"
one() {  # mode wait_s ; a refusal (rc 3, e.g. low memory) is retried, a finished or interrupted session never is
  for try in 1 2 3 4 5 6; do
    P2_WAIT=$2 sh bmoe_paper2.sh $1 > paper2_nohup_$1_$try.log 2>&1; rc=$?
    say "$1 try=$try rc=$rc $(grep -h REFUSED paper2_nohup_$1_$try.log | tail -1)"
    [ $rc = 3 ] || return 0; sleep 240
  done
}
one ablation 36000
if [ "$(batt)" -ge 38 ]; then one prompts 60; else say "prompts not started: battery"; fi
if [ "$(batt)" -ge 42 ]; then one long 60; else say "long not started: battery"; fi
say "queue finished"
