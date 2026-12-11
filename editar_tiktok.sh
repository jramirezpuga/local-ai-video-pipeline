#!/bin/zsh
ARCHIVO="$1"
if [ -z "$ARCHIVO" ]; then
  echo "Uso: ./editar_tiktok.sh nombre_del_video"
  exit 1
fi

echo "1/3 Quitando silencios..."
auto-editor "$ARCHIVO" --margin 0.2sec -o paso1_cortado.mp4

echo "2/3 Generando subtítulos en español..."
whisper-ctranslate2 paso1_cortado.mp4 --model base --language es --output_format srt

echo "3/3 Renderizando vertical 1080x1920 con subtítulos..."
ffmpeg -y -i paso1_cortado.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,subtitles=paso1_cortado.srt:force_style='Fontsize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Alignment=2,MarginV=60'" -r 30 -c:v h264_videotoolbox -b:v 8M -c:a aac -b:a 128k "tiktok_${ARCHIVO%.*}.mp4"

rm -f paso1_cortado.mp4 paso1_cortado.srt
echo "¡Listo! Guardado como tiktok_${ARCHIVO%.*}.mp4"
