import os, re, json, hashlib, shutil, subprocess

VIDEO_CAMARA = "clips_crudos/IMG_4817.mov"
VIDEO_DEMO = "demo_terminal.mp4"
INICIO_CORTE = 5.20
CACHE_FILE = "cortes/.cache_state.json"

def duracion_media(ruta):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", ruta
    ]).strip()
    return float(out)

def siguiente_version(carpeta, prefijo, ext=".mp4"):
    os.makedirs(carpeta, exist_ok=True)
    patron = re.compile(rf"^{re.escape(prefijo)}_v(\d+){re.escape(ext)}$")
    nums = [int(m.group(1)) for f in os.listdir(carpeta) if (m := patron.match(f))]
    sig = max(nums, default=0) + 1
    return os.path.join(carpeta, f"{prefijo}_v{sig:02d}{ext}")

def huella_bloque(archivos, config_extra):
    h = hashlib.sha256()
    h.update(json.dumps(config_extra, sort_keys=True).encode())
    for ruta in archivos:
        if os.path.exists(ruta):
            st = os.stat(ruta)
            h.update(f"{ruta}:{st.st_size}:{int(st.st_mtime)}".encode())
    return h.hexdigest()[:16]

cache = json.load(open(CACHE_FILE)) if os.path.exists(CACHE_FILE) else {}
dur_orig = duracion_media(VIDEO_CAMARA)
dur_util = dur_orig - INICIO_CORTE

inserciones_raw = [
    (52.5,  66.0,  "slides_png/slide_02.png"),
    (93.0,  106.0, "slides_png/slide_02.png"),
    (148.0, 168.0, "slides_png/slide_03.png"),
    (287.0, 304.0, "slides_png/slide_04.png"),
    (328.5, 348.0, "slides_png/slide_05.png"),
    (396.5, 415.0, "slides_png/slide_06.png"),
    (435.5, 452.0, "slides_png/slide_07.png"),
    (506.5, 526.0, "slides_png/slide_09.png"),
]

inserciones = [
    (t0, min(t1, dur_util - 0.5), spng)
    for t0, t1, spng in inserciones_raw
    if os.path.exists(spng) and t0 < dur_util - 1.0
]

zoom_expr = "if(lt(mod(t,12),8), 1.0, 1.15)"
afiltro = "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=10:release=100,loudnorm=I=-16:TP=-1.5:LRA=11"

# 1. Verificar si el bloque principal ya existe con exactamente los mismos insumos y configuración
hash_cam = huella_bloque(
    [VIDEO_CAMARA] + [s for _, _, s in inserciones],
    {"inicio": INICIO_CORTE, "inserciones": inserciones, "zoom": zoom_expr, "audio": afiltro}
)

camara_actual = cache.get("camara_file")
if cache.get("camara_hash") == hash_cam and camara_actual and os.path.exists(camara_actual):
    print(f"⚡ Caché hit: Reutilizando bloque principal sin re-renderizar -> {camara_actual}")
else:
    camara_actual = siguiente_version("cortes", "01_camara_con_slides")
    inputs = ["-ss", f"{INICIO_CORTE:.2f}", "-i", VIDEO_CAMARA]
    for _, _, spng in inserciones:
        inputs += ["-loop", "1", "-i", spng]

    filtros = [
        f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
        f"scale=w='1920*{zoom_expr}':h='1080*{zoom_expr}':eval=frame,"
        f"crop=1920:1080:'(iw-1920)/2':'(ih-1080)*0.42',"
        f"fps=30,format=yuv420p[v0]"
    ]
    prev = "v0"
    for idx, (t0, t1, _) in enumerate(inserciones):
        in_id = idx + 1
        out_lbl = f"v{in_id}"
        filtros.append(f"[{in_id}:v]scale=1920:1080[s{in_id}]")
        filtros.append(f"[{prev}][s{in_id}]overlay=0:0:enable='between(t,{t0:.2f},{t1:.2f})'[{out_lbl}]")
        prev = out_lbl

    print(f"🎬 Renderizando nueva versión de bloque principal -> {camara_actual}...")
    subprocess.run([
        "ffmpeg", "-y", *inputs,
        "-filter_complex", ";".join(filtros),
        "-map", f"[{prev}]", "-map", "0:a",
        "-af", afiltro,
        "-t", f"{dur_util:.3f}",
        "-c:v", "h264_videotoolbox", "-b:v", "10M", "-r", "30",
        "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k",
        camara_actual
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    cache["camara_hash"] = hash_cam
    cache["camara_file"] = camara_actual
    json.dump(cache, open(CACHE_FILE, "w"), indent=2)

# 2. Si existe demo_terminal.mp4, cachear también su normalización y versionar el final
if os.path.exists(VIDEO_DEMO):
    hash_demo = huella_bloque([VIDEO_DEMO], {"res": "1920x1080", "fps": 30})
    demo_actual = cache.get("demo_file")
    if cache.get("demo_hash") == hash_demo and demo_actual and os.path.exists(demo_actual):
        print(f"⚡ Caché hit: Reutilizando demo normalizada -> {demo_actual}")
    else:
        demo_actual = siguiente_version("cortes", "02_demo_normalizada")
        print(f"🎬 Normalizando nueva versión de demo -> {demo_actual}...")
        subprocess.run([
            "ffmpeg", "-y", "-i", VIDEO_DEMO,
            "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=#0f172a,fps=30,format=yuv420p",
            "-c:v", "h264_videotoolbox", "-b:v", "10M", "-r", "30",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k",
            demo_actual
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cache["demo_hash"] = hash_demo
        cache["demo_file"] = demo_actual
        json.dump(cache, open(CACHE_FILE, "w"), indent=2)

    final_ver = siguiente_version("renders", "youtube_tutorial")
    with open("lista_yt.txt", "w") as f:
        f.write(f"file '{camara_actual}'\n")
        f.write(f"file '{demo_actual}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "lista_yt.txt",
        "-c", "copy", final_ver
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove("lista_yt.txt")
    shutil.copy2(final_ver, "renders/youtube_tutorial_LATEST.mp4")
    print(f"✓ Nueva versión ensamblada: {final_ver} (copiada también a renders/youtube_tutorial_LATEST.mp4)")
    subprocess.run(["open", final_ver])
else:
    print(f"✓ Bloque principal activo: {camara_actual}. Cuando agregues '{VIDEO_DEMO}', se ensamblará sin re-renderizar este bloque.")
