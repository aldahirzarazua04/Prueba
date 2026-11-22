# Genera el notebook de Colab de la versión 3 del tablero (cambios de la retroalimentación de los evaluadores).
# El código de app.py se divide en bloques: el primero lo crea con %%writefile y los demás le agregan su parte
# con %%writefile -a. Antes de cada bloque se agrega una celda de texto con la explicación.
# Uso: python3 -I documentar_tablero_v3.py app.py notebook_base.ipynb salida.ipynb
#      (notebook_base es el notebook anterior del tablero, del que se toman las celdas de Drive y del túnel)
import json
import sys

APP = open(sys.argv[1], encoding="utf-8").read()
base = json.load(open(sys.argv[2], encoding="utf-8"))
j = lambda x: "".join(x) if isinstance(x, list) else x
C = base["cells"]
L = APP.rstrip("\n").split("\n")


def md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t.strip("\n")}


def code(t, outputs=None):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": outputs or [], "source": t}


# Bloques de app.py: (línea con la que inicia, título, explicación)
BLOQUES = [
    ('"""', "3.1 Configuración Inicial", """
Se comienza el archivo con una descripción de la aplicación, en la que también se anotaron los cambios de esta versión. Posteriormente, se importan las librerías y se configura la página de Streamlit en modo ancho y con el menú lateral abierto desde el inicio (`initial_sidebar_state="expanded"`).

Al igual que en la versión anterior, se lee el archivo `rutas_drive.json` que se genera en la sección 2, para tomar la base y el logo directamente desde Drive, y se fija la semilla `RANDOM_STATE = 42` de la Etapa 5.1.
"""),
    ("# Paleta y catálogos", "3.2 Paleta de Colores y Catálogos", """
Uno de los comentarios de los evaluadores fue que no se distinguían bien los paneles del fondo ni algunos textos. Por esto, se ajustó la paleta:

- El fondo de la página (`FONDO`) ahora es un gris más oscuro que los paneles, que se quedan en blanco con un borde (`BORDE`) y una ligera sombra (`SOMBRA`).
- Los textos secundarios pasaron de un gris claro a uno más oscuro (`GRIS`), que se lee mejor sobre blanco.
- Se agregó `SIGNIFICADO`, con una explicación sencilla de cada nivel de sobrestock, ya que también se comentó que no quedaba claro qué significa "Crítico", "Alto" o "Bajo".

También se definieron las fuentes del tablero: **IBM Plex Sans** para los textos y las cifras, y **Source Serif 4** para los títulos de las secciones y el encabezado. Se cambiaron porque las fuentes que traía el tablero son las que aparecen por defecto en muchas páginas, y con estas el tablero se ve más como un reporte formal.

Los colores de los niveles (verde, amarillo, naranja y rojo) y de las acciones se mantienen, para que el tablero sea consistente con la versión anterior. Por último, se agregó `ACTIVA`, con el texto que indica con qué nivel se activa cada acción.
"""),
    ("# Estilo global", "3.3 Estilo General y Menú Lateral", """
En este bloque se agregan las reglas de CSS que cambian la apariencia del tablero. Además del fondo y los paneles, se le dio estilo a dos elementos nuevos:

- **Menú lateral:** se pinta de azul marino, con los textos en blanco y los filtros en blanco, para que se distinga del contenido del tablero. Las etiquetas de los filtros van en mayúsculas pequeñas.
- **Pestañas:** la pestaña seleccionada se muestra como una ficha blanca unida a la página, con una línea azul debajo, para que quede claro en qué parte del tablero se encuentra el usuario.

Al inicio del bloque se cargan las fuentes desde Google Fonts. También se le dio formato a los botones de descarga de la pestaña de detalle, que ahora son blancos con borde azul.
"""),
    ("# Datos y modelo", "3.4 Carga de los Datos y Modelo de Pronóstico", """
Esta parte no cambió respecto a la versión anterior. La función `cargar_datos` prepara la base (meses de inventario, valor del inventario y nombres en español), y la función `entrenar_y_pronosticar` entrena la red neuronal de la Etapa 5.1 (una capa de 64 neuronas, `alpha=0.001`, `learning_rate_init=0.001`, partición 70/30) para pronosticar el nivel de sobrestock de los siguientes 3 meses y definir la acción recomendada de cada producto-región.

NOTA: El nivel de **hoy** (`nivel_obs`) es el que se observa en el mes, mientras que el nivel **en 3 meses** (`nivel_pred`) es el que pronostica el modelo si no se toman acciones. Esta diferencia es la que se utiliza en la nueva sección de la pestaña de pronóstico.
"""),
    ("# Funciones de formato", "3.5 Funciones de Formato", """
Se mantienen las funciones que dan formato a las cifras del tablero, como `dinero` (montos en millones o miles), `meses` (cobertura en meses) y `pill` (etiqueta de color de cada nivel). A las etiquetas de nivel se les agregó un borde, para que se distingan mejor sobre fondos claros.
"""),
    ("# Componentes visuales", "3.6 Componentes Visuales", """
Se definen las piezas con las que se arma el tablero. Respecto a la versión anterior, se hicieron los siguientes cambios:

- Todos los paneles comparten el mismo estilo (`PANEL`): fondo blanco, borde gris, esquinas poco redondeadas y una sombra ligera, para que resalten sobre el fondo.
- Los títulos de sección (`encabezado_seccion`) ya no van dentro de un recuadro con número grande e ícono. Ahora tienen una línea pequeña con el número de sección, el título en Source Serif 4 y una línea divisoria, como en un reporte.
- Se agregó la función `fila_tarjetas`, que acomoda una fila de tarjetas con **CSS subgrid**. Cada tarjeta se divide en renglones (título, cifra, monto, texto, etc.) y cada renglón toma la misma altura en todas las tarjetas. Así, las cifras y los montos quedan alineados entre tarjetas aunque un título ocupe dos líneas, que fue uno de los problemas que se observaron en la versión anterior.
- Las funciones `kpi`, `cifra`, `muestra` y `titulo_tarjeta` arman los renglones de las tarjetas con el mismo formato: etiqueta en mayúsculas pequeñas, cifra grande con números del mismo ancho y un cuadro de color para identificar el nivel o la acción.
- La función `nota` muestra explicaciones para el usuario de negocio como texto con una línea de color a la izquierda.
- La función `estilo_fig` le da el mismo formato a todas las gráficas de Plotly, con el título y el subtítulo en el mismo estilo que las tarjetas.
- La función `descargar` crea el botón para descargar cada tabla en CSV.

NOTA: Cuando una tarjeta va junto a una gráfica, ambas se crean con la misma altura (por ejemplo, 440 px), para que queden alineadas.
"""),
    ("# Carga de datos y modelo", "3.7 Carga de los Datos", """
Antes de dibujar el tablero, se revisa que exista la base de datos y se entrena el modelo. Después, se arman los textos con el rango de meses de cada nivel (por ejemplo, "hasta 5.4 meses"), que se utilizan en las explicaciones del menú lateral y de las tarjetas.
"""),
    ("# Menú lateral", "3.8 Menú Lateral con los Filtros", """
Este es el primer cambio que se pidió: los filtros se pasaron de la parte superior del tablero a un **menú lateral** del lado izquierdo (`st.sidebar`). De esta forma, los filtros se quedan visibles mientras el usuario recorre cualquier pestaña, y el menú se puede ocultar o volver a mostrar con la flecha de la esquina superior.

El menú contiene los mismos filtros de la versión anterior (Región, Categoría, Subcategoría, Producto y Rango de fechas) y el botón de **Limpiar filtros**. Debajo, se agregó un recuadro desplegable de "¿Qué significa cada nivel?", que explica con palabras sencillas cada nivel de sobrestock y su rango de meses.

Con los filtros seleccionados se arma la máscara de registros, se separan los meses del periodo (`rango`) y el último mes (`cierre`), y se calcula la acción final de cada producto-región, incluyendo la región de destino cuando se recomienda transferir.
"""),
    ("# Encabezado", "3.9 Encabezado y Pestañas", """
Se dibuja el encabezado del tablero. En lugar de la franja azul de la versión anterior, ahora es un encabezado tipo reporte: el nombre de Nexxus en una línea pequeña, el título en Source Serif 4 y debajo la vista que se está consultando (por ejemplo, "Sureste · Calzado · Ene 2024 a Dic 2025"), para que el usuario sepa en todo momento qué filtros tiene aplicados.

Las pestañas se reordenaron siguiendo la retroalimentación de los evaluadores, quienes comentaron que si se empieza con lo predictivo, las personas no entienden el contexto. Por esto, el tablero ahora va **de lo general a lo particular**:

1. **Panorama general:** cómo está hoy el negocio (descriptivo).
2. **Pronóstico a 3 meses:** qué va a pasar si no se hace nada y qué acciones tomar (predictivo).
3. **Detalle y descargas:** las tablas con el detalle de cada producto-región.
"""),
    ("# Pestaña 1", "3.10 Panorama General: Indicadores Clave", """
La primera pestaña inicia con los cinco indicadores clave del periodo: ventas, unidades vendidas, cumplimiento de venta, inventario al cierre y porcentaje del inventario en niveles Alto y Crítico. Cada uno se compara contra el año anterior, y ahora incluye una breve descripción de lo que mide (por ejemplo, "Vendido ÷ venta esperada").
"""),
    ("# 01 · Ventas vs inventario", "3.11 Panorama General: Ventas e Inventario en Riesgo", """
En la versión anterior, las ventas y el inventario en riesgo se mostraban en dos gráficas separadas. Los evaluadores sugirieron juntarlas en una **gráfica de doble eje**, con una medida en barras y la otra en línea, para comparar cómo se comportan al mismo tiempo:

- **Barras (eje izquierdo):** las ventas de cada mes, en millones.
- **Línea (eje derecho):** el porcentaje del valor del inventario que se encuentra en niveles Alto y Crítico.

Los títulos de los ejes indican qué mide cada uno, ya que también se comentó que no quedaba claro que la línea era un porcentaje. Debajo de la gráfica se agregó una nota que resume lo que se observa.
"""),
    ("# 02 · Salud del inventario", "3.12 Panorama General: Salud del Inventario", """
Se crean cuatro tarjetas, una por nivel de sobrestock, con `fila_tarjetas` para que todos sus renglones queden alineados. A diferencia de la versión anterior, cada tarjeta explica qué significa el nivel y destaca el porcentaje del valor del inventario que representa. En los últimos renglones se muestra cuántos producto-región tiene, su valor y su cumplimiento de venta, con las cifras alineadas a la derecha.
"""),
    ("# 03 · Regiones", "3.13 Panorama General: Regiones", """
Siguiendo el comentario de usar menos tablas y más visuales, la tabla de regiones se cambió por dos gráficas de barras:

- **Inventario por nivel de sobrestock:** el valor del inventario de cada región, dividido por nivel (barras apiladas), ordenado de mayor a menor inventario en Alto y Crítico.
- **Meses que tarda en venderse el inventario:** la cobertura mediana de cada región, con el color de su nivel de sobrestock.
"""),
    ("# 04 · Productos", "3.14 Panorama General: Productos", """
De la misma forma, la sección de productos se resume en dos gráficas: las ventas de cada subcategoría y el porcentaje de sus producto-región que se encuentra en cada nivel de sobrestock. Con esto se puede identificar rápidamente qué productos venden más y cuáles concentran el sobrestock.
"""),
    ("# Pestaña 2", "3.15 Pronóstico a 3 Meses: Hoy contra 3 Meses", """
Esta es la sección nueva que se agregó a partir de la retroalimentación. Los evaluadores comentaron que el pronóstico a 3 meses tiene valor si se compara contra la situación de hoy: no es lo mismo un producto que hoy está en nivel Medio y en 3 meses pasará a Crítico, que uno que ya está en Crítico y se va a mantener igual.

Por esto, la pestaña compara el nivel de **hoy** (último mes del rango de fechas) contra el nivel que pronostica la red neuronal para los **próximos 3 meses si no se hace nada**:

- **Tarjetas:** cuántos producto-región empeoran, se mantienen o mejoran, y cuántos pasan a nivel Crítico.
- **Matriz de cambio:** las filas son el nivel de hoy y las columnas el nivel en 3 meses. Las celdas en rojo son los que empeoran, en gris los que se mantienen y en verde los que mejoran.
- **Gráfica de barras:** cuántos producto-región hay en cada nivel hoy (gris) y en 3 meses (color).
"""),
    ("# 02 · Acciones recomendadas", "3.16 Pronóstico a 3 Meses: Acciones Recomendadas", """
Se mantienen las cuatro tarjetas de acciones (reducir compras, transferir, reabastecer y mantener). En la versión anterior, los montos de inventario no quedaban a la misma altura entre tarjetas, porque el título "Reducir compras" ocupaba dos líneas. Ahora las tarjetas se arman con `fila_tarjetas`, y el nivel con el que se activa cada acción va en su propio renglón, por lo que el número de producto-región, el valor del inventario y el texto de qué hacer quedan alineados.

El título de la sección ahora es "¿Qué hacer desde este mes?", para dejar claro que las acciones se toman hoy, para evitar llegar al nivel pronosticado en 3 meses.
"""),
    ("# 03 · Prioridades por región", "3.17 Pronóstico a 3 Meses: Dónde Actuar Primero", """
Se muestra el inventario por liberar de cada región en una gráfica de barras apiladas, separando lo que corresponde a reducir compras y a transferir. Junto a la gráfica, se presentan las 8 transferencias principales; la lista completa se movió a la pestaña de detalle.
"""),
    ("# 04 · Consulta", "3.18 Pronóstico a 3 Meses: Consulta de un Producto", """
La consulta de un producto ahora muestra, lado a lado, el nivel de **hoy** y el nivel **en 3 meses sin acciones**, junto con si el nivel empeora, mejora o se mantiene. Debajo aparece la acción recomendada, y del lado derecho una gráfica con la probabilidad que el modelo le da a cada nivel.
"""),
    ("# Pestaña 3", "3.19 Detalle y Descargas", """
Los evaluadores comentaron que las tablas de detalle distraían como primera impresión, y que era mejor ir de lo visual al detalle, dejando las tablas al final con una opción para exportarlas. Por esto, todas las tablas se movieron a esta pestaña:

- Lista de prioridades, ordenada por valor del inventario y por menor rotación.
- Transferencias recomendadas, con los meses de inventario en el origen y en el destino.
- Todos los producto-región, con su nivel de hoy, su nivel en 3 meses y su acción.
- Resumen por región y por subcategoría.

Las tablas se crearon con `st.dataframe`, que permite ordenarlas y buscar dentro de ellas, y cada una tiene un botón para **descargarla en CSV** y abrirla en Excel. Además, se agregó la columna de rotación (veces al año), ya que se pidió priorizar por inventario y por rotación.
"""),
    ("# Pie de página", "3.20 Pie de Página", """
Para finalizar, se agrega la nota al pie con los cortes de cada nivel, las reglas de las acciones y la forma en que se calculan las cifras. En esta versión también se explica la diferencia entre el nivel de "hoy" y el de "en 3 meses". Con este bloque termina el archivo `app.py`.
"""),
]

# Línea de inicio de cada bloque (incluye la línea "# ────" que va antes del título de sección)
inicios, desde = [], 0
for marca, _, _ in BLOQUES:
    k = next(i for i in range(desde, len(L)) if L[i].strip().startswith(marca))
    while k > 0 and L[k - 1].strip().startswith("# ─"):
        k -= 1
    inicios.append(k)
    desde = k + 1
assert inicios[0] == 0
rangos = [[a, b] for a, b in zip(inicios, inicios[1:] + [len(L)])]
# Las líneas en blanco al final de un bloque se pasan al siguiente (Colab no agrega el salto final si la celda ya termina en uno)
for k in range(len(rangos) - 1):
    while rangos[k][1] > rangos[k][0] + 1 and L[rangos[k][1] - 1].strip() == "":
        rangos[k][1] -= 1
        rangos[k + 1][0] -= 1

celdas = []
celdas.append(md("""
# Movimiento de Inventario - DanuStore · Tablero en Streamlit (versión 3)

**Nexxus Consulting · Equipo 6 · TI3002C**

## Descripción de la Versión

En la revisión del tablero con los evaluadores se recibieron varios comentarios para que el tablero sea más fácil de entender para una persona de DanuStore que lo vea por primera vez. En esta versión se incorporaron esos cambios:

- Los filtros se pasaron a un **menú lateral**, que se queda visible en todo el tablero y se puede ocultar.
- Se mejoró el **contraste** entre el fondo, los paneles y los textos.
- El tablero ahora va **de lo general a lo particular**: primero el panorama (descriptivo), después el pronóstico (predictivo) y al final el detalle.
- Las ventas y el inventario en riesgo se muestran en una **gráfica de doble eje**.
- Se agregó una **explicación de cada nivel** de sobrestock.
- En el pronóstico se compara el nivel de **hoy** contra el de **3 meses si no se hace nada**, para saber cuántos producto-región van a empeorar.
- Las **tablas** se movieron a una pestaña de detalle, con botón para **descargarlas en CSV**.
- Se cambiaron las **fuentes** (IBM Plex Sans y Source Serif 4) y el formato de los paneles, y se cuidó que las tarjetas y gráficas que van juntas queden **alineadas**.

El modelo de pronóstico es el mismo de la versión anterior (red neuronal de la Etapa 5.1).

NOTA: Este notebook es independiente de la versión anterior del tablero, la cual no se modificó. Las celdas se deben correr en orden, de arriba hacia abajo.
"""))
celdas.append(md("""
# 1. Instalación de Librerías

Se instalan Streamlit, con la que se construye el tablero, y Plotly, con la que se hacen las gráficas interactivas. Las demás librerías (pandas, numpy y scikit-learn) ya vienen incluidas en Colab.
"""))
celdas.append(code(j(C[2]["source"])))
celdas.append(md("""
# 2. Conexión con Google Drive

Se conecta Google Drive y se buscan la base mensual y el logo de Danu en las carpetas que utiliza el equipo, igual que en la versión anterior. Las rutas encontradas se guardan en `rutas_drive.json` y la aplicación lee los archivos directamente desde Drive. Si la base no se encuentra, la celda pide subirla de forma manual.
"""))
celdas.append(code(j(C[4]["source"])))
celdas.append(md("""
# 3. Código de la Aplicación (`app.py`)

Al igual que en la versión anterior, el código de la aplicación se escribe en el archivo `app.py` por bloques: el bloque 3.1 crea el archivo con `%%writefile app.py` y los siguientes le agregan su parte con `%%writefile -a app.py`. Estas celdas solo escriben el código, por lo que únicamente muestran el mensaje "Writing app.py" o "Appending to app.py". El código se ejecuta hasta la sección 5, cuando se lanza el tablero.

En cada bloque se explica qué hace y, cuando aplica, qué se cambió respecto a la versión anterior a partir de los comentarios de los evaluadores.

NOTA: Si se modifica alguno de los bloques, se deben volver a correr todos desde el 3.1, ya que ese bloque crea el archivo desde cero.
"""))
for n, ((a, b), (_, titulo, texto)) in enumerate(zip(rangos, BLOQUES)):
    celdas.append(md(f"### {titulo}\n" + texto))
    magia = "%%writefile app.py" if n == 0 else "%%writefile -a app.py"
    celdas.append(code(magia + "\n" + "\n".join(L[a:b])))
celdas.append(md("""
# 4. Verificación de los Archivos

Antes de lanzar el tablero, se revisa que `app.py` se haya escrito completo y que la base se pueda leer desde la ruta de Drive guardada en la sección 2. La base debe tener 21,840 registros y 20 variables.
"""))
celdas.append(code(j(C[8]["source"]).replace("# debe ser > 400", "# debe ser > 600")))
celdas.append(md("""
# 5. Lanzamiento del Tablero

Se lanza el tablero y se publica con un túnel (localtunnel) para poder abrirlo desde el navegador:

1. Correr la primera celda y copiar la IP que aparece, ya que funciona como contraseña del túnel.
2. Correr la segunda celda y abrir la dirección `https://...loca.lt`.
3. Pegar la IP y dar clic en "Click to Submit".

La primera vez tarda unos segundos en cargar, ya que se entrena la red neuronal. El menú lateral con los filtros aparece del lado izquierdo; si no se ve, se abre con la flecha de la esquina superior izquierda.

NOTA: La dirección deja de funcionar cuando se detiene la celda o se cierra la sesión de Colab.
"""))
celdas.append(code(j(C[10]["source"])))
celdas.append(code(j(C[11]["source"])))
celdas.append(md("""
### Alternativa si Localtunnel no Carga

Si localtunnel no carga, se detiene la celda anterior y se corre esta, que utiliza un túnel de Cloudflare. La dirección aparece entre los mensajes, termina en `trycloudflare.com` y no pide contraseña.
"""))
celdas.append(code(j(C[14]["source"])))
celdas.append(md("""
### Revisión de Errores

Si el tablero no abre o muestra algún error, en esta celda se pueden consultar los últimos mensajes de Streamlit.
"""))
celdas.append(code(j(C[16]["source"])))

nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"},
                   "language_info": {"name": "python"}},
      "cells": celdas}
for i, c in enumerate(nb["cells"]):
    c["id"] = f"celda{i:03d}"
json.dump(nb, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Celdas:", len(celdas), "| bloques de app.py:", len(BLOQUES))
