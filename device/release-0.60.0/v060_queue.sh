#!/system/bin/sh
# v060_queue.sh — learn, check that every arm sees the same prompt, then the A/B. Progress: v060_queue.log
H=/data/local/tmp/moe-stream; cd $H; L=$H/v060_queue.log
say() { echo "$(date +%Y-%m-%dT%H:%M:%S) batt=$(dumpsys battery | grep -m1 ' level:' | tr -dc 0-9)% $*" >> $L; }
say "queue: learn"
sh bmoe_v060_h2h.sh learn > v060_learn_nohup.log 2>&1; rc=$?; D=$(ls -d bmoe_v060_learn_* | tail -1)
n=$(grep -hoE 'prefill: [0-9]+ tokens' $D/*.out | sort -u | tr '\n' ';'); ok=$(grep -c '^exit=0' $D/log.txt)
say "learn rc=$rc good=$ok/3 prompt=[$n]"
[ "$ok" = 3 ] && [ "$n" = "prefill: 34 tokens;" ] || { say "prompts differ or a run failed; A/B not started"; exit 1; }
for try in 1 2 3 4; do
  sh bmoe_v060_h2h.sh ab > v060_ab_nohup_$try.log 2>&1; rc=$?
  say "ab try=$try rc=$rc $(grep -h REFUSED v060_ab_nohup_$try.log | tail -1)"; [ $rc = 3 ] || break; sleep 120
done
say "v060 queue finished"
