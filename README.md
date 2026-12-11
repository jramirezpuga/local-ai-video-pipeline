# Local AI Video Automation Pipeline (macOS)

Pipeline local y gratuito en Python para automatizar la edición de videos largos para **YouTube (16:9)** y clips verticales para **TikTok / YouTube Shorts (9:16)** utilizando aceleración por hardware en Apple Silicon (`h264_videotoolbox`) e inteligencia artificial local.

## Stack Tecnológico
- **Python 3**: Orquestación, control de versiones, manejo de caché y generación de overlays gráficos con Pillow.
- **FFmpeg (`h264_videotoolbox`)**: Renderizado acelerado por hardware, micro-zooms, mezcla vocal de estudio, PiP circular y empaquetado vertical.
- **Ollama (`qwen3:8b`)**: Curaduría semántica local de momentos clave y memes desde subtítulos `.srt`.
- **OpenAI Whisper (local)**: Transcripción automática con marcas de tiempo.
- **edge-tts**: Síntesis de voz neuronal en español.

## Instalación en macOS
- `brew install ffmpeg ollama`
- `ollama pull qwen3:8b`
- `python3 -m venv .venv && source .venv/bin/activate`
- `pip install pillow edge-tts openai-whisper`

## Estructura del Proyecto
- `youtube_pipeline/`: Flujo principal de tutoriales largos, extracción de diapositivas desde PDF, limpieza vocal, PiP circular y generación de Shorts verticales.
- `tiktok_x5m_competition/`: Flujo vertical dinámico con curaduría automática de memes por IA local.
