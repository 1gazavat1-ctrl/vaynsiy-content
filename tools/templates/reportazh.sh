#!/usr/bin/env bash
# Собирает ролик VAYN SIY по шаблону «РЕПОРТАЖ» — вертикально или горизонтально.
#   bash tools/templates/reportazh.sh in.mp4 out.mp4 [v|h|auto] [crop w:h:x:y]
# Переменные окружения: RUBRIC (слово на плашке, по умолчанию РЕПОРТАЖ),
#   DATE (дата, по умолчанию сегодня), LINKS (ссылки). Дата и ссылки — только в горизонтальной рамке.
#   RUBRIC=АНАЛИТИКА DATE=02.01.2027 bash tools/templates/reportazh.sh in.mp4 out.mp4 h
# v    — 1080×1920 (рамка frame_v_base.png + плашка, окно 92,158 896×1596)
# h    — 1920×1080 (рамка frame_h_base.png + плашка, дата, ссылки; окно 236,132 1448×814)
# auto — по форме входного видео (по умолчанию).
# Любое видео (вертикальное или горизонтальное) вписывается в окно целиком, поля — размытая подложка.
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); IN=$1; OUT=$2; MODE=${3:-auto}; C=${4:-iw:ih:0:0}
case "$MODE" in *:*) C=$MODE; MODE=auto;; esac
if [ "$MODE" = auto ]; then
  read -r IW IH < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$IN" | tr x ' ')
  if [ "$IW" -gt "$IH" ]; then MODE=h; else MODE=v; fi
fi
if [ "$MODE" = h ]; then
  W=1920; H=1080; FR=h; X=236; Y=132; WW=1448; WH=814; BW=362; BH=204
  # вертикальное интро по центру, по бокам — его же размытая копия
  INTRO="[0:v]fps=30,split[ia][ib];[ia]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,gblur=sigma=12,eq=brightness=-0.25:saturation=0.7,scale=1920:1080[ibg];[ib]scale=-2:1080:flags=bicubic[ifg];[ibg][ifg]overlay=(W-w)/2:0"
else
  W=1080; H=1920; FR=v; X=92; Y=158; WW=896; WH=1596; BW=224; BH=400
  INTRO="[0:v]scale=1080:1920:flags=bicubic"
fi
FRAME=$(mktemp --suffix=.png); trap 'rm -f "$FRAME"' EXIT
ARGS=(--rubric "${RUBRIC:-РЕПОРТАЖ}"); [ -n "${DATE:-}" ] && ARGS+=(--date "$DATE"); [ -n "${LINKS:-}" ] && ARGS+=(--links "$LINKS")
python3 "$D/frame_text.py" "$FR" "$FRAME" "${ARGS[@]}"
if [ -n "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN")" ]; then
  SND="[2:a]"; EXTRA=()
else
  L=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
  SND="[3:a]"; EXTRA=(-f lavfi -t "$L" -i anullsrc=r=48000:cl=stereo)
fi
ffmpeg -v error -y -i "$D/reportazh_intro.mp4" -loop 1 -framerate 30 -i "$FRAME" -i "$IN" "${EXTRA[@]}" -filter_complex "
[2:v]crop=$C,fps=30,setsar=1,split[a][b];
[a]scale=$BW:$BH:force_original_aspect_ratio=increase,crop=$BW:$BH,gblur=sigma=11,eq=brightness=-0.12:saturation=0.8,scale=$WW:$WH[bg];
[b]scale=$WW:$WH:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos[v0];
[bg][v0]overlay=(W-w)/2:(H-h)/2[win];
[1:v][win]overlay=$X:$Y:shortest=1,setsar=1,fps=30,settb=1/30,format=yuv420p[body];
$INTRO,setsar=1,fps=30,settb=1/30,format=yuv420p[i];
[i][body]xfade=transition=hblur:duration=0.8:offset=6.6[v];
[0:a]aresample=48000,aformat=channel_layouts=stereo[x];
${SND}aresample=48000,aformat=channel_layouts=stereo[y];
[x][y]acrossfade=d=0.8[s]" -map "[v]" -map "[s]" -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 192k -movflags +faststart "$OUT"
echo "$OUT: $MODE ${W}x${H}"
