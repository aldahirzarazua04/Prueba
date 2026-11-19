# Genera la versión documentada del notebook del tablero de DanuStore.
# El código de app.py, que en el original está en una sola celda, se divide en bloques:
# el primero lo crea con %%writefile y los demás le agregan su parte con %%writefile -a.
# Antes de cada bloque se inserta una celda de texto que explica qué hace, por qué y qué resultado da.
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
    """Líneas a..b del cuadro de código (numeración 1, igual que en la celda original)."""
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
# Movimiento de Inventario - DanuStore · Tablero en Streamlit (versión documentada)
**Nexxus Consulting · Equipo 6 · TI3002C**

Este notebook construye y publica el tablero "Movimiento de Inventario - DanuStore". El tablero tiene dos pestañas:

- **Plan de acción** (predictivo): usa la red neuronal (MLP) seleccionada en la Etapa 5.1 para pronosticar el nivel de sobrestock del siguiente trimestre y recomendar una acción para cada producto-región.
- **Diagnóstico** (descriptivo): muestra la situación actual del inventario, las ventas y el sobrestock por región y por producto.

En esta versión se documenta cada parte del código. Antes de cada celda de código hay una explicación con tres partes: **Qué hace**, **Por qué** y **Resultado**. El código de la aplicación (`app.py`) se dividió en bloques para poder explicarlo por partes: el primer bloque crea el archivo y los siguientes le agregan su parte, por lo que el archivo final es el mismo que el de la versión sin documentar.

| Paso | Qué hace |
|---|---|
| 1 | Instala las librerías |
| 2 | Conecta Google Drive y localiza la data (y el logo de Danu, si existe) |
| 3 | Escribe el código de la app en `app.py`, bloque por bloque (3.1 a 3.20) |
| 4 | Revisa que todo esté listo |
| 5 | Lanza la app y abre el túnel para verla en el navegador |

**Cómo correrlo:** las celdas se deben correr **en orden**, de arriba hacia abajo. Si se cambia algún bloque del paso 3, hay que volver a correr **todos** los bloques del paso 3 (desde el 3.1) y después el paso 5.
"""))

# ---------------------------------------------------------------------------------------------
# PASO 1
# ---------------------------------------------------------------------------------------------
celdas.append(md("""
## 1. Instalar librerías

**Qué hace:** instala Streamlit, la librería con la que se construye el tablero, y Plotly, con la que se hacen las gráficas interactivas. La opción `-q` evita que la instalación llene la pantalla de mensajes y `-U` instala la versión más reciente.

**Por qué:** Colab ya trae pandas, numpy y scikit-learn, pero no trae Streamlit, y la versión de Plotly puede ser antigua.

**Resultado:** no muestra nada si todo sale bien. Hay que correrla cada vez que se abre una sesión nueva de Colab.
"""))
celdas.append(code(j(C[2]["source"])))

# ---------------------------------------------------------------------------------------------
# PASO 2
# ---------------------------------------------------------------------------------------------
celdas.append(md("""
## 2. Conectar Google Drive y localizar los archivos

**Qué hace:** monta Google Drive y busca la base mensual `data_DanuStore_Equipo6_Mensual.csv` y el logo `logo_danu.png` en las carpetas que usa el equipo:

- `Mi unidad/Danu Store Equipo 6/`
- `Mi unidad/TODO EL RETO DE DANU/` (y su acceso directo `DanuStore Equipo 6`)
- `Mi unidad/DanuStore Equipo 6/` (ruta de quien tenga la carpeta compartida directamente en Mi unidad)
- `Mi unidad/7mo/`

La función `buscar` revisa primero esas carpetas y, si no encuentra el archivo, lo busca por nombre en todo Mi unidad. Los archivos **no se copian** a Colab: sus rutas se guardan en `rutas_drive.json` y la app los lee directamente desde Drive. Si la base no aparece, la celda pide subirla manualmente.

**Por qué:** cada integrante tiene la carpeta del reto con un nombre o en un lugar distinto. Con esta búsqueda el mismo notebook funciona para todo el equipo sin cambiar rutas a mano, y cualquier cambio en el archivo de Drive se refleja en el tablero.

**Resultado:** Colab pide permiso para acceder a Drive y después muestra la ruta de la que se leerá la data. En la ejecución guardada, la data se encontró en `Mi unidad/Danu Store Equipo 6/` y el logo no se encontró, lo cual no afecta al tablero.
"""))
celdas.append(code(j(C[4]["source"]), C[4].get("outputs", [])))

# ---------------------------------------------------------------------------------------------
# PASO 3: app.py por bloques
# ---------------------------------------------------------------------------------------------
celdas.append(md("""
## 3. Código de la app (`app.py`)

El código de la aplicación se escribe en el archivo `app.py`, que después ejecuta Streamlit. Como es un código largo (614 líneas), se dividió en 20 bloques:

- El bloque 3.1 crea el archivo con `%%writefile app.py`.
- Los bloques 3.2 a 3.20 le agregan su parte con `%%writefile -a app.py` (la `-a` significa "agregar al final").

Estas celdas no ejecutan el código, solo lo escriben en el archivo. Por eso no muestran resultados, salvo el mensaje "Writing app.py" o "Appending to app.py". El código se ejecuta hasta el paso 5, cuando se lanza la app.

| Bloques | Parte de la app |
|---|---|
| 3.1 a 3.3 | Configuración, colores, catálogos y estilo |
| 3.4 y 3.5 | Carga de datos y modelo de pronóstico (red neuronal) |
| 3.6 y 3.7 | Funciones de formato y componentes visuales |
| 3.8 a 3.10 | Encabezado, filtros y reglas de transferencia |
| 3.11 a 3.13 | Pestaña Plan de acción |
| 3.14 a 3.19 | Pestaña Diagnóstico |
| 3.20 | Pie de página |
"""))

BLOQUES = [
    (2, 40, "3.1 Configuración inicial y rutas de los archivos", """
**Qué hace:** inicia el archivo con una descripción de la app y del modelo, importa las librerías y configura la página de Streamlit en modo ancho (`layout="wide"`). Después lee `rutas_drive.json`, que se generó en el paso 2, para saber de dónde tomar la data y el logo. Si ese archivo no existe, busca los archivos en la misma carpeta que `app.py`. También fija la semilla `RANDOM_STATE = 42`.

**Por qué:** la descripción del inicio deja claro qué datos y qué modelo usa la app. La lectura de rutas permite usar los archivos directamente desde Drive en Colab y, al mismo tiempo, que la app funcione si se publica en otro lugar con los archivos en su carpeta. La semilla hace que el modelo dé siempre el mismo resultado.

**Resultado:** la app sabe qué archivos usar y la página ocupa todo el ancho de la pantalla.
"""),
    (41, 76, "3.2 Paleta de colores y catálogos", """
**Qué hace:** define los colores del tablero y los catálogos que se usan en todas las secciones:

- `NIVELES` y `COL_NIVEL`: los cuatro niveles de sobrestock (Bajo, Medio, Alto y Crítico) con sus colores (verde, amarillo, naranja y rojo). `PILL` define los colores de las etiquetas de nivel.
- `ACCIONES`, `COL_ACCION`, `NIVELES_ACCION` y `QUE_HACER`: las cuatro acciones (Reducir compras, Transferir, Reabastecer y Mantener), su color, los niveles que las activan y el texto de qué hacer.
- `MESES`, `REGION_ES`, `CATEGORIA_ES` y `SUBCAT_ES`: la traducción al español de meses, regiones, categorías y subcategorías.
- `ICONOS`: los íconos de cada sección, dibujados en SVG.

**Por qué:** tener los colores y textos en un solo lugar asegura que un mismo nivel o acción se vea igual en todo el tablero y facilita cambiarlos si hace falta.

**Resultado:** variables que usan los demás bloques; no se muestra nada en pantalla.
"""),
    (77, 92, "3.3 Estilo global (CSS)", """
**Qué hace:** agrega reglas de CSS que cambian la apariencia general de Streamlit: fondo gris claro, ancho máximo de la página, tipo de letra, tamaño de las pestañas y de las etiquetas de los filtros, y tarjetas blancas con bordes redondeados para las gráficas.

**Por qué:** el estilo por defecto de Streamlit es muy básico. Con estas reglas el tablero tiene una imagen corporativa, con los colores de Nexxus, y las secciones se distinguen mejor.

**Resultado:** el estilo se aplica a todo el tablero al abrir la app.
"""),
    (93, 109, "3.4 Carga y preparación de los datos", """
**Qué hace:** la función `cargar_datos` lee la base mensual y crea las columnas que necesita el tablero:

- `mes` (1 a 12) y `t`, un índice de tiempo de 0 (enero 2024) a 23 (diciembre 2025);
- `Región`, `Categoría`, `Subcategoría` y `Producto`, con los nombres en español;
- `meses_inv`: los meses que tardaría en venderse el inventario (días de cobertura ÷ 30.4);
- `valor_inv`: el valor del inventario, igual al stock restante multiplicado por el precio.

El decorador `@st.cache_data` guarda el resultado en memoria.

**Por qué:** el tablero trabaja en meses de inventario y en valor monetario, que son más fáciles de interpretar para el negocio que los días o las piezas. Gracias a la memoria caché, la base se lee una sola vez y el tablero responde rápido al mover los filtros.

**Resultado:** una tabla de 21,840 registros (7 regiones × 130 productos × 24 meses) lista para el modelo y las gráficas.
"""),
    (110, 141, "3.5 Modelo de pronóstico y reglas de acción", """
**Qué hace:** la función `entrenar_y_pronosticar` reproduce el modelo seleccionado en la Etapa 5.1:

1. **Niveles de sobrestock:** calcula los cortes por cuartiles de los meses de inventario (5.4, 8.8 y 12.6 meses). El nivel objetivo (`nivel_real`) es el promedio de los meses de inventario de los tres meses siguientes (t+1, t+2 y t+3). También calcula el nivel observado del mes (`nivel_obs`), que se usa en el Diagnóstico.
2. **Variables de entrada:** `units_expected`, `percentage`, `static_price` y `mes` (numéricas) y `region` y `subcategory` (codificadas con one-hot). Son solo variables que se conocen antes de vender, para evitar fuga de datos.
3. **Entrenamiento:** un `Pipeline` con `StandardScaler` y una red neuronal `MLPClassifier` con una capa de 64 neuronas, `alpha=0.001`, `learning_rate_init=0.001`, activación `relu`, optimizador `adam` y early stopping. Se entrena con la partición 70/30 estratificada, que fue la de mejores resultados (F1 macro ≈ 0.82).
4. **Pronóstico:** calcula para cada producto-región y mes el nivel más probable (`nivel_pred`) y la probabilidad de cada nivel (`p_Bajo`, `p_Medio`, `p_Alto`, `p_Crítico`).
5. **Acción recomendada:** divide la demanda esperada en terciles (baja, media y alta) y la cruza con el nivel pronosticado:

| Acción | Cuándo se recomienda |
|---|---|
| Reducir compras | Nivel Alto, o nivel Crítico con demanda baja |
| Transferir | Nivel Crítico con demanda media o alta |
| Reabastecer | Nivel Bajo con demanda alta |
| Mantener | El resto de los casos |

El decorador `@st.cache_resource` guarda el modelo entrenado.

**Por qué:** el tablero usa exactamente la misma configuración que se evaluó en la Etapa 5.1, por lo que sus pronósticos tienen el desempeño reportado en ese análisis. Gracias a la memoria caché, la red neuronal se entrena una sola vez por sesión y no cada vez que se mueve un filtro.

**Resultado:** la tabla de datos con el nivel pronosticado, las probabilidades y la acción de cada producto-región, además de los cortes de los niveles.
"""),
    (142, 189, "3.6 Funciones de formato", """
**Qué hace:** define funciones pequeñas que dan formato a los valores que se muestran en pantalla:

- `esc`: protege los textos antes de mostrarlos como HTML.
- `dinero`: escribe los montos en millones (M) o miles (K), por ejemplo "$31.0 M".
- `meses`, `pct` y `etiqueta_mes`: muestran la cobertura en meses, los porcentajes y los meses como "Dic 2025".
- `pill`: crea la etiqueta de color de cada nivel de sobrestock.
- `svg_img`, `icono`, `LOGO_NEXXUS` y `punto`: dibujan los íconos, el logo de Nexxus y los puntos de color de cada acción.

**Por qué:** las mismas cifras aparecen en muchas secciones. Con estas funciones siempre se muestran con el mismo formato y el código de cada sección es más corto.

**Resultado:** funciones que usan las secciones del tablero; no se muestra nada en pantalla.
"""),
    (190, 279, "3.7 Componentes visuales", """
**Qué hace:** define las piezas con las que se arma el tablero:

- `encabezado_seccion`: el título numerado de cada sección, con ícono y descripción.
- `tarjeta`: el recuadro blanco que contiene cada elemento.
- `tabla`: las tablas, con encabezado fijo y barra de desplazamiento cuando hay muchos registros.
- `barras_h` y `barras_nivel`: las gráficas de barras horizontales y las de barras por nivel de sobrestock.
- `kpi_html`: las tarjetas de indicadores, con la flecha y el color de la comparación contra el año anterior. El verde indica mejora y el rojo deterioro, según si al indicador le conviene subir o bajar.
- `grid`: acomoda varias tarjetas en columnas.
- `grafica_linea`: las gráficas de línea interactivas de Plotly.

**Por qué:** al definir cada componente una sola vez, todas las secciones tienen el mismo diseño y el código de las pestañas solo se encarga de calcular y acomodar la información.

**Resultado:** funciones de dibujo que se usan en los bloques 3.11 a 3.20.
"""),
    (280, 316, "3.8 Encabezado del tablero y carga del modelo", """
**Qué hace:**

- **Revisión de la data:** si no encuentra el archivo de datos, muestra un mensaje de error que indica volver a correr el paso 2.
- **Encabezado:** dibuja la franja azul marino con el logo de Nexxus, el nombre del tablero y el logo de Danu, si existe.
- **Datos y modelo:** carga los datos y entrena el modelo, mostrando el mensaje "Preparando el modelo de pronóstico…" mientras termina.

**Por qué:** el encabezado identifica la herramienta y a sus autores. El mensaje de espera avisa al usuario que la primera carga tarda unos segundos, porque en ese momento se entrena la red neuronal.

**Resultado:** el encabezado del tablero y la tabla `dp` con los pronósticos, que usan todas las secciones.
"""),
    (317, 353, "3.9 Barra de filtros", """
**Qué hace:** crea la barra de filtros con cinco controles y un botón:

- listas desplegables (`selectbox`) de Región, Producto, Categoría y Subcategoría;
- selector de rango de fechas (`date_input`), entre enero de 2024 y diciembre de 2025;
- botón **Limpiar**, que con la función `limpiar_filtros` regresa todos los filtros a su valor inicial.

Los filtros están encadenados: las opciones de Subcategoría dependen de la Categoría elegida, y las de Producto de ambas. Con los filtros elegidos se arma la máscara `mask`, que deja solo los registros que cumplen todas las condiciones. El último mes del rango (`T1`) funciona como mes base.

**Por qué:** los filtros permiten pasar de la vista general de toda la empresa a una región, una categoría o un producto específico. Encadenarlos evita elegir combinaciones que no existen. Los valores se guardan en `st.session_state`, lo que permite limpiarlos con un solo botón.

**Resultado:** la barra de filtros en pantalla y la tabla `dims` con los registros filtrados, que usan las dos pestañas.
"""),
    (354, 372, "3.10 Reglas de transferencia y pestañas", """
**Qué hace:**

- **Función `destinos`:** para cada producto, busca las regiones en las que ese mismo producto tiene nivel de sobrestock Bajo pronosticado. Da prioridad a las que no necesitan reabastecerse y a las de menor cobertura.
- **Función `texto_accion`:** escribe la acción final. Si la acción es transferir, indica la región de destino (por ejemplo, "Transferir a Ciudad de México"); si ninguna región cumple, recomienda liquidar.
- **Pestañas:** crea las dos pestañas del tablero, "Plan de acción" y "Diagnóstico".

**Por qué:** una transferencia solo tiene sentido si el producto va a una región donde sí se vende. Al elegir regiones con nivel Bajo y menor cobertura, el inventario se mueve a donde tiene mayor salida.

**Resultado:** las dos pestañas del tablero y las funciones que convierten el pronóstico en una acción concreta.
"""),
    (373, 420, "3.11 Plan de acción · 01 Acciones recomendadas", """
**Qué hace:** toma los producto-región del mes base y crea la primera sección de la pestaña:

- **Cuatro tarjetas, una por acción:** cada una muestra el número de producto-región, el valor de su inventario, qué hacer y las dos regiones donde más se presenta.
- **Lista de prioridades:** se controla con un selector de botones (`segmented_control`) y un interruptor "Ver todas" (`toggle`). Por defecto muestra los casos de reducir compras y transferir, ordenados por valor del inventario. La opción Reabastecer se ordena de menor a mayor cobertura.

**Por qué:** las tarjetas dan una visión rápida de cuántos productos necesitan cada acción y cuánto dinero representan. La lista ordena los casos para atender primero los que tienen más dinero detenido.

**Resultado:** con todos los filtros, 395 producto-región para reducir compras, 117 para transferir, 140 para reabastecer y 258 para mantener.
"""),
    (421, 436, "3.12 Plan de acción · 02 Distribución regional", """
**Qué hace:** crea dos elementos lado a lado:

- **Barras horizontales:** el inventario por liberar (acciones de reducir compras y transferir) en cada región.
- **Tabla de transferencias recomendadas:** para cada producto en nivel Crítico, indica la región de origen, la de destino, el valor del inventario y cómo cambiaría la cobertura al moverlo (por ejemplo, de 17.4 a 3.5 meses).

**Por qué:** muestra en qué regiones se concentra el inventario que se debe liberar y a dónde conviene moverlo, para resolver parte del sobrestock sin necesidad de descuentos.

**Resultado:** con todos los filtros, el inventario por liberar está en Bajío, Noroeste, Sureste y Sur, y las transferencias van principalmente a la Ciudad de México.
"""),
    (437, 482, "3.13 Plan de acción · 03 Consulta de pronósticos", """
**Qué hace:** permite consultar el pronóstico de casos específicos de dos formas:

- **Consulta por producto:** se elige un producto, una región y un mes base. Se muestra el nivel pronosticado, la acción recomendada, las razones (cobertura, demanda esperada y nivel observado) y una gráfica con la probabilidad de cada nivel.
- **Consulta por región:** se elige una región y un mes base. Se muestra cuántos productos quedan en cada nivel y la lista de productos con su acción.

**Por qué:** los gerentes de DanuStore necesitan revisar casos puntuales antes de hacer un pedido o un traspaso, y la probabilidad de cada nivel indica qué tan seguro está el modelo de su pronóstico.

**Resultado:** por ejemplo, las Botas P113 en el Sureste tienen 99% de probabilidad de estar en nivel Crítico, y el tablero recomienda transferirlas a la Ciudad de México.
"""),
    (483, 516, "3.14 Diagnóstico · Indicadores clave", """
**Qué hace:** inicia la pestaña de Diagnóstico y separa los datos en dos grupos:

- `rango`: todos los meses del periodo elegido, para las ventas y las unidades, que se acumulan;
- `cierre`: solo el último mes del periodo, para el inventario, que no se debe sumar mes a mes.

Después calcula cinco indicadores (ventas, unidades vendidas, cumplimiento de venta, valor del inventario al cierre y porcentaje del inventario en niveles Alto y Crítico) y los compara contra los mismos meses del año anterior.

**Por qué:** sumar el inventario de varios meses contaría las mismas piezas más de una vez. Con esta separación las cifras son correctas para cualquier rango de fechas.

**Resultado:** con todos los filtros, ventas de $316.8 M, cumplimiento de 17.0%, inventario al cierre de $90.4 M y 41.0% del inventario en niveles Alto y Crítico.
"""),
    (517, 537, "3.15 Diagnóstico · 01 Producto-región con mayor sobrestock", """
**Qué hace:** ordena los producto-región del mes de cierre de mayor a menor cobertura y los muestra en una tabla. La tabla incluye el nivel observado, la cobertura, la variación contra el mes anterior (en rojo si aumentó y en verde si disminuyó), el valor del inventario y el cumplimiento de venta. El interruptor "Ver todas" cambia la tabla de los 12 primeros casos a la lista completa.

**Por qué:** permite identificar de inmediato los productos con más inventario acumulado y si su situación está mejorando o empeorando.

**Resultado:** con todos los filtros, los primeros lugares son productos del Sureste con hasta 29 meses de inventario.
"""),
    (538, 556, "3.16 Diagnóstico · 02 Inventario por nivel de sobrestock", """
**Qué hace:** crea cuatro tarjetas, una por nivel de sobrestock. Cada una muestra el rango de meses del nivel, el número de producto-región, el valor del inventario, su porcentaje del total, la cobertura mediana y el cumplimiento de venta.

**Por qué:** muestra cómo se reparte el inventario entre los cuatro niveles y permite comparar el cumplimiento de venta de cada uno.

**Resultado:** con todos los filtros, el cumplimiento baja de 32.4% en el nivel Bajo a 7.4% en el nivel Crítico.
"""),
    (557, 571, "3.17 Diagnóstico · 03 Evolución mensual", """
**Qué hace:** agrupa los datos por mes y crea dos gráficas de línea con Plotly:

- las ventas de cada mes, en millones;
- el porcentaje del valor del inventario en niveles Alto y Crítico.

Al pasar el cursor sobre un punto aparece el mes y su valor exacto, y la barra de herramientas permite hacer zoom o descargar la gráfica.

**Por qué:** permite ver la tendencia de las ventas y del sobrestock a lo largo del tiempo, así como la temporada de fin de año.

**Resultado:** se observa que en noviembre y diciembre suben las ventas y baja el porcentaje del inventario en riesgo, que vuelve a subir en enero.
"""),
    (572, 587, "3.18 Diagnóstico · 04 Desempeño por región", """
**Qué hace:** crea dos elementos lado a lado:

- **Barras horizontales:** el valor del inventario en niveles Alto y Crítico de cada región.
- **Tabla de resumen:** ventas, cumplimiento, inventario, cobertura mediana y nivel de sobrestock predominante (la moda del nivel observado) de cada región, ordenada por ventas.

**Por qué:** la región es el factor que más influye en el sobrestock, por lo que conviene comparar las siete regiones en un solo lugar.

**Resultado:** con todos los filtros, la Ciudad de México vende su inventario en 3.0 meses y el Sureste en 13.4 meses.
"""),
    (588, 605, "3.19 Diagnóstico · 05 Desempeño por producto", """
**Qué hace:** crea dos elementos lado a lado:

- **Barras horizontales:** las ventas de cada subcategoría.
- **Tabla de detalle:** agrupada por categoría, con ventas, cumplimiento, cobertura mediana y cuántos producto-región de cada subcategoría están en niveles Alto o Crítico.

**Por qué:** permite identificar qué productos venden más y cuáles concentran el sobrestock, para enfocar descuentos o reducir compras.

**Resultado:** con todos los filtros, los tenis y las botas son las subcategorías que más venden, pero también tienen bajo cumplimiento (14.6%) y alta cobertura.
"""),
    (606, 616, "3.20 Pie de página", """
**Qué hace:** agrega al final del tablero una nota con los cortes de cada nivel de sobrestock, las reglas de cada acción, la forma en que se calculan las cifras y la fuente de los datos y del modelo.

**Por qué:** permite que cualquier persona de DanuStore entienda cómo leer el tablero sin conocer el código ni el modelo.

**Resultado:** el pie de página del tablero. Con este bloque termina el archivo `app.py`.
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
## 4. Verificar archivos

**Qué hace:** cuenta las líneas de `app.py` y lee la base desde la ruta de Drive guardada en el paso 2.

**Por qué:** confirma que los 20 bloques del paso 3 se escribieron completos y que la data se puede leer antes de lanzar la app. Así, si algo falla, se sabe que el problema no está en el tablero.

**Resultado:** `app.py` debe tener más de 600 líneas y la data debe tener 21,840 registros y 20 columnas. En la ejecución guardada se obtuvo 614 líneas y (21840, 20).
"""))
celdas.append(code(j(C[8]["source"]), C[8].get("outputs", [])))

celdas.append(md("""
## 5. Lanzar la app

**Qué hace:** la primera celda muestra la IP pública de la sesión de Colab. La segunda ejecuta `streamlit run app.py` en segundo plano (guardando los mensajes en `logs.txt`) y abre un túnel con localtunnel, que genera una dirección `https://...loca.lt` para ver el tablero desde el navegador.

**Por qué:** Colab no permite abrir directamente una página que corre dentro de la sesión, por lo que se necesita un túnel que la publique en internet. La IP funciona como contraseña de localtunnel.

**Cómo usarlo:**
1. Correr la primera celda y copiar la IP.
2. Correr la segunda celda y abrir la URL `https://...loca.lt`.
3. Pegar la IP y dar clic en Click to Submit.

**Resultado:** el tablero abierto en el navegador. La primera carga tarda unos segundos porque se entrena la red neuronal. El link deja de funcionar cuando se detiene la celda o se cierra la sesión de Colab.
"""))
celdas.append(code(j(C[10]["source"])))
celdas.append(code(j(C[11]["source"])))

celdas.append(md("""
### Alternativa si localtunnel no carga

**Qué hace:** descarga cloudflared y abre un túnel de Cloudflare hacia la app.

**Por qué:** a veces localtunnel no carga o tarda mucho. Cloudflare genera una dirección `https://...trycloudflare.com` que no pide contraseña.

**Cómo usarlo:** detener la celda anterior, correr esta y buscar en los mensajes la URL que termina en `trycloudflare.com`.
"""))
celdas.append(code(j(C[14]["source"])))

celdas.append(md("""
### Si algo falla: revisar el log

**Qué hace:** muestra las últimas 40 líneas de `logs.txt`, donde Streamlit guarda sus mensajes.

**Por qué:** si el tablero no abre o muestra un error, aquí aparece la causa (por ejemplo, un archivo que no se encontró).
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
