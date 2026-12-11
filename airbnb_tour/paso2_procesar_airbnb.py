import os, glob, shutil, subprocess

CRUDOS = "clips_crudos"
LIMPIOS = "clips_limpios"
TMP_IMG = "_tmp_imgs"

os.makedirs(LIMPIOS, exist_ok=True)
os.makedirs(TMP_IMG, exist_ok=True)
for f in os.listdir(LIMPIOS):
    os.remove(os.path.join(LIMPIOS, f))

# Filtro de luz calida de playa (levanta sombras interiores + tono golden hour + nitidez)
COLOR_PLAYA = (
    "eq=contrast=1.06:brightness=0.03:saturation=1.14,"
    "colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:gm=0.01:bm=-0.03:rh=0.05:gh=0.02:bh=-0.04,"
    "unsharp=5:5:0.45:5:5:0.0,vignette=PI/7"
)

ext_img = (".jpg", ".jpeg", ".png", ".heic", ".webp")
ext_vid = (".mp4", ".mov", ".m4v")

archivos = sorted([
    f for f in os.listdir(CRUDOS)
    if not f.startswith(".") and f.lower().endswith(ext_img + ext_vid)
])

if not archivos:
    print("No se encontraron fotos ni videos en clips_crudos.")
    raise SystemExit(1)

print(f"Procesando {len(archivos)} archivos con etalonaje aesthetic de playa...")

idx_img = 0
for f in archivos:
    ruta_in = os.path.join(CRUDOS, f)
    base, ext = os.path.splitext(f)
    ext_l = ext.lower()
    nombre_safe = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in base)

    if ext_l in ext_img:
        idx_img += 1
        # Convertir HEIC/WEBP con sips (nativo en macOS) a JPG alta calidad para FFmpeg
        jpg_tmp = os.path.join(TMP_IMG, f"{nombre_safe}.jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "95", ruta_in, "--out", jpg_tmp],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        out_mp4 = os.path.join(LIMPIOS, f"foto_{idx_img:02d}_{nombre_safe}.mp4")
        # Alternar zoom-in y zoom-out suave (Ken Burns 3.5s a 30fps = 105 frames)
        if idx_img % 2 == 1:
            z_expr = "min(zoom+0.0012,1.13)"
        else:
            z_expr = "if(eq(on,1),1.13,max(zoom-0.0012,1.0))"

        vf = (
            f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
            f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=105:s=1080x1920:fps=30,"
            f"{COLOR_PLAYA},format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-i", jpg_tmp,
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf", vf, "-t", "3.5",
            "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
            "-c:a", "aac", "-b:a", "128k", out_mp4
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"  [FOTO -> CLIP] {f} -> {os.path.basename(out_mp4)} (3.5s, zoom suave + luz cálida)")

    elif ext_l in ext_vid:
        out_mp4 = os.path.join(LIMPIOS, f"vid_{nombre_safe}.mp4")
        vf = (
            f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            f"{COLOR_PLAYA},format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-i", ruta_in,
            "-vf", vf,
            "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out_mp4
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Transcribir por si hay voz o ambiente relevante
        subprocess.run([
            "whisper-ctranslate2", out_mp4, "--model", "medium", "--compute_type", "int8",
            "--language", "es", "--output_format", "srt", "--output_dir", LIMPIOS
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        dur = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", out_mp4
        ]).decode().strip()
        print(f"  [VIDEO] {f} -> {os.path.basename(out_mp4)} ({float(dur):.1f}s, luz cálida + 44.1kHz)")

shutil.rmtree(TMP_IMG, ignore_errors=True)
print("\n✓ Check 2 completado. Archivos listos en clips_limpios/:")
for res in sorted(os.listdir(LIMPIOS)):
    if res.endswith(".mp4"):
        print("  -", res)
