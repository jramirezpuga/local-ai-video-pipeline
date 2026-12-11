#!/bin/bash

# Navigate to the video directory
cd EdicionDeVideoConClaudio || exit

# Find the first .MOV file
VIDEO_FILE=$(ls *.MOV | head -n 1)

# Remove silences from audio using auto-editor
AUTO_EDITOR_OUTPUT="${VIDEO_FILE%.MOV}_no_silence.mov"
auto-editor --silence --input "${VIDEO_FILE%.MOV}.mov" --output "${AUTO_EDITOR_OUTPUT%.mov}.mov" || exit 1

# Generate Spanish subtitles with whisper-ctranslate2
SUBTITLE_FILE="${VIDEO_FILE%.MOV}_es.srt"
whisper-ctranslate2 --model base --language es --input "${VIDEO_FILE%.MOV}.mov" --output "${SUBTITLE_FILE%.srt}.srt" || exit 1

# Export vertical 1080x1920 video with burned-in subtitles using h264_videotoolbox
ffmpeg -i "${AUTO_EDITOR_OUTPUT%.mov}.mov" -vf "scale=1080:1920,subtitles="${SUBTITLE_FILE%.srt}.srt"" -c:a copy -c:v h264_videotoolbox prueba_tiktok.mp4 || exit 1

# Clean up temporary files
cd -
