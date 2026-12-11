import os, json, subprocess

out_dir = os.path.expanduser("~/Documents/Videos_Claudio/Libreria_Overlays")
tmp_txt = "/tmp/ov_badge_txt.txt"

items = [
    ("gym_modo_bestia.png", "MODO BESTIA", "#ea580c", "Esfuerzo maximo o levantando mucho peso", "pop"),
    ("gym_alerta_calambre.png", "ALERTA DE CALAMBRE", "#dc2626", "Sufrimiento muscular, temblor o serie pesada", "latido"),
    ("gym_rip_piernas.png", "R.I.P. PIERNAS", "#18181b", "Agotamiento extremo tras prensa, hack o sentadilla", "deslizar"),
    ("gym_sobrevivimos.png", "PRUEBA SUPERADA", "#16a34a", "Cierre exitoso del entrenamiento", "pop"),
    ("gym_sin_excusas.png", "SIN EXCUSAS", "#2563eb", "Motivacion y constancia en el gym", "deslizar"),
    ("humor_mentira.png", "SPOILER: ERA MENTIRA", "#dc2626", "Contraste comico cuando lo dicho no se cumple", "pop"),
    ("humor_plot_twist.png", "PLOT TWIST", "#7c3aed", "Giro inesperado o sorpresa en la historia", "pop"),
    ("humor_error_404.png", "ERROR 404: ENERGIA", "#18181b", "Cansancio fisico o quedarse sin pila", "latido"),
    ("humor_dato_real.png", "100% REAL NO FAKE", "#059669", "Confirmacion sarcastica o verdad incomoda", "deslizar"),
    ("vlog_pov.png", "POV: EL PROCESO", "#0f172a", "Inicio de vlog o toma en primera persona", "deslizar"),
    ("vlog_tip_clave.png", "DATO CLAVE", "#d97706", "Consejo importante o truco util", "pop"),
    ("vlog_resultado.png", "EL RESULTADO FINAL", "#16a34a", "Mostrar el antes y despues o logro final", "pop"),
    ("autos_alerta_motor.png", "CHECK ENGINE", "#dc2626", "Falla mecanica, gasto inesperado o susto con el vehiculo", "latido"),
    ("autos_modo_sport.png", "MODO SPORT", "#ea580c", "Aceleracion, ruta en moto o manejo deportivo", "deslizar"),
    ("tech_automatizado.png", "100% AUTOMATIZADO", "#2563eb", "Scripts, IA local o ahorro de tiempo con codigo", "pop"),
    ("finanzas_alerta_gasto.png", "ALERTA DE GASTO", "#b91c1c", "Compras impulsivas o impacto al presupuesto", "latido"),
]

catalogo = []
for archivo, texto, color, desc, anim in items:
    with open(tmp_txt, "w", encoding="utf-8") as tf:
        tf.write(texto)
    salida = os.path.join(out_dir, archivo)
    vf = (
        f"drawbox=x=6:y=6:w=608:h=118:color=white@0.95:t=fill,"
        f"drawbox=x=12:y=12:w=596:h=106:color={color}@0.95:t=fill,"
        f"drawtext=textfile={tmp_txt}:expansion=none:fontcolor=white:fontsize=36:x=(w-text_w)/2:y=(h-text_h)/2"
    )
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=black@0.0:s=620x130,format=rgba",
        "-vf", vf, "-frames:v", "1", salida
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    catalogo.append({
        "archivo": archivo,
        "categoria": archivo.split("_")[0],
        "descripcion": desc,
        "animacion_recomendada": anim
    })

if os.path.exists(tmp_txt):
    os.remove(tmp_txt)

with open(os.path.join(out_dir, "catalogo.json"), "w", encoding="utf-8") as f:
    json.dump(catalogo, f, indent=2, ensure_ascii=False)

print(f"✓ Libreria creada con {len(catalogo)} overlays + catalogo.json")
