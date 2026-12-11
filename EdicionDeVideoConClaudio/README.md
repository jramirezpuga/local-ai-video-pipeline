# Generador Automático de TikToks con IA Local (tiktok_ia.py)

Pipeline 100% local en macOS (Apple Silicon) que toma clips crudos de entrenamiento/lifestyle, elimina tiempos muertos, transcribe el audio, usa un LLM local para estructurar una narrativa viral y renderiza el video vertical (1080x1920) con subtítulos quemados.

## 1. Arquitectura y Herramientas
- auto-editor: Recorta silencios y pausas muertas dejando un margen de 0.2s.
- ffmpeg (libass + h264_videotoolbox): Estandariza a 1080x1920 30fps por hardware, concatena cortes y quema subtítulos.
- whisper-ctranslate2 (medium / int8): Transcribe voz en español con marcas de tiempo por palabra.
- Ollama (qwen3:8b): Actúa como director creativo eligiendo y ordenando los mejores momentos.

## 2. Flujo de Ejecución
1. Ingesta y Caché (temp_clips/): Normaliza y transcribe hasta 3 videos en paralelo. Si repites en la misma carpeta, reutiliza el caché en segundos.
2. Indexación: Numera cada oración detectada con su duración exacta.
3. Dirección con IA: qwen3:8b devuelve los IDs ordenados (gancho -> desarrollo -> remate) sumando los segundos pedidos.
4. Ensamblaje (tiktok_ia_final.mp4): Une las escenas, genera subtítulos cortos de 1 línea y abre el resultado.

## 3. Cómo Usarlo
- Modo estándar (45s): tiktok_ia.py
- Con instrucción personalizada: tiktok_ia.py "Crea un TikTok de 30 segundos enfocado en el sufrimiento de pierna"
- Limpiar caché y re-procesar: rm -rf temp_clips && tiktok_ia.py
