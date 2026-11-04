# Une los dos avances de la Etapa 5 del Equipo 6 (DanuStore) en un solo notebook, sin mezclar los análisis:
#   Parte A = notebook de Aldahir Zarazúa Núñez (Modelos de Clustering: K-means y jerárquico), completo y en su orden.
#   Parte B = notebook de Javier Alejandro Padilla Matus (Árbol de Decisión y Red Neuronal), completo y en su orden.
# Lo único que se comparte es una celda inicial de librerías y carga de datos (sección 0), para que todo corra de corrido.
# Las celdas de código se copian tal cual; solo se cambia lo indispensable para que funcionen juntas (ver CAMBIOS_CODIGO).
# Uso: python3 -I unir_notebooks.py originales/Aldahir.ipynb originales/Javier.ipynb salida.ipynb
import sys
import nbformat as nbf

aldahir = nbf.read(sys.argv[1], as_version=4)
javier = nbf.read(sys.argv[2], as_version=4)


def src(nb, i):
    return nb.cells[i].source


def reemplazar(texto, cambios, donde):
    for viejo, nuevo in cambios:
        n = texto.count(viejo)
        if n != 1:
            raise ValueError(f"{donde}: se esperaba 1 coincidencia y hay {n}: {viejo[:70]!r}")
        texto = texto.replace(viejo, nuevo)
    return texto


md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell
celdas = []

# =====================================================================================================
# 0. PORTADA Y CONFIGURACIÓN COMÚN
# =====================================================================================================
celdas.append(md(r"""# TI3002C · Etapa 5 — Código ML · DanuStore

**Equipo 6 · Nexxus Consulting**

| Integrante | Matrícula | Parte del notebook |
|---|---|---|
| Aldahir Zarazúa Núñez | A01571549 | **Parte A** · Modelos de Clustering (no supervisado): K-means y Agrupamiento jerárquico |
| Javier Alejandro Padilla Matus | A01571744 | **Parte B** · Modelos de Clasificación (supervisado): Árbol de Decisión y Red Neuronal (MLP) |

**Problemática:** DanuStore acumula inventario de más (sobrestock) en sus combinaciones de producto y región. El equipo lo analiza desde dos enfoques que se presentan **juntos, uno después del otro**, sin mezclar los análisis:

| Parte | Pregunta | Datos | Modelos | Mejor resultado |
|---|---|---|---|---|
| **A. Clustering** | ¿Qué grupos de producto-región existen según su cobertura, precio y stock? | 910 producto-región (promedio de los 24 meses) | K-means vs Jerárquico (3 ajustes cada uno) | K-means C, k = 3 (silueta ≈ 0.352) |
| **B. Clasificación** | ¿Qué nivel de sobrestock (Bajo, Medio, Alto, Crítico) tendrá cada producto-región en los próximos 3 meses? | 19,110 registros producto-región-mes | Árbol de Decisión vs Red Neuronal (3 divisiones) | Red Neuronal, partición 70/30 (F1 macro ≈ 0.818) |

**Cómo ejecutar:** en Google Colab, *Entorno de ejecución → Ejecutar todas*. La sección 0 instala y carga las librerías de las dos partes, monta Google Drive y localiza los archivos de datos. Después, cada parte corre completa y en orden. Las variables de la Parte B (`df`, `X`, `Z`, `datos`, `metricas`, `resultados`, `mejor`, `acciones`, …) **reutilizan nombres** de la Parte A, así que el notebook debe correrse **de arriba hacia abajo**; si se quiere repetir una celda de la Parte A después de correr la Parte B, primero hay que volver a correr la Parte A desde su inicio.

**Archivos de datos** (carpeta del equipo en Drive):
- `data_DanuStore_Equipo6_Mensual.csv` — 21,840 registros (7 regiones × 130 productos × 24 meses, 2024–2025). Lo usan las dos partes.
- `data_DanuStore_Equipo6.csv` — base diaria (≈ 750 MB). Solo la usa el anexo B.11, que lee las primeras 100,000 transacciones; si el archivo no está, el anexo se omite y el resto del notebook corre igual.

**Contenido**

- **0.** Configuración común (librerías, Google Drive y datos)
- **Parte A · Clustering (Aldahir):** A.2 Carga y preparación · A.3 Selección de variables · A.4 Estandarización · A.5 Hiperparámetros · A.6 K-means · A.7 Jerárquico · A.8 Comparación de los 6 ajustes · A.9 Comprobación de hiperparámetros · A.10 Interpretación de los clusters · A.11 Biplot · A.12 Aplicación al Objetivo 1 · A.13 Conclusiones
- **Parte B · Clasificación (Javier):** B.2 Importación de datos · B.3 Exploración y selección de variables · B.4 Preprocesamiento · B.5 Hiperparámetros · B.6 Modelado · B.7 Evaluación · B.8 Predicción (demanda esperada × nivel pronosticado) · B.9 Mejor modelo · B.10 Demo · B.11 Anexo diario · B.12 Conclusiones
- **Conclusiones generales del equipo** y **Referencias**"""))

celdas.append(md(r"""# 0. Configuración común

Esta celda reúne lo que antes estaba repetido al inicio de cada notebook:

- Instala `adjustText` (no viene en Colab; la Parte A la usa en el biplot para que las etiquetas no se encimen).
- Importa **todas** las librerías de las dos partes.
- Monta Google Drive y busca la carpeta de datos. Cada integrante tenía la carpeta con un nombre distinto (`DanuStore Equipo 6` y `Danu Store Equipo 6`), así que se prueban las dos. Fuera de Colab, se buscan los CSV junto al notebook.
- Carga una sola vez la base mensual en `data_DanuStore_Mensual`; cada parte trabaja sobre su propia copia.
- El formato de 3 decimales de las tablas de la Parte A se fija al inicio de la Parte A (A.2) y se restablece al inicio de la Parte B (B.2).
- Define las constantes de la Parte B (`RANDOM_STATE`, `NIVELES`, `COLORES`). La Parte A usa `random_state=123` directamente en sus celdas, igual que en su avance."""))

celdas.append(code(r"""!pip install adjustText -q

import os, sys, warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from adjustText import adjust_text

from scipy.stats import chi2_contingency
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor

from sklearn.base import clone
from sklearn.preprocessing import StandardScaler, label_binarize
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split, GridSearchCV, StratifiedKFold, validation_curve
from sklearn.pipeline import Pipeline
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,
                             roc_curve, confusion_matrix, ConfusionMatrixDisplay)
from sklearn.metrics import silhouette_score, silhouette_samples
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score
from sklearn.metrics import adjusted_rand_score

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")
pd.set_option("display.max_columns", 50)
pd.set_option("display.max_colwidth", 120)

# Constantes de la Parte B
RANDOM_STATE = 42
NIVELES = ["Bajo", "Medio", "Alto", "Crítico"]               # niveles para las clases
COLORES = ["#4C9F70", "#F2C14E", "#F78154", "#D1495B"]

# Google Drive (solo en Colab)
try:
    from google.colab import drive
    drive.mount('/content/drive')
except ImportError:
    print("Fuera de Colab: se buscan los archivos junto al notebook.")

ARCHIVO_MENSUAL = 'data_DanuStore_Equipo6_Mensual.csv'
ARCHIVO_DIARIO = 'data_DanuStore_Equipo6.csv'
CARPETAS = ['/content/drive/MyDrive/DanuStore Equipo 6/',    # carpeta usada en la Parte B
            '/content/drive/MyDrive/Danu Store Equipo 6/',   # carpeta usada en la Parte A
            './']
CARPETA = next((c for c in CARPETAS if os.path.exists(os.path.join(c, ARCHIVO_MENSUAL))), None)
if CARPETA is None:
    raise FileNotFoundError(f"No se encontró {ARCHIVO_MENSUAL} en: {CARPETAS}. Actualiza la lista CARPETAS.")

data_DanuStore_Mensual = pd.read_csv(os.path.join(CARPETA, ARCHIVO_MENSUAL))
RUTA_DIARIO = os.path.join(CARPETA, ARCHIVO_DIARIO)
print("Carpeta de datos:", CARPETA)
print("Base mensual:", data_DanuStore_Mensual.shape, "| Base diaria disponible:", os.path.exists(RUTA_DIARIO))"""))

# =====================================================================================================
# PARTE A — ALDAHIR
# =====================================================================================================
TITULOS_A = {   # índice de celda -> encabezado nuevo (se renumera con el prefijo A.)
    0: "# PARTE A · Modelos de Clustering\n\n*(Autor: Aldahir Zarazúa Núñez · A01571549)*",
    2: None,     # "# 1. Librerías" se reemplaza abajo
}
# Celdas de Aldahir que se omiten porque ya están en la sección 0: 1 (equipo, ya en la portada), 3 (!pip), 4 (imports + drive)
OMITIR_A = {1, 3, 4}

TEXTO_A = {  # correcciones de texto (ortografía y referencias a secciones) en las celdas markdown de Aldahir
    5: [("# 2. Carga y preparación de los datos", "## A.2 Carga y preparación de los datos"),
        ("Cargue el archivo mensual", "Cargué el archivo mensual"),
        ("resumi los 24 meses", "resumí los 24 meses"),
        ("cumplimiento y cobertura", "cumplimiento y cobertura.")],
    7: [("Se hace ahora un renglón por registro, en este caso haciendo producto × región",
         "Ahora se deja un renglón por cada producto × región")],
    10: [("sin valores nulos. la cobertura", "sin valores nulos. La cobertura"),
         ("casi no varia (alrededor de 99.8).", "casi no varía (alrededor de 99.8).")],
    11: [("# 3. Selección de variables", "## A.3 Selección de variables"),
         ("### 3.1 Correlaciones", "### A.3.1 Correlaciones"),
         ("Utilice la correlación", "Utilicé la correlación"),
         ("no todas las relaciones son lineales)", "no todas las relaciones son lineales).")],
    13: [("estan casi 100% relacionadas de forma negativa (≈ -0.99): mientras mas se vende",
          "están casi 100% relacionadas de forma negativa (≈ -0.99): mientras más se vende"),
         ("`esperado_prom` y `stock_prom` tambien estan", "`esperado_prom` y `stock_prom` también están"),
         ("`venta_prom` esta muy relacionada", "`venta_prom` está muy relacionada"),
         ("con las demas.", "con las demás."),
         ("### 3.2 Análisis de PCA", "### A.3.2 Análisis de PCA"),
         ("Aplique un PCA", "Apliqué un PCA"),
         ("explican casi toda la informacion, significa que varias variables dicen lo mismo",
          "explican casi toda la información, significa que varias variables dicen lo mismo.")],
    15: [("de la informacion** de las 9 variables", "de la información** de las 9 variables"),
         ("### 3.3 Variables seleccionadas", "### A.3.3 Variables seleccionadas"),
         ("mostró que la informacion se concentra", "mostró que la información se concentra"),
         ("Ademas, para el Objetivo 1 me interesa que el **tamaño del inventario** tambien",
          "Además, para el Objetivo 1 me interesa que el **tamaño del inventario** también"),
         ("se cuenta dos veces. las variables eliminadas no se pierden: las utilice después",
          "se cuenta dos veces. Las variables eliminadas no se pierden: las utilicé después"),
         ("para **interpretar** los grupos", "para **interpretar** los grupos.")],
    16: [("# 4. Estandarización", "## A.4 Estandarización"),
         ("pesaria mucho más", "pesaría mucho más")],
    18: [("# 5. Hiperparámetros utilizados", "## A.5 Hiperparámetros utilizados"),
         ("utilize **3 hiperparámetros**", "utilicé **3 hiperparámetros**"),
         ("### Modelo 1: K-means", "### A.5.1 Modelo 1: K-means"),
         ("En los tres ajustes utilice `random_state=123`", "En los tres ajustes utilicé `random_state=123`"),
         ("### Modelo 2: Agrupamiento jerárquico", "### A.5.2 Modelo 2: Agrupamiento jerárquico"),
         ("utilizan el **mismo numero de grupos** (de 2 a 10) y las **mismas variables estandarizadas**. además,",
          "utilizan el **mismo número de grupos** (de 2 a 10) y las **mismas variables estandarizadas**. Además,")],
    20: [("# 6. Modelo 1: K-means", "## A.6 Modelo 1: K-means"),
         ("Lo qu ehace un K-means elige", "K-means elige")],
    22: [("y a partir de ahí baja más despacio", "y a partir de ahí baja más despacio."),
         ("(  0.35)", "(≈ 0.35)") if "(  0.35)" in src(aldahir, 22) else ("( 0.35)", "(≈ 0.35)"),
         ("además, 3 grupos", "Además, 3 grupos"),
         ("dan practicamente las mismas curvas", "dan prácticamente las mismas curvas"),
         ("(de aprox 1,720", "(de aprox. 1,720"),
         ("por lo que trabaje con", "por lo que trabajé con"),
         ("(k = 9 y 10)", "(k = 9 y 10).")],
    23: [("# 7. Modelo 2: Agrupamiento jerarquico", "## A.7 Modelo 2: Agrupamiento jerárquico"),
         ("los dos grupos mas parecidos", "los dos grupos más parecidos"),
         ("en el numero de grupos deseado", "en el número de grupos deseado")],
    25: [("las lineas verticales mas largas estan en las ultimas uniones",
          "las líneas verticales más largas están en las últimas uniones")],
    26: [("# 8. Comparación de los 6 ajustes con k = 3", "## A.8 Comparación de los 6 ajustes con k = 3"),
         ("Compare los 6 ajustes", "Comparé los 6 ajustes"),
         ("qué tan bien esta cada punto", "qué tan bien está cada punto"),
         ("(de -1 a 1, **mas alto es mejor**)", "(de -1 a 1, **más alto es mejor**)"),
         ("que tan separados están", "qué tan separados están"),
         ("que tan parecido es cada grupo a su grupo mas cercano (**mas bajo es mejor**).",
          "qué tan parecido es cada grupo a su grupo más cercano (**más bajo es mejor**)."),
         ("gana el de **mayor silueta**", "gana el de **mayor silueta**.")],
    29: [("es el que tiene la silueta mas alta", "es el que tiene la silueta más alta"),
         ("un poco abajo de K-means. los **Jerárquicos B y C**", "un poco abajo de K-means. Los **Jerárquicos B y C**"),
         ("su grupo mas pequeño tiene 48 producto-región, justo arriba del límite de 46",
          "su grupo más pequeño tiene 48 producto-región, justo arriba del límite de 46.")],
    30: [("### 8.1 Comparación visual de las métricas", "### A.8.1 Comparación visual de las métricas"),
         ("ver de forma mas clara cual ajuste fue mejor, grafique", "ver de forma más clara cuál ajuste fue mejor, grafiqué"),
         ("y despues como cambian con distinto numero de grupos", "y después cómo cambian con distinto número de grupos"),
         ("(lineas)", "(líneas)")],
    32: [("**Lo que muestran las graficas:**", "**Lo que muestran las gráficas:**"),
         ("(naranja), la diferencia", "(naranja); la diferencia"),
         ("**Lineas por número de grupos:** las lineas continuas", "**Líneas por número de grupos:** las líneas continuas"),
         ("para casi cualquier numero de grupos, osea que", "para casi cualquier número de grupos, o sea que"),
         ("Tambien se ve que en **k = 3** esta el punto mas alto", "También se ve que en **k = 3** está el punto más alto"),
         ("En Davies-Bouldin con mas grupos", "En Davies-Bouldin con más grupos"),
         ("# 9. Comprobación de los mejores hiperparámetros", "## A.9 Comprobación de los mejores hiperparámetros"),
         ("### 9.1 ¿Cuál ajuste de K-means es mas estable?", "### A.9.1 ¿Cuál ajuste de K-means es más estable?"),
         ("revise si dan", "revisé si dan"),
         ("ajuste C. para comparar dos agrupaciones utilice el **Adjusted Rand Index (ARI)**: 1 significa que son idénticas",
          "ajuste C. Para comparar dos agrupaciones utilicé el **Adjusted Rand Index (ARI)**: 1 significa que son idénticas.")],
    34: [("(ARI arriba de 0.98 con todas las semillas), osea sin importar", "(ARI arriba de 0.98 con todas las semillas), o sea, sin importar"),
         ("forman practicamente", "forman prácticamente"),
         ("es el unico que da", "es el único que da"),
         ("y además es el de mayor silueta por lo que", "y además es el de mayor silueta, por lo que"),
         ("(`init='k-means++'`, `n_init=50`)**", "(`init='k-means++'`, `n_init=50`)**."),
         ("### 9.2 ¿K-means y el jerárquico encuentran los mismos grupos?", "### A.9.2 ¿K-means y el jerárquico encuentran los mismos grupos?")],
    36: [("### 9.3 Centroides del modelo final", "### A.9.3 Centroides del modelo final"),
         ],
    38: [("( 152 dias)", "(≈ 152 días)") if "( 152 dias)" in src(aldahir, 38) else ("152 dias", "152 días"),
         ("(359 dias", "(≈ 359 días"),
         ("tiene poco inventario pero aun asi es demasiado", "tiene poco inventario, pero aun así es demasiado"),
         ("precio alto ( 155)", "precio alto (≈ 155)") if "precio alto ( 155)" in src(aldahir, 38) else ("( 155)", "(≈ 155)"),
         ("En la sección 10 los reordené", "En la sección A.10 los reordené"),
         ("promedios de la sección 10", "promedios de la sección A.10"),
         ("### 9.4 Resumen de hiperparámetros seleccionados", "### A.9.4 Resumen de hiperparámetros seleccionados")],
    39: [("# 10. Interpretación de los clusters", "## A.10 Interpretación de los clusters"),
         ("Asigne a cada producto-región", "Asigné a cada producto-región"),
         ("el de mejor rotacion y el cluster 2 el de peor rotacion. despues les puse nombre",
          "el de mejor rotación y el cluster 2 el de peor rotación. Después les puse nombre"),
         ("mas de 180 = sobrestock).", "más de 180 = sobrestock).")],
    41: [("### 10.1 Tamaño de cada cluster", "### A.10.1 Tamaño de cada cluster"),
         ("Primero revisé cuantos", "Primero revisé cuántos")],
    43: [("es el mas grande", "es el más grande"),
         ("tienen sobrestock**\n", "tienen sobrestock**.\n"),
         ("### 10.2 Perfil de cada cluster (mapa de calor)", "### A.10.2 Perfil de cada cluster (mapa de calor)"),
         ("en comparacion con los demás grupos", "en comparación con los demás grupos"),
         ("Incluí tambien las variables", "Incluí también las variables")],
    45: [("a las que mas inventario se envía. aunque las ventas", "a las que más inventario se envía. Aunque las ventas"),
         ("si resumen el comportamiento de venta", "sí resumen el comportamiento de venta."),
         ("lo que mas lo distingue", "lo que más lo distingue"),
         ("las ventas mas inestables", "las ventas más inestables"),
         ("lo poco que vende", "lo poco que vende."),
         ("### 10.3 Distribución de las variables por cluster (boxplots)", "### A.10.3 Distribución de las variables por cluster (boxplots)")],
    47: [("es el grupo que mejor vende", "es el grupo que mejor vende."),
         ("tiene precios **mucho mas altos**", "tiene precios **mucho más altos**"),
         ("### 10.4 Región y categoría de cada cluster", "### A.10.4 Región y categoría de cada cluster"),
         ("Revisé que porcentaje de cada cluster pertenece a cada región y a cada categoria",
          "Revisé qué porcentaje de cada cluster pertenece a cada región y a cada categoría")],
    49: [("el **cluster 0** esta formado", "el **cluster 0** está formado"),
         ("que son los productos con mayor precio", "que son los productos con mayor precio."),
         ("**la región es lo que mas separa", "**la región es lo que más separa"),
         ("### 10.5 Calidad de cada cluster (silueta por observación)", "### A.10.5 Calidad de cada cluster (silueta por observación)"),
         ("indica que esta en la frontera y se parece más a otro grupo.", "indica que está en la frontera y se parece más a otro grupo.")],
    51: [("(silueta promedio = 0.39)", "(silueta promedio ≈ 0.39)"),
         ("y casi no tienen valores negativos", "y casi no tienen valores negativos."),
         ("es el menos definido (= 0.24) y es donde estan casi todos los negativos (13) ya que reúne",
          "es el menos definido (≈ 0.24) y es donde están casi todos los negativos (13), ya que reúne"),
         ("con coberturas muy distintas", "con coberturas muy distintas."),
         ("(= 2%) tienen silueta negativa**, osea casi todos están claramente ubicados en su grupo",
          "(≈ 2%) tienen silueta negativa**, o sea, casi todos están claramente ubicados en su grupo."),
         ("### 10.6 Resumen: ¿qué significa cada cluster?", "### A.10.6 Resumen: ¿qué significa cada cluster?"),
         ("el problema es mucho mas grave", "el problema es mucho más grave")],
    52: [("# 11. Visualización con biplot (PCA)", "## A.11 Visualización con biplot (PCA)"),
         ("y desarrolle un **biplot**,  Cada punto", "y desarrollé un **biplot**. Cada punto")],
    54: [("hacia la izquierda", "hacia la izquierda."),
         ("En la grafica del jerarquico", "En la gráfica del jerárquico"),
         ("está mas mezclada, lo que explica el ARI de ≈ 0.66 de la sección 9.2.",
          "está más mezclada, lo que explica el ARI de ≈ 0.66 de la sección A.9.2.")],
    55: [("# 12. Aplicación al Objetivo 1 (Inventario)", "## A.12 Aplicación al Objetivo 1 (Inventario)"),
         ("Para cada grupo propuse una accion y estimé", "Para cada grupo propuse una acción y estimé"),
         ("× precio). como la base no incluye", "× precio). Como la base no incluye"),
         ],
    58: [("es el que mas dinero tiene detenido (≈ 37%), a pesar de ser el grupo mas pequeño",
          "es el que más dinero tiene detenido (≈ 37%), a pesar de ser el grupo más pequeño")],
    59: [("# 13. Conclusiones", "## A.13 Conclusiones de la Parte A"),
         ("que tan grande es el inventario). Así el inventario", "qué tan grande es el inventario). Así el inventario"),
         ("se cuenta dos veces. las demás variables las utilicé para interpretar los grupos",
          "se cuenta dos veces. Las demás variables las utilicé para interpretar los grupos."),
         ("en cada modelo utilice 3 hiperparámetros con 3 ajustes. en K-means", "en cada modelo utilicé 3 hiperparámetros con 3 ajustes. En K-means"),
         ("y seleccione el ajuste C", "y seleccioné el ajuste C"),
         ("porque tuvo la silueta mas alta", "porque tuvo la silueta más alta"),
         ("(`method='ward'`, `metric='euclidean'`)", "(`method='ward'`, `metric='euclidean'`)."),
         ("quedó en la frontera entre grupos", "quedó en la frontera entre grupos."),
         ("(donde esta la mayor parte del dinero detenido)", "(donde está la mayor parte del dinero detenido)")],
}

CAMBIOS_CODIGO_A = {
    # La base ya se cargó en la sección 0 (una sola lectura para las dos partes)
    6: [("df_mensual = pd.read_csv('/content/drive/MyDrive/Danu Store Equipo 6/data_DanuStore_Equipo6_Mensual.csv')",
         "pd.options.display.float_format = '{:.3f}'.format   # formato de 3 decimales de la Parte A\n"
         "df_mensual = data_DanuStore_Mensual.copy()   # cargada en la sección 0")],
    # Se parte de la tabla de K-means para que la celda se pueda volver a correr sin duplicar filas
    24: [("for nombre, params in ajustes_jerarquico.items():",
          "resultados = resultados_kmeans.to_dict('records')   # parte de los resultados de K-means (permite re-ejecutar la celda)\n"
          "for nombre, params in ajustes_jerarquico.items():")],
    # El estado del cluster 1 coincide con su nombre ('1 - Sobrestock (precio alto)')
    40: [("perfil['estado'] = ['Baja rotación', 'Sobrestock severo (precio alto)', 'Sobrestock severo']",
          "perfil['estado'] = ['Baja rotación', 'Sobrestock (precio alto)', 'Sobrestock severo']"),
         ("#Or denar los clusters", "# Ordenar los clusters")],
}

for i, c in enumerate(aldahir.cells):
    if i in OMITIR_A:
        continue
    if i == 0:
        celdas.append(md(TITULOS_A[0] + "\n\n**Objetivo:** agrupar las 910 combinaciones producto-región según su inventario (cobertura, precio y stock) "
                         "para proponer una estrategia distinta por grupo. Se comparan **K-means** y **Agrupamiento jerárquico**, cada uno con 3 ajustes."))
        continue
    if i == 2:
        celdas.append(md("## A.1 Librerías\n\nLas librerías de esta parte (`pandas`, `numpy`, `matplotlib`, `seaborn`, `adjustText`, "
                         "`StandardScaler`, `PCA`, `KMeans`, las métricas de clustering y `linkage`/`dendrogram`/`fcluster` de `scipy`) "
                         "y la conexión con Google Drive ya se cargaron en la **sección 0**."))
        continue
    if c.cell_type == "markdown":
        celdas.append(md(reemplazar(c.source, TEXTO_A.get(i, []), f"A[{i}]")))
    else:
        nueva = code(reemplazar(c.source, CAMBIOS_CODIGO_A.get(i, []), f"A[{i}]"))
        celdas.append(nueva)

# =====================================================================================================
# PARTE B — JAVIER
# =====================================================================================================
OMITIR_B = {1, 3, 4}   # 1 = celda de código vacía; 3 = imports y constantes (sección 0); 4 = montar Drive (sección 0)

TEXTO_B = {
    0: [("# TI3002C · Etapa 5.1 — Código ML (Avance Evidencia 2)", "---\n# PARTE B · Modelos de Clasificación: Árbol de Decisión y Red Neuronal"),
        ("Equipo 6 - Nexxus Consulting\n\nJavier Alejandro Padilla Matus\nA01571744",
         "*(Autor: Javier Alejandro Padilla Matus · A01571744)*"),
        ("de cada combinación producto y región, usando solo la información disponible.",
         "de cada combinación producto y región, usando solo la información disponible en el mes actual.")],
    5: [("## 2. Importación de datos", "## B.2 Importación de datos"),
        ("se da prioridad al Dataset **mensual** con el que cuenta el equipo, que engloba",
         "se da prioridad al dataset **mensual** con el que cuenta el equipo (ya cargado en la sección 0), que engloba")],
    7: [("## 3. Exploración y selección de variables  *(Rúbrica: Exploración y análisis inicial)*",
         "## B.3 Exploración y selección de variables  *(Rúbrica: Exploración y análisis inicial)*"),
        ("### 3.1 Universo de variables", "### B.3.1 Universo de variables"),
        ("son **variable de salida**, y usarlas representaría caer en la fuga de datos.",
         "son **variables de salida**, y usarlas representaría caer en fuga de datos.")],
    8: [("### 3.2 Comprobación de fuga", "### B.3.2 Comprobación de fuga")],
    10: [("### 3.3 Hallazgo: El indicador de stock que utiliza DanuStore NO detecta el sobrestock real.",
          "### B.3.3 Hallazgo: el indicador de stock que utiliza DanuStore NO detecta el sobrestock real"),
         ("Por eso mismo, lo comparo", "Por eso, lo comparo")],
    12: [("sobreestima la demanda real apróximadamente unas 6 veces", "sobreestima la demanda real aproximadamente unas 6 veces"),
         ("**Es de aquí, que nace la necesidad de hacer un modelo.**", "**De aquí nace la necesidad de hacer un modelo.**")],
    13: [("### 3.4 ¿Número de Clases? Complemento con K-Means.", "### B.3.4 ¿Número de clases? Complemento con K-Means"),
         ("propuse de inicio 4 classes", "propuse de inicio 4 clases"),
         ("NOTA: No es uno de los modelos evaluados, solo un complemento.",
          "NOTA: No es uno de los modelos evaluados en esta parte, solo un complemento (los modelos de clustering se comparan a fondo en la Parte A).")],
    15: [("Cómo se puede observar", "Como se puede observar"),
         ("a la situción de DanuStore", "a la situación de DanuStore"),
         ("Posteriormente, el análiis coloca", "Posteriormente, el análisis coloca"),
         ("como los diferencias si ambos son \"Alto\".", "¿cómo los diferencias si ambos son \"Alto\"?")],
    16: [("### 3.5 Variable objetivo", "### B.3.5 Variable objetivo")],
    18: [("Como se puede observar, las cuatro clases, en este caso también cuartiles, quedan balanceados, con un promedio de 25.25 % entre clases.",
          "Como se puede observar, las cuatro clases (cuartiles) quedan balanceadas: cada una tiene entre 23% y 28% de los registros (los cortes son los cuartiles de los 21,840 registros; al promediar el trimestre y descartar los últimos 3 meses de cada serie, las proporciones cambian un poco).")],
    19: [("### 3.6 Correlaciones", "### B.3.6 Correlaciones")],
    21: [("refuerza el hallazgo de la sección 3.3.", "refuerza el hallazgo de la sección B.3.3 (y coincide con el cluster 0 de la Parte A).")],
    22: [("### 3.7 Multicolinealidad (VIF)", "### B.3.7 Multicolinealidad (VIF)"),
         ("La evaluo de acuerdo", "La evalúo de acuerdo")],
    24: [("Como decisión final, decido dejar de incluir la variable `stock` (VIF ≈ 65,",
          "Como decisión final, dejo de incluir la variable `stock` (VIF ≈ 64.5,")],
    25: [("### 3.8 Variables categóricas", "### B.3.8 Variables categóricas")],
    27: [("### 3.9 Variables finales", "### B.3.9 Variables finales")],
    29: [("## 4. Preprocesamiento", "## B.4 Preprocesamiento"),
         ("| `StandardScaler` **úncamente en la Red Neuronal**, dentro. | La MLP aprende con descenso de gradiente y es sensible a la escala. El árbol, al dividor por umbrales,",
          "| `StandardScaler` **únicamente en la Red Neuronal**, dentro de un `Pipeline`. | La MLP aprende con descenso de gradiente y es sensible a la escala. El árbol, al dividir por umbrales,"),
         ("| Cuartiles (25% por clase)` |", "| Cuartiles (25% por clase) |"),
         ("| VIF ≈ 66 → ≈ 1 |", "| VIF ≈ 64.5 → ≈ 1 |")],
    31: [("## 5. Hiperparámetros: qué controlan y por qué estos valores.", "## B.5 Hiperparámetros: qué controlan y por qué estos valores"),
         ("### 5.1 Árbol de Decisión", "### B.5.1 Árbol de Decisión"),
         ("arriba de 12 solo crece la brecha (ver 5.4)", "arriba de 12 solo crece la brecha (ver B.5.4)"),
         ("### 5.2 Red Neuronal (MLP)", "### B.5.2 Red Neuronal (MLP)"),
         ("Entre 1 y 3 veces las ~23 entradas", "De ≈ 0.7 a ≈ 4.5 veces las 22 entradas (4 numéricas + 6 de región + 12 de subcategoría)"),
         ("### 5.3 Comparación justa entre los dos modelos", "### B.5.3 Comparación justa entre los dos modelos")],
    32: [("### 5.4 Curvas de validación", "### B.5.4 Curvas de validación")],
    34: [("Esto pasa con un árbol poco profundo(`min_samples_leaf` muy grande, por ejemplo).",
          "Esto pasa con un árbol poco profundo (o con `min_samples_leaf` muy grande, por ejemplo)."),
         ("los rangos del Grid Search (5.1 y 5.2)", "los rangos del Grid Search (B.5.1 y B.5.2)")],
    35: [("## 6. Modelado: 3 divisiones × 2 modelos + Grid Search", "## B.6 Modelado: 3 divisiones × 2 modelos + Grid Search"),
         ("en cada una de las tres divisiones realizadas. (solo con train), para posteriormente",
          "en cada una de las tres divisiones realizadas (solo con train), para posteriormente")],
    38: [("### 6.1 Mapa del Grid Search", "### B.6.1 Mapa del Grid Search")],
    40: [("## 7. Evaluación de desempeño.", "## B.7 Evaluación de desempeño")],
    41: [("### 7.1 Comparación", "### B.7.1 Comparación")],
    43: [("### 7.2 Gráficado de métricas por modelo y división", "### B.7.2 Gráfica de métricas por modelo y división")],
    45: [("### 7.3 Impacto", "### B.7.3 Impacto")],
    47: [("### 7.4 Matrices de confusión (Normalizadas por la Clase Real) Árbol vs Red Neuronal",
          "### B.7.4 Matrices de confusión (normalizadas por la clase real): Árbol vs Red Neuronal")],
    49: [("### 7.5 Curvas ROC", "### B.7.5 Curvas ROC")],
    51: [("### 7.6 Validación temporal", "### B.7.6 Validación temporal")],
    53: [("### 7.7 Pronóstico mes a mes", "### B.7.7 Pronóstico mes a mes"),
         ("El resultado muestra como sería", "El resultado muestra cómo sería"),
         ("y reafirma, por qué conviene", "y reafirma por qué conviene")],
    55: [("### 7.8 Línea base y robustez", "### B.7.8 Línea base y robustez")],
    57: [("## 8. Predicción: Demanda Esperada × Nivel de Sobrestock Pronosticado", "## B.8 Predicción: Demanda Esperada × Nivel de Sobrestock Pronosticado"),
         ("para simular como podría verse", "para simular cómo podría verse"),
         ("en el eje que se pronóstica.", "en el eje que se pronostica."),
         ("Para la predicciín, se utilizan", "Para la predicción, se utilizan")],
    60: [("## 9. Mejor modelo y división", "## B.9 Mejor modelo y división")],
    62: [("## 10. Demo: Cómo predice el Modelo?", "## B.10 Demo: ¿Cómo predice el modelo?")],
    64: [("### 10.1 Ejemplos aleatorios", "### B.10.1 Ejemplos aleatorios")],
    66: [("### 10.2 Tabla de pronóstico", "### B.10.2 Tabla de pronóstico")],
    70: [("## 11. Anexo: consistencia del esquema con datos diarios (muestra de 100k transacciones)",
          "## B.11 Anexo: consistencia del esquema con datos diarios (muestra de 100k transacciones)"),
         ("se descartan porque describen la transacción, no el inventario.",
          "se descartan porque describen la transacción, no el inventario.\n- La base diaria pesa ≈ 750 MB, así que solo se leen las primeras 100,000 filas. Si el archivo no está en la carpeta de datos, la celda avisa y se omite (el resto del notebook no depende de ella).")],
    72: [("## 12. Conclusiones", "## B.12 Conclusiones de la Parte B"),
         ("y entre divisiones la diferencia es menor a 0.5 pts, por lo que el resultado es estable.\n\n\n",
          "y entre divisiones la diferencia es de ≈ 0.5 pts, por lo que el resultado es estable.\n\n"),
         ("(VIF ≈ 65 → ≈ 1)", "(VIF ≈ 64.5 → ≈ 1)"),
         ("Y ningún error es de más de un nivel, sino que solo con niveles vecinos.",
          "Además, ningún error es de más de un nivel: el modelo solo confunde niveles vecinos.")],
}

CAMBIOS_CODIGO_B = {
    # La base mensual ya se cargó en la sección 0; la diaria se lee solo en el anexo B.11
    6: [("data_DanuStore_Diario = pd.read_csv('/content/drive/MyDrive/DanuStore Equipo 6/data_DanuStore_Equipo6.csv', nrows=100_000)\n"
         "data_DanuStore_Mensual = pd.read_csv('/content/drive/MyDrive/DanuStore Equipo 6/data_DanuStore_Equipo6_Mensual.csv')\n",
         "# data_DanuStore_Mensual se cargó en la sección 0; la base diaria se lee en el anexo B.11\n"
         "pd.reset_option(\"display.float_format\")   # la Parte A fijó 3 decimales; la Parte B usa el formato por defecto\n")],
    71: [("dd = data_DanuStore_Diario.sort_values(\"stock_mov_id\").head(100_000)",
          "if not os.path.exists(RUTA_DIARIO):\n"
          "    print(f\"Anexo omitido: no se encontró {RUTA_DIARIO}\")\n"
          "else:\n"
          "    data_DanuStore_Diario = pd.read_csv(RUTA_DIARIO, nrows=100_000)\n"
          "    dd = data_DanuStore_Diario.sort_values(\"stock_mov_id\").head(100_000)")],
}

for i, c in enumerate(javier.cells):
    if i in OMITIR_B:
        continue
    if i == 2:
        celdas.append(md("## B.1 Librerías y Google Drive\n\nLas librerías de esta parte (`statsmodels`, `chi2_contingency`, `DecisionTreeClassifier`, "
                         "`MLPClassifier`, `GridSearchCV`, métricas de clasificación, etc.), las constantes `RANDOM_STATE = 42`, `NIVELES` y `COLORES`, "
                         "y la conexión con Google Drive ya se cargaron en la **sección 0**."))
        continue
    if c.cell_type == "markdown":
        celdas.append(md(reemplazar(c.source, TEXTO_B.get(i, []), f"B[{i}]")))
    else:
        texto = reemplazar(c.source, CAMBIOS_CODIGO_B.get(i, []), f"B[{i}]")
        if i == 71:   # todo lo que sigue a la lectura queda dentro del else (sangría de 4 espacios)
            cabeza, cuerpo = texto.split("    dd = data_DanuStore_Diario.sort_values(\"stock_mov_id\").head(100_000)\n", 1)
            cuerpo = "\n".join(("    " + l if l.strip() else l) for l in cuerpo.split("\n"))
            cuerpo = cuerpo.replace("    pd.DataFrame(anexo).T.round(4)", "    display(pd.DataFrame(anexo).T.round(4))")
            texto = cabeza + "    dd = data_DanuStore_Diario.sort_values(\"stock_mov_id\").head(100_000)\n" + cuerpo
        celdas.append(code(texto))

# =====================================================================================================
# CONCLUSIONES GENERALES (al final, antes de las referencias de la Parte B)
# =====================================================================================================
conclusiones = md(r"""---
# Conclusiones generales del equipo

Las dos partes se hicieron por separado y con preguntas distintas, pero llegan a la misma lectura del problema de DanuStore:

| | Parte A · Clustering | Parte B · Clasificación |
|---|---|---|
| Pregunta | ¿Qué tipos de producto-región hay? | ¿Qué nivel de sobrestock tendrá el próximo trimestre? |
| Unidad | 910 producto-región (promedio de 24 meses) | 19,110 producto-región-mes |
| Mejor modelo | **K-means C** (`k-means++`, `n_init=50`, k = 3) | **Red Neuronal (MLP)**, partición 70/30 |
| Desempeño | Silueta ≈ 0.352 · Davies-Bouldin ≈ 1.03 (vs 0.328 del jerárquico ward) | F1 macro ≈ 0.818 · AUC ≈ 0.955 · F1 ≈ 0.837 en meses futuros |

- **El sobrestock es general.** En la Parte A ningún cluster llega a una cobertura saludable (menos de 90 días); en la Parte B se vende en promedio solo el 15.7% de lo esperado y apenas el 2.9% de los registros tiene 3 meses de inventario o menos.
- **La región es lo que más pesa.** En la Parte A, CDMX, Monterrey y Guadalajara forman el cluster de mejor rotación (0) y Bajío, Noroeste, Sur y Sureste el de sobrestock severo (2). En la Parte B, la región es la variable con mayor Chi² y la regla "solo región" ya acierta cerca del 74%.
- **El indicador actual no sirve.** La Parte B muestra que `percentage` no detecta el sobrestock real porque el pronóstico de demanda está inflado unas 6 veces; la Parte A muestra que el problema no es cuánto stock hay, sino cuánto hay **comparado con lo que se vende**.
- **Cómo se complementan:** la Parte A dice **qué estrategia** necesita cada producto-región (venta cruzada, descuentos y traspasos para los productos caros, o liquidación) y cuánto dinero está detenido en cada grupo; la Parte B dice **cuándo actuar**, porque anticipa con 3 meses de ventaja el nivel de sobrestock de cada producto-región.""")

# Javier tiene sus referencias en la última celda; las conclusiones generales van justo antes
celdas.insert(len(celdas) - 1, conclusiones)

ref = celdas[-1]
ref.source = reemplazar(ref.source, [
    ("- Shearer, C. (2000).",
     "- Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65.\n"
     "- Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*(1), 193–218.\n"
     "- Shearer, C. (2000)."),
    ("estructuración,revisión de la metodología y redacción (Realizado con supervisión e integridad).",
     "estructuración, revisión de la metodología, redacción y unión de los dos avances en un solo notebook (realizado con supervisión e integridad)."),
], "Referencias")

nb = nbf.v4.new_notebook()
nb.cells = celdas
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
               "language_info": {"name": "python"}, "colab": {"provenance": []}}
nbf.write(nb, sys.argv[3])
print(f"Celdas: {len(celdas)} (Aldahir {len(aldahir.cells)} + Javier {len(javier.cells)} originales) → {sys.argv[3]}")
