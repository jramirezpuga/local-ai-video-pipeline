import os, glob, json, subprocess

BASE_DIR = os.path.expanduser("~/Documents/Videos_Claudio")
DIR_MUSICA = os.path.join(BASE_DIR, "Libreria_Audio/musica")
DIR_SFX = os.path.join(BASE_DIR, "Libreria_Audio/sfx")
DIR_OVERLAYS = os.path.join(BASE_DIR, "Libreria_Overlays")

def archivo_valido(ruta, min_bytes=200):
    return bool(ruta) and os.path.exists(ruta) and os.path.getsize(ruta) > min_bytes

def duracion_media(ruta):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", ruta
    ]).strip()
    return float(out)

musica_autos = ""
for m in ["autos_phonk.mp3", "autos_synthwave.mp3", "autos_action.mp3", "tension_fast.mp3"]:
    if archivo_valido(os.path.join(DIR_MUSICA, m), 2048):
        musica_autos = m
        break
if not musica_autos and os.path.exists(DIR_MUSICA):
    cand = [f for f in os.listdir(DIR_MUSICA) if f.endswith(".mp3")]
    if cand: musica_autos = cand[0]

# El plan de corte y narración con humor y datos reales
guion = [
    {
        "clip": "escena_01_forza_portada.mp4",
        "voz": "Por qué el Mazda 3 Signature es MEJOR compra que un Golf GTI... aunque te duela.",
        "sfx": "auto_aceleracion_corta.mp3",
        "overlay": "autos_modo_sport.png", "anim": "pop"
    },
    {
        "clip": "escena_02_golf_gti_frontal.mp4",
        "voz": "El GTI es una leyenda, sí... pero hoy en día es ridículamente caro.",
        "sfx": "alerta_alarma_corta.mp3",
        "overlay": "humor_dato_real.png", "anim": "deslizar"
    },
    {
        "clip": "escena_03_mazda3_signature_perfil.mp4",
        "voz": "Por casi doscientos mil pesos menos, el Signature te da algo que el GTI ya no.",
        "sfx": "vlog_pop_minimal.mp3",
        "overlay": "", "anim": ""
    },
    {
        "clip": "escena_04_mazda3_interior_bose.mp4",
        "voz": "Empezando por el interior: piel, audio Bose de doce bocinas y materiales premium de verdad.",
        "sfx": "vlog_pop_minimal.mp3",
        "overlay": "vlog_tip_clave.png", "anim": "pop"
    },
    {
        "clip": "escena_05_gti_interior_pantalla.mp4",
        "voz": "Mientras que el Golf te atasca de plásticos duros y botones táctiles que dan coraje.",
        "sfx": "auto_frenazo.mp3",
        "overlay": "humor_error_404.png", "anim": "pop"
    },
    {
        "clip": "escena_06_mazda3_motor_turbo.mp4",
        "voz": "Bajo el cofre: 2.5 Turbo con trescientas diez libras-pie de torque.",
        "sfx": "auto_aceleracion_corta.mp3",
        "overlay": "", "anim": ""
    },
    {
        "clip": "escena_07_mazda3_lluvia_traccion.mp4",
        "voz": "Y la joya de la corona: tracción integral AWD.",
        "sfx": "vlog_pop_minimal.mp3",
        "overlay": "tech_automatizado.png", "anim": "pop"
    },
    {
        "clip": "escena_09_forza_curva_awd.mp4",
        "voz": "En lluvia o curvas, el AWD te pega al suelo mientras el GTI patina como FWD.",
        "sfx": "auto_llantas_derrape.mp3",
        "overlay": "autos_alerta_motor.png", "anim": "latido"
    },
    {
        "clip": "escena_08_mazda3_precio_logica.jpg.mp4",
        "clip_alt": "escena_08_mazda3_precio_logica.mp4",
        "voz": "Mantenimientos baratos y un perfil sleeper que no grita: párenme a revisar.",
        "sfx": "vlog_pop_minimal.mp3",
        "overlay": "", "anim": ""
    },
    {
        "clip": "escena_10_mazda3_trasera_sleeper.mp4",
        "voz": "A menos que quieras pagar de más por pura nostalgia... el Signature gana. ¿Tú con cuál te quedas?",
        "sfx": "auto_aceleracion_corta.mp3",
        "overlay": "vlog_resultado.png", "anim": "pop"
    }
]

os.makedirs("mazda_vs_gti/cortes_final", exist_ok=True)
for f in os.listdir("mazda_vs_gti/cortes_final"):
    os.remove(os.path.join("mazda_vs_gti/cortes_final", f))

print("1/4 Generando locución y renderizando escenas...")
with open("mazda_vs_gti/lista_cortes.txt", "w") as lista:
    for idx, esc in enumerate(guion):
        num = idx + 1
        clip_name = esc["clip"]
        src = os.path.join("mazda_vs_gti/clips_limpios", clip_name)
        if not os.path.exists(src) and "clip_alt" in esc:
            src = os.path.join("mazda_vs_gti/clips_limpios", esc["clip_alt"])

        if not os.path.exists(src):
            cands = sorted(glob.glob(f"mazda_vs_gti/clips_limpios/*{clip_name.split('_')[1]}*.mp4"))
            src = cands[0] if cands else ""

        if not src or not os.path.exists(src):
            # Fallback a escena_01 si falta alguna foto de Pinterest
            src = glob.glob("mazda_vs_gti/clips_limpios/*.mp4")[0]

        voz_mp3 = f"mazda_vs_gti/cortes_final/voz_{num:02d}.mp3"
        subprocess.run([
            "python3", "-m", "edge_tts", "--voice", "es-MX-JorgeNeural",
            "--rate=+6%", "--text", esc["voz"], "--write-media", voz_mp3
        ], check=True, stdout=subprocess.DEVNULL)

        dur_voz = duracion_media(voz_mp3)
        dur_objetivo = max(3.2, dur_voz + 0.35)

        out_escena = f"mazda_vs_gti/cortes_final/e_{num:02d}.mp4"
        sfx_path = os.path.join(DIR_SFX, esc["sfx"]) if esc["sfx"] else ""
        tiene_sfx = archivo_valido(sfx_path, 2048)

        ov_path = os.path.join(DIR_OVERLAYS, esc["overlay"]) if esc["overlay"] else ""
        tiene_ov = archivo_valido(ov_path, 200)

        cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-ss", "0.0", "-i", src]
        id_next = 1
        if tiene_ov:
            flag_ov = ["-ignore_loop", "0"] if ov_path.endswith(".gif") else ["-loop", "1"]
            cmd += flag_ov + ["-t", f"{dur_objetivo:.3f}", "-i", ov_path]
            id_next += 1
        cmd += ["-i", voz_mp3]
        id_voz = id_next; id_next += 1
        if tiene_sfx:
            cmd += ["-i", sfx_path]
            id_sfx = id_next; id_next += 1

        t_fin = max(0.8, dur_objetivo - 0.20)
        if tiene_ov:
            if esc["anim"] == "deslizar":
                ov_prep = "[1:v]scale=540:-1[ov]"
                pos = f"x='if(lt(t,0.35), W - (W - (W-w)/2)*(t/0.35), (W-w)/2)':y=320:enable='between(t,0.10,{t_fin:.2f})'"
            elif esc["anim"] == "latido":
                ov_prep = "[1:v]scale=w='trunc(520*(1+0.07*sin(2*PI*2.5*(n/30)))/2)*2':h=-2:eval=frame[ov]"
                pos = f"x=(W-w)/2:y=320:enable='between(t,0.10,{t_fin:.2f})'"
            else:
                ov_prep = "[1:v]scale=w='trunc(if(lt(n,7), 540*(0.25 + 0.85*(n/7)), 540)/2)*2':h=-2:eval=frame[ov]"
                pos = f"x=(W-w)/2:y=320:enable='between(t,0.08,{t_fin:.2f})'"
            vf_str = f"[0:v]scale=1080:1920[bg];{ov_prep};[bg][ov]overlay={pos}[vout]"
        else:
            vf_str = "[0:v]scale=1080:1920[vout]"

        if tiene_sfx:
            af_str = f"[0:a]volume=0.08[amb];[{id_voz}:a]volume=1.05[voz];[{id_sfx}:a]volume=0.35[sfx];[amb][voz][sfx]amix=inputs=3:duration=longest:normalize=0[aout]"
        else:
            af_str = f"[0:a]volume=0.08[amb];[{id_voz}:a]volume=1.05[voz];[amb][voz]amix=inputs=2:duration=longest:normalize=0[aout]"

        cmd += ["-t", f"{dur_objetivo:.3f}", "-filter_complex", f"{vf_str};{af_str}",
                "-map", "[vout]", "-map", "[aout]",
                "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out_escena]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"  Escena {num:02d} ({dur_objetivo:.1f}s) -> {esc['voz'][:45]}...")
        lista.write(f"file 'cortes_final/e_{num:02d}.mp4'\n")

print("2/4 Concatenando y mezclando música phonk...")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "mazda_vs_gti/lista_cortes.txt", "-c", "copy", "mazda_vs_gti/raw_sin_mus.mp4"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

dur_total = duracion_media("mazda_vs_gti/raw_sin_mus.mp4")
mus_path = os.path.join(DIR_MUSICA, musica_autos) if musica_autos else ""
if archivo_valido(mus_path, 2048):
    fade_st = max(0, dur_total - 2.2)
    subprocess.run([
        "ffmpeg", "-y", "-i", "mazda_vs_gti/raw_sin_mus.mp4", "-stream_loop", "-1", "-i", mus_path,
        "-filter_complex", f"[1:a]volume=0.22,afade=t=out:st={fade_st:.2f}:d=2.2[bg];[0:a][bg]amix=inputs=2:duration=first:normalize=0",
        "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k", "mazda_vs_gti/raw_con_mus.mp4"
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
else:
    os.replace("mazda_vs_gti/raw_sin_mus.mp4", "mazda_vs_gti/raw_con_mus.mp4")

print("3/4 Generando subtítulos con Whisper...")
subprocess.run([
    "whisper-ctranslate2", "mazda_vs_gti/raw_con_mus.mp4", "--model", "medium", "--compute_type", "int8",
    "--language", "es", "--output_format", "srt", "--output_dir", "mazda_vs_gti",
    "--max_line_width", "20", "--max_line_count", "1", "--word_timestamps", "True"
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

salida = "mazda_vs_gti/tiktok_mazda_vs_gti.mp4"
print(f"4/4 Añadiendo barra de progreso + subtítulos en {salida}...")
filtro_final = (
    f"color=c=yellow@0.95:s=1080x12:d={dur_total:.3f}[bar];"
    f"[0:v][bar]overlay=x='-W + W*(t/{dur_total:.3f})':y=0,"
    f"subtitles=filename=mazda_vs_gti/raw_con_mus.srt:force_style='Fontsize=23\\,PrimaryColour=&H0000FFFF\\,OutlineColour=&H00000000\\,BorderStyle=1\\,Outline=2.5\\,Alignment=2\\,MarginV=180'"
)
subprocess.run([
    "ffmpeg", "-y", "-i", "mazda_vs_gti/raw_con_mus.mp4",
    "-filter_complex", filtro_final,
    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-c:a", "copy", salida
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for tmp in ["mazda_vs_gti/lista_cortes.txt", "mazda_vs_gti/raw_sin_mus.mp4", "mazda_vs_gti/raw_con_mus.mp4", "mazda_vs_gti/raw_con_mus.srt"]:
    if os.path.exists(tmp): os.remove(tmp)

print(f"\n✓ ¡Listo! Abriendo {salida}...")
subprocess.run(["open", salida])
