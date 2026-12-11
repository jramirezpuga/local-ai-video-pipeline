import os, glob, subprocess, concurrent.futures

os.makedirs("gym_desde_cero/clips_limpios", exist_ok=True)
videos = [v for v in sorted(glob.glob("*.[mM][oO][vV]") + glob.glob("*.mp4")) if not v.startswith(("tiktok_", "raw_"))]

def procesar(vid):
    base = os.path.splitext(vid)[0]
    raw = f"gym_desde_cero/clips_limpios/{base}_raw.mp4"
    out = f"gym_desde_cero/clips_limpios/{base}.mp4"
    subprocess.run(["auto-editor", vid, "--margin", "0.2sec", "-o", raw], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([
        "ffmpeg", "-y", "-i", raw,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
        "-r", "30", "-c:v", "h264_videotoolbox", "-b:v", "8M", "-c:a", "aac", "-b:a", "128k", out
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(raw): os.remove(raw)
    subprocess.run([
        "whisper-ctranslate2", out, "--model", "medium", "--compute_type", "int8",
        "--language", "es", "--output_format", "srt", "--output_dir", "gym_desde_cero/clips_limpios"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return f"✓ Listo: {base}.mp4 + {base}.srt"

print(f"Procesando {len(videos)} videos en paralelo...")
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    for msg in ex.map(procesar, videos):
        print(" ", msg)
