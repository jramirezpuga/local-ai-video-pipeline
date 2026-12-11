import os, json, subprocess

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

def construir_filtro_video(txt_file, tiene_overlay, animacion, dur_escena):
    base = (
        f"[0:v]vignette=PI/5,scale=1134:2016,crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2,"
        f"drawtext=textfile='{txt_file}':expansion=none:fontcolor=white:fontsize=46:"
        f"box=1:boxcolor=black@0.65:boxborderw=14:x=(w-text_w)/2:y=185[bg]"
    )
    if not tiene_overlay:
        return f"{base};[bg]null[vout]"

    t_fin = max(0.8, dur_escena - 0.20)
    # En FFmpeg scale se usa n (numero de frame a 30fps -> n/30 = segundos)
    if animacion == "deslizar":
        ov_prep = "[1:v]scale=580:-1[ov]"
        pos = f"x='if(lt(t,0.35), W - (W - (W-w)/2)*(t/0.35), (W-w)/2)':y=330:enable='between(t,0.10,{t_fin:.2f})'"
    elif animacion == "latido":
        ov_prep = "[1:v]scale=w='trunc(560*(1+0.07*sin(2*PI*2.5*(n/30)))/2)*2':h=-2:eval=frame[ov]"
        pos = f"x=(W-w)/2:y=330:enable='between(t,0.10,{t_fin:.2f})'"
    else:
        # pop-in con rebote usando n/30
        ov_prep = "[1:v]scale=w='trunc(if(lt(n,7), 580*(0.25 + 0.85*(n/7)), 580)/2)*2':h=-2:eval=frame[ov]"
        pos = f"x=(W-w)/2:y=330:enable='between(t,0.08,{t_fin:.2f})'"

    return f"{base};{ov_prep};[bg][ov]overlay={pos}[vout]"

plan = json.load(open("gym_desde_cero/plan_gym_hibrido.json", encoding="utf-8"))
escenas = plan["escenas"]

os.makedirs("gym_desde_cero/cortes_pro", exist_ok=True)
for f in os.listdir("gym_desde_cero/cortes_pro"):
    os.remove(os.path.join("gym_desde_cero/cortes_pro", f))

print("1/4 Renderizando escenas con stickers animados y SFX...")
with open("gym_desde_cero/lista_pro.txt", "w", encoding="utf-8") as lista:
    for i, esc in enumerate(escenas):
        num = i + 1
        src = os.path.join("gym_desde_cero/clips_limpios", esc["archivo"])
        out = f"gym_desde_cero/cortes_pro/e_{num:02d}.mp4"
        txt_file = f"gym_desde_cero/cortes_pro/t_{num:02d}.txt"
        with open(txt_file, "w", encoding="utf-8") as tf:
            tf.write(esc.get("titulo", ""))

        ini = float(esc["ini"])
        fin = float(esc["fin"])
        dur_clip_max = duracion_media(src)

        sfx_nombre = esc.get("sfx", "")
        sfx_path = os.path.join(DIR_SFX, sfx_nombre) if sfx_nombre else ""
        tiene_sfx = archivo_valido(sfx_path, 2048)

        ov_nombre = esc.get("overlay", "")
        ov_path = os.path.join(DIR_OVERLAYS, ov_nombre) if ov_nombre else ""
        tiene_ov = archivo_valido(ov_path, 200)
        animacion = esc.get("animacion", "pop")

        if esc.get("modo") == "voz_off" and esc.get("voz_off", "").strip():
            voz_mp3 = f"gym_desde_cero/cortes_pro/voz_{num:02d}.mp3"
            subprocess.run([
                "python3", "-m", "edge_tts", "--voice", "es-MX-JorgeNeural",
                "--rate=+7%", "--text", esc["voz_off"], "--write-media", voz_mp3
            ], check=True, stdout=subprocess.DEVNULL)
            dur_objetivo = max(fin - ini, duracion_media(voz_mp3) + 0.30)

            cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-ss", f"{min(ini, max(0, dur_clip_max-0.5)):.3f}", "-i", src]
            idx_next = 1
            if tiene_ov:
                flag_ov = ["-ignore_loop", "0"] if ov_path.lower().endswith(".gif") else ["-loop", "1"]
                cmd += flag_ov + ["-t", f"{dur_objetivo:.3f}", "-i", ov_path]
                idx_next += 1
            cmd += ["-i", voz_mp3]
            idx_voz = idx_next; idx_next += 1
            if tiene_sfx:
                cmd += ["-i", sfx_path]
                idx_sfx = idx_next; idx_next += 1

            vf_str = construir_filtro_video(txt_file, tiene_ov, animacion, dur_objetivo)
            if tiene_sfx:
                af_str = f"[0:a]volume=0.14[amb];[{idx_voz}:a]volume=1.05[voz];[{idx_sfx}:a]volume=0.32[sfx];[amb][voz][sfx]amix=inputs=3:duration=longest:normalize=0[aout]"
            else:
                af_str = f"[0:a]volume=0.14[amb];[{idx_voz}:a]volume=1.05[voz];[amb][voz]amix=inputs=2:duration=longest:normalize=0[aout]"

            cmd += ["-t", f"{dur_objetivo:.3f}", "-filter_complex", f"{vf_str};{af_str}",
                    "-map", "[vout]", "-map", "[aout]",
                    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  {num}. {esc['archivo']} ({dur_objetivo:.1f}s) [VOZ OFF]" + (f" + STICKER({ov_nombre} / {animacion})" if tiene_ov else ""))
        else:
            fin_seguro = min(dur_clip_max, fin)
            dur_objetivo = max(0.5, fin_seguro - ini)
            cmd = ["ffmpeg", "-y", "-ss", f"{ini:.3f}", "-to", f"{fin_seguro:.3f}", "-i", src]
            idx_next = 1
            if tiene_ov:
                flag_ov = ["-ignore_loop", "0"] if ov_path.lower().endswith(".gif") else ["-loop", "1"]
                cmd += flag_ov + ["-t", f"{dur_objetivo:.3f}", "-i", ov_path]
                idx_next += 1
            if tiene_sfx:
                cmd += ["-i", sfx_path]
                idx_sfx = idx_next; idx_next += 1

            vf_str = construir_filtro_video(txt_file, tiene_ov, animacion, dur_objetivo)
            if tiene_sfx:
                af_str = f"[{idx_sfx}:a]volume=0.32[sfx];[0:a]volume=1.20[orig];[orig][sfx]amix=inputs=2:duration=first:normalize=0[aout]"
            else:
                af_str = "[0:a]volume=1.20[aout]"

            cmd += ["-filter_complex", f"{vf_str};{af_str}",
                    "-map", "[vout]", "-map", "[aout]",
                    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  {num}. {esc['archivo']} ({dur_objetivo:.1f}s) [ORIGINAL]" + (f" + STICKER({ov_nombre} / {animacion})" if tiene_ov else ""))

        lista.write(f"file 'cortes_pro/e_{num:02d}.mp4'\n")

print("2/4 Uniendo escenas y mezclando música viral...")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "gym_desde_cero/lista_pro.txt", "-c", "copy", "gym_desde_cero/pro_sin_mus.mp4"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

musica_path = os.path.join(DIR_MUSICA, plan.get("musica", ""))
dur_total = duracion_media("gym_desde_cero/pro_sin_mus.mp4")
if archivo_valido(musica_path, 2048):
    fade_st = max(0, dur_total - 2.2)
    subprocess.run([
        "ffmpeg", "-y", "-i", "gym_desde_cero/pro_sin_mus.mp4", "-stream_loop", "-1", "-i", musica_path,
        "-filter_complex", f"[1:a]volume=0.20,afade=t=out:st={fade_st:.2f}:d=2.2[bg];[0:a][bg]amix=inputs=2:duration=first:normalize=0",
        "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k", "gym_desde_cero/pro_raw.mp4"
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
else:
    os.replace("gym_desde_cero/pro_sin_mus.mp4", "gym_desde_cero/pro_raw.mp4")

print("3/4 Generando subtítulos dinámicos con Whisper (medium)...")
subprocess.run([
    "whisper-ctranslate2", "gym_desde_cero/pro_raw.mp4", "--model", "medium", "--compute_type", "int8",
    "--language", "es", "--output_format", "srt", "--output_dir", "gym_desde_cero",
    "--max_line_width", "22", "--max_line_count", "1", "--word_timestamps", "True"
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

salida = "gym_desde_cero/tiktok_gym_pro.mp4"
print(f"4/4 Añadiendo barra de progreso + subtítulos y exportando {salida}...")
filtro_final = (
    f"color=c=yellow@0.95:s=1080x14:d={dur_total:.3f}[bar];"
    f"[0:v][bar]overlay=x='-W + W*(t/{dur_total:.3f})':y=0,"
    f"subtitles=filename=gym_desde_cero/pro_raw.srt:force_style='Fontsize=24\\,PrimaryColour=&H0000FFFF\\,OutlineColour=&H00000000\\,BorderStyle=1\\,Outline=3\\,Alignment=2\\,MarginV=170'"
)
subprocess.run([
    "ffmpeg", "-y", "-i", "gym_desde_cero/pro_raw.mp4",
    "-filter_complex", filtro_final,
    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-c:a", "copy", salida
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for tmp in ["gym_desde_cero/lista_pro.txt", "gym_desde_cero/pro_sin_mus.mp4", "gym_desde_cero/pro_raw.mp4", "gym_desde_cero/pro_raw.srt"]:
    if os.path.exists(tmp): os.remove(tmp)

print(f"¡Listo! Abriendo {salida}...")
subprocess.run(["open", salida])
