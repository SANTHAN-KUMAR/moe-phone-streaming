#!/system/bin/sh
# v060_queue2.sh — the "tuned v0.60" sensitivity check, right after the pre-registered A/B
H=/data/local/tmp/moe-stream; cd $H; L=$H/v060_queue.log
batt() { dumpsys battery | grep -m1 ' level:' | tr -dc 0-9; }
say() { echo "$(date +%Y-%m-%dT%H:%M:%S) batt=$(batt)% $*" >> $L; }
w=0; while ! grep -q 'v060 queue finished' $L; do [ $w -ge 5400 ] && { say "tuned: A/B never finished; exiting"; exit 1; }; sleep 10; w=$((w + 10)); done
[ "$(batt)" -ge 34 ] || { say "tuned skipped: battery"; exit 1; }
for try in 1 2 3 4; do
  sh bmoe_v060_h2h.sh tuned > v060_tuned_nohup_$try.log 2>&1; rc=$?
  say "tuned try=$try rc=$rc $(grep -h REFUSED v060_tuned_nohup_$try.log | tail -1)"; [ $rc = 3 ] || break; sleep 120
done
say "tuned finished"
