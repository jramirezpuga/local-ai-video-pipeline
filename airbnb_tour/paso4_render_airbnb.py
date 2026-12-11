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

def elegir_musica():
    if not os.path.exists(DIR_MUSICA):
        return ""
    candidatas = sorted([
        f for f in os.listdir(DIR_MUSICA)
        if not f.startswith(("gym_", "autos_")) and archivo_valido(os.path.join(DIR_MUSICA, f), 2048)
    ])
    for pref in ("vlog_", "tech_", "humor_"):
        for c in candidatas:
            if c.startswith(pref):
                return c
    return candidatas[0] if candidatas else ""

def elegir_sfx(nombre_preferido):
    ruta = os.path.join(DIR_SFX, nombre_preferido)
    if archivo_valido(ruta, 2048):
        return nombre_preferido
    if os.path.exists(DIR_SFX):
        for f in sorted(os.listdir(DIR_SFX)):
            if f.startswith("vlog_") and archivo_valido(os.path.join(DIR_SFX, f), 2048):
                return f
    return ""

def resolver_overlay(candidatos):
    for c in candidatos:
        if archivo_valido(os.path.join(DIR_OVERLAYS, c), 200):
            return c
    return ""

plan = {
    "musica": elegir_musica(),
    "escenas": [
        {
            "archivo": "foto_02_Foto_del_amanecer_des_de_el_depa.mp4",
            "modo": "voz_off", "ini": 0.0, "fin": 3.5,
            "voz_off": "Por fuera parece un edificio viejito, pero espera a ver este Airbnb frente al mar.",
            "titulo": "JOYA ESCONDIDA",
            "sfx": elegir_sfx("vlog_whoosh_suave.mp3"),
            "overlay": resolver_overlay(["vlog_pov.png"]),
            "animacion": "deslizar"
        },
        {
            "archivo": "vid_Video_tour_airbnb.mp4",
            "modo": "voz_off", "ini": 15.0, "fin": 19.0,
            "voz_off": "Tiene elevador y por dentro está remodelado con súper buen gusto y limpieza.",
            "titulo": "REMODELADO",
            "sfx": "", "overlay": "", "animacion": ""
        },
        {
            "archivo": "vid_Video_tour_airbnb.mp4",
            "modo": "voz_off", "ini": 35.0, "fin": 39.2,
            "voz_off": "Cocina equipada, cafetera y hasta filtro de agua para no cargar garrafones.",
            "titulo": "TODO EQUIPADO",
            "sfx": elegir_sfx("vlog_pop_minimal.mp3"),
            "overlay": resolver_overlay(["vlog_tip_clave.png"]),
            "animacion": "pop"
        },
        {
            "archivo": "vid_Video_tour_airbnb.mp4",
            "modo": "voz_off", "ini": 44.0, "fin": 48.0,
            "voz_off": "Literalmente puedes prepararte algo de comer viendo toda la bahía.",
            "titulo": "VISTA AL MAR",
            "sfx": "", "overlay": "", "animacion": ""
        },
        {
            "archivo": "foto_01_Desayuno_delicioso_con_vista_maravillosa_del_mar.mp4",
            "modo": "voz_off", "ini": 0.0, "fin": 3.5,
            "voz_off": "Así se ven las mañanas desayunando aquí frente a la costa.",
            "titulo": "DESAYUNO TOP",
            "sfx": "", "overlay": "", "animacion": ""
        },
        {
            "archivo": "vid_Video_tour_airbnb.mp4",
            "modo": "voz_off", "ini": 71.0, "fin": 75.5,
            "voz_off": "Eso sí, solo hay aire acondicionado en las recámaras, pero duermes súper fresco.",
            "titulo": "RECAMARAS CON AC",
            "sfx": elegir_sfx("vlog_pop_minimal.mp3"),
            "overlay": resolver_overlay(["humor_dato_real.png"]),
            "animacion": "deslizar"
        },
        {
            "archivo": "vid_Video_tour_airbnb.mp4",
            "modo": "voz_off", "ini": 149.0, "fin": 153.5,
            "voz_off": "Baño amplio, agua caliente siempre lista y luz cálida para relajarte.",
            "titulo": "LUZ CALIDA",
            "sfx": "", "overlay": "", "animacion": ""
        },
        {
            "archivo": "vid_Video_tour_airbnb.mp4",
            "modo": "original", "ini": 110.8, "fin": 113.5,
            "voz_off": "",
            "titulo": "DETRAS DE CAMARAS",
            "sfx": "",
            "overlay": resolver_overlay(["humor_plot_twist.png"]),
            "animacion": "pop"
        },
        {
            "archivo": "foto_10_vista_al_malecon_de_dia.mp4",
            "modo": "voz_off", "ini": 0.0, "fin": 3.5,
            "voz_off": "Bajando tienes este malecón privado súper tranquilo para desconectarte.",
            "titulo": "MALECON PRIVADO",
            "sfx": "", "overlay": "", "animacion": ""
        },
        {
            "archivo": "foto_16_yo_viendo_como_mi_novia_se_toma_fotos_infinitas.mp4",
            "modo": "voz_off", "ini": 0.0, "fin": 3.5,
            "voz_off": "Con hamacas donde mi novia se tomó unas quinientas fotos seguidas.",
            "titulo": "SESION INFINITA",
            "sfx": elegir_sfx("vlog_pop_minimal.mp3"),
            "overlay": resolver_overlay(["humor_gif_08.gif", "humor_mentira.png"]),
            "animacion": "pop"
        },
        {
            "archivo": "foto_13_yo_con_mi_hermosa_novia_relajandome_en_las_amacas_del_malecon_privado.mp4",
            "modo": "voz_off", "ini": 0.0, "fin": 3.5,
            "voz_off": "Y después tocaba tirarnos horas en la hamaca sin hacer nada.",
            "titulo": "MODO RELAX",
            "sfx": "", "overlay": "", "animacion": ""
        },
        {
            "archivo": "foto_05_Yo_nadando_en_el_mar_cerca_del_malecon_con_el_pendiente_de_peces_globo_al_acecho__jaja.mp4",
            "modo": "voz_off", "ini": 0.0, "fin": 3.5,
            "voz_off": "Su playa privada está deliciosa, aunque nadando me topé peces globo bien cerca.",
            "titulo": "PLAYA PRIVADA",
            "sfx": "",
            "overlay": resolver_overlay(["alerta_sticker_01.gif", "humor_error_404.png"]),
            "animacion": "latido"
        },
        {
            "archivo": "foto_09_foto_nocturna_de_comedor_con_vista_a_la_bahia.mp4",
            "modo": "voz_off", "ini": 0.0, "fin": 3.5,
            "voz_off": "Y de noche la vista de la bahía iluminada se pone todavía mejor.",
            "titulo": "NOCHE EN BAHIA",
            "sfx": "", "overlay": "", "animacion": ""
        },
        {
            "archivo": "foto_07_echandome_una_cheve_en_el_airbnb.mp4",
            "modo": "voz_off", "ini": 0.0, "fin": 3.5,
            "voz_off": "Buena música, una cheve fría y cero ganas de irnos. Diez de diez.",
            "titulo": "10 DE 10",
            "sfx": elegir_sfx("vlog_pop_minimal.mp3"),
            "overlay": resolver_overlay(["vlog_resultado.png"]),
            "animacion": "pop"
        }
    ]
}

with open("plan_airbnb.json", "w", encoding="utf-8") as f:
    json.dump(plan, f, indent=2, ensure_ascii=False)

def construir_filtro_video(txt_file, tiene_overlay, animacion, dur_escena):
    base = "[0:v]scale=1080:1920[bg]" 
    if not tiene_overlay:
        return f"{base};[bg]null[vout]"

    t_fin = max(0.8, dur_escena - 0.20)
    if animacion == "deslizar":
        ov_prep = "[1:v]scale=540:-1[ov]"
        pos = f"x='if(lt(t,0.35), W - (W - (W-w)/2)*(t/0.35), (W-w)/2)':y=315:enable='between(t,0.10,{t_fin:.2f})'"
    elif animacion == "latido":
        ov_prep = "[1:v]scale=w='trunc(520*(1+0.07*sin(2*PI*2.5*(n/30)))/2)*2':h=-2:eval=frame[ov]"
        pos = f"x=(W-w)/2:y=315:enable='between(t,0.10,{t_fin:.2f})'"
    else:
        ov_prep = "[1:v]scale=w='trunc(if(lt(n,7), 540*(0.25 + 0.85*(n/7)), 540)/2)*2':h=-2:eval=frame[ov]"
        pos = f"x=(W-w)/2:y=315:enable='between(t,0.08,{t_fin:.2f})'"

    return f"{base};{ov_prep};[bg][ov]overlay={pos}[vout]"

os.makedirs("cortes_airbnb", exist_ok=True)
for f in os.listdir("cortes_airbnb"):
    os.remove(os.path.join("cortes_airbnb", f))

print(f"1/4 Renderizando 14 escenas (Música: {plan['musica'] or 'sin pista'})...")
with open("lista_airbnb.txt", "w", encoding="utf-8") as lista:
    for i, esc in enumerate(plan["escenas"]):
        num = i + 1
        src = os.path.join("clips_limpios", esc["archivo"])
        out = f"cortes_airbnb/e_{num:02d}.mp4"
        txt_file = f"cortes_airbnb/t_{num:02d}.txt"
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
            voz_mp3 = f"cortes_airbnb/voz_{num:02d}.mp3"
            subprocess.run([
                "python3", "-m", "edge_tts", "--voice", "es-MX-JorgeNeural",
                "--rate=+5%", "--text", esc["voz_off"], "--write-media", voz_mp3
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
                af_str = f"[0:a]volume=0.10[amb];[{idx_voz}:a]volume=1.05[voz];[{idx_sfx}:a]volume=0.28[sfx];[amb][voz][sfx]amix=inputs=3:duration=longest:normalize=0[aout]"
            else:
                af_str = f"[0:a]volume=0.10[amb];[{idx_voz}:a]volume=1.05[voz];[amb][voz]amix=inputs=2:duration=longest:normalize=0[aout]"

            cmd += ["-t", f"{dur_objetivo:.3f}", "-filter_complex", f"{vf_str};{af_str}",
                    "-map", "[vout]", "-map", "[aout]",
                    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  {num:02d}. {esc['titulo']} ({dur_objetivo:.1f}s) [VOZ OFF]" + (f" + STICKER({ov_nombre})" if tiene_ov else ""))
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
                af_str = f"[{idx_sfx}:a]volume=0.28[sfx];[0:a]volume=1.25[orig];[orig][sfx]amix=inputs=2:duration=first:normalize=0[aout]"
            else:
                af_str = "[0:a]volume=1.25[aout]"

            cmd += ["-filter_complex", f"{vf_str};{af_str}",
                    "-map", "[vout]", "-map", "[aout]",
                    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-r", "30",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k", out]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"  {num:02d}. {esc['titulo']} ({dur_objetivo:.1f}s) [ORIGINAL]" + (f" + STICKER({ov_nombre})" if tiene_ov else ""))

        lista.write(f"file 'cortes_airbnb/e_{num:02d}.mp4'\n")

print("2/4 Uniendo escenas y mezclando música de fondo...")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "lista_airbnb.txt", "-c", "copy", "ab_sin_mus.mp4"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

musica_path = os.path.join(DIR_MUSICA, plan.get("musica", ""))
dur_total = duracion_media("ab_sin_mus.mp4")
if archivo_valido(musica_path, 2048):
    fade_st = max(0, dur_total - 2.5)
    subprocess.run([
        "ffmpeg", "-y", "-i", "ab_sin_mus.mp4", "-stream_loop", "-1", "-i", musica_path,
        "-filter_complex", f"[1:a]volume=0.18,afade=t=out:st={fade_st:.2f}:d=2.5[bg];[0:a][bg]amix=inputs=2:duration=first:normalize=0",
        "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "192k", "ab_raw.mp4"
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
else:
    os.replace("ab_sin_mus.mp4", "ab_raw.mp4")

print("3/4 Generando subtítulos dinámicos con Whisper (medium)...")
subprocess.run([
    "whisper-ctranslate2", "ab_raw.mp4", "--model", "medium", "--compute_type", "int8",
    "--language", "es", "--output_format", "srt", "--output_dir", ".",
    "--max_line_width", "22", "--max_line_count", "1", "--word_timestamps", "True"
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

salida = "tiktok_airbnb_aesthetic.mp4"
print(f"4/4 Añadiendo barra de progreso + subtítulos y exportando {salida}...")
filtro_final = (
    f"color=c=white@0.90:s=1080x10:d={dur_total:.3f}[bar];"
    f"[0:v][bar]overlay=x='-W + W*(t/{dur_total:.3f})':y=0,"
    f"subtitles=filename=ab_raw.srt:force_style='Fontsize=23\\,PrimaryColour=&H00FFFFFF\\,OutlineColour=&H00000000\\,BorderStyle=1\\,Outline=2\\,Shadow=1\\,Alignment=2\\,MarginV=175'"
)
subprocess.run([
    "ffmpeg", "-y", "-i", "ab_raw.mp4",
    "-filter_complex", filtro_final,
    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-c:a", "copy", salida
], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for tmp in ["lista_airbnb.txt", "ab_sin_mus.mp4", "ab_raw.mp4", "ab_raw.srt"]:
    if os.path.exists(tmp): os.remove(tmp)

print(f"\n✓ ¡Listo! Abriendo {salida}...")
subprocess.run(["open", salida])
