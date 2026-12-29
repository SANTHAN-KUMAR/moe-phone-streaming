#!/system/bin/sh
# bmoe_paper2.sh MODE — Paper 2 runs on the OnePlus 15R. Same protocol as moe-phone/device/bmoe_h2h.sh
# (thermal_wait 30, mem_ready 6500 120, held awake, battery guard 25%), one engine for every setup.
#   smoke     every setup once, -n 32 (checks only, not data; the one mode allowed on a charger)
#   ablation  base A B C full, 6 rounds, order reversed on even rounds, -n 256
#   prompts   B and full on code / math / hindi, 3 rounds, -n 256
#   long      B and full on ~500 and ~2000 token prompts, 3 rounds, -n 256 (-c 4096 for the 2000 one)
# Every row is kept: a failed or slow run stays in the folder and in log.txt.
set -u
MODE=${1:-smoke}
H=${P2_H:-/data/local/tmp/moe-stream}
BIN=bmoe-i8mm-0027; WANT_MD5=3c8adf7119496f38a14229fa8673ec60; WANT_SIZE=17379988032
M=$H/Qwen3-30B-A3B-Q4_0.gguf
PR=$H/paper2_prompts
case $MODE in smoke|ablation|prompts|long) ;; *) echo "unknown mode $MODE"; exit 2 ;; esac
. $H/thermal_gate.sh
O=$H/bmoe_paper2_${MODE}_$(date +%Y%m%d_%H%M%S); mkdir -p "$O"
refuse() { echo "REFUSED: $*" | tee "$O/REFUSED"; exit 3; }
powered() { dumpsys battery | grep -E '(AC|USB|Wireless|Dock) powered: true' | tr -d ' ' | tr '\n' ','; }
batt() { dumpsys battery | grep -m1 ' level:' | tr -dc 0-9; }
locked() { dumpsys window 2>/dev/null | grep -q 'isKeyguardShowing=true'; }
btemp() { dumpsys battery | grep -m1 ' temperature:' | tr -dc 0-9; }

COMMON="--chatml -t 4 --ubatch 512 --moe-stream --cache-mb auto --io-threads 4 --overlap --dense-weights anon"
PIN="--cpu-mask f0 --io-cpu-mask 0f"
CACHE="--cache-floor-mb 1024 --cache-ceil-mb 5000"
flags() {
  case $1 in
    base) echo "--cache-ceil-mb 4000" ;;
    A)    echo "--cache-ceil-mb 4000 $PIN" ;;
    B)    echo "$PIN $CACHE" ;;
    C)    echo "$PIN $CACHE --expert-slru" ;;
    full) echo "$PIN $CACHE --expert-slru --predict-prefetch --spec-adopt-selective" ;;
  esac
}

[ -e $H/.phone_busy ] && refuse "phone busy: $(cat $H/.phone_busy)"
got=$(md5sum $H/$BIN/bmoe-cli | cut -d' ' -f1); [ "$got" = "$WANT_MD5" ] || refuse "engine md5 $got"
sz=$(stat -c %s $M 2>/dev/null); [ "$sz" = "$WANT_SIZE" ] || refuse "model size ${sz:-missing}"
LOCKED=no; locked && { LOCKED=yes; : > "$O/.locked"; }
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
# a long session is pointless if the cache cannot reach its size: 6000 MiB is a little below the lowest start (see log.txt) that still gave the ablation a ~4.6-5.0 GB cache
if [ "$MODE" != smoke ]; then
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
  [ "$v" -ge 6000 ] || refuse "only $m0 before the first run, need 6000MiB"
fi

{ echo "locked_at_start=$LOCKED (yes, or once it locks: screen held on with a cancelled touch every 5 s)"; echo "mode=$MODE binary=$BIN md5=$got model=$(basename $M) size=$sz"
  echo "device=$(getprop ro.product.model) build=$(getprop ro.build.display.id) kernel=$(uname -r)"
  echo "common=[$COMMON]"
  for a in base A B C full; do echo "setup $a=[$(flags $a)]"; done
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
  ( cd $H/$BIN && LD_LIBRARY_PATH=. ./bmoe-cli -m $M $COMMON $(flags $1) -n $4 ${5:-} --csv "$O/$tag.csv" -p "$P" > "$O/$tag.out" 2> "$O/$tag.err" )
  rc=$?
  echo "exit=$rc AFTER batt=$(batt)% batt_temp=$(btemp) $(thermal_state) $(grep -hE 'generation:|prefill:|moe-stream:|moe-cache:|moe-overlap|FATAL' "$O/$tag.out" "$O/$tag.err" | tr '\n' ' ')" | tee -a "$O/log.txt"
}
pair() {  # round prompt extra : B/full, order reversed on even rounds
  if [ $(($1 % 2)) -eq 1 ]; then run B $2 $1 256 "$3"; run full $2 $1 256 "$3"
  else run full $2 $1 256 "$3"; run B $2 $1 256 "$3"; fi
}

case $MODE in
  smoke) for a in base A B C full; do run $a essay 1 32; done ;;
  ablation)
    for r in 1 2 3 4 5 6; do
      if [ $((r % 2)) -eq 1 ]; then order="base A B C full"; else order="full C B A base"; fi
      for a in $order; do run $a essay $r 256; done
    done ;;
  prompts) for r in 1 2 3; do for p in code math hindi; do pair $r $p ""; done; done ;;
  long) for r in 1 2 3; do pair $r long500 ""; pair $r long2000 "-c 4096"; done ;;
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
