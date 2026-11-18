# Tablero DanuStore (Streamlit) · Secciones 1.2 a 1.4

*Las cifras corresponden a la vista del tablero sin filtros (todas las regiones, categorías y productos) y con el periodo completo, de enero de 2024 a diciembre de 2025.*

## 1.2 Explicación del layout del Tablero

El tablero "Movimiento de Inventario - DanuStore" está organizado de arriba hacia abajo para que el usuario pase de una vista general a una consulta particular. En la parte superior se encuentra un encabezado en azul marino con el logo de Nexxus Consulting, el nombre del tablero y el logo de Danu Analítica, que identifica la herramienta y a sus autores. Debajo del encabezado se ubica la barra de filtros, que permanece visible y afecta a todo el tablero. En ella se puede seleccionar la región, el producto, la categoría, la subcategoría y el rango de fechas, y se incluye un botón para limpiar todos los filtros. Los filtros están encadenados: al elegir una categoría solo aparecen sus subcategorías y productos. El último mes del rango de fechas funciona como mes base, ya que en él se toma el inventario al cierre y a partir de él se hace el pronóstico.

El contenido se divide en dos pestañas que responden preguntas de negocio distintas. La primera, "Plan de acción", es predictiva: responde qué hacer con cada producto-región en el siguiente trimestre a partir del pronóstico de la red neuronal. La segunda, "Diagnóstico", es descriptiva: muestra cómo está hoy el inventario y dónde se concentra el problema. Las dos pestañas se dividen en secciones numeradas, cada una con un ícono, un título y una breve descripción.

La pestaña "Plan de acción" tiene tres secciones. La primera, "Acciones recomendadas", presenta cuatro tarjetas, una por cada acción posible: reducir compras, transferir, reabastecer y mantener. Cada tarjeta indica:

- los niveles de sobrestock que activan la acción;
- cuántos producto-región la requieren;
- el valor de su inventario;
- qué se debe hacer;
- las regiones donde más se presenta.

Debajo de las tarjetas aparece una lista de prioridades que se puede filtrar por acción y que, por defecto, muestra los casos de reducir compras y transferir ordenados por valor del inventario. La segunda sección, "Distribución regional", muestra a la izquierda el inventario por liberar en cada región. A la derecha presenta una tabla con las transferencias recomendadas, que indica para cada producto la región de origen, la región de destino, el valor del inventario y cómo cambiaría su cobertura al moverlo. La tercera sección, "Consulta de pronósticos", permite elegir un producto, una región y un mes para ver el nivel de sobrestock pronosticado, la acción sugerida, las razones de esa recomendación y la probabilidad que el modelo asigna a cada nivel. También permite consultar una región completa para ver cuántos productos quedan en cada nivel y la acción de cada uno.

La pestaña "Diagnóstico" inicia con una fila de cinco indicadores clave: ventas, unidades vendidas, cumplimiento de venta, valor del inventario al cierre y porcentaje del inventario en niveles Alto y Crítico. Cada indicador se compara contra el año anterior, en verde cuando es una mejora y en rojo cuando es un deterioro. Después vienen cinco secciones. La primera es una tabla de los producto-región con mayor sobrestock, ordenada por meses de cobertura. La segunda presenta cuatro tarjetas con la composición del inventario por nivel de sobrestock. La tercera contiene dos gráficas de evolución mensual, una de ventas y otra del inventario en niveles Alto y Crítico. La cuarta compara el desempeño de las siete regiones. La quinta muestra las ventas y el sobrestock por categoría y subcategoría.

Al final del tablero, un pie de página explica los cortes de cada nivel de sobrestock (Bajo hasta 5.4 meses, Medio de 5.4 a 8.8, Alto de 8.8 a 12.6 y Crítico más de 12.6), las reglas que definen cada acción, la forma en que se calculan las cifras y la fuente de los datos. En cuanto al diseño, se usan siempre los mismos colores para los niveles de sobrestock (verde, amarillo, naranja y rojo) y colores propios para cada acción. Las secciones se presentan en tarjetas blancas sobre un fondo gris claro y se distribuyen en dos columnas: a la izquierda la vista general y a la derecha el detalle.

## 1.3 Explicación general de la realización en Streamlit

El tablero se desarrolló en Python con la librería Streamlit y se ejecuta desde un notebook de Google Colab en cinco pasos:

1. Se instalan las librerías `streamlit` y `plotly`.
2. Se monta Google Drive y se copian la base mensual `data_DanuStore_Equipo6_Mensual.csv` y el logo de Danu. Si la base no se encuentra, el notebook pide subirla manualmente.
3. Con el comando `%%writefile` se escribe todo el código de la aplicación en el archivo `app.py`.
4. Se verifica que el archivo y la base estén completos (21,840 registros y 20 columnas).
5. Se lanza la aplicación con `streamlit run app.py` y se publica mediante un túnel (`localtunnel`, o `cloudflared` como alternativa), que genera una dirección para abrir el tablero desde el navegador.

El código de `app.py` se organiza en bloques. El primero carga y prepara los datos: calcula el número de mes y un índice de tiempo, traduce al español los nombres de regiones, categorías y subcategorías, convierte los días de cobertura en meses de inventario y calcula el valor del inventario como el stock restante multiplicado por el precio. Esta función usa `@st.cache_data`, por lo que la base se lee una sola vez y el tablero responde rápido al cambiar los filtros.

El segundo bloque reproduce el modelo seleccionado en la Etapa 5.1: una red neuronal (MLP) con una capa oculta de 64 neuronas, `alpha` de 0.001, tasa de aprendizaje de 0.001 y *early stopping*, precedida de una estandarización con `StandardScaler`. Sus variables de entrada son las unidades esperadas, el porcentaje de inventario planeado, el precio, el mes, la región y la subcategoría. El modelo se entrena con una partición 70/30 estratificada y con semilla 42, y pronostica el nivel de sobrestock del trimestre siguiente en cuatro niveles definidos por cuartiles. Para cada producto-región y cada mes, la red calcula el nivel más probable y la probabilidad de cada uno de los cuatro niveles. El modelo se guarda con `@st.cache_resource`, de modo que se entrena una sola vez por sesión y no cada vez que se mueve un filtro.

El tercer bloque convierte el pronóstico en una recomendación. Para ello cruza el nivel pronosticado con la demanda esperada, dividida en terciles (baja, media y alta):

- **Reducir compras:** nivel Alto, o nivel Crítico con demanda baja.
- **Transferir:** nivel Crítico con demanda media o alta.
- **Reabastecer:** nivel Bajo con demanda alta.
- **Mantener:** el resto de los casos.

Cuando la acción es transferir, el tablero busca el mismo producto en otra región con nivel Bajo pronosticado y elige la que tiene menor cobertura y no necesita reabastecerse. Si ninguna región cumple esa condición, recomienda liquidar el inventario.

La interacción se construyó con componentes nativos de Streamlit:

- listas desplegables para región, producto, categoría y subcategoría;
- un selector de fechas;
- un control segmentado y un interruptor para la lista de prioridades;
- pestañas para separar las dos vistas.

Los valores de los filtros se guardan en el estado de la sesión, lo que permite encadenarlos y limpiarlos con un solo botón. Las tarjetas, tablas, etiquetas de nivel y gráficas de barras se diseñaron con HTML y CSS propios, para darle al tablero una imagen corporativa con la paleta de Nexxus. Las gráficas de evolución mensual se hicieron con Plotly, que permite ver el valor de cada mes al pasar el cursor.

Por último, se definieron reglas de cálculo para que las cifras sean correctas con cualquier filtro:

- Las ventas, unidades y cumplimiento se acumulan en el rango de fechas elegido.
- El inventario se toma solo del último mes del rango, para no sumar el mismo inventario varias veces.
- En el Diagnóstico los niveles de sobrestock son los observados.
- En el Plan de acción los niveles son los pronosticados para el trimestre siguiente.

## 1.4 Insights más importantes del Tablero

**Más de la mitad del portafolio necesita una acción correctiva.** Con el pronóstico del trimestre siguiente a diciembre de 2025, el tablero recomienda:

- reducir compras en 395 producto-región ($31.0 millones de inventario);
- transferir inventario en 117 ($14.7 millones);
- reabastecer solo en 140 ($17.0 millones), casi todos en Ciudad de México y Monterrey.

Los dos primeros grupos suman 512 de las 910 combinaciones (56%) y $45.7 millones de inventario por liberar.

**El inventario por liberar está solo en cuatro regiones.**

- **Dónde está:** todo el inventario con acción de reducir compras o transferir se encuentra en Bajío ($13.2 millones), Noroeste ($11.5 millones), Sureste ($11.1 millones) y Sur ($10.0 millones). Ciudad de México, Monterrey y Guadalajara no tienen inventario por liberar.
- **A dónde se mueve:** de las 117 transferencias recomendadas, 113 van a Ciudad de México y 4 a Monterrey. En el destino, el mismo producto se vende en 2 a 5 meses, mientras que en el origen tardaría de 8 a 22 meses.
- **Ejemplo:** las botas P107 del Sureste pasarían de 17.4 a 3.5 meses de cobertura al transferirse a Ciudad de México.

**La diferencia entre regiones es muy grande.**

| Región | Duración del inventario | Cumplimiento de venta | Ventas del periodo |
|---|---|---|---|
| Ciudad de México | 3.0 meses | 33.5% | $112.6 millones |
| Sureste | 13.4 meses | 6.7% | $14.8 millones |

El Sureste también es la región con más inventario en niveles Alto y Crítico ($10.9 millones), seguida del Noroeste ($9.7 millones) y del Sur ($9.2 millones).

**El calzado concentra el mayor valor en riesgo.**

- **Ventas:** tenis y botas son las subcategorías que más venden, con $53.3 y $47.1 millones.
- **Rotación:** están entre las de menor cumplimiento (14.6%) y mayor cobertura (8.9 meses los tenis y 9.7 las botas).
- **Prioridades:** las botas y los tenis ocupan los primeros lugares de la lista por valor del inventario, con hasta $526 mil por producto-región.
- **Sobrestock:** 58 de los 112 producto-región de tenis están en nivel Alto o Crítico.

**El problema empeoró de 2024 a 2025.**

| Indicador | Cambio contra 2024 |
|---|---|
| Ventas | +2.3% |
| Unidades vendidas | +0.3% |
| Valor del inventario al cierre | +7.6% |
| Inventario en niveles Alto y Crítico | +3.5 puntos, hasta 41.0% del valor |

Además, el cumplimiento de venta es de apenas 17.0%. DanuStore sigue comprando más de lo que vende.

**La temporada de noviembre y diciembre es la única que reduce el sobrestock.** En esos meses las ventas mensuales suben de cerca de $12 millones a cerca de $16 millones. La parte del inventario en niveles Alto y Crítico baja de alrededor de 50% a entre 33% y 41%, y vuelve a subir en enero. Conviene aprovechar esa temporada para desplazar el inventario acumulado y no hacer pedidos grandes para el inicio del año.

**El mismo producto puede necesitar acciones opuestas según la región.** La consulta de pronósticos lo muestra:

- **Botas P113 en el Sureste:** tienen 99% de probabilidad de estar en nivel Crítico el siguiente trimestre, y el tablero recomienda transferirlas a Ciudad de México.
- **Noroeste completo:** sus 130 productos quedan pronosticados en nivel Alto (99) o Crítico (31).

Esto confirma que las decisiones de compra y distribución deben tomarse por producto y por región, y no solo por producto.
