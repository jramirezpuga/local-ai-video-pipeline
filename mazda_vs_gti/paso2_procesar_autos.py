import os, glob, shutil, subprocess

CRUDOS = "mazda_vs_gti/clips_crudos"
LIMPIOS = "mazda_vs_gti/clips_limpios"
TMP_IMG = "mazda_vs_gti/_tmp_imgs"

os.makedirs(LIMPIOS, exist_ok=True)
os.makedirs(TMP_IMG, exist_ok=True)
for f in os.listdir(LIMPIOS):
    os.remove(os.path.join(LIMPIOS, f))

# Look automotriz cinematografico: contraste marcado, tonos profundos, nitidez y viñeta
COLOR_AUTOS = (
    "eq=contrast=1.12:brightness=0.01:saturation=1.16,"
    "colorbalance=rs=0.02:gs=0.0:bs=0.02:rm=0.01:gm=-0.01:bm=0.02,"
    "unsharp=5:5:0.55:5:5:0.0,vignette=PI/6.5"
)

ext_img = (".jpg", ".jpeg", ".png", ".heic", ".webp")
ext_vid = (".mp4", ".mov", ".m4v")

archivos = sorted([
    f for f in os.listdir(CRUDOS)
    if not f.startswith(".") and f.lower().endswith(ext_img + ext_vid)
])

if not archivos:
    print("No se encontraron archivos en clips_crudos. Guarda las imágenes ahí.")
    raise SystemExit(1)

print(f"Procesando {len(archivos)} archivos con look cinematográfico Forza...")

for idx, f in enumerate(archivos):
    ruta_in = os.path.join(CRUDOS, f)
    base, ext = os.path.splitext(f)
    ext_l = ext.lower()
    nombre_safe = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in base)

    if ext_l in ext_img:
        jpg_tmp = os.path.join(TMP_IMG, f"{nombre_safe}.jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "95", ruta_in, "--out", jpg_tmp],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        out_mp4 = os.path.join(LIMPIOS, f"escena_{idx+1:02d}_{nombre_safe}.mp4")
        # Alternar zoom suave y paneo para que se sientan vivas las fotos fijas
        if idx % 2 == 0:
            z_expr = "min(zoom+0.0011,1.11)"
        else:
            z_expr = "if(eq(on,1),1.11,max(zoom-0.0011,1.0))"

        vf = (
            f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
            f"zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=105:s=1080x1920:fps=30,"
            f"{COLOR_AUTOS},format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-i", jpg_tmp,
            "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-vf", vf, "-t", "3.5",
            "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
            "-c:a", "aac", "-b:a", "128k", out_mp4
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"  ✓ {f} -> {os.path.basename(out_mp4)} (3.5s)")

    elif ext_l in ext_vid:
        out_mp4 = os.path.join(LIMPIOS, f"escena_{idx+1:02d}_{nombre_safe}.mp4")
        vf = (
            f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            f"{COLOR_AUTOS},format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-i", ruta_in,
            "-vf", vf,
            "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out_mp4
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"  ✓ [VIDEO] {f} -> {os.path.basename(out_mp4)}")

shutil.rmtree(TMP_IMG, ignore_errors=True)
print("\n✓ Procesamiento listo en mazda_vs_gti/clips_limpios/")
