import os, json, urllib.request, subprocess

OUT_DIR = os.path.expanduser("~/Documents/Videos_Claudio/Libreria_Overlays")
CAT_PATH = os.path.join(OUT_DIR, "catalogo.json")
os.makedirs(OUT_DIR, exist_ok=True)

links = [
    ("gym_gif_01.gif", "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExdmQ4ZHltNDBvM2RlZmhiZnhhbmhidXNqNGx2MDRmeTc1Y3c4aG45byZlcD12MV9naWZzX3NlYXJjaCZjdD1n/V1Z9lxeXHF2c8/giphy.gif", "Reaccion animada de gimnasio o entrenamiento 1", "pop"),
    ("gym_gif_02.gif", "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExdmQ4ZHltNDBvM2RlZmhiZnhhbmhidXNqNGx2MDRmeTc1Y3c4aG45byZlcD12MV9naWZzX3NlYXJjaCZjdD1n/T3z2Ydux9KI5q/giphy.gif", "Reaccion animada de gimnasio o entrenamiento 2", "pop"),
    ("gym_gif_03.gif", "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExdXdpOHV6eHcyeGZsdWpjemRiNmI5bmhrNWxibjVzYXJ0dmZhbm1ueiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/lOqNS2HUyN8OJV0CuF/giphy.gif", "Animacion gym o humor 3", "pop"),
    ("gym_gif_04.gif", "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExdXdpOHV6eHcyeGZsdWpjemRiNmI5bmhrNWxibjVzYXJ0dmZhbm1ueiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/zR742ZPPvZqDzmyyWT/giphy.gif", "Animacion gym o humor 4", "deslizar"),
    ("gym_gif_05.gif", "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExdXdpOHV6eHcyeGZsdWpjemRiNmI5bmhrNWxibjVzYXJ0dmZhbm1ueiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/FGiavUwla7m1ppSsnu/giphy.gif", "Animacion gym o humor 5", "pop"),
    ("gym_gif_06.gif", "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExdXdpOHV6eHcyeGZsdWpjemRiNmI5bmhrNWxibjVzYXJ0dmZhbm1ueiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/5VFlaiUM8u8G9Tv9xO/giphy.gif", "Animacion gym o humor 6", "latido"),
    ("gym_gif_07.gif", "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExdXdpOHV6eHcyeGZsdWpjemRiNmI5bmhrNWxibjVzYXJ0dmZhbm1ueiZlcD12MV9naWZzX3NlYXJjaCZjdD1n/Nf9kT8LvdkkStAMGEp/giphy.gif", "Animacion gym o humor 7", "pop"),
    ("humor_gif_08.gif", "https://media.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3enVydWxqNW90MzRreG9kajRpeGZyejdjdHhvZ2ZyYmV6NzJzd2lmaSZlcD12MV9naWZzX3NlYXJjaCZjdD1n/28lD3EFJO7bO24LKS3/giphy.gif", "Reaccion comica animada 8", "pop"),
    ("humor_gif_09.gif", "https://media.giphy.com/media/v1.Y2lkPWVjZjA1ZTQ3enVydWxqNW90MzRreG9kajRpeGZyejdjdHhvZ2ZyYmV6NzJzd2lmaSZlcD12MV9naWZzX3NlYXJjaCZjdD1n/gZBOUWihEbc65J4qlA/giphy.gif", "Reaccion comica animada 9", "deslizar"),
]

catalogo = json.load(open(CAT_PATH, encoding="utf-8")) if os.path.exists(CAT_PATH) else []
registrados = {item["archivo"] for item in catalogo}
headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}

for nombre, url, desc, anim in links:
    destino = os.path.join(OUT_DIR, nombre)
    raw = os.path.join(OUT_DIR, f"_tmp_{nombre}")
    print(f"Descargando {nombre}...")
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp, open(raw, "wb") as out_f:
            out_f.write(resp.read())

        # Re-codificar a GIF limpio a 24fps y 520px de ancho conservando canal alfa
        subprocess.run([
            "ffmpeg", "-y", "-i", raw,
            "-vf", "fps=24,scale=520:-1:flags=lanczos,split[s0][s1];[s0]palettegen=reserve_transparent=1[p];[s1][p]paletteuse=alpha_threshold=128",
            destino
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        if os.path.exists(destino) and os.path.getsize(destino) > 1000:
            if nombre not in registrados:
                catalogo.append({
                    "archivo": nombre,
                    "categoria": nombre.split("_")[0],
                    "descripcion": desc,
                    "animacion_recomendada": anim
                })
                registrados.add(nombre)
            print(f"  ✓ Guardado y catalogado: {nombre}")
    except Exception as e:
        print(f"  ✗ Error con {nombre}: {e}")
    finally:
        if os.path.exists(raw):
            os.remove(raw)

with open(CAT_PATH, "w", encoding="utf-8") as f:
    json.dump(catalogo, f, indent=2, ensure_ascii=False)

print(f"\n✓ Listo: {len(catalogo)} overlays disponibles en {OUT_DIR}")
