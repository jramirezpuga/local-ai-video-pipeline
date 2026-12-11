import os, json, subprocess

BASE_AUDIO = os.path.expanduser("~/Documents/Videos_Claudio/Libreria_Audio")
DIR_MUSICA = os.path.join(BASE_AUDIO, "musica")
DIR_SFX = os.path.join(BASE_AUDIO, "sfx")

def audio_valido(ruta):
    return bool(ruta) and os.path.exists(ruta) and os.path.getsize(ruta) > 2048

def duracion_media(ruta):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", ruta
    ]).strip()
    return float(out)

plan = json.load(open("gym_desde_cero/plan_gym_hibrido.json", encoding="utf-8"))
escenas = plan["escenas"]

os.makedirs("gym_desde_cero/cortes_hib", exist_ok=True)
for f in os.listdir("gym_desde_cero/cortes_hib"):
    os.remove(os.path.join("gym_desde_cero/cortes_hib", f))

print("1/4 Renderizando las 9 escenas con SFX de gym y audio unificado...")
with open("gym_desde_cero/lista_hib.txt", "w", encoding="utf-8") as lista:
    for i, esc in enumerate(escenas):
        num = i + 1
        src = os.path.join("gym_desde_cero/clips_limpios", esc["archivo"])
        out = f"gym_desde_cero/cortes_hib/e_{num:02d}.mp4"
        txt_file = f"gym_desde_cero/cortes_hib/t_{num:02d}.txt"
        with open(txt_file, "w", encoding="utf-8") as tf:
            tf.write(esc.get("titulo", ""))

        ini = float(esc["ini"])
        fin = float(esc["fin"])
        dur_clip_max = duracion_media(src)

        sfx_nombre = esc.get("sfx", "")
        sfx_path = os.path.join(DIR_SFX, sfx_nombre) if sfx_nombre else ""
        tiene_sfx = audio_valido(sfx_path)

        vf = (
            f"vignette=PI/5,scale=1134:2016,crop=1080:1920:(in_w-1080)/2:(in_h-1920)/2,"
            f"drawtext=textfile='{txt_file}':fontcolor=white:fontsize=46:"
            f"box=1:boxcolor=black@0.65:boxborderw=14:x=(w-text_w)/2:y=185"
        )

        if esc.get("modo") == "voz_off" and esc.get("voz_off", "").strip():
            voz_mp3 = f"gym_desde_cero/cortes_hib/voz_{num:02d}.mp3"
            subprocess.run([
                "python3", "-m", "edge_tts", "--voice", "es-MX-JorgeNeural",
                "--rate=+7%", "--text", esc["voz_off"], "--write-media", voz_mp3
            ], check=True, stdout=subprocess.DEVNULL)
            dur_objetivo = max(fin - ini, duracion_media(voz_mp3) + 0.30)
            tag_sfx = f" + SFX({sfx_nombre})" if tiene_sfx else ""
            print(f"  {num}. {esc['archivo']} ({dur_objetivo:.1f}s) [VOZ OFF]{tag_sfx}")

            if tiene_sfx:
                subprocess.run([
                    "ffmpeg", "-y", "-stream_loop", "-1", "-ss", f"{min(ini, max(0, dur_clip_max-0.5)):.3f}", "-i", src,
                    "-i", voz_mp3, "-i", sfx_path, "-t", f"{dur_objetivo:.3f}", "-vf", vf,
                    "-filter_complex", "[0:a]volume=0.14[amb];[1:a]volume=1.05[voz];[2:a]volume=0.32[sfx];[amb][voz][sfx]amix=inputs=3:duration=longest:normalize=0[aout]",
                    "-map", "0:v", "-map", "[aout]",
                    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                subprocess.run([
                    "ffmpeg", "-y", "-stream_loop", "-1", "-ss", f"{min(ini, max(0, dur_clip_max-0.5)):.3f}", "-i", src,
                    "-i", voz_mp3, "-t", f"{dur_objetivo:.3f}", "-vf", vf,
                    "-filter_complex", "[0:a]volume=0.14[amb];[1:a]volume=1.05[voz];[amb][voz]amix=inputs=2:duration=longest:normalize=0[aout]",
                    "-map", "0:v", "-map", "[aout]",
                    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            fin_seguro = min(dur_clip_max, fin)
            tag_sfx = f" + SFX({sfx_nombre})" if tiene_sfx else ""
            print(f"  {num}. {esc['archivo']} ({fin_seguro - ini:.1f}s) [ORIGINAL]{tag_sfx}")
            if tiene_sfx:
                subprocess.run([
                    "ffmpeg", "-y", "-ss", f"{ini:.3f}", "-to", f"{fin_seguro:.3f}", "-i", src,
                    "-i", sfx_path, "-vf", vf,
                    "-filter_complex", "[1:a]volume=0.32[sfx];[0:a]volume=1.20[orig];[orig][sfx]amix=inputs=2:duration=first:normalize=0[aout]",
                    "-map", "0:v", "-map", "[aout]",
                    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                subprocess.run([
                    "ffmpeg", "-y", "-ss", f"{ini:.3f}", "-to", f"{fin_seguro:.3f}", "-i", src,
                    "-vf", vf, "-af", "volume=1.20",
                    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        lista.write(f"file 'cortes_hib/e_{num:02d}.mp4'\n")

print("2/4 Mezclando música viral de gym de fondo...")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "gym_desde_cero/lista_hib.txt", "-c", "copy", "gym_desde_cero/hib_sin_musica.mp4"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

musica_path = os.path.join(DIR_MUSICA, plan.get("musica", ""))
if audio_valido(musica_path):
    dur = duracion_media("gym_desde_cero/hib_sin_musica.mp4")
    fade_st = max(0, dur - 2.2)
    subprocess.run([
        "ffmpeg", "-y", "-i", "gym_desde_cero/hib_sin_musica.mp4", "-stream_loop", "-1", "-i", musica_path,
        "-filter_complex", f"[1:a]volume=0.20,afade=t=out:st={fade_st:.2f}:d=2.2[bg];[0:a][bg]amix=inputs=2:duration=first:normalize=0",
        "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k", "gym_desde_cero/hib_raw.mp4"
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
else:
    os.replace("gym_desde_cero/hib_sin_musica.mp4", "gym_desde_cero/hib_raw.mp4")

print("3/4 Generando subtítulos dinámicos con Whisper (medium)...")
subprocess.run([
    "whisper-ctranslate2", "gym_desde_cero/hib_raw.mp4", "--model", "medium", "--compute_type", "int8",
    "--language", "es", "--output_format", "srt", "--output_dir", "gym_desde_cero",
    "--max_line_width", "22", "--max_line_count", "1", "--word_timestamps", "True"
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

salida = "gym_desde_cero/tiktok_gym_viral.mp4"
print(f"4/4 Quemando subtítulos y exportando {salida}...")
subprocess.run([
    "ffmpeg", "-y", "-i", "gym_desde_cero/hib_raw.mp4",
    "-vf", "subtitles=filename=gym_desde_cero/hib_raw.srt:force_style='Fontsize=24\,PrimaryColour=&H0000FFFF\,OutlineColour=&H00000000\,BorderStyle=1\,Outline=3\,Alignment=2\,MarginV=170'",
    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-c:a", "copy", salida
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for tmp in ["gym_desde_cero/lista_hib.txt", "gym_desde_cero/hib_sin_musica.mp4", "gym_desde_cero/hib_raw.mp4", "gym_desde_cero/hib_raw.srt"]:
    if os.path.exists(tmp): os.remove(tmp)

print(f"¡Listo! Abriendo {salida}...")
subprocess.run(["open", salida])
