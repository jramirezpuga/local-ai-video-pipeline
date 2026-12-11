import os, json, subprocess

MEME_DIR = os.path.expanduser("~/Documents/Videos_Claudio/Libreria_Memes")
CAT_PATH = os.path.join(MEME_DIR, "catalogo_memes.json")

catalogo = json.load(open(CAT_PATH, encoding="utf-8")) if os.path.exists(CAT_PATH) else []
registrados = {item["archivo"] for item in catalogo}

ext_vid = (".mp4", ".mov", ".m4v", ".webm", ".mkv")
nuevos = 0

for f in sorted(os.listdir(MEME_DIR)):
    if f.startswith("_") or f in registrados or not f.lower().endswith(ext_vid):
        continue

    ruta_in = os.path.join(MEME_DIR, f)
    base = os.path.splitext(f)[0]
    nombre_safe = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in base)
    if not nombre_safe.startswith("meme_"):
        nombre_safe = f"meme_{nombre_safe}"
    nombre_final = f"{nombre_safe}.mp4"
    ruta_out = os.path.join(MEME_DIR, nombre_final)
    tmp_out = os.path.join(MEME_DIR, f"_tmp_{nombre_final}")

    # Normalizar a 1080x1920 vertical (fondo blur si viene horizontal 16:9) + 30fps + 44.1kHz stereo
    vf = (
        "[0:v]split=2[bg][fg];"
        "[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[bg_blur];"
        "[fg]scale=1080:-2:force_original_aspect_ratio=decrease[fg_fit];"
        "[bg_blur][fg_fit]overlay=(W-w)/2:(H-h)/2,fps=30,format=yuv420p[vout]"
    )

    subprocess.run([
        "ffmpeg", "-y", "-i", ruta_in,
        "-filter_complex", vf, "-map", "[vout]", "-map", "0:a?",
        "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
        "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k",
        tmp_out
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if ruta_in != ruta_out and os.path.exists(ruta_in):
        os.remove(ruta_in)
    os.replace(tmp_out, ruta_out)

    dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", ruta_out
    ]).strip())

    desc = nombre_safe.replace("meme_", "").replace("_", " ")
    catalogo.append({
        "archivo": nombre_final,
        "duracion": round(dur, 2),
        "uso": f"Clip de transición o remate cómico: {desc}"
    })
    registrados.add(nombre_final)
    nuevos += 1
    print(f"  ✓ Normalizado: {nombre_final} ({dur:.2f}s)")

with open(CAT_PATH, "w", encoding="utf-8") as out:
    json.dump(catalogo, out, indent=2, ensure_ascii=False)

print(f"\n✓ {nuevos} clips nuevos listos en Libreria_Memes (Total en catálogo: {len(catalogo)}).")
