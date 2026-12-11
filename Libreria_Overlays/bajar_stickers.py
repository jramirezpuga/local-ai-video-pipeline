import os, sys, json, subprocess

OUT_DIR = os.path.expanduser("~/Documents/Videos_Claudio/Libreria_Overlays")
CAT_PATH = os.path.join(OUT_DIR, "catalogo.json")

# Si pasas argumentos: python3 bajar_stickers.py "nombre_archivo" "busqueda o url" "descripcion" "animacion"
# Si no pasas argumentos, descarga un paquete inicial de stickers de GIPHY
paquete = []
if len(sys.argv) >= 3:
    nombre = sys.argv[1] if sys.argv[1].endswith(".gif") else f"{sys.argv[1]}.gif"
    query = sys.argv[2]
    desc = sys.argv[3] if len(sys.argv) >= 4 else nombre.replace("_", " ")
    anim = sys.argv[4] if len(sys.argv) >= 5 else "pop"
    paquete.append((nombre, query, desc, anim))
else:
    paquete = [
        ("gym_fuego_animado.gif", "https://giphy.com/stickers/fire-flame-transparent-l0HlNaQ6gWfllcjDO", "Llamas de fuego intenso para esfuerzo maximo", "pop"),
        ("humor_calavera_risa.gif", "https://giphy.com/stickers/skull-laughing-dead-3o7TKsQ8UQ4l4LhGz6", "Calavera de risa o muerte tras ejercicio pesado", "pop"),
        ("vlog_flecha_neon.gif", "https://giphy.com/stickers/arrow-neon-pointing-xT9IgzoKnwFNmISR8I", "Flecha neon llamativa para senalar algo clave", "deslizar"),
        ("humor_explosion_mente.gif", "https://giphy.com/stickers/mind-blown-explosion-l0IylOPCNkiqOgMyA", "Explosion mental por sorpresa o dato impactante", "pop"),
        ("gym_bateria_baja.gif", "https://giphy.com/stickers/low-battery-tired-3o7btPCcdNniyf0ArS", "Bateria agotada o sin energia al final de la rutina", "latido"),
    ]

catalogo = json.load(open(CAT_PATH, encoding="utf-8")) if os.path.exists(CAT_PATH) else []
registrados = {item["archivo"] for item in catalogo}

for nombre, fuente, desc, anim in paquete:
    destino = os.path.join(OUT_DIR, nombre)
    raw = os.path.join(OUT_DIR, f"_tmp_{nombre}")
    print(f"Descargando {nombre}...")
    res = subprocess.run([
        "yt-dlp", "-o", raw, fuente, "--quiet", "--no-warnings"
    ])
    if res.returncode == 0 and os.path.exists(raw):
        # Convertir a GIF optimizado manteniendo canal alfa (transparencia)
        subprocess.run([
            "ffmpeg", "-y", "-i", raw,
            "-vf", "fps=24,scale=540:-1:flags=lanczos,split[s0][s1];[s0]palettegen=reserve_transparent=1[p];[s1][p]paletteuse=alpha_threshold=128",
            destino
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.remove(raw)
        if os.path.exists(destino) and os.path.getsize(destino) > 500:
            if nombre not in registrados:
                catalogo.append({
                    "archivo": nombre,
                    "categoria": nombre.split("_")[0] if "_" in nombre else "general",
                    "descripcion": desc,
                    "animacion_recomendada": anim
                })
                registrados.add(nombre)
            print(f"  ✓ Guardado: {nombre}")
    else:
        if os.path.exists(raw): os.remove(raw)
        print(f"  ✗ No se pudo bajar directo de esa URL (puedes guardarlo manual desde el navegador)")

with open(CAT_PATH, "w", encoding="utf-8") as f:
    json.dump(catalogo, f, indent=2, ensure_ascii=False)
print(f"\n✓ Catálogo actualizado ({len(catalogo)} elementos en total).")
