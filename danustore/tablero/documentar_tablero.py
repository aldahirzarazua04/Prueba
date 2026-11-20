# Genera la versión documentada del notebook del tablero de DanuStore, con el mismo estilo de
# documentación de los notebooks anteriores del equipo (texto narrativo antes de cada bloque de código
# y notas de interpretación después de los resultados).
# El código de app.py, que en el original está en una sola celda, se divide en bloques:
# el primero lo crea con %%writefile y los demás le agregan su parte con %%writefile -a.
# El app.py que se obtiene al correr las celdas es idéntico al original.
# Uso: python3 -I documentar_tablero.py original.ipynb salida.ipynb
import json
import sys

orig = json.load(open(sys.argv[1], encoding="utf-8"))
j = lambda x: "".join(x) if isinstance(x, list) else x
C = orig["cells"]
APP = j(C[6]["source"])
assert APP.startswith("%%writefile app.py\n")
L = APP.split("\n")                       # L[0] = "%%writefile app.py"; el código va de la línea 2 a la 616


def lineas(a, b):
    return "\n".join(L[a - 1:b])


def md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t.strip("\n")}


def code(t, outputs=None):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": outputs or [], "source": t}


celdas = []

# ---------------------------------------------------------------------------------------------
# PORTADA
# ---------------------------------------------------------------------------------------------
celdas.append(md("""
# Movimiento de Inventario - DanuStore · Tablero en Streamlit

**Nexxus Consulting · Equipo 6 · TI3002C**

## Descripción del Tablero

Como parte del reto de DanuStore, el equipo desarrolló un tablero en Streamlit que reúne los resultados de los análisis anteriores en una herramienta que la empresa pueda consultar directamente. El tablero se divide en dos pestañas:

- **Plan de acción:** utiliza la red neuronal (MLP) seleccionada en la Etapa 5.1 para pronosticar el nivel de sobrestock del siguiente trimestre de cada producto-región, y a partir de ese pronóstico recomienda una acción (reducir compras, transferir, reabastecer o mantener).
- **Diagnóstico:** muestra la situación actual del inventario, las ventas y el sobrestock por región y por producto, con base en los datos observados.

En este notebook se construye la aplicación y se publica para poder abrirla desde el navegador. Para que el código se pueda explicar por partes, la aplicación (`app.py`) se dividió en varios bloques a lo largo de la sección 3.

NOTA: Las celdas se deben correr en orden, de arriba hacia abajo.
"""))

# ---------------------------------------------------------------------------------------------
# PASO 1
# ---------------------------------------------------------------------------------------------
celdas.append(md("""
# 1. Instalación de Librerías

Para este tablero se agregan dos librerías que no vienen instaladas en Colab, o que pueden venir en una versión antigua:

- **Streamlit:** con la que se construye el tablero y se publica como una página web.
- **Plotly:** utilizada para las gráficas de evolución mensual, ya que permite que sean interactivas (ver el valor de cada mes al pasar el cursor, hacer zoom o descargarlas).

Las demás librerías que utiliza la aplicación, como pandas, numpy y scikit-learn, ya vienen incluidas en Colab.
"""))
celdas.append(code(j(C[2]["source"])))

# ---------------------------------------------------------------------------------------------
# PASO 2
# ---------------------------------------------------------------------------------------------
celdas.append(md("""
# 2. Conexión con Google Drive

### Localización de los Archivos

Se conecta Google Drive con Colab, ya que la base de datos se encuentra guardada en la carpeta del equipo. El problema es que cada integrante tiene la carpeta del reto con un nombre o en una ubicación diferente (por ejemplo, `Danu Store Equipo 6` o `TODO EL RETO DE DANU`). Por esto, en lugar de escribir una sola ruta, se creó la función `buscar`, que revisa primero las carpetas que utiliza el equipo y, si no encuentra el archivo, lo busca por nombre en todo Mi unidad.

Con esta función se buscan dos archivos:

- `data_DanuStore_Equipo6_Mensual.csv`, la base mensual con la que se ha trabajado en las entregas pasadas.
- `logo_danu.png`, el logo de Danu Analítica que aparece en el encabezado del tablero. Este archivo es opcional.

Los archivos no se copian a Colab. Las rutas encontradas se guardan en `rutas_drive.json`, y la aplicación lee los archivos directamente desde Drive. De esta forma, si se actualiza la base en Drive, el tablero toma la versión nueva. En caso de que la base no se encuentre, la celda pide subirla de forma manual.
"""))
celdas.append(code(j(C[4]["source"]), C[4].get("outputs", [])))
celdas.append(md("""
Se observa que la base se encontró en la carpeta `Mi unidad/Danu Store Equipo 6/`, y que sus rutas quedaron guardadas en `rutas_drive.json`. El logo de Danu no se encontró en Drive, lo cual no afecta el funcionamiento del tablero; únicamente no aparece en el encabezado.
"""))

# ---------------------------------------------------------------------------------------------
# PASO 3
# ---------------------------------------------------------------------------------------------
celdas.append(md("""
# 3. Código de la Aplicación (`app.py`)

Streamlit no se ejecuta celda por celda como el resto del notebook, sino que necesita que todo el código de la aplicación esté en un archivo de Python, en este caso `app.py`. Como este código es largo (614 líneas), se dividió en bloques para poder explicar cada parte:

- El primer bloque (3.1) crea el archivo con `%%writefile app.py`.
- Los siguientes bloques le van agregando su parte al final con `%%writefile -a app.py`.

Estas celdas solo escriben el código en el archivo, pero no lo ejecutan, por lo que únicamente muestran el mensaje "Writing app.py" o "Appending to app.py". El código se ejecuta hasta la sección 5, cuando se lanza la aplicación.

NOTA: Si se modifica alguno de los bloques, se deben volver a correr todos desde el 3.1, ya que ese bloque crea el archivo desde cero.
"""))

BLOQUES = [
    (2, 40, "3.1 Configuración Inicial", """
Se comienza el archivo con una breve descripción de la aplicación: los datos que utiliza, el modelo con el que pronostica y sus hiperparámetros. Posteriormente, se importan las librerías y se configura la página de Streamlit en modo ancho, para aprovechar todo el espacio de la pantalla.

Después, se lee el archivo `rutas_drive.json` que se generó en la sección 2, para saber de qué ruta tomar la base y el logo. Si este archivo no existe, la aplicación busca los archivos en la misma carpeta que `app.py`, lo que permite que también funcione fuera de Colab. Por último, se fija la semilla `RANDOM_STATE = 42`, la misma que se utilizó en la Etapa 5.1, para que el modelo siempre dé los mismos resultados.
"""),
    (41, 76, "3.2 Paleta de Colores y Catálogos", """
En este bloque se definen los colores y los textos que se repiten en todo el tablero. Los más importantes son los cuatro niveles de sobrestock (Bajo, Medio, Alto y Crítico), a los que se les asignó un color fijo: verde, amarillo, naranja y rojo. Lo mismo se hizo con las cuatro acciones recomendadas, que además tienen asignados los niveles que las activan y el texto de lo que se debe hacer en cada caso.

También se definen los diccionarios para traducir al español los meses, las regiones, las categorías y las subcategorías, ya que en la base vienen en inglés (por ejemplo, `Footwear` pasa a "Calzado" y `Sneakers` a "Tenis"), y los íconos que acompañan a cada sección.

Se decidió tener todo esto en un solo lugar para que un mismo nivel o acción se vea igual en cualquier parte del tablero.
"""),
    (77, 92, "3.3 Estilo General", """
Por defecto, Streamlit tiene un diseño muy básico, por lo que se agregaron algunas reglas de CSS para darle una imagen más formal al tablero: un fondo gris claro, tarjetas blancas con bordes redondeados para las gráficas, un tipo de letra uniforme y un tamaño más legible para las pestañas y las etiquetas de los filtros.
"""),
    (93, 109, "3.4 Carga y Preparación de los Datos", """
La función `cargar_datos` lee la base mensual y crea las columnas que se necesitan en el tablero:

- `mes` y `t`: el número de mes (1 a 12) y un índice de tiempo que va de 0 (enero 2024) a 23 (diciembre 2025), para poder ordenar y filtrar los meses.
- `Región`, `Categoría`, `Subcategoría` y `Producto`: los nombres en español.
- `meses_inv`: los meses que tardaría en venderse el inventario, que se obtienen dividiendo los días de cobertura entre 30.4. Es la misma variable que se usó para definir los niveles de sobrestock en la Etapa 5.1.
- `valor_inv`: el valor del inventario, que se calcula multiplicando el stock restante por el precio de cada producto.

La función utiliza `@st.cache_data`, que guarda el resultado en memoria. Esto evita que la base se vuelva a leer cada vez que se mueve un filtro, por lo que el tablero responde más rápido.
"""),
    (110, 141, "3.5 Modelo de Pronóstico", """
La función `entrenar_y_pronosticar` reproduce la red neuronal que el equipo seleccionó en la Etapa 5.1, con la misma configuración que se evaluó en ese análisis.

Primero, se calculan los cortes de los niveles de sobrestock con los cuartiles de los meses de inventario (5.4, 8.8 y 12.6 meses). Para cada producto-región y mes, la variable objetivo es el nivel promedio de los tres meses siguientes (t+1, t+2 y t+3), igual que en la Etapa 5.1. Además, se guarda el nivel observado en el propio mes (`nivel_obs`), que es el que se utiliza en la pestaña de Diagnóstico.

Como variables de entrada solo se utilizan las que se conocen antes de vender: `units_expected`, `percentage`, `static_price`, el mes, la región y la subcategoría (estas dos últimas con one-hot), para no caer en fuga de datos. El modelo es un `Pipeline` con `StandardScaler` y un `MLPClassifier` con una capa de **64 neuronas**, `alpha=0.001`, `learning_rate_init=0.001` y early stopping, entrenado con la partición **70/30**, que fue la que obtuvo los mejores resultados (F1 macro de 0.818).

Con el modelo entrenado, se calcula para cada producto-región y mes el nivel de sobrestock más probable y la probabilidad de cada uno de los cuatro niveles. Por último, el nivel pronosticado se cruza con la demanda esperada, dividida en terciles (baja, media y alta), para definir la acción recomendada:

| Acción | Cuándo se recomienda |
|---|---|
| Reducir compras | Nivel Alto, o nivel Crítico con demanda baja |
| Transferir | Nivel Crítico con demanda media o alta |
| Reabastecer | Nivel Bajo con demanda alta |
| Mantener | El resto de los casos |

NOTA: La función utiliza `@st.cache_resource`, por lo que la red neuronal se entrena una sola vez al abrir el tablero, y no cada vez que se cambia un filtro.
"""),
    (142, 189, "3.6 Funciones de Formato", """
Como las mismas cifras aparecen en varias secciones del tablero, se crearon funciones pequeñas para mostrarlas siempre con el mismo formato. Por ejemplo, `dinero` escribe los montos en millones o miles ("$31.0 M"), `meses` muestra la cobertura en meses, `etiqueta_mes` escribe los meses como "Dic 2025", y `pill` crea la etiqueta de color de cada nivel de sobrestock. En este bloque también se dibujan los íconos, el logo de Nexxus y los puntos de color de cada acción.
"""),
    (190, 279, "3.7 Componentes Visuales", """
En este bloque se definen las piezas con las que se arma el tablero, para no repetir el mismo código en cada sección:

- `encabezado_seccion` y `tarjeta`: el título numerado de cada sección y los recuadros blancos que contienen la información.
- `tabla`: las tablas, que mantienen fijo el encabezado y agregan una barra de desplazamiento cuando hay muchos registros.
- `barras_h` y `barras_nivel`: las gráficas de barras horizontales y las de barras por nivel de sobrestock.
- `kpi_html`: las tarjetas de indicadores, que comparan contra el año anterior con una flecha y un color. Cabe mencionar que el color depende de si al indicador le conviene subir o bajar; por ejemplo, un aumento en el inventario se marca en rojo.
- `grafica_linea`: las gráficas de línea interactivas de Plotly.
"""),
    (280, 316, "3.8 Encabezado y Carga del Modelo", """
Antes de dibujar el tablero, se revisa que exista la base de datos. Si no se encuentra, se muestra un mensaje que indica volver a correr la sección 2.

Después, se dibuja el encabezado con el logo de Nexxus, el nombre del tablero y, si se encontró, el logo de Danu. Posteriormente, se cargan los datos y se entrena el modelo. Mientras esto sucede, aparece el mensaje "Preparando el modelo de pronóstico…", ya que la primera carga tarda unos segundos.
"""),
    (317, 353, "3.9 Filtros", """
Se crea la barra de filtros, que permite pasar de la vista general de toda la empresa a una región, categoría o producto en específico. Cuenta con listas desplegables para Región, Producto, Categoría y Subcategoría, un selector de rango de fechas (de enero 2024 a diciembre 2025) y un botón de **Limpiar**, que regresa todos los filtros a su valor inicial.

Los filtros están conectados entre sí: al elegir una categoría, en Subcategoría y Producto solo aparecen las opciones que pertenecen a ella, lo que evita elegir combinaciones que no existen. Con los filtros seleccionados se arma una máscara que deja únicamente los registros que cumplen todas las condiciones.

NOTA: El último mes del rango de fechas funciona como **mes base**. Con él se toma el inventario al cierre y a partir de él se hace el pronóstico del trimestre siguiente.
"""),
    (354, 372, "3.10 Reglas de Transferencia y Pestañas", """
Cuando el modelo recomienda transferir un producto, es necesario indicar a qué región se debe enviar. Para esto, la función `destinos` busca las regiones en las que ese mismo producto tiene un nivel de sobrestock Bajo pronosticado, dando prioridad a las que no necesitan reabastecerse y a las de menor cobertura. Así, el inventario se manda a donde sí se está vendiendo. Si ninguna región cumple con esto, se recomienda liquidar.

Con la función `texto_accion` se escribe la acción final (por ejemplo, "Transferir a Ciudad de México"). Finalmente, se crean las dos pestañas del tablero: "Plan de acción" y "Diagnóstico".
"""),
    (373, 420, "3.11 Plan de Acción: Acciones Recomendadas", """
A partir de este bloque se construye la pestaña de Plan de acción. La primera sección muestra cuatro tarjetas, una por cada acción, con el número de producto-región que la requieren, el valor de su inventario, lo que se debe hacer y las dos regiones donde más se presenta.

Debajo de las tarjetas se encuentra una lista de prioridades. Por defecto muestra los casos de reducir compras y transferir, ordenados por valor del inventario, para que se atiendan primero los que tienen más dinero detenido. Con los botones de arriba se puede ver una sola acción, y con el interruptor "Ver todas" se muestra la lista completa.

Con todos los filtros, el tablero recomienda reducir compras en **395** producto-región, transferir en **117**, reabastecer en **140** y mantener en **258**.
"""),
    (421, 436, "3.12 Plan de Acción: Distribución Regional", """
En esta sección se muestra en qué regiones se concentra el inventario que se debe liberar y hacia dónde conviene moverlo. Del lado izquierdo, una gráfica de barras indica el inventario por liberar de cada región. Del lado derecho, una tabla muestra las transferencias recomendadas, con la región de origen, la de destino, el valor del inventario y cómo cambiaría la cobertura al mover el producto (por ejemplo, las Botas P107 del Sureste pasarían de 17.4 a 3.5 meses).
"""),
    (437, 482, "3.13 Plan de Acción: Consulta de Pronósticos", """
La última sección de la pestaña permite revisar casos en específico, de dos formas:

- **Por producto:** se elige un producto, una región y un mes base, y se muestra el nivel de sobrestock pronosticado, la acción recomendada, las razones de esa recomendación y una gráfica con la probabilidad de cada nivel.
- **Por región:** se elige una región y un mes base, y se muestra cuántos productos quedan en cada nivel y la lista de productos con su acción.

La probabilidad de cada nivel sirve para saber qué tan seguro está el modelo. Por ejemplo, para las Botas P113 en el Sureste, el modelo da un **99%** de probabilidad de que estén en nivel Crítico y recomienda transferirlas a la Ciudad de México.
"""),
    (483, 516, "3.14 Diagnóstico: Indicadores Clave", """
A partir de aquí se construye la pestaña de Diagnóstico. Primero, los datos filtrados se separan en dos grupos: todos los meses del rango, que se utilizan para las ventas y las unidades vendidas, y solo el último mes del rango, que se utiliza para el inventario. Esto se hizo porque las ventas sí se pueden sumar mes con mes, pero si se sumara el inventario de varios meses se contarían las mismas piezas más de una vez.

Posteriormente, se calculan cinco indicadores (ventas, unidades vendidas, cumplimiento de venta, valor del inventario al cierre y porcentaje del inventario en niveles Alto y Crítico) y se comparan contra los mismos meses del año anterior.

Con todos los filtros, las ventas suman **$316.8 M**, el cumplimiento de venta es de apenas **17.0%** y el **41.0%** del valor del inventario se encuentra en niveles Alto o Crítico.
"""),
    (517, 537, "3.15 Diagnóstico: Producto-Región con Mayor Sobrestock", """
Se arma una tabla con los producto-región ordenados de mayor a menor cobertura al cierre del periodo. Además del nivel de sobrestock y del valor del inventario, la tabla muestra la variación de la cobertura respecto al mes anterior, en rojo si aumentó y en verde si disminuyó, para saber si la situación de cada producto está mejorando o empeorando. Por defecto se muestran los 12 primeros casos, y con el interruptor "Ver todas" se puede ver la lista completa de 910.
"""),
    (538, 556, "3.16 Diagnóstico: Inventario por Nivel de Sobrestock", """
Se crean cuatro tarjetas, una por nivel de sobrestock, con el número de producto-región, el valor del inventario, su porcentaje del total, la cobertura mediana y el cumplimiento de venta de cada nivel. Con estas tarjetas se puede observar que, entre mayor es el nivel de sobrestock, menor es el cumplimiento: pasa de **32.4%** en el nivel Bajo a **7.4%** en el nivel Crítico.
"""),
    (557, 571, "3.17 Diagnóstico: Evolución Mensual", """
Se agrupan los datos por mes para crear dos gráficas de línea: las ventas de cada mes y el porcentaje del inventario en niveles Alto y Crítico. Estas gráficas permiten observar la tendencia a lo largo de los dos años y el efecto de la temporada de fin de año, en la que suben las ventas y baja el sobrestock, para después volver a subir en enero.
"""),
    (572, 587, "3.18 Diagnóstico: Desempeño por Región", """
Como se observó en los análisis anteriores, la región es el factor que más influye en el sobrestock, por lo que se dedicó una sección a comparar las siete regiones. Del lado izquierdo se muestra el inventario en niveles Alto y Crítico de cada región, y del lado derecho una tabla con sus ventas, cumplimiento, inventario, cobertura y nivel de sobrestock predominante. Por ejemplo, en la Ciudad de México el inventario se vende en **3.0 meses**, mientras que en el Sureste tarda **13.4 meses**.
"""),
    (588, 605, "3.19 Diagnóstico: Desempeño por Producto", """
De la misma forma que con las regiones, se comparan las subcategorías de productos. La gráfica de barras muestra las ventas de cada subcategoría, y la tabla de detalle indica, por categoría, su cumplimiento, su cobertura y cuántos producto-región se encuentran en niveles Alto o Crítico. En esta sección se puede observar que los tenis y las botas son los productos que más venden, pero también de los que tienen menor cumplimiento (14.6%).
"""),
    (606, 616, "3.20 Pie de Página", """
Para finalizar, se agrega una nota al pie del tablero con los cortes de cada nivel de sobrestock, las reglas de cada acción, la forma en que se calculan las cifras y la fuente de los datos y del modelo. Esto permite que cualquier persona de DanuStore pueda leer el tablero aunque no conozca el código ni el modelo. Con este bloque termina el archivo `app.py`.
"""),
]

# Comprobación: los bloques cubren todo el código sin huecos ni encimarse
assert BLOQUES[0][0] == 2 and BLOQUES[-1][1] == len(L)
for (a1, b1, *_), (a2, *_) in zip(BLOQUES, BLOQUES[1:]):
    assert a2 == b1 + 1, (b1, a2)

# Las líneas en blanco al final de un bloque se pasan al inicio del siguiente: Colab solo agrega el salto de
# línea final cuando la celda no termina en uno, así que un bloque que termina en línea vacía perdería una línea.
BLOQUES = [list(x) for x in BLOQUES]
for k in range(len(BLOQUES) - 1):
    while BLOQUES[k][1] > BLOQUES[k][0] and L[BLOQUES[k][1] - 1].strip() == "":
        BLOQUES[k][1] -= 1
        BLOQUES[k + 1][0] -= 1

for k, (a, b, titulo, texto) in enumerate(BLOQUES):
    celdas.append(md(f"### {titulo}\n" + texto))
    magia = "%%writefile app.py" if k == 0 else "%%writefile -a app.py"
    celdas.append(code(magia + "\n" + lineas(a, b)))

# ---------------------------------------------------------------------------------------------
# PASOS 4 y 5
# ---------------------------------------------------------------------------------------------
celdas.append(md("""
# 4. Verificación de los Archivos

Antes de lanzar la aplicación, se revisa que todo esté listo: se cuentan las líneas de `app.py`, para confirmar que se escribieron todos los bloques de la sección 3, y se lee la base desde la ruta de Drive guardada en la sección 2. De esta forma, si el tablero llegara a fallar, se sabe que el problema no está en los archivos.
"""))
celdas.append(code(j(C[8]["source"]), C[8].get("outputs", [])))
celdas.append(md("""
El archivo `app.py` cuenta con **614 líneas**, y la base se leyó correctamente desde Drive con **21,840 registros y 20 variables** (7 regiones × 130 productos × 24 meses), lo que coincide con lo trabajado en las entregas pasadas.
"""))

celdas.append(md("""
# 5. Lanzamiento del Tablero

Colab no permite abrir directamente una página que se ejecuta dentro de la sesión, por lo que se utiliza un túnel (localtunnel), que publica el tablero en una dirección de internet. Para abrirlo:

1. Correr la primera celda y copiar la IP que aparece, ya que funciona como contraseña del túnel.
2. Correr la segunda celda y abrir la dirección `https://...loca.lt`.
3. Pegar la IP y dar clic en "Click to Submit".

La primera vez que se abre, el tablero tarda unos segundos en cargar, ya que en ese momento se entrena la red neuronal.

NOTA: La dirección deja de funcionar cuando se detiene la celda o se cierra la sesión de Colab, por lo que cada vez que se quiera abrir el tablero se debe volver a correr el notebook.
"""))
celdas.append(code(j(C[10]["source"])))
celdas.append(code(j(C[11]["source"])))

celdas.append(md("""
### Alternativa si Localtunnel no Carga

En algunas ocasiones localtunnel no carga o tarda demasiado. En ese caso, se detiene la celda anterior y se corre esta, que utiliza un túnel de Cloudflare. La dirección aparece entre los mensajes y termina en `trycloudflare.com`; esta opción no pide contraseña.
"""))
celdas.append(code(j(C[14]["source"])))

celdas.append(md("""
### Revisión de Errores

Si el tablero no abre o muestra algún error, en esta celda se pueden consultar los últimos mensajes de Streamlit, donde aparece la causa del problema (por ejemplo, que no se encontró algún archivo).
"""))
celdas.append(code(j(C[16]["source"])))

nb = {"nbformat": 4, "nbformat_minor": 5,
      "metadata": {"colab": {"provenance": []}, "kernelspec": {"display_name": "Python 3", "name": "python3"},
                   "language_info": {"name": "python"}},
      "cells": celdas}
for i, c in enumerate(nb["cells"]):
    c["id"] = f"celda{i:03d}"
json.dump(nb, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Celdas:", len(celdas), "| bloques de app.py:", len(BLOQUES))
