#!/usr/bin/env bash
# Собирает ролик VAYN SIY по шаблону «РЕПОРТАЖ».
# bash tools/templates/reportazh.sh in.mp4 out.mp4 [crop w:h:x:y]
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); IN=$1; OUT=$2; C=${3:-iw:ih:0:0}
if [ -n "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN")" ]; then
  SND="[2:a]"; EXTRA=()
else
  L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
  SND="[3:a]"; EXTRA=(-f lavfi -t "$L" -i anullsrc=r=48000:cl=stereo)
fi
ffmpeg -v error -y -i "$D/reportazh_intro.mp4" -loop 1 -framerate 30 -i "$D/reportazh_frame.png" -i "$IN" "${EXTRA[@]}" -filter_complex "
[2:v]crop=$C,fps=30,setsar=1,split[a][b];
[a]scale=224:400:force_original_aspect_ratio=increase,crop=224:400,gblur=sigma=11,eq=brightness=-0.12:saturation=0.8,scale=896:1596[bg];
[b]scale=896:1596:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[v0];
[bg][v0]overlay=(W-w)/2:(H-h)/2[win];
[1:v][win]overlay=92:158:shortest=1,setsar=1,fps=30,settb=1/30,format=yuv420p[body];
[0:v]scale=1080:1920:flags=bicubic,setsar=1,fps=30,settb=1/30,format=yuv420p[i];
[i][body]xfade=transition=hblur:duration=0.8:offset=6.6[v];
[0:a]aresample=48000,aformat=channel_layouts=stereo[x];
${SND}aresample=48000,aformat=channel_layouts=stereo[y];
[x][y]acrossfade=d=0.8[s]" -map "[v]" -map "[s]" -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 192k -movflags +faststart "$OUT"
