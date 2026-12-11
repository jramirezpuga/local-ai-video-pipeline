import os, shutil, subprocess

BASE_DIR = os.path.expanduser("~/Documents/Videos_Claudio")
CRUDOS = os.path.join(BASE_DIR, "mazda_vs_gti/clips_crudos")
WORK = os.path.join(BASE_DIR, "mazda_vs_gti/_work_pro")
DIR_MUSICA = os.path.join(BASE_DIR, "Libreria_Audio/musica")
DIR_SFX = os.path.join(BASE_DIR, "Libreria_Audio/sfx")
DIR_OVERLAYS = os.path.join(BASE_DIR, "Libreria_Overlays")

os.makedirs(WORK, exist_ok=True)
for f in os.listdir(WORK):
    os.remove(os.path.join(WORK, f))

def archivo_valido(ruta, min_bytes=200):
    return bool(ruta) and os.path.exists(ruta) and os.path.getsize(ruta) > min_bytes

def duracion_media(ruta):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", ruta
    ]).strip()
    return float(out)

# Elegir música de autos/phonk disponible
musica_autos = ""
for m in ["autos_phonk.mp3", "autos_synthwave.mp3", "autos_action.mp3", "tension_fast.mp3"]:
    if archivo_valido(os.path.join(DIR_MUSICA, m), 2048):
        musica_autos = m
        break
if not musica_autos and os.path.exists(DIR_MUSICA):
    cand = sorted([f for f in os.listdir(DIR_MUSICA) if f.endswith(".mp3") and archivo_valido(os.path.join(DIR_MUSICA, f), 2048)])
    if cand:
        musica_autos = cand[0]

# Escaleta de 18 cortes rápidos: cada micro-frase empalma con su foto exacta
escaleta = [
    # BLOQUE 1: GANCHO (0-5s)
    {
        "img": "generadaiachoosecarcomparativa.jpeg",
        "voz": "El Mazda 3 Signature es mejor compra que un Golf GTI...",
        "efecto": "punch_flash", "sfx": "auto_aceleracion_corta.mp3",
        "overlay": "autos_modo_sport.png", "anim": "pop"
    },
    {
        "img": "generadaporiacomparativa en montañas.jpeg",
        "voz": "y aquí te van los datos, aunque les duela.",
        "efecto": "shake", "sfx": "", "overlay": "", "anim": ""
    },
    # BLOQUE 2: EL RIVAL (GTI) Y SU SOBREPRECIO
    {
        "img": "frentegti.jpeg",
        "voz": "El Golf GTI es un ícono, nadie lo niega,",
        "efecto": "zoom_in", "sfx": "", "overlay": "", "anim": ""
    },
    {
        "img": "Golf Mk8 Gti.jpeg",
        "voz": "pero hoy te lo venden a precio de auto de lujo.",
        "efecto": "shake_flash", "sfx": "alerta_alarma_corta.mp3",
        "overlay": "humor_dato_real.png", "anim": "deslizar"
    },
    # BLOQUE 3: EXTERIOR MAZDA 3 SIGNATURE
    {
        "img": "mazda 3 bp 2021 year.jpeg",
        "voz": "Por mucho menos dinero, el Mazda 3 Signature...",
        "efecto": "punch_flash", "sfx": "vlog_pop_minimal.mp3", "overlay": "", "anim": ""
    },
    {
        "img": "mazdaq3costadotuning.jpeg",
        "voz": "trae un diseño mucho más limpio y elegante.",
        "efecto": "zoom_out", "sfx": "", "overlay": "", "anim": ""
    },
    # BLOQUE 4: CONTRASTE REAL DE INTERIORES (1 A 1)
    {
        "img": "interiormazda3rojo.jpeg",
        "voz": "Mira esta cabina: piel roja, acabados suaves...",
        "efecto": "punch_flash", "sfx": "vlog_pop_minimal.mp3",
        "overlay": "vlog_tip_clave.png", "anim": "pop"
    },
    {
        "img": "interiormazda3.jpeg",
        "voz": "y sonido Bose de doce bocinas de serie.",
        "efecto": "zoom_in", "sfx": "", "overlay": "", "anim": ""
    },
    {
        "img": "interior gti.jpeg",
        "voz": "Mientras que en el GTI pagas más...",
        "efecto": "shake_flash", "sfx": "auto_frenazo.mp3", "overlay": "", "anim": ""
    },
    {
        "img": "interior gti1.jpeg",
        "voz": "por plásticos duros y botones táctiles que desesperan.",
        "efecto": "zoom_in", "sfx": "",
        "overlay": "humor_error_404.png", "anim": "pop"
    },
    # BLOQUE 5: POTENCIA Y TRACCIÓN AWD VS FWD
    {
        "img": "mazda3tuning.jpeg",
        "voz": "En desempeño: motor dos punto cinco Turbo...",
        "efecto": "punch_flash", "sfx": "auto_aceleracion_corta.mp3", "overlay": "", "anim": ""
    },
    {
        "img": "Mazda 3 Volk Racing TE37 Wheels.jpeg",
        "voz": "con trescientas diez libras-pie de torque.",
        "efecto": "shake", "sfx": "", "overlay": "", "anim": ""
    },
    {
        "img": "Gemini_Generated_Image_yyek0tyyek0tyyek.jpeg",
        "voz": "Y la ventaja definitiva: tracción integral AWD.",
        "efecto": "punch_flash", "sfx": "auto_llantas_derrape.mp3",
        "overlay": "autos_alerta_motor.png", "anim": "latido"
    },
    {
        "img": "gtiatardecer.jpeg",
        "voz": "En lluvia o curva cerrada, el GTI patina por ser tracción delantera,",
        "efecto": "zoom_out", "sfx": "", "overlay": "", "anim": ""
    },
    {
        "img": "Gemini_Generated_Image_yyek0tyyek0tyyek (1).jpeg",
        "voz": "mientras el Signature sale disparado pegado al piso.",
        "efecto": "shake_flash", "sfx": "", "overlay": "", "anim": ""
    },
    # BLOQUE 6: ESTILO SLEEPER Y CIERRE
    {
        "img": "backgti.jpeg",
        "voz": "Además, el GTI llama demasiado la atención donde lo pares.",
        "efecto": "zoom_in", "sfx": "", "overlay": "", "anim": ""
    },
    {
        "img": "traseromazda3noche.jpeg",
        "voz": "El Mazda 3 es un sleeper total: discreto, confiable y brutal.",
        "efecto": "punch_flash", "sfx": "vlog_pop_minimal.mp3", "overlay": "", "anim": ""
    },
    {
        "img": "mazda3playa.jpeg",
        "voz": "Menos postureo y más máquina. ¿Tú cuál te compras?",
        "efecto": "zoom_in", "sfx": "auto_aceleracion_corta.mp3",
        "overlay": "vlog_resultado.png", "anim": "pop"
    }
]

COLOR_AUTOS = (
    "eq=contrast=1.14:brightness=0.01:saturation=1.18,"
    "colorbalance=rs=0.02:gs=0.0:bs=0.02:rm=0.01:gm=-0.01:bm=0.02,"
    "unsharp=5:5:0.65:5:5:0.0,vignette=PI/6.5"
)

print("1/4 Renderizando 18 cortes rápidos con efectos agresivos y 1-a-1 sync...")
with open(os.path.join(WORK, "lista.txt"), "w") as lista:
    for idx, esc in enumerate(escaleta):
        num = idx + 1
        img_src = os.path.join(CRUDOS, esc["img"])
        if not os.path.exists(img_src):
            print(f"  ! No encontrada: {esc['img']}, usando portada...")
            img_src = os.path.join(CRUDOS, "generadaiachoosecarcomparativa.jpeg")

        # Normalizar imagen con sips para evitar fallos por .jpeg o espacios
        jpg_clean = os.path.join(WORK, f"src_{num:02d}.jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "95", img_src, "--out", jpg_clean],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Generar voz rápida y contundente (+10% velocidad para ritmo viral)
        voz_mp3 = os.path.join(WORK, f"voz_{num:02d}.mp3")
        subprocess.run([
            "python3", "-m", "edge_tts", "--voice", "es-MX-JorgeNeural",
            "--rate=+10%", "--text", esc["voz"], "--write-media", voz_mp3
        ], check=True, stdout=subprocess.DEVNULL)

        dur_voz = duracion_media(voz_mp3)
        dur = max(1.65, dur_voz + 0.14)
        frames = int(round(dur * 30))

        ef = esc["efecto"]
        flash_str = ",fade=t=in:st=0:d=0.11:c=white" if "flash" in ef else ""

        if "punch" in ef:
            # Zoom agresivo en los primeros 6 frames + avance suave
            z_expr = "if(lt(on,6), 1.0 + 0.022*on, min(zoom+0.0012, 1.22))"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = "ih/2-(ih/zoom/2)"
        elif "shake" in ef:
            # Zoom fijo + vibracion de camara en los primeros 9 frames
            z_expr = "1.14"
            x_expr = "iw/2-(iw/zoom/2) + if(lt(on,9), 26*sin(on*2.3), 0)"
            y_expr = "ih/2-(ih/zoom/2) + if(lt(on,9), 18*cos(on*2.9), 0)"
        elif "zoom_out" in ef:
            z_expr = "if(eq(on,1), 1.18, max(zoom-0.0022, 1.02))"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = "ih/2-(ih/zoom/2)"
        else:
            z_expr = "min(zoom+0.0022, 1.18)"
            x_expr = "iw/2-(iw/zoom/2)"
            y_expr = "ih/2-(ih/zoom/2)"

        vf_base = (
            f"[0:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
            f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s=1080x1920:fps=30,"
            f"{COLOR_AUTOS}{flash_str},format=yuv420p[bg]"
        )

        ov_path = os.path.join(DIR_OVERLAYS, esc["overlay"]) if esc["overlay"] else ""
        tiene_ov = archivo_valido(ov_path, 200)
        sfx_path = os.path.join(DIR_SFX, esc["sfx"]) if esc["sfx"] else ""
        tiene_sfx = archivo_valido(sfx_path, 2048)

        out_clip = os.path.join(WORK, f"c_{num:02d}.mp4")
        cmd = ["ffmpeg", "-y", "-i", jpg_clean]
        id_next = 1
        if tiene_ov:
            flag_ov = ["-ignore_loop", "0"] if ov_path.endswith(".gif") else ["-loop", "1"]
            cmd += flag_ov + ["-t", f"{dur:.3f}", "-i", ov_path]
            id_next += 1
        cmd += ["-i", voz_mp3]
        id_voz = id_next; id_next += 1
        if tiene_sfx:
            cmd += ["-i", sfx_path]
            id_sfx = id_next; id_next += 1

        if tiene_ov:
            t_fin = max(0.5, dur - 0.12)
            if esc["anim"] == "deslizar":
                ov_prep = "[1:v]scale=520:-1[ov]"
                pos = f"x='if(lt(t,0.28), W - (W - (W-w)/2)*(t/0.28), (W-w)/2)':y=300:enable='between(t,0.05,{t_fin:.2f})'"
            elif esc["anim"] == "latido":
                ov_prep = "[1:v]scale=w='trunc(500*(1+0.08*sin(2*PI*3.0*(n/30)))/2)*2':h=-2:eval=frame[ov]"
                pos = f"x=(W-w)/2:y=300:enable='between(t,0.05,{t_fin:.2f})'"
            else:
                ov_prep = "[1:v]scale=w='trunc(if(lt(n,6), 520*(0.25 + 0.90*(n/6)), 520)/2)*2':h=-2:eval=frame[ov]"
                pos = f"x=(W-w)/2:y=300:enable='between(t,0.05,{t_fin:.2f})'"
            vf_total = f"{vf_base};{ov_prep};[bg][ov]overlay={pos}[vout]"
        else:
            vf_total = f"{vf_base};[bg]null[vout]"

        if tiene_sfx:
            af_total = f"[{id_voz}:a]volume=1.08[voz];[{id_sfx}:a]volume=0.38[sfx];[voz][sfx]amix=inputs=2:duration=first:normalize=0[aout]"
        else:
            af_total = f"[{id_voz}:a]volume=1.08[aout]"

        cmd += [
            "-t", f"{dur:.3f}", "-filter_complex", f"{vf_total};{af_total}",
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out_clip
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"  {num:02d}. [{dur:.1f}s | {ef}] {esc['img']} -> {esc['voz']}")
        lista.write(f"file 'c_{num:02d}.mp4'\n")

print("2/4 Uniendo los 18 cortes y mezclando música phonk...")
raw_sin = os.path.join(WORK, "raw_sin.mp4")
raw_con = os.path.join(WORK, "raw_con.mp4")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(WORK, "lista.txt"), "-c", "copy", raw_sin],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

dur_total = duracion_media(raw_sin)
mus_path = os.path.join(DIR_MUSICA, musica_autos) if musica_autos else ""
if archivo_valido(mus_path, 2048):
    fade_st = max(0, dur_total - 2.0)
    mus_path = os.path.join(DIR_MUSICA, "autos_phonk_agresivo.mp3")
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_sin, "-stream_loop", "-1", "-ss", "8.0", "-i", mus_path,
        "-filter_complex", f"[1:a]volume=0.28,afade=t=out:st={fade_st:.2f}:d=2.0[bg];[0:a][bg]amix=inputs=2:duration=first:normalize=0",
        "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k", raw_con
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
else:
    os.replace(raw_sin, raw_con)

print("3/4 Generando subtítulos rápidos palabra por palabra...")
subprocess.run([
    "whisper-ctranslate2", raw_con, "--model", "medium", "--compute_type", "int8",
    "--language", "es", "--output_format", "srt", "--output_dir", WORK,
    "--max_line_width", "18", "--max_line_count", "1", "--word_timestamps", "True"
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

srt_file = os.path.join(WORK, "raw_con.srt")
salida = os.path.join(BASE_DIR, "mazda_vs_gti/tiktok_mazda_vs_gti_pro.mp4")
print(f"4/4 Exportando video final con barra de progreso en {salida}...")
filtro_final = (
    f"color=c=red@0.95:s=1080x12:d={dur_total:.3f}[bar];"
    f"[0:v][bar]overlay=x='-W + W*(t/{dur_total:.3f})':y=0,"
    f"subtitles=filename='{srt_file}':force_style='Fontsize=24\\,PrimaryColour=&H0000FFFF\\,OutlineColour=&H00000000\\,BorderStyle=1\\,Outline=2.5\\,Alignment=2\\,MarginV=185'"
)
subprocess.run([
    "ffmpeg", "-y", "-i", raw_con,
    "-filter_complex", filtro_final,
    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-c:a", "copy", salida
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

shutil.rmtree(WORK, ignore_errors=True)
print(f"\n✓ ¡Listo! Abriendo {salida} ({dur_total:.1f}s)...")
subprocess.run(["open", salida])
