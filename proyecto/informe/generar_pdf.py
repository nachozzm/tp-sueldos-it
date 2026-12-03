"""Genera el PDF del informe (informe + apéndice) en la raíz del repositorio, a partir de los .md.

Usa Firefox en modo headless a través de geckodriver (vienen con Firefox en Ubuntu),
así no hay que instalar nada más. Correr desde la raíz del repositorio:
    python proyecto/informe/generar_apendice.py
    python proyecto/informe/generar_pdf.py
"""
import base64
import shutil
import socket
import subprocess
import time
from pathlib import Path

import markdown
import requests

CARPETA = Path(__file__).resolve().parent
HTML_TMP = CARPETA / "_informe_pdf.html"      # tiene que estar acá para que anden las imágenes
SALIDA = CARPETA.parent.parent / "Informe_TP_Sueldos_IT.pdf"   # raíz del repositorio

CSS = """
@page { size: A4; margin: 2cm 2cm 2cm 2cm; }
body { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111; }
h1 { font-size: 18pt; margin: 0 0 6pt 0; }
h2 { font-size: 13.5pt; margin: 18pt 0 6pt 0; border-bottom: 1px solid #999; padding-bottom: 2pt;
     break-after: avoid; }
p, li { text-align: left; }
table { border-collapse: collapse; margin: 8pt 0; font-size: 9.5pt; break-inside: avoid; }
th, td { border: 1px solid #888; padding: 3pt 6pt; vertical-align: top; }
th { background: #eee; }
img { max-width: 100%; max-height: 10cm; display: block; margin: 8pt auto; }
p:has(> img) { break-inside: avoid; }   /* que los gráficos no queden cortados entre páginas */
code { font-family: "DejaVu Sans Mono", monospace; font-size: 9pt; background: #f3f3f3; padding: 0 2pt; }
pre { background: #f3f3f3; padding: 6pt; font-size: 9pt; }
hr { border: none; border-top: 1px solid #bbb; margin: 12pt 0; }
.salto { break-before: page; }
.apendice p { margin: 4pt 0; }
.apendice ul { margin: 0 0 8pt 0; }
"""


def md_a_html(ruta):
    texto = ruta.read_text(encoding="utf-8")
    return markdown.markdown(texto, extensions=["tables", "fenced_code", "sane_lists"])


def puerto_libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    cuerpo = md_a_html(CARPETA / "informe.md")
    apendice = md_a_html(CARPETA / "apendice_problemas.md")
    html = (f"<!doctype html><html lang='es'><head><meta charset='utf-8'>"
            f"<title>Informe TP</title><style>{CSS}</style></head><body>"
            f"{cuerpo}<div class='salto apendice'>{apendice}</div></body></html>")
    HTML_TMP.write_text(html, encoding="utf-8")

    geckodriver = shutil.which("geckodriver") or shutil.which("firefox.geckodriver")
    assert geckodriver, "No se encontró geckodriver (viene con Firefox)"
    puerto = puerto_libre()
    proceso = subprocess.Popen([geckodriver, "--port", str(puerto)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{puerto}"
    try:
        for _ in range(50):
            try:
                requests.get(url + "/status", timeout=1)
                break
            except requests.ConnectionError:
                time.sleep(0.2)
        sesion = requests.post(url + "/session", json={"capabilities": {"alwaysMatch": {
            "moz:firefoxOptions": {"args": ["-headless"]}}}}, timeout=60).json()["value"]["sessionId"]
        base = f"{url}/session/{sesion}"
        requests.post(base + "/url", json={"url": HTML_TMP.as_uri()}, timeout=60)
        time.sleep(1)
        pdf = requests.post(base + "/print", json={
            "page": {"width": 21.0, "height": 29.7},
            "margin": {"top": 0, "bottom": 0, "left": 0, "right": 0},   # los márgenes los pone el CSS
            "background": True, "shrinkToFit": False}, timeout=120).json()["value"]
        SALIDA.write_bytes(base64.b64decode(pdf))
        requests.delete(base, timeout=30)
    finally:
        HTML_TMP.unlink(missing_ok=True)
        try:
            requests.delete(url + "/shutdown", timeout=5)   # geckodriver se cierra solo
        except requests.RequestException:
            pass
        try:
            proceso.terminate()
        except PermissionError:   # el geckodriver de snap no deja mandarle señales
            pass
    print("PDF generado:", SALIDA.name)


if __name__ == "__main__":
    main()
