import os, subprocess, glob

html_files = glob.glob("*.html")
if not html_files:
    print("Guarda primero check5_arquitectura_video_ia.html dentro de youtube_pipeline/")
    raise SystemExit(1)

html_path = os.path.abspath(html_files[0])
print(f"Convirtiendo diapositivas de {os.path.basename(html_path)} a PNG 1920x1080...")

# Usando Playwright (si está instalado) o Chrome headless para capturar cada .slide-container limpio
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=1.5)
        page.goto(f"file://{html_path}")
        page.wait_for_timeout(1000)
        slides = page.locator(".slide-container")
        count = slides.count()
        for i in range(count):
            out_png = f"slides_png/slide_{i+1:02d}.png"
            slides.nth(i).screenshot(path=out_png)
            print(f"  ✓ {out_png}")
        browser.close()
except ImportError:
    print("Instalando playwright rápido para renderizar las diapositivas...")
    subprocess.run(["pip", "install", "playwright"], check=True)
    subprocess.run(["playwright", "install", "chromium"], check=True)
    os.execvp("python3", ["python3", __file__])
