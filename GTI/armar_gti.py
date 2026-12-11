import os, json, subprocess

BASE_DIR = os.path.expanduser("~/Documents/Videos_Claudio/GTI")
os.chdir(BASE_DIR)

BASE_AUDIO = os.path.expanduser("~/Documents/Videos_Claudio/Libreria_Audio")
DIR_MUSICA = os.path.join(BASE_AUDIO, "musica")
DIR_SFX = os.path.join(BASE_AUDIO, "sfx")

def audio_valido(ruta):
    return bool(ruta) and os.path.exists(ruta) and os.path.getsize(ruta) > 2048

guion = [
    ("1", "¿Por qué todo entusiasta sueña con una Golf GTI… si parece un simple hatchback de diario?", "¿EL AUTO DEFINITIVO O TRAMPA?", False),
    ("2", "El secreto está en el motor EA888 2.0 Turbo. De fábrica trae cigüeñal y bielas forjadas de acero. Por eso, con solo Stage 1 o 2, pasa de 230 a más de 380 o 400 caballos sin abrir el motor.", "MAX POWER: 410 HP", False),
    ("3", "De agencia viene limitada a 250 por hora, pero liberada supera los 280 kilómetros por hora. Todo en un auto que puedes usar para ir al súper o viajar cómodo.", "TOP SPEED: 285 KM/H", False),
    ("4", "Su relación costo-beneficio es absurda. Por lo que cuesta, humillas a deportivos que valen el doble. Es práctica, rápida y el catálogo de modificaciones es infinito.", "PROS: COSTO-BENEFICIO", False),
    ("5", "Pero cuidado con los contras: la famosa caja DSG. Es rapidísima, sí, pero delicada. Si el dueño anterior no le cambió el aceite y filtro cada 60 mil kilómetros... la mecatrónica te va a costar un riñón.", "CONTRAS: CAJA DSG", True),
    ("6", "Súmale la típica fuga en la bomba de agua de plástico y que al ser tracción delantera, con 400 caballos vas a patinar llanta todo el día.", "BOMBA DE AGUA / FWD", False),
    ("7", "Conclusión: bien cuidada, es el daily perfecto. ¿Tú te la comprarías o prefieres caja manual? Déjamelo en los comentarios.", "¿COMPRARÍAS UNA?", False)
]

lista_musica = sorted([f for f in os.listdir(DIR_MUSICA) if audio_valido(os.path.join(DIR_MUSICA, f))]) if os.path.exists(DIR_MUSICA) else []
lista_sfx = sorted([f for f in os.listdir(DIR_SFX) if audio_valido(os.path.join(DIR_SFX, f))]) if os.path.exists(DIR_SFX) else []

seleccion_audio = {"musica": "", "sfx": {}}
if lista_musica or lista_sfx:
    print("1/5 Pidiendo a qwen3:8b que elija música y SFX desde Libreria_Audio...")
    prompt_audio = f"""Eres un diseñador sonoro experto en TikTok viral de autos.
Catálogo disponible:
MÚSICA: {lista_musica}
EFECTOS (SFX): {lista_sfx}

Elige 1 pista de MÚSICA y 1 SFX por escena para este video del Volkswagen Golf GTI:
1: Gancho inicial (motor/arranque)
2: Motor EA888 Turbo (turbo/impacto)
3: Top Speed 285 km/h (cambio de marcha)
4: Pros costo-beneficio (caja registradora/dinero)
5: Contras falla caja DSG (alerta/glitch error)
6: Bomba de agua y llantas patinando (chillido llantas)
7: Cierre y pregunta final (escape DSG/impacto)

Responde SOLO con un JSON válido:
{{"musica": "archivo.mp3", "sfx": {{"1": "sfx.mp3", "2": "sfx.mp3", "3": "sfx.mp3", "4": "sfx.mp3", "5": "sfx.mp3", "6": "sfx.mp3", "7": "sfx.mp3"}}}}"""
    res = subprocess.check_output(["ollama", "run", "qwen3:8b", "--hidethinking", prompt_audio], text=True)
    try:
        seleccion_audio = json.loads(res[res.find("{"):res.rfind("}")+1])
    except Exception:
        seleccion_audio = {"musica": lista_musica[0] if lista_musica else "", "sfx": {}}

print("=== DISEÑO SONORO ELEGIDO ===")
print("Música:", seleccion_audio.get("musica", "Ninguna"))
print("SFX:", seleccion_audio.get("sfx", {}))

datos = json.load(open("mapa_escenas.json", encoding="utf-8"))
archivos = datos["archivos"]
mapa = datos["mapa"]

os.makedirs("temp_gti", exist_ok=True)
print("2/5 Generando voces, mezclando efectos y animando escenas...")

with open("lista_gti.txt", "w", encoding="utf-8") as lista:
    for num, voz, titulo, rojo in guion:
        audio_voz = f"temp_gti/voz_{num}.mp3"
        audio_escena = f"temp_gti/audio_mix_{num}.m4a"
        txt_file = f"temp_gti/titulo_{num}.txt"
        with open(txt_file, "w", encoding="utf-8") as tf:
            tf.write(titulo)

        subprocess.run([
            "python3", "-m", "edge_tts", "--voice", "es-MX-JorgeNeural",
            "--rate=+5%", "--text", voz, "--write-media", audio_voz
        ], check=True, stdout=subprocess.DEVNULL)

        dur_total = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", audio_voz
        ]).strip()) + 0.30

        sfx_nombre = seleccion_audio.get("sfx", {}).get(num, "")
        sfx_path = os.path.join(DIR_SFX, sfx_nombre) if sfx_nombre else ""
        mezclado_ok = False

        if audio_valido(sfx_path):
            res_sfx = subprocess.run([
                "ffmpeg", "-y", "-i", audio_voz, "-i", sfx_path,
                "-filter_complex", "[1:a]volume=0.45[sfx];[0:a][sfx]amix=inputs=2:duration=first:normalize=0",
                "-c:a", "aac", "-b:a", "128k", audio_escena
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if res_sfx.returncode == 0 and audio_valido(audio_escena):
                print(f"  Escena {num} ({dur_total:.1f}s) -> SFX: {sfx_nombre}")
                mezclado_ok = True

        if not mezclado_ok:
            freq = "95" if rojo else "65"
            print(f"  Escena {num} ({dur_total:.1f}s) -> Impacto grave sintetizado")
            subprocess.run([
                "ffmpeg", "-y", "-i", audio_voz,
                "-f", "lavfi", "-t", "0.6", "-i", f"sine=frequency={freq}:sample_rate=44100",
                "-filter_complex", "[1:a]afade=t=out:st=0.05:d=0.55,volume=0.30[imp];[0:a][imp]amix=inputs=2:duration=first:normalize=0",
                "-c:a", "aac", "-b:a", "128k", audio_escena
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        indices = [i for i in mapa.get(num, [0]) if i < len(archivos)] or [0]
        dur_toma = dur_total / len(indices)

        for idx_sub, img_idx in enumerate(indices):
            src = os.path.join("imagenesGTI", archivos[img_idx])
            clip_video = f"temp_gti/escena_{num}_{idx_sub}_v.mp4"
            frames = max(1, int(dur_toma * 30))

            tinte = ",colorbalance=rs=0.40:gs=-0.25:bs=-0.25" if rojo else ""
            shake_x = "iw/2-(iw/zoom/2)+sin(on*1.8)*12" if rojo else "iw/2-(iw/zoom/2)"
            zoom_expr = "min(zoom+0.0018,1.28)" if idx_sub % 2 == 0 else "max(1.28-0.0018*on,1.0)"
            texto_vf = f",drawtext=textfile='{txt_file}':fontcolor=white:fontsize=52:box=1:boxcolor=black@0.75:boxborderw=16:x=(w-text_w)/2:y=190"

            vf = (
                f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
                f"zoompan=z='{zoom_expr}':d={frames}:x='{shake_x}':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,"
                f"vignette=PI/5{tinte}{texto_vf}"
            )
            subprocess.run([
                "ffmpeg", "-y", "-loop", "1", "-i", src, "-t", f"{dur_toma:.3f}",
                "-vf", vf, "-c:v", "h264_videotoolbox", "-b:v", "8M", "-pix_fmt", "yuv420p", clip_video
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        sublista = f"temp_gti/sub_{num}.txt"
        with open(sublista, "w", encoding="utf-8") as sl:
            for idx_sub in range(len(indices)):
                sl.write(f"file 'escena_{num}_{idx_sub}_v.mp4'\n")

        escena_completa = f"temp_gti/escena_{num}_final.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", sublista,
            "-i", audio_escena, "-c:v", "copy", "-c:a", "copy", "-shortest", escena_completa
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        lista.write(f"file 'temp_gti/escena_{num}_final.mp4'\n")

print("3/5 Uniendo escenas y mezclando música de fondo...")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "lista_gti.txt", "-c", "copy", "gti_sin_musica.mp4"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

musica_nombre = seleccion_audio.get("musica", "")
musica_path = os.path.join(DIR_MUSICA, musica_nombre) if musica_nombre else ""
if not audio_valido(musica_path) and lista_musica:
    musica_path = os.path.join(DIR_MUSICA, lista_musica[0])

musica_ok = False
if audio_valido(musica_path):
    dur_vid = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", "gti_sin_musica.mp4"
    ]).strip())
    fade_inicio = max(0, dur_vid - 2.5)
    res_bg = subprocess.run([
        "ffmpeg", "-y", "-i", "gti_sin_musica.mp4", "-stream_loop", "-1", "-i", musica_path,
        "-filter_complex", f"[1:a]volume=0.14,afade=t=out:st={fade_inicio:.2f}:d=2.5[bg];[0:a][bg]amix=inputs=2:duration=first:normalize=0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "gti_raw.mp4"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if res_bg.returncode == 0 and audio_valido("gti_raw.mp4"):
        musica_ok = True

if not musica_ok:
    os.replace("gti_sin_musica.mp4", "gti_raw.mp4")

print("4/5 Generando subtítulos dinámicos con Whisper (medium)...")
subprocess.run([
    "whisper-ctranslate2", "gti_raw.mp4", "--model", "medium", "--compute_type", "int8",
    "--language", "es", "--output_format", "srt", "--max_line_width", "22", "--max_line_count", "1", "--word_timestamps", "True"
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print("5/5 Quemando subtítulos y exportando tiktok_golf_gti.mp4...")
subprocess.run([
    "ffmpeg", "-y", "-i", "gti_raw.mp4",
    "-vf", "subtitles=filename=gti_raw.srt:force_style='Fontsize=24\,PrimaryColour=&H0000FFFF\,OutlineColour=&H00000000\,BorderStyle=1\,Outline=3\,Alignment=2\,MarginV=170'",
    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-c:a", "copy", "tiktok_golf_gti.mp4"
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for tmp in ["lista_gti.txt", "gti_sin_musica.mp4", "gti_raw.mp4", "gti_raw.srt"]:
    if os.path.exists(tmp): os.remove(tmp)

print("¡Listo! Abriendo tiktok_golf_gti.mp4...")
subprocess.run(["open", "tiktok_golf_gti.mp4"])
