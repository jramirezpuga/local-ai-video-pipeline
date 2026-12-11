# Reglas de Edición de Video (macOS Apple Silicon)
- Sistema operativo: macOS (Zsh). Prohibido usar comandos exclusivos de Linux como `find -printf`.
- Herramientas instaladas: `ffmpeg`, `ffprobe`, `auto-editor`, `whisper-ctranslate2`.
- No uses la herramienta `skill` ni `ask-for-help`; ejecuta directamente los comandos con `Bash`.

## Comandos exactos obligatorios para TikTok (9:16):
1. Cortar silencios:
   `auto-editor "<archivo.MOV>" --margin 0.2sec -o paso1_cortado.mp4`
2. Generar subtítulos:
   `whisper-ctranslate2 paso1_cortado.mp4 --model base --language es --output_format srt`
3. Exportar vertical (1080x1920) con recorte centrado y subtítulos quemados (usa exactamente este comando):
   `ffmpeg -y -i paso1_cortado.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,subtitles=paso1_cortado.srt:force_style='Fontsize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Alignment=2,MarginV=60'" -r 30 -c:v h264_videotoolbox -b:v 8M -c:a aac -b:a 128k prueba_tiktok.mp4`
4. Limpiar temporales:
   `rm -f paso1_cortado.mp4 paso1_cortado.srt`
