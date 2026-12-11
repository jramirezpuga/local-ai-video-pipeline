import os, re, glob, json, subprocess

BASE_AUDIO = os.path.expanduser("~/Documents/Videos_Claudio/Libreria_Audio")
DIR_MUSICA = os.path.join(BASE_AUDIO, "musica")
DIR_SFX = os.path.join(BASE_AUDIO, "sfx")

def a_seg(t):
    h, m, s, ms = map(int, re.split("[:,]", t))
    return h*3600 + m*60 + s + ms/1000.0

def audio_valido(ruta):
    return bool(ruta) and os.path.exists(ruta) and os.path.getsize(ruta) > 2048

frases = []
idx = 1
for srt_path in sorted(glob.glob("gym_desde_cero/clips_limpios/*.srt")):
    mp4_path = srt_path.replace(".srt", ".mp4")
    if not os.path.exists(mp4_path): continue
    contenido = open(srt_path, encoding="utf-8").read().strip()
    for bloque in re.split(r"\n\s*\n", contenido):
        lineas = bloque.splitlines()
        if len(lineas) >= 3 and "-->" in lineas[1]:
            ini_s, fin_s = [x.strip() for x in lineas[1].split("-->")]
            ini, fin = a_seg(ini_s), a_seg(fin_s)
            dur = round(fin - ini, 2)
            texto = " ".join(lineas[2:]).strip()
            if dur >= 1.2 and len(texto) > 3:
                frases.append({
                    "id": idx,
                    "archivo": mp4_path,
                    "ini": max(0.0, ini - 0.1),
                    "fin": fin + 0.15,
                    "dur": dur,
                    "texto": texto
                })
                idx += 1

lista_prompt = "\n".join([f"[{f["id"]}] ({f["dur"]}s) {os.path.basename(f["archivo"])}: \"{f["texto"]}\"" for f in frases])
lista_musica = sorted([f for f in os.listdir(DIR_MUSICA) if audio_valido(os.path.join(DIR_MUSICA, f))]) if os.path.exists(DIR_MUSICA) else []
lista_sfx = sorted([f for f in os.listdir(DIR_SFX) if audio_valido(os.path.join(DIR_SFX, f))]) if os.path.exists(DIR_SFX) else []

prompt = f"""Eres un director creativo y diseñador sonoro experto en TikToks virales de gimnasio.
Tienes estas {len(frases)} frases reales transcritas de los clips del entrenamiento:
{lista_prompt}

Catálogo de audio disponible:
MÚSICA: {lista_musica}
SFX: {lista_sfx}

TAREA:
1. Selecciona y ORDENA los IDs de las frases para crear un TikTok de ~45 segundos con un gancho gracioso o intenso al inicio, momentos de esfuerzo/sufrimiento en el desarrollo y un buen remate final.
2. Elige 1 pista de MÚSICA de fondo adecuada y 3 efectos de sonido (sfx_inicio, sfx_climax, sfx_remate) usando nombres exactos del catálogo.
3. Responde UNICAMENTE con un JSON válido:
{{"ids": [1, 5, 8], "musica": "archivo.mp3", "sfx_inicio": "sfx.mp3", "sfx_climax": "sfx.mp3", "sfx_remate": "sfx.mp3"}}"""

print(f"Analizando {len(frases)} frases detectadas con qwen3:8b...")
res = subprocess.check_output(["ollama", "run", "qwen3:8b", "--hidethinking", prompt], text=True)
plan = json.loads(res[res.find("{"):res.rfind("}")+1])

mapa = {f["id"]: f for f in frases}
seleccion, total = [], 0.0
for fid in plan.get("ids", []):
    fid = int(fid)
    if fid in mapa and not any(s["id"] == fid for s in seleccion):
        if total + mapa[fid]["dur"] <= 48.0:
            seleccion.append(mapa[fid])
            total += mapa[fid]["dur"]

with open("gym_desde_cero/plan_gym.json", "w", encoding="utf-8") as out_f:
    json.dump({"seleccion": seleccion, "plan": plan}, out_f, indent=2, ensure_ascii=False)

print(f"\n=== GUION Y DISEÑO SONORO PROPUESTO ({round(total, 1)}s) ===")
print("Música de fondo:", plan.get("musica", "Ninguna"))
print("SFX Inicio:", plan.get("sfx_inicio", "Ninguno"))
print("SFX Clímax:", plan.get("sfx_climax", "Ninguno"))
print("SFX Remate:", plan.get("sfx_remate", "Ninguno"))
print("\nEscenas elegidas:")
for i, s in enumerate(seleccion, 1):
    print(f"  {i}. [{os.path.basename(s["archivo"])} | {s["dur"]}s] {s["texto"]}")
