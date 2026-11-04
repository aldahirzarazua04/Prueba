# Convierte el notebook unido a un .py estilo Colab (# %% por celda; markdown como comentarios).
# Uso: python3 -I exportar_py.py TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.ipynb TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.py
import ast, sys, nbformat
nb = nbformat.read(sys.argv[1], 4)
NO_ENVOLVER = {"print", "predecir", "display"}
out = ['# -*- coding: utf-8 -*-',
       '"""TI3002C · Etapa 5 — Código ML · DanuStore (Equipo 6, Nexxus Consulting)',
       '',
       'Versión .py del notebook TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.ipynb.',
       'Parte A: Modelos de Clustering (Aldahir Zarazúa Núñez). Parte B: Modelos de Clasificación (Javier Alejandro Padilla Matus).',
       'En Colab: subir este archivo y ejecutarlo con  %run TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.py',
       'o copiar cada bloque "# %%" en una celda. Fuera de Colab, el CSV mensual debe estar en la misma carpeta.',
       '"""', '', 'from IPython.display import display', '']
for c in nb.cells:
    if c.cell_type == "markdown":
        out.append("# %% [markdown]")
        out += [("# " + l).rstrip() for l in c.source.split("\n")]
        out.append("")
        continue
    src = c.source.replace("!pip install adjustText -q\n",
        "import subprocess, sys\n"
        "try:\n    import adjustText\n"
        "except ImportError:\n    subprocess.run([sys.executable, '-m', 'pip', 'install', 'adjustText', '-q'], check=True)\n")
    assert "!" not in [l.strip()[:1] for l in src.split("\n")], src[:80]
    arbol = ast.parse(src)
    if arbol.body and isinstance(arbol.body[-1], ast.Expr):
        e = arbol.body[-1].value
        nombre = getattr(getattr(e, "func", None), "id", None) or getattr(getattr(e, "func", None), "attr", None)
        es_plt = isinstance(getattr(e, "func", None), ast.Attribute) and getattr(e.func.value, "id", "") == "plt"
        if not (isinstance(e, ast.Call) and (nombre in NO_ENVOLVER or es_plt)):
            lineas = src.split("\n")
            ini, fin = arbol.body[-1].lineno - 1, arbol.body[-1].end_lineno
            expr = "\n".join(lineas[ini:fin])
            src = "\n".join(lineas[:ini] + ["display(" + expr + ")"] + lineas[fin:])
    ast.parse(src)
    out += ["# %%", src, ""]
open(sys.argv[2], "w").write("\n".join(out))
