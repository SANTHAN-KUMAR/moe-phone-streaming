#!/system/bin/sh
# bmoe_v060_h2h.sh MODE — our engine against the CURRENT baseline (BigMoeOnEdge v0.60.0 @ 2ff9086, llama.cpp 2b8a2ec), same phone,
# model file, prompt and session. Protocol of moe-phone/device/bmoe_h2h.sh. Written 2026-12-26 before any row.
#   ours   bmoe-i8mm-0027, the Paper 2 "Full" setup
#   doc    v0.60 with its documented command (docs/benchmark-method.md) and the SAME memory rule as ours (floor 1024, ceiling 5000)
#   auto   v0.60 configuring itself (--auto), planning from what it learned on this phone in the smoke run; it picks its own memory
#   smoke  each arm once, -n 64, fills the --auto record. Not data.
#   learn  after the smoke run showed v0.60's --chatml switches the model's thinking off (38 prompt tokens against our 34): --think
#          added to both v0.60 arms, prompt length checked, and two full-length --auto runs so its self-tuning has settled. Not data.
#   ab     6 rounds, order rotated and reversed so no arm keeps a position, -n 256
#   tuned  added 23:40, after 11 A/B rows: v0.60 was losing 650-1500 cached experts per run to its default --cache-discard (the cache is
#          offered to the kernel). Sensitivity check giving v0.60 its best case, 3 rounds, same rule against each arm:
#            keep  doc + --no-cache-discard --no-cache-pin (ordinary memory, as our engine uses)
#            lock  doc + --no-cache-discard (its cache locked in RAM, as far as Android allows)
# PRIMARY  decode tok/s, paired within a round: ours-doc and ours-auto. Decisive = SE/|mean| < 0.5 and same sign in >= 5 of 6 rounds.
# DECISION if ours is not decisively faster than BOTH, the engine-speed claim is dropped.
# Keep rule: exit 0, no foreign engine, Awake at start and end, on battery. Text differences between engines are reported.
# CPU decode only: this v0.60 build has no NPU backend, so prefill here does NOT represent its NPU prefill.
set -u
MODE=${1:-smoke}
H=${P2_H:-/data/local/tmp/moe-stream}
BIN=bmoe-i8mm-0027; WANT_MD5=3c8adf7119496f38a14229fa8673ec60; WANT_SIZE=17379988032
M=$H/Qwen3-30B-A3B-Q4_0.gguf
PR=$H/paper2_prompts
case $MODE in smoke|learn|ab|tuned) ;; *) echo "unknown mode $MODE"; exit 2 ;; esac
. $H/thermal_gate.sh
O=$H/bmoe_v060_${MODE}_$(date +%Y%m%d_%H%M%S); mkdir -p "$O"
refuse() { echo "REFUSED: $*" | tee "$O/REFUSED"; exit 3; }
powered() { dumpsys battery | grep -E '(AC|USB|Wireless|Dock) powered: true' | tr -d ' ' | tr '\n' ','; }
batt() { dumpsys battery | grep -m1 ' level:' | tr -dc 0-9; }
locked() { dumpsys window 2>/dev/null | grep -q 'isKeyguardShowing=true'; }
btemp() { dumpsys battery | grep -m1 ' temperature:' | tr -dc 0-9; }

COMMON="--chatml -t 4 --ubatch 512 --moe-stream --cache-mb auto --io-threads 4 --overlap --dense-weights anon"
PIN="--cpu-mask f0 --io-cpu-mask 0f"
CACHE="--cache-floor-mb 1024 --cache-ceil-mb 5000"
V60=bmoe-v0.60.0
bin() { [ $1 = ours ] && echo $BIN || echo $V60; }
flags() {
  case $1 in
    ours) echo "$COMMON $PIN $CACHE --expert-slru --predict-prefetch --spec-adopt-selective" ;;
    doc)  echo "$COMMON $CACHE --think" ;;
    keep) echo "$COMMON $CACHE --think --no-cache-discard --no-cache-pin" ;;
    lock) echo "$COMMON $CACHE --think --no-cache-discard" ;;
    auto) echo "--chatml --think --auto --plan-explain --routing-dir $H/v060_routing" ;;
  esac
}

[ -e $H/.phone_busy ] && refuse "phone busy: $(cat $H/.phone_busy)"
got=$(md5sum $H/$BIN/bmoe-cli | cut -d' ' -f1); [ "$got" = "$WANT_MD5" ] || refuse "engine md5 $got"
sz=$(stat -c %s $M 2>/dev/null); [ "$sz" = "$WANT_SIZE" ] || refuse "model size ${sz:-missing}"
LOCKED=no; locked && { LOCKED=yes; : > "$O/.locked"; }
[ -x $H/$V60/bmoe-cli ] || refuse "no v0.60 build on the phone"
mkdir -p $H/v060_routing; echo "v060 md5=$(md5sum $H/$V60/bmoe-cli | cut -d" " -f1)" >> "$O/log.txt"
OLD_TIMEOUT=$(settings get system screen_off_timeout)
cleanup() {
  rm -f $H/.phone_busy
  settings put system screen_off_timeout "${OLD_TIMEOUT:-60000}"
  dumpsys deviceidle enable >/dev/null 2>&1
}
trap cleanup EXIT
trap 'exit 130' INT TERM HUP
echo "paper2 $MODE $(date +%H:%M:%S)" > $H/.phone_busy
dumpsys deviceidle disable >/dev/null 2>&1
settings put system screen_off_timeout 14400000
# keep-awake guard: re-wake and record it (the scorer drops the row it happened in)
( while [ -e $H/.phone_busy ]; do
    dumpsys power 2>/dev/null | grep -q 'mWakefulness=Awake' || { echo "REWAKE $(date +%H:%M:%S)" >> "$O/log.txt"; input keyevent KEYCODE_WAKEUP; locked && : > "$O/.locked"; }
    sleep 15
  done ) &
# the lock screen turns the display off after 10 s whatever the timeout setting; a touch that is cancelled at once (~15 ms,
# presses nothing, does not unlock) counts as activity and holds it on. Only sent while the phone is locked.
( while [ -e $H/.phone_busy ]; do
    [ -e "$O/.locked" ] && { input motionevent DOWN 600 1300; input motionevent CANCEL 600 1300; }
    sleep 5
  done ) >/dev/null 2>&1 &
# a long session is pointless if the cache cannot reach its size: the smoke run started at 5.9 GB and gave every arm a 4.1-4.5 GB cache
if { [ "$MODE" = ab ] || [ "$MODE" = tuned ]; }; then
  # started over USB: hold the screen on and wait for the cable to come out, then settle for a minute
  if [ -n "$(powered)" ]; then
    w=0; echo "waiting for unplug" | tee "$O/WAITING"
    while [ -n "$(powered)" ]; do
      [ $w -ge ${P2_WAIT:-1800} ] && refuse "still charging after ${w}s ($(powered))"
      [ $((w % 60)) -eq 0 ] && settings put system screen_off_timeout 14400000
      sleep 5; w=$((w + 5))
    done
    rm -f "$O/WAITING"; sleep 60
  fi
  thermal_wait 0 >/dev/null; m0=$(mem_ready 6500 120); v=${m0#mem_ready=}; v=${v%%MiB*}
  [ "$v" -ge 5700 ] || refuse "only $m0 before the first run, need 5700MiB"
fi

{ echo "locked_at_start=$LOCKED (yes, or once it locks: screen held on with a cancelled touch every 5 s)"; echo "mode=$MODE binary=$BIN md5=$got model=$(basename $M) size=$sz"
  echo "device=$(getprop ro.product.model) build=$(getprop ro.build.display.id) kernel=$(uname -r)"
  echo "common=[$COMMON]"
  for a in ours doc auto keep lock; do echo "setup $a=[$(flags $a)]"; done
} >> "$O/log.txt"
cp -r $PR "$O/prompts"

run() {  # setup prompt-name round n extra
  tag=$1_$2_rep$3
  [ -n "${STOPPED:-}" ] && return
  b=$(batt); if [ "${b:-0}" -lt 25 ]; then echo "STOP battery ${b}% before $tag" | tee -a "$O/log.txt"; STOPPED=1; return; fi
  g=$(thermal_wait 30); mr=$(mem_ready 6500 120)
  # force-stopping Settings puts the timeout back to 60 s, so set it again before every row
  settings put system screen_off_timeout 14400000
  dumpsys power | grep -q 'mWakefulness=Awake' || { input keyevent KEYCODE_WAKEUP; sleep 1; }
  foreign=$(ps -A -o ARGS | grep -E "llama-bench|bmoe-cli|zcbench|gx_|com\.moephone" | grep -v grep | tr " " "_" | tr "\n" ",")
  locked && : > "$O/.locked"
  ws=$(dumpsys power | grep -m1 'mWakefulness=' | cut -d= -f2)
  echo "=== $tag $(date +%H:%M:%S) batt=${b}% batt_temp=$(btemp) powered=[$(powered)] wake_start=${ws} $mr foreign=[${foreign}] BEFORE $(echo $g)" | tee -a "$O/log.txt"
  P=$(cat "$PR/$2.txt")
  ( cd $H/$(bin $1) && LD_LIBRARY_PATH=. ./bmoe-cli -m $M $(flags $1) -n $4 ${5:-} --csv "$O/$tag.csv" -p "$P" > "$O/$tag.out" 2> "$O/$tag.err" )
  rc=$?
  echo "exit=$rc AFTER batt=$(batt)% batt_temp=$(btemp) $(thermal_state) $(grep -hE 'generation:|prefill:|moe-stream:|moe-cache:|moe-overlap|plan: predicted|FATAL' "$O/$tag.out" "$O/$tag.err" | tr '\n' ' ')" | tee -a "$O/log.txt"
}

case $MODE in
  smoke) for a in ours doc auto; do run $a essay 1 64; done ;;
  learn) run doc essay 1 64; run auto essay 1 256; run auto essay 2 256 ;;
  tuned)
    r=0
    for order in "ours keep lock" "lock keep ours" "keep ours lock"; do
      r=$((r + 1)); for a in $order; do run $a essay $r 256; done
    done ;;
  ab)
    r=0
    for order in "ours doc auto" "auto doc ours" "doc auto ours" "ours auto doc" "auto ours doc" "doc ours auto"; do
      r=$((r + 1)); for a in $order; do run $a essay $r 256; done
    done ;;
esac

# text check: every setup should give the same greedy text for the same prompt
for f in "$O"/*.out; do
  t=$(basename "$f" .out); p=${t#*_}; p=${p%_rep*}
  sed -n '1,/^generation:/p' "$f" | sed '$d' > "$O/.t"
  [ -f "$O/.ref_$p" ] || { cp "$O/.t" "$O/.ref_$p"; echo "text_reference $p=$t" >> "$O/log.txt"; }
  if cmp -s "$O/.t" "$O/.ref_$p"; then echo "text_match $t OK" >> "$O/log.txt"; else echo "text_match $t DIFFERS" >> "$O/log.txt"; fi
done
rm -f "$O"/.t "$O"/.ref_* "$O"/.locked
echo "done $(date)" | tee "$O/DONE"
