"""Empaqueta cada tablero en un solo .html autocontenido (estilos, código, datos y ECharts adentro).

Uso: python scripts/empaquetar.py [url_tablero_1] [url_tablero_2]
- Sin argumentos: crea dist/DanuStore_Tablero1_Descriptivo.html y dist/DanuStore_Tablero2_MachineLearning.html,
  enlazados entre sí por nombre de archivo (abren con doble clic, sin internet).
- Con las dos URL: además crea dist/artifact/ con versiones enlazadas a esas URL.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIST = os.path.join(ROOT, "dist")
OUT1, OUT2 = "DanuStore_Tablero1_Descriptivo.html", "DanuStore_Tablero2_MachineLearning.html"


def leer(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def script(rel):
    return "<script>\n" + leer(rel).replace("</script", "<\\/script") + "\n</script>"


def empaquetar(src, link1, link2):
    html = leer(src)
    reemplazos = {
        '<link rel="stylesheet" href="assets/danu.css">': "<style>\n" + leer("assets/danu.css") + "\n</style>",
        '<script src="https://cdnjs.cloudflare.com/ajax/libs/echarts/5.5.0/echarts.min.js"></script>': script("vendor/echarts-5.5.0.min.js"),
        '<script src="data/danustore_data.js"></script>': script("data/danustore_data.js"),
        '<script src="assets/danu-common.js"></script>': script("assets/danu-common.js"),
        'href="tablero_descriptivo.html"': f'href="{link1}"',
        'href="tablero_machine_learning.html"': f'href="{link2}"',
    }
    for a, b in reemplazos.items():
        if a not in html:
            raise SystemExit(f"No se encontró en {src}: {a}")
        html = html.replace(a, b)
    return html


def escribir(ruta, texto):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(texto)
    print(f"{ruta}  ({os.path.getsize(ruta) / 1e6:.2f} MB)")


escribir(os.path.join(DIST, OUT1), empaquetar("tablero_descriptivo.html", OUT1, OUT2))
escribir(os.path.join(DIST, OUT2), empaquetar("tablero_machine_learning.html", OUT1, OUT2))

if len(sys.argv) == 3:
    # Versión para Artifacts: sin las 4 primeras líneas (doctype/html/meta) ni el </html> final
    for src, out in [("tablero_descriptivo.html", OUT1), ("tablero_machine_learning.html", OUT2)]:
        lineas = empaquetar(src, sys.argv[1], sys.argv[2]).split("\n")
        cuerpo = "\n".join(lineas[4:]).rstrip()
        if cuerpo.endswith("</html>"):
            cuerpo = cuerpo[: -len("</html>")]
        escribir(os.path.join(DIST, "artifact", out), cuerpo)
