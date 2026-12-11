import os, sys
from PIL import Image, ImageDraw, ImageFont

img_in = sys.argv[1] if len(sys.argv) > 1 else "fotos_crudos/swift_sport.jpg"
img_out = sys.argv[2] if len(sys.argv) > 2 else "portadas/portada_swift_hud.png"

W, H = 1080, 1920  # Formato vertical 9:16 para TikTok / Shorts

if os.path.exists(img_in):
    base = Image.open(img_in).convert("RGBA")
    ratio = max(W / base.width, H / base.height)
    base = base.resize((int(base.width * ratio), int(base.height * ratio)), Image.Resampling.LANCZOS)
    left, top = (base.width - W) // 2, (base.height - H) // 2
    base = base.crop((left, top, left + W, top + H))
else:
    base = Image.new("RGBA", (W, H), (15, 23, 42, 255))

overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw_ov = ImageDraw.Draw(overlay)
for y in range(H):
    if y < 480:
        draw_ov.line([(0, y), (W, y)], fill=(10, 12, 18, int(215 * (1 - y / 480))))
    elif y > 960:
        draw_ov.line([(0, y), (W, y)], fill=(10, 12, 18, int(235 * ((y - 960) / (H - 960)))))

canvas = Image.alpha_composite(base, overlay)
draw = ImageDraw.Draw(canvas)

def cargar_fuente(size, bold=True):
    for r in [
        "/System/Library/Fonts/Supplemental/Impact.ttf" if bold else "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc"
    ]:
        if os.path.exists(r):
            return ImageFont.truetype(r, size)
    return ImageFont.load_default()

AMARILLO, BLANCO, PANEL = (250, 204, 21, 255), (248, 250, 252, 255), (15, 23, 42, 220)

draw.rectangle([60, 110, 440, 165], fill=AMARILLO)
draw.text((80, 118), "CLASS: HOT HATCH", fill=(10, 12, 18, 255), font=cargar_fuente(34, True))
draw.text((60, 185), "SUZUKI SWIFT SPORT", fill=BLANCO, font=cargar_fuente(86, True))
draw.text((60, 285), "1.4L BOOSTERJET TURBO • CALIDAD-PRECIO", fill=AMARILLO, font=cargar_fuente(40, False))

panel_x0, panel_y0, panel_x1, panel_y1 = 60, 1080, W - 60, 1790
draw.rounded_rectangle([panel_x0, panel_y0, panel_x1, panel_y1], radius=24, fill=PANEL, outline=AMARILLO, width=3)

stats = [
    ("POTENCIA (HP)",   "138 HP @ 5,500 rpm",     0.74),
    ("TORQUE",          "170 lb-pie (230 Nm)",    0.82),
    ("PESO PLUMA",      "970 kg (7.0 kg/HP)",     0.95),
    ("TOP SPEED",       "210 km/h (0-100: 8.0s)", 0.78),
    ("TRACCIÓN",        "FWD • Manual 6 Vel.",    0.85),
    ("CALIDAD-PRECIO",  "~$375k - $445k MXN",     0.98),
]

y_cursor = panel_y0 + 40
bar_x0, bar_w = panel_x0 + 40, (panel_x1 - panel_x0) - 80

for etiqueta, valor, pct in stats:
    draw.text((bar_x0, y_cursor), etiqueta, fill=AMARILLO, font=cargar_fuente(34, True))
    bbox = draw.textbbox((0, 0), valor, font=cargar_fuente(34, False))
    draw.text((bar_x0 + bar_w - (bbox[2] - bbox[0]), y_cursor), valor, fill=BLANCO, font=cargar_fuente(34, False))
    by = y_cursor + 46
    draw.rounded_rectangle([bar_x0, by, bar_x0 + bar_w, by + 18], radius=9, fill=(51, 65, 85, 255))
    draw.rounded_rectangle([bar_x0, by, bar_x0 + int(bar_w * pct), by + 18], radius=9, fill=AMARILLO)
    y_cursor += 110

os.makedirs(os.path.dirname(img_out) or ".", exist_ok=True)
canvas.convert("RGB").save(img_out, quality=95)
print(f"✓ Portada HUD vertical generada: {img_out}")
