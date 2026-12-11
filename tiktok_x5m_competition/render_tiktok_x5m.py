import os, glob, json, random, shutil, subprocess, urllib.request
from PIL import Image, ImageDraw, ImageFont

os.makedirs("renders/temp", exist_ok=True)
os.makedirs("memes_crudos", exist_ok=True)

def buscar_binario(nombre):
    local_venv = os.path.abspath(f".venv/bin/{nombre}")
    return local_venv if os.path.isfile(local_venv) else shutil.which(nombre)

def duracion(ruta):
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", ruta
    ]).strip())

def fmt_t(sec):
    h, r = divmod(sec, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s-int(s))*1000):03d}"

todos_memes = sorted([
    f for f in glob.glob("memes_crudos/*.*")
    if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".mp4", ".gif"))
    and os.path.getsize(f) >= 5000
])

def curar_5_memes_con_ollama(lista_archivos):
    claves = ["lambo", "stock", "mods", "familia", "gasolina"]
    if not lista_archivos:
        return {k: None for k in claves}
    nombres = [os.path.basename(f) for f in lista_archivos]
    mapa_nombre = {os.path.basename(f): f for f in lista_archivos}
    prompt = (
        "Tienes esta lista de archivos de memes:\n" + json.dumps(nombres, ensure_ascii=False) + "\n\n"
        "Elige 5 archivos DISTINTOS (usando exactamente su nombre de archivo) para un video dramático sobre una BMW X5 M Competition que humilla a un Lamborghini:\n"
        "1) \"lambo\": reacción de shock/incredulidad al ver que una SUV familiar le gana a un Lamborghini.\n"
        "2) \"stock\": reacción de poder/respeto ante 625 HP y 0-100 en 3.8 segundos de fábrica.\n"
        "3) \"mods\": reacción de locura extrema cuando con Stage 1 sube a ~720 HP y 3.3s al 100.\n"
        "4) \"familia\": reacción de jefe/superioridad al humillar superautos llevando maletas y familia.\n"
        "5) \"gasolina\": reacción de dolor de cartera/susto cuando advierte que pesa más de 2 toneladas y traga gasolina.\n\n"
        "Responde ÚNICAMENTE con un JSON válido con las 5 llaves: \"lambo\", \"stock\", \"mods\", \"familia\", \"gasolina\"."
    )
    try:
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=json.dumps({
                "model": "qwen3:8b",
                "think": False,
                "format": "json",
                "prompt": prompt,
                "stream": False
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            elegidos = json.loads(json.loads(resp.read().decode("utf-8")).get("response", "{}"))
            res, usados = {}, set()
            for clave in claves:
                cand = elegidos.get(clave)
                if cand in mapa_nombre and mapa_nombre[cand] not in usados:
                    res[clave] = mapa_nombre[cand]
                    usados.add(mapa_nombre[cand])
                else:
                    restantes = [f for f in lista_archivos if f not in usados] or lista_archivos
                    pick = random.choice(restantes)
                    res[clave] = pick
                    usados.add(pick)
            return res
    except Exception as e:
        print(f"   ⚠️ Fallback selección local ({e})")
        pool = lista_archivos * 2
        muestra = random.sample(pool, 5)
        return dict(zip(claves, muestra))

print(f"🤖 [1/4] Ollama (qwen3:8b) curando 5 memes dramáticos entre {len(todos_memes)} archivos...")
sel = curar_5_memes_con_ollama(todos_memes)
for k, v in sel.items():
    print(f"   ✓ Meme [{k}]: {v}")

def preparar_meme_overlay(ruta_meme, salida_mov):
    if not ruta_meme or not os.path.exists(ruta_meme):
        return None
    ext = os.path.splitext(ruta_meme)[1].lower()
    if ext in (".jpg", ".jpeg", ".png", ".webp"):
        im = Image.open(ruta_meme).convert("RGBA")
        im.thumbnail((640, 440), Image.Resampling.LANCZOS)
        marco = Image.new("RGBA", (im.width + 18, im.height + 18), (220, 38, 38, 240))
        marco.paste(im, (9, 9), im)
        png_out = salida_mov.replace(".mp4", ".png")
        marco.save(png_out)
        return ("img", png_out)
    else:
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-stats",
            "-stream_loop", "-1", "-i", ruta_meme, "-t", "3.2",
            "-vf", "scale=640:-2,pad=iw+18:ih+18:9:9:red,fps=30,format=yuv420p",
            "-c:v", "h264_videotoolbox", "-b:v", "4M", "-an", salida_mov
        ], check=True)
        return ("vid", salida_mov)

ov = {k: preparar_meme_overlay(v, f"renders/temp/ov_{k}.mp4") for k, v in sel.items()}

def crear_banner_dramatico(texto_hook, salida_png):
    W, H = 980, 155
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([20, 8, W - 20, H - 8], radius=16, fill=(8, 10, 15, 238), outline=(220, 38, 38, 255), width=4)
    try:
        fnt = ImageFont.truetype("/System/Library/Fonts/Supplemental/Impact.ttf", 40)
    except Exception:
        fnt = ImageFont.load_default()
    lineas = texto_hook.upper().split("\n")
    y = 24 if len(lineas) > 1 else 52
    for l in lineas:
        bbox = draw.textbbox((0, 0), l, font=fnt)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, y), l, fill=(248, 250, 252, 255), font=fnt)
        y += 48
    img.save(salida_png)
    return salida_png

def listar_media(carpeta):
    imgs = sorted([f for f in glob.glob(f"{carpeta}/*.*") if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))])
    vids = sorted([f for f in glob.glob(f"{carpeta}/*.*") if f.lower().endswith((".mp4", ".mov", ".m4v"))])
    return imgs, vids

port_imgs, port_vids = listar_media("portadas")
x5_imgs, x5_vids     = listar_media("fotos_x5m")
mods_imgs, mods_vids = listar_media("fotos_mods")

todos_vids = port_vids + x5_vids + mods_vids
todas_imgs = port_imgs + x5_imgs + mods_imgs

if not todos_vids and not todas_imgs:
    raise SystemExit("⚠️ Coloca el video del arrancón vs Lambo y las fotos de la X5 M en fotos_x5m/ o portadas/.")

clip_lambo = todos_vids[0] if todos_vids else None
print(f"🎬 Clip principal detectado (sin audio original): {clip_lambo}")
print(f"🖼️ Imágenes de la X5 M detectadas: {len(todas_imgs)}")

tracks_techno = sorted([
    f for f in glob.glob("musica/*.*")
    if any(k in os.path.basename(f).lower() for k in ["techno", "schranz", "hard", "rave"])
    and f.lower().endswith((".mp3", ".wav", ".m4a"))
])
musica_bg = tracks_techno[0] if tracks_techno else ("musica/autos_phonk_agresivo.mp3" if os.path.exists("musica/autos_phonk_agresivo.mp3") else None)

def slice_imgs(lista, ini, fin):
    if not lista:
        return []
    sub = lista[ini:fin]
    return sub if sub else [lista[ini % len(lista)]]

escenas = [
    {
        "nombre": "01_hook_lambo",
        "hook": "¿SABÍAS QUE ESTA SUV LE GANA A UN LAMBO?",
        "voz": "¿Sabías que una camioneta familiar como la BMW X5 M Competition... puede dejar atrás a un Lamborghini... con solo un par de cambios?",
        "imagenes": [] if clip_lambo else slice_imgs(todas_imgs, 0, 1),
        "clips": [clip_lambo] if clip_lambo else [],
        "zoom": False,
        "flash": False,
        "sfx": "musica/auto_arranque_motor.mp3",
        "meme": ov["lambo"]
    },
    {
        "nombre": "02_v8_stock",
        "hook": "625 HP • 750 NM\n0–100 KM/H EN 3.8S",
        "voz": "De fábrica trae un V8 biturbo de 625 caballos y 750 Nm de torque. Con su tracción integral M xDrive, hace el 0 a 100 en 3.8 segundos... clavándote al asiento como superauto.",
        "imagenes": slice_imgs(todas_imgs, 0, 2),
        "clips": [],
        "zoom": True,
        "flash": True,
        "sfx": "musica/auto_turbo_valvula.mp3",
        "meme": ov["stock"]
    },
    {
        "nombre": "03_stage1_mods",
        "hook": "CON UN PAR DE MODS:\n~720+ HP • ~3.3S AL 100",
        "voz": "Lo más loco es su margen: con una simple reprogramación Stage 1 o un módulo de potencia, más buena admisión y escape... trepa cerca de los 720 caballos y baja a unos 3.3 segundos.",
        "imagenes": mods_imgs if mods_imgs else slice_imgs(todas_imgs, 2, 4),
        "clips": [],
        "zoom": True,
        "flash": True,
        "sfx": "musica/auto_escape_explosiones.mp3",
        "meme": ov["mods"]
    },
    {
        "nombre": "04_espacio_suv",
        "hook": "POTENCIA DE SUPERAUTO\nCON ESPACIO DE SUV",
        "voz": "Ahí es donde empieza a humillar superautos en línea recta... pero llevando maletas, pasajeros y postura alta en carretera.",
        "imagenes": slice_imgs(todas_imgs, 3, 5),
        "clips": [],
        "zoom": True,
        "flash": True,
        "sfx": "musica/auto_cambio_marcha.mp3",
        "meme": ov["familia"]
    },
    {
        "nombre": "05_cierre_pregunta",
        "hook": "¿SUV TUNEADA O SUPERAUTO DE FÁBRICA?",
        "voz": "Eso sí: pesa más de dos toneladas y gasta bastante gasolina. Tú qué prefieres... ¿una X5 M modificada... o un superauto de fábrica?",
        "imagenes": slice_imgs(todas_imgs, -2, len(todas_imgs)),
        "clips": [],
        "zoom": True,
        "flash": True,
        "sfx": "musica/dinero_caja_registradora.mp3",
        "meme": ov["gasolina"]
    }
]

edge_bin = buscar_binario("edge-tts")
audios_escena, sfx_eventos, meme_eventos, hook_eventos, srt_entries = [], [], [], [], []
t_acumulado = 0.0

print("🎙️ [2/4] Generando voz DRAMÁTICA (grave y pausada) con Jorge...")
for idx, esc in enumerate(escenas):
    mp3_esc = f"renders/temp/voz_{idx:02d}.mp3"
    subprocess.run([
        edge_bin, "--voice", "es-MX-JorgeNeural",
        "--pitch=-14Hz", "--rate=-6%",
        "--text", esc["voz"], "--write-media", mp3_esc
    ], check=True)
    d_voz = duracion(mp3_esc)
    esc["duracion_real"] = d_voz + 0.45
    audios_escena.append((mp3_esc, esc["duracion_real"]))

    banner_png = crear_banner_dramatico(esc["hook"], f"renders/temp/hook_{idx:02d}.png")
    hook_eventos.append((banner_png, t_acumulado + 0.05, t_acumulado + esc["duracion_real"] - 0.10))

    if esc["sfx"] and os.path.exists(esc["sfx"]):
        offset_sfx = t_acumulado + (d_voz * 0.48 if esc["meme"] else 0.05)
        sfx_eventos.append((esc["sfx"], offset_sfx))

    if esc["meme"]:
        tipo_m, path_m = esc["meme"]
        meme_eventos.append((tipo_m, path_m, t_acumulado + d_voz * 0.45, t_acumulado + esc["duracion_real"] - 0.15))

    palabras = esc["voz"].split()
    bloques = [" ".join(palabras[i:i+4]) for i in range(0, len(palabras), 4)]
    paso = d_voz / max(len(bloques), 1)
    t_local = t_acumulado
    for bl in bloques:
        srt_entries.append((t_local, t_local + paso, bl))
        t_local += paso
    t_acumulado += esc["duracion_real"]

srt_file = "renders/temp/voz_x5m_drama.srt"
with open(srt_file, "w", encoding="utf-8") as f:
    for i, (t0, t1, txt) in enumerate(srt_entries, 1):
        f.write(f"{i}\n{fmt_t(t0)} --> {fmt_t(t1)}\n{txt}\n\n")

voz_full = "renders/temp/voz_full.mp3"
inputs_a, filtros_a = [], []
for i, (mp3_p, d_tot) in enumerate(audios_escena):
    inputs_a += ["-i", mp3_p]
    filtros_a.append(f"[{i}:a]apad=whole_dur={d_tot:.3f}[a{i}]")
filtros_a.append("".join([f"[a{i}]" for i in range(len(audios_escena))]) + f"concat=n={len(audios_escena)}:v=0:a=1[afull]")
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs_a, "-filter_complex", ";".join(filtros_a), "-map", "[afull]", "-c:a", "libmp3lame", "-q:a", "2", voz_full], check=True)

print("🎬 [3/4] Renderizando segmentos visuales (con audio original silenciado)...")
cine_grade = "eq=contrast=1.14:brightness=-0.03:saturation=0.92,vignette=PI/4.5,format=yuv420p"

def foto_a_clip(ruta_img, dur, salida, zoom=True, flash=False):
    frames = max(int(dur * 30), 1)
    if zoom:
        vf = f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='min(zoom+0.0022,1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30,{cine_grade}"
    else:
        vf = f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,{cine_grade}"
    if flash:
        vf += ",fade=t=in:st=0:d=0.16:color=white"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-stats", "-loop", "1", "-t", f"{dur:.3f}", "-i", ruta_img, "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=44100:cl=stereo", "-vf", vf, "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k", "-shortest", salida], check=True)

segmentos, seg_idx = [], 0
for esc in escenas:
    dur_restante = esc["duracion_real"]
    primer = True
    for c in esc["clips"]:
        d_clip = min(duracion(c), dur_restante)
        seg = f"renders/temp/x5d_{seg_idx:02d}.mp4"
        vf_c = f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,{cine_grade}" + (",fade=t=in:st=0:d=0.16:color=white" if esc["flash"] and primer else "")
        # Silenciar pista original del clip usando anullsrc
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-stats",
            "-i", c, "-f", "lavfi", "-t", f"{d_clip:.3f}", "-i", "anullsrc=r=44100:cl=stereo",
            "-t", f"{d_clip:.3f}", "-map", "0:v:0", "-map", "1:a:0",
            "-vf", vf_c, "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k", seg
        ], check=True)
        segmentos.append(seg); seg_idx += 1; dur_restante = max(0.0, dur_restante - d_clip); primer = False
    if esc["imagenes"] and dur_restante > 0.2:
        d_img = dur_restante / len(esc["imagenes"])
        for img in esc["imagenes"]:
            seg = f"renders/temp/x5d_{seg_idx:02d}.mp4"
            foto_a_clip(img, d_img, seg, zoom=esc["zoom"], flash=(esc["flash"] and primer))
            segmentos.append(seg); seg_idx += 1; primer = False

with open("renders/temp/concat_x5d.txt", "w") as f:
    for s in segmentos:
        f.write(f"file '{os.path.basename(s)}'\n")

video_base = "renders/temp/video_x5d_sin_sub.mp4"
subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "renders/temp/concat_x5d.txt", "-c:v", "copy", "-af", "aresample=async=1", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k", video_base], check=True)

print("🎚️ [4/4] Mezclando voz dramática nítida + 5 Memes + Hard Techno...")
salida_final = "renders/bmw_x5m_dramatico_v02.mp4"
estilo_sub = "FontName=Arial Bold,FontSize=10,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=165"

cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-stats", "-i", video_base, "-i", voz_full]
fc_parts = ["[0:a]volume=0.0[escape]", "[1:a]volume=1.55[voz]"]
mix_inputs = ["[escape]", "[voz]"]
in_idx = 2

if musica_bg:
    cmd += ["-stream_loop", "-1", "-i", musica_bg]
    fc_parts.append(f"[{in_idx}:a]volume=0.10[bg]")
    mix_inputs.append("[bg]"); in_idx += 1

for k, (sfx_path, delay_s) in enumerate(sfx_eventos):
    cmd += ["-i", sfx_path]
    ms = int(delay_s * 1000)
    fc_parts.append(f"[{in_idx}:a]adelay={ms}|{ms},volume=0.38[sfx{k}]")
    mix_inputs.append(f"[sfx{k}]"); in_idx += 1

v_curr = "[0:v]"
for h_idx, (h_path, t_ini, t_fin) in enumerate(hook_eventos):
    cmd += ["-i", h_path]
    v_next = f"[vh{h_idx}]"
    fc_parts.append(f"{v_curr}[{in_idx}:v]overlay=(W-w)/2:115:enable='between(t,{t_ini:.2f},{t_fin:.2f})'{v_next}")
    v_curr = v_next; in_idx += 1

for m_idx, (tipo_m, m_path, t_ini, t_fin) in enumerate(meme_eventos):
    cmd += (["-itsoffset", f"{t_ini:.2f}", "-i", m_path] if tipo_m == "vid" else ["-i", m_path])
    v_next = f"[vm{m_idx}]"
    fc_parts.append(f"{v_curr}[{in_idx}:v]overlay=(W-w)/2:305:enable='between(t,{t_ini:.2f},{t_fin:.2f})'{v_next}")
    v_curr = v_next; in_idx += 1

fc_parts.append(f"{v_curr}subtitles={srt_file}:force_style='{estilo_sub}'[vout]")
fc_parts.append("".join(mix_inputs) + f"amix=inputs={len(mix_inputs)}:duration=longest:dropout_transition=2:normalize=0[aout]")

cmd += ["-filter_complex", ";".join(fc_parts), "-map", "[vout]", "-map", "[aout]", "-shortest", "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30", "-c:a", "aac", "-b:a", "192k", salida_final]
subprocess.run(cmd, check=True)

print(f"\n🔥 TikTok BMW X5 M Dramático v02 listo: {salida_final}")
subprocess.run(["open", salida_final])
