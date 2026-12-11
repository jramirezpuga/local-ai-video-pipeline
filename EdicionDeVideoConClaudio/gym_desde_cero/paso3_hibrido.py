import os, re, glob, json, subprocess

BASE_DIR = os.path.expanduser("~/Documents/Videos_Claudio")
DIR_MUSICA = os.path.join(BASE_DIR, "Libreria_Audio/musica")
DIR_SFX = os.path.join(BASE_DIR, "Libreria_Audio/sfx")
CAT_OVERLAYS = os.path.join(BASE_DIR, "Libreria_Overlays/catalogo.json")

def a_seg(t):
    h, m, s, ms = map(int, re.split("[:,]", t))
    return h*3600 + m*60 + s + ms/1000.0

def audio_valido(ruta):
    return bool(ruta) and os.path.exists(ruta) and os.path.getsize(ruta) > 2048

def duracion_media(ruta):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", ruta
    ]).strip()
    return round(float(out), 2)

clips_info = []
for mp4 in sorted(glob.glob("gym_desde_cero/clips_limpios/*.mp4")):
    nombre = os.path.basename(mp4)
    dur = duracion_media(mp4)
    srt_path = mp4.replace(".mp4", ".srt")
    dialogos = []
    if os.path.exists(srt_path):
        contenido = open(srt_path, encoding="utf-8").read().strip()
        for bloque in re.split(r"\n\s*\n", contenido):
            lineas = bloque.splitlines()
            if len(lineas) >= 3 and "-->" in lineas[1]:
                ini_s, fin_s = [x.strip() for x in lineas[1].split("-->")]
                ini, fin = a_seg(ini_s), a_seg(fin_s)
                txt = " ".join(lineas[2:]).strip()
                if (fin - ini) >= 1.2 and len(txt) > 8:
                    dialogos.append({"ini": round(max(0.0, ini - 0.1), 2), "fin": round(min(dur, fin + 0.15), 2), "texto": txt})
    clips_info.append({"archivo": nombre, "duracion_total": dur, "dialogos": dialogos})

lista_musica = sorted([
    f for f in os.listdir(DIR_MUSICA)
    if not f.startswith("autos_") and audio_valido(os.path.join(DIR_MUSICA, f))
]) if os.path.exists(DIR_MUSICA) else []

lista_sfx = sorted([
    f for f in os.listdir(DIR_SFX)
    if not f.startswith(("auto_", "dinero_", "alerta_")) and audio_valido(os.path.join(DIR_SFX, f))
]) if os.path.exists(DIR_SFX) else []

cat_ov = json.load(open(CAT_OVERLAYS, encoding="utf-8")) if os.path.exists(CAT_OVERLAYS) else []
overlays_gym = [o for o in cat_ov if o.get("categoria") in ("gym", "humor", "vlog")]

prompt = f"""Eres un guionista y director de TikToks virales de gimnasio con humor mexicano ligero.
Clips disponibles:
{json.dumps(clips_info, indent=2, ensure_ascii=False)}

Catálogo de audio:
MÚSICA: {lista_musica}
SFX: {lista_sfx}

Catálogo de overlays visuales:
{json.dumps(overlays_gym, indent=2, ensure_ascii=False)}

TAREA:
1. Ordena los 9 clips para armar una historia fluida de día de pierna.
2. Si el clip tiene diálogo gracioso real, usa "modo": "original" con su [ini, fin] y deja "voz_off": "".
3. Si el clip no tiene diálogo, usa "modo": "voz_off" (3.0 a 3.8s) y escribe una narración graciosa de gym (máx 12 palabras).
4. Pon un título corto en pantalla (máx 3 palabras), un "sfx" opcional del catálogo y elige 3 o 4 escenas clave para ponerles un "overlay" del catálogo con su "animacion" ("pop", "deslizar" o "latido"); en el resto deja "overlay": "" y "animacion": "".

Responde UNICAMENTE con un JSON válido:
{{
  "musica": "gym_viral_phonk.mp3",
  "escenas": [
    {{"archivo": "Prensa.mp4", "modo": "voz_off", "ini": 0.0, "fin": 3.5, "voz_off": "Frase aquí", "titulo": "DÍA DE PIERNA", "sfx": "gym_discos_metal.mp3", "overlay": "gym_modo_bestia.png", "animacion": "pop"}}
  ]
}}"""

print("Diseñando escaleta con overlays automáticos usando qwen3:8b...")
res = subprocess.check_output(["ollama", "run", "qwen3:8b", "--hidethinking", prompt], text=True)
plan = json.loads(res[res.find("{"):res.rfind("}")+1])

with open("gym_desde_cero/plan_gym_ia_overlays.json", "w", encoding="utf-8") as f:
    json.dump(plan, f, indent=2, ensure_ascii=False)
print("✓ Escaleta IA guardada en gym_desde_cero/plan_gym_ia_overlays.json")
