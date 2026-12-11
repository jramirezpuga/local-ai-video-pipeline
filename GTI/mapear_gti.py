import os, glob, json, subprocess

archivos = sorted(os.listdir("imagenesGTI"))
archivos = [f for f in archivos if f.lower().endswith((".jpg", ".jpeg", ".png", ".mp4"))]

lista_txt = "\n".join([f"[{i}] {nombre}" for i, nombre in enumerate(archivos)])

prompt = f"""Tienes estas {len(archivos)} imágenes para un TikTok sobre el Volkswagen Golf GTI:
{lista_txt}

Asigna los índices más adecuados (puedes poner 1 o 2 índices por escena para que haya variedad visual) a estas 7 escenas del guion:
1: Gancho inicial (Imagen estilo videojuego del Golf GTI, normalmente Gemini_Generated_Image o shot épico inicial)
2: Motor EA888 2.0 Turbo y potencia (renders 3D técnicos de motor / cutaway / estudio)
3: Top Speed 285 km/h y conducción rápida (POV del conductor / velocímetro / acción nocturna)
4: Pros y costo-beneficio (GTI rodando en pista o calle de noche, tomas cinematográficas)
5: Contras: Caja DSG delicada (cutaway de transmisión dual-clutch / interior / palanca)
6: Bomba de agua y tracción delantera patinando (otro render técnico cutaway o toma de llantas/acción)
7: Cierre / CTA (vuelta a la imagen estilo videojuego o toma final del GTI)

Responde UNICAMENTE un JSON válido con las llaves "1" a "7" y listas de índices enteros. Ejemplo:
{{"1": [14], "2": [0, 8], "3": [12, 11], "4": [1, 3], "5": [9], "6": [6, 5], "7": [14]}}"""

print("Analizando los nombres completos de tus 15 imágenes...")
for i, a in enumerate(archivos):
    print(f"  [{i}] {a}")

res = subprocess.check_output(["ollama", "run", "qwen3:8b", "--hidethinking", prompt], text=True)
inicio_json = res.find("{")
fin_json = res.rfind("}") + 1
mapa = json.loads(res[inicio_json:fin_json])

with open("mapa_escenas.json", "w", encoding="utf-8") as f:
    json.dump({"archivos": archivos, "mapa": mapa}, f, indent=2, ensure_ascii=False)

print("\n=== ASIGNACIÓN PROPUESTA POR LA IA ===")
for k in sorted(mapa.keys()):
    nombres = [archivos[idx] for idx in mapa[k] if idx < len(archivos)]
    print(f"Escena {k}: {nombres}")
