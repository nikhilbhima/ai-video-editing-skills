#!/bin/zsh
# Merge cut-out masks with their frames into a transparent ProRes 4444 clip.
#   zsh cutout.sh <seg dir holding f/ and m/> <out.mov> [frame rate, default 30] [erode px, default 2] [blur sigma, default 1.1]
# The masks get a 3-frame temporal blend (kills edge flicker), a small erosion (drops the bright
# halo of window or wall that clings to the edge) and a soft blur (an anti-aliased edge).
# In Remotion play it with <OffthreadVideo src=... transparent />.
set -e
if [[ $# -lt 2 || $1 == --help ]]; then sed -n 2,6p "$0"; exit 0; fi
D=$1; OUT=$2; FR=${3:-30}; ER=${4:-2}; BL=${5:-1.1}
ER_FILTER=""
for i in $(seq 1 $ER); do ER_FILTER="${ER_FILTER}erosion,"; done
ffmpeg -hide_banner -loglevel error -y \
  -framerate "$FR" -i "$D/f/%05d.jpg" \
  -framerate "$FR" -i "$D/m/%05d.png" \
  -filter_complex "[1:v]format=gray,tmix=frames=3:weights='1 2 1',${ER_FILTER}gblur=sigma=${BL}[m];[0:v]format=yuv444p[c];[c][m]alphamerge,format=yuva444p10le[o]" \
  -map "[o]" -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -vendor apl0 "$OUT"
echo "$OUT $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")s"
