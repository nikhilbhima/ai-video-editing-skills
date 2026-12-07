#!/usr/bin/env bash
# retime.sh: turn a raw terminal take into the cut the film plays, in one ffmpeg call.
#
# A take is one prompt typed into a terminal (or an agent), a long pasted part inside it (a link,
# a path), Enter, the run, and the answer. The cut keeps five pieces of the raw take:
#
#   type    the prompt typed at 1x                        TYPE0  -> PASTE0
#   paste   the pasted part already in: its typing        PASTE1 -> HOLD1
#           frames (PASTE0 -> PASTE1) are cut, so it
#           lands in one go, like a real paste
#   enter   Enter and the first frames of the run          ENTER0 -> RUN0
#   run     the run, played faster to fit RUN_OUT s       RUN0   -> ANS
#   answer  the answer at 1x                              ANS    -> ANS + TAIL
#
# All times are seconds of the raw take. Frames between HOLD1 and ENTER0 are dropped (a pause
# before Enter). With no paste, give PASTE0 = PASTE1 = HOLD1 and the type piece runs to HOLD1.
# A piece of zero length is skipped.
#
# Usage:
#   scripts/retime.sh <take.mp4> <out.mp4> TYPE0 PASTE0 PASTE1 HOLD1 ENTER0 RUN0 ANS RUN_OUT TAIL [FPS]
# Example:
#   scripts/retime.sh tapes/take3.mp4 public/term.mp4 1.47 2.58 4.48 4.88 5.36 5.56 20.80 3.0 3.2
#
# Prints where each piece lands in the cut (put these numbers in the film's clock file) and the
# speed of the run. Show a "sped up" tag from RUN_START to RUN_END whenever the speed is over 1x.
#
# VHS writes 25 fps whatever the tape says: measure times on the take itself (see
# references/recording.md, Measuring a take). The output is resampled to FPS (default 30).
# Needs: bash, awk, ffmpeg, ffprobe.

set -euo pipefail

usage() { awk 'NR > 1 && /^#/ { sub(/^# ?/, ""); print; next } NR > 1 { exit }' "$0"; }

if [ "$#" -lt 11 ]; then
  usage
  exit 2
fi
command -v ffmpeg >/dev/null || { echo "ffmpeg is missing. Ask the user before installing it." >&2; exit 1; }

SRC=$1; OUT=$2
TYPE0=$3; PASTE0=$4; PASTE1=$5; HOLD1=$6; ENTER0=$7; RUN0=$8; ANS=$9; RUN_OUT=${10}; TAIL=${11}
FPS=${12:-30}

[ -f "$SRC" ] || { echo "no such take: $SRC" >&2; exit 1; }

calc() { awk "BEGIN { printf \"%.4f\", $1 }"; }
lt() { awk "BEGIN { exit !($1 < $2) }"; }    # true when $1 < $2
le() { awk "BEGIN { exit !($1 <= $2) }"; }   # true when $1 <= $2

# The times must run in order, and the run must have some length.
prev=$TYPE0; prev_name=TYPE0
for pair in "PASTE0:$PASTE0" "PASTE1:$PASTE1" "HOLD1:$HOLD1" "ENTER0:$ENTER0" "RUN0:$RUN0" "ANS:$ANS"; do
  name=${pair%%:*}; t=${pair#*:}
  le "$prev" "$t" || { echo "$name ($t) is before $prev_name ($prev): times must run in order" >&2; exit 1; }
  prev=$t; prev_name=$name
done
lt "$RUN0" "$ANS" || { echo "RUN0 must be before ANS" >&2; exit 1; }
lt 0 "$RUN_OUT" || { echo "RUN_OUT must be over 0" >&2; exit 1; }

SPEED=$(calc "($ANS - $RUN0) / $RUN_OUT")
END=$(calc "$ANS + $TAIL")

graph=""; labels=""; n=0
piece() {  # piece <label> <from> <to> [speed]
  local label=$1 from=$2 to=$3 speed=${4:-1}
  lt "$from" "$to" || return 0
  graph+="[0:v]trim=${from}:${to},setpts=(PTS-STARTPTS)/${speed}[${label}];"
  labels+="[${label}]"
  n=$((n + 1))
}
piece type "$TYPE0" "$PASTE0"
piece paste "$PASTE1" "$HOLD1"
piece enter "$ENTER0" "$RUN0"
piece run "$RUN0" "$ANS" "$SPEED"
piece answer "$ANS" "$END"

mkdir -p "$(dirname "$OUT")"
ffmpeg -v error -y -i "$SRC" -filter_complex "${graph}${labels}concat=n=${n}:v=1:a=0,fps=${FPS}" \
  -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p -movflags +faststart "$OUT"

TYPE_LEN=$(calc "$PASTE0 - $TYPE0")
PASTE_LEN=$(calc "$HOLD1 - $PASTE1")
ENTER_LEN=$(calc "$RUN0 - $ENTER0")
awk -v a="$TYPE_LEN" -v p="$PASTE_LEN" -v e="$ENTER_LEN" -v r="$RUN_OUT" -v t="$TAIL" -v s="$SPEED" -v fps="$FPS" 'BEGIN {
  printf "PASTE = %.3f  ENTER = %.3f  RUN_START = %.3f  RUN_END = %.3f  TERM_LEN = %.3f\n", a, a + p + 1 / fps, a + p + e, a + p + e + r, a + p + e + r + t
  printf "run speed = %.2fx%s\n", s, (s > 1.0 ? "  (show a \"sped up\" tag from RUN_START to RUN_END)" : "")
}'
printf "file length = %ss\n" "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")"
