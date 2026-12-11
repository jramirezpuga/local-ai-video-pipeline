import re, subprocess, os

def a_seg(t):
    h, m, s, ms = map(int, re.split('[:,]', t))
    return h*3600 + m*60 + s + ms/1000.0

# 1. Leer guion_detectado.txt y extraer bloques reales con su duración
contenido = open("guion_detectado.txt", encoding="utf-8").read()
secciones = re.split(r'=== CLIP: (temp_clips/[^\s]+) ===', contenido)

frases = []
idx = 1
for i in range(1, len(secciones), 2):
    archivo = secciones[i].strip()
    srt = secciones[i+1].strip()
    for bloque in re.split(r'\n\s*\n', srt):
        lineas = bloque.splitlines()
        if len(lineas) >= 3 and '-->' in lineas[1]:
            ini_str, fin_str = [x.strip() for x in lineas[1].split('-->')]
            ini, fin = a_seg(ini_str), a_seg(fin_str)
            dur = round(fin - ini, 2)
            texto = " ".join(lineas[2:]).strip()
            if dur >= 1.2 and len(texto) > 3:
                frases.append({
                    "id": idx,
                    "archivo": archivo,
                    "ini": max(0.0, ini - 0.1),
                    "fin": fin + 0.15,
                    "dur": dur,
                    "texto": texto
                })
                idx += 1

lista_prompt = "\n".join([f"[{f['id']}] ({f['dur']}s) {os.path.basename(f['archivo'])}: \"{f['texto']}\"" for f in frases])

# 2. Pedir a qwen3:8b que arme el guion viral de 45 segundos
prompt = f"""Eres un director experto en TikTok viral de fitness y humor.
Tienes esta lista numerada de frases reales extraídas de 7 videos de entrenamiento:

{lista_prompt}

TU OBJETIVO:
Selecciona y ORDENA los mejores fragmentos para crear un TikTok de 45 segundos que atrape desde el segundo 1.
Reglas:
1. Empieza con el GANCHO más gracioso, intenso o impactante (ej. sufrimiento, quejas divertidas o algo que dé curiosidad).
2. Alterna momentos de esfuerzo real, comentarios graciosos y técnica/consejos para mantener la retención.
3. Cierra con una frase fuerte o graciosa de remate.
4. Selecciona suficientes IDs para que la suma de sus duraciones sea cercana a 45 segundos (entre 18 y 24 bloques).
5. Responde UNICAMENTE con los números de ID separados por comas en el orden exacto en que deben aparecer (ejemplo: 14, 3, 4, 22, 8, 9, 15). Sin texto extra ni explicaciones."""

print("1/4 Pidiendo a qwen3:8b que diseñe el guion viral de 45 segundos...")
res = subprocess.check_output(["ollama", "run", "qwen3:8b", "--hidethinking", prompt], text=True)
ids_elegidos = [int(x) for x in re.findall(r'\d+', res)]

# Filtrar válidos y ajustar a ~45 segundos
seleccion = []
tiempo_total = 0.0
mapa_frases = {f["id"]: f for f in frases}

for fid in ids_elegidos:
    if fid in mapa_frases and not any(s["id"] == fid for s in seleccion):
        item = mapa_frases[fid]
        if tiempo_total + item["dur"] <= 48.0:
            seleccion.append(item)
            tiempo_total += item["dur"]

print(f"\n=== GUION ELEGIDO POR LA IA ({round(tiempo_total, 1)} segundos totales) ===")
os.makedirs("cortes_temp", exist_ok=True)
for f in os.listdir("cortes_temp"):
    os.remove(os.path.join("cortes_temp", f))

with open("lista_concat.txt", "w") as lista:
    for i, s in enumerate(seleccion, 1):
        print(f"Escena {i} [{os.path.basename(s['archivo'])} | {s['dur']}s]: {s['texto']}")
        out_clip = f"cortes_temp/escena_{i:02d}.mp4"
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{s['ini']:.3f}", "-to", f"{s['fin']:.3f}",
            "-i", s["archivo"], "-c:v", "h264_videotoolbox", "-b:v", "8M",
            "-r", "30", "-c:a", "aac", "-b:a", "128k", out_clip
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        lista.write(f"file '{out_clip}'\n")

print("\n2/4 Uniendo escenas del guion...")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "lista_concat.txt", "-c", "copy", "video_45s_raw.mp4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

print("3/4 Generando subtítulos dinámicos estilo TikTok (medium)...")
subprocess.run(["whisper-ctranslate2", "video_45s_raw.mp4", "--model", "medium", "--language", "es", "--output_format", "srt", "--max_line_width", "22", "--max_line_count", "1", "--word_timestamps", "True"])

print("4/4 Quemando subtítulos y exportando tiktok_guion_45s.mp4...")
subprocess.run([
    "ffmpeg", "-y", "-i", "video_45s_raw.mp4",
    "-vf", "subtitles=filename=video_45s_raw.srt:force_style='Fontsize=24\\,PrimaryColour=&H0000FFFF\\,OutlineColour=&H00000000\\,BorderStyle=1\\,Outline=3\\,Alignment=2\\,MarginV=160'",
    "-c:v", "h264_videotoolbox", "-b:v", "8M", "-c:a", "copy", "tiktok_guion_45s.mp4"
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for tmp in ["lista_concat.txt", "video_45s_raw.mp4", "video_45s_raw.srt"]:
    if os.path.exists(tmp): os.remove(tmp)

print("\n¡Listo! Abriendo tiktok_guion_45s.mp4...")
subprocess.run(["open", "tiktok_guion_45s.mp4"])
