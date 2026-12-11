#!/bin/zsh
mkdir -p cortes_temp
rm -f cortes_temp/* lista_concat.txt

i=1
while IFS='|' read -r ARCHIVO INICIO FIN; do
  [[ "$ARCHIVO" != temp_clips/* ]] && continue
  ARCHIVO=$(echo "$ARCHIVO" | xargs)
  INICIO=$(echo "$INICIO" | xargs)
  FIN=$(echo "$FIN" | xargs)
  
  echo "1/4 Cortando tramo $i: $ARCHIVO ($INICIO -> $FIN)..."
  ffmpeg -y -ss "$INICIO" -to "$FIN" -i "$ARCHIVO" -c:v h264_videotoolbox -b:v 8M -r 30 -c:a aac -b:a 128k "cortes_temp/tramo_${i}.mp4" 2>/dev/null
  echo "file 'cortes_temp/tramo_${i}.mp4'" >> lista_concat.txt
  ((i++))
done < cortes_ia.txt

if [ ! -s lista_concat.txt ]; then
  echo "Error: cortes_ia.txt no tiene líneas válidas con formato temp_clips/archivo.mp4|INICIO|FIN"
  cat cortes_ia.txt
  exit 1
fi

echo "2/4 Uniendo los mejores momentos..."
ffmpeg -y -f concat -safe 0 -i lista_concat.txt -c copy video_unido_sin_subs.mp4 2>/dev/null

echo "3/4 Generando subtítulos de alta precisión (medium)..."
whisper-ctranslate2 video_unido_sin_subs.mp4 --model medium --language es --output_format srt

echo "4/4 Renderizando tiktok_final_ia.mp4 con subtítulos quemados..."
ffmpeg -y -i video_unido_sin_subs.mp4 -vf "subtitles=filename=video_unido_sin_subs.srt:force_style='Fontsize=22\,PrimaryColour=&H00FFFFFF\,OutlineColour=&H00000000\,BorderStyle=1\,Outline=2\,Alignment=2\,MarginV=90'" -c:v h264_videotoolbox -b:v 8M -c:a copy tiktok_final_ia.mp4

rm -rf cortes_temp lista_concat.txt video_unido_sin_subs.mp4 video_unido_sin_subs.srt
echo "¡Listo! Abriendo tiktok_final_ia.mp4..."
open tiktok_final_ia.mp4
