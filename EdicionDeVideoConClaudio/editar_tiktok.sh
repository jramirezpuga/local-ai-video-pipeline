#!/bin/zsh
ARCHIVO="$1"
if [ -z "$ARCHIVO" ]; then
  echo "Uso: ./editar_tiktok.sh \"nombre_del_video.MOV\""
  exit 1
fi

echo "=== PASO 1: Cortando silencios de $ARCHIVO ==="
auto-editor "$ARCHIVO" --margin 0.2sec -o paso1_cortado.mp4

echo "=== PASO 2: Transcribiendo audio a subtítulos (.srt) ==="
whisper-ctranslate2 paso1_cortado.mp4 --model base --language es --output_format srt
echo "--- Vista previa de los subtítulos detectados ---"
head -n 12 paso1_cortado.srt

echo "=== PASO 3: Renderizando vertical 1080x1920 con subtítulos quemados ==="
ffmpeg -y -i paso1_cortado.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,subtitles=filename=paso1_cortado.srt:force_style='Fontsize=22\,PrimaryColour=&H00FFFFFF\,OutlineColour=&H00000000\,BorderStyle=1\,Outline=2\,Alignment=2\,MarginV=90'" -r 30 -c:v h264_videotoolbox -b:v 8M -c:a aac -b:a 128k "tiktok_${ARCHIVO%.*}.mp4"

rm -f paso1_cortado.mp4 paso1_cortado.srt
echo "=== ¡TERMINADO! Abriendo tiktok_${ARCHIVO%.*}.mp4 ==="
open "tiktok_${ARCHIVO%.*}.mp4"
