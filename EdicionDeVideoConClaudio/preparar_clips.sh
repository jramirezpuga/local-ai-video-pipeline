#!/bin/zsh
mkdir -p temp_clips
rm -f temp_clips/* guion_detectado.txt

echo "Analizando todos los videos de la carpeta..."
for VID in *.MOV *.mov; do
  [ -e "$VID" ] || continue
  [[ "$VID" == tiktok_* ]] && continue

  BASE="${VID%.*}"
  echo "-> Procesando $VID..."
  # 1. Corta silencios y estandariza a 1080x1920 30fps para poder unirlos sin errores
  auto-editor "$VID" --margin 0.2sec -o "temp_clips/${BASE}_raw.mp4"
  ffmpeg -y -i "temp_clips/${BASE}_raw.mp4" -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -r 30 -c:v h264_videotoolbox -b:v 8M -c:a aac -b:a 128k "temp_clips/${BASE}.mp4" 2>/dev/null
  rm -f "temp_clips/${BASE}_raw.mp4"

  # 2. Transcripción de alta precisión en español
  whisper-ctranslate2 "temp_clips/${BASE}.mp4" --model medium --language es --output_format srt --output_dir temp_clips

  echo "=== CLIP: temp_clips/${BASE}.mp4 ===" >> guion_detectado.txt
  cat "temp_clips/${BASE}.srt" >> guion_detectado.txt
  echo "\n" >> guion_detectado.txt
done

echo "¡Listo! Todo el contenido transcrito está en guion_detectado.txt"
