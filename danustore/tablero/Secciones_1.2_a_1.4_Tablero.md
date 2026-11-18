# Tablero DanuStore (Streamlit) · Secciones 1.2 a 1.4

Cifras tomadas del tablero ejecutado con `data_DanuStore_Equipo6_Mensual.csv`, sin filtros (todas las regiones, categorías y productos) y con el periodo completo (enero 2024 a diciembre 2025).

## 1.2 Explicación del layout del Tablero

El tablero **"Movimiento de Inventario - DanuStore"** se organiza de arriba hacia abajo en cuatro zonas, para que el usuario pase de lo general a lo particular.

**1. Encabezado.** Una franja azul marino con el logo de Nexxus Consulting, el título del tablero y el logo de Danu Analítica. Identifica al tablero y a sus autores.

**2. Barra de filtros.** Está siempre visible y afecta a las dos pestañas:

- Región, Producto, Categoría y Subcategoría. Los filtros están encadenados: al elegir una categoría, solo aparecen sus subcategorías y productos.
- Rango de fechas, de enero 2024 a diciembre 2025.
- Botón **Limpiar**, que regresa todo a su valor inicial.

El último mes del rango funciona como **mes base**: en él se toma el inventario al cierre y desde él se hace el pronóstico.

**3. Dos pestañas**, una para cada pregunta de negocio:

| Pestaña | Pregunta que responde | Tipo de análisis | Secciones |
|---|---|---|---|
| **Plan de acción** | ¿Qué hacer con cada producto-región en el próximo trimestre? | Predictivo (Red Neuronal de la Etapa 5.1) | 01 Acciones recomendadas · 02 Distribución regional · 03 Consulta de pronósticos |
| **Diagnóstico** | ¿Cómo está hoy el inventario y dónde se concentra el problema? | Descriptivo (datos observados) | Indicadores clave · 01 Producto-región con mayor sobrestock · 02 Inventario por nivel · 03 Evolución mensual · 04 Desempeño por región · 05 Desempeño por producto |

**Pestaña Plan de acción**

- **01 Acciones recomendadas.** Cuatro tarjetas, una por acción: Reducir compras, Transferir, Reabastecer y Mantener. Cada tarjeta muestra:
  - el color de la acción y los niveles de sobrestock que la activan;
  - el número de producto-región y el valor de su inventario;
  - qué hacer y las regiones principales.

  Debajo hay una **lista de prioridades** con un selector por acción y la opción "Ver todas".
- **02 Distribución regional.**
  - A la izquierda, barras con el inventario por liberar en cada región.
  - A la derecha, la tabla de transferencias recomendadas: producto, región de origen, región de destino, valor e indicador de cobertura de origen → destino.
- **03 Consulta de pronósticos.**
  - **Consulta por producto:** se elige producto, región y mes base. Se muestra el nivel pronosticado, la acción y el porqué, junto con una gráfica de la probabilidad de cada nivel.
  - **Consulta por región:** muestra cuántos productos hay en cada nivel y la lista de productos con su acción.

**Pestaña Diagnóstico**

- **Fila de 5 indicadores (KPI):** ventas, unidades vendidas, cumplimiento de venta, valor del inventario al cierre y porcentaje del inventario en niveles Alto y Crítico. Cada uno compara contra el año anterior. El verde indica una mejora y el rojo un deterioro.
- **01 Producto-región con mayor sobrestock:** tabla ordenada por cobertura. Muestra la variación contra el mes anterior, el valor del inventario y el cumplimiento de venta.
- **02 Inventario por nivel de sobrestock:** cuatro tarjetas (Bajo, Medio, Alto y Crítico). Cada una trae su rango en meses, el número de producto-región, el valor, el porcentaje del total, la cobertura mediana y el cumplimiento.
- **03 Evolución mensual:** dos gráficas de línea interactivas. Una muestra las ventas por mes y la otra el porcentaje del inventario en niveles Alto y Crítico.
- **04 Desempeño por región:** barras del inventario en Alto y Crítico por región, más una tabla resumen. La tabla incluye ventas, cumplimiento, inventario, cobertura y nivel predominante.
- **05 Desempeño por producto:** barras de ventas por subcategoría y una tabla de detalle por categoría y subcategoría. La tabla indica cuántos producto-región están en Alto o Crítico.

**4. Pie de página.** Explica:

- los cortes de los niveles (Bajo ≤ 5.4, Medio 5.4–8.8, Alto 8.8–12.6 y Crítico > 12.6 meses);
- las reglas de cada acción;
- cómo se calculan las cifras;
- la fuente de datos.

**Criterios de diseño**

- **Colores de nivel consistentes:** verde, amarillo, naranja y rojo para Bajo, Medio, Alto y Crítico, en tarjetas, etiquetas y gráficas.
- **Colores de acción propios:** cada acción tiene su color, distinto al de los niveles.
- **Secciones numeradas:** cada sección tiene número e ícono, en tarjetas blancas sobre fondo gris claro.
- **Ancho de pantalla:** se aprovecha completo con dos columnas por sección. A la izquierda queda la vista general y a la derecha el detalle.

## 1.3 Explicación general de la realización en Streamlit

El tablero se desarrolló en **Python con Streamlit** y se ejecuta desde un notebook de Google Colab en cinco pasos:

1. **Instalar librerías.** Se instalan `streamlit` y `plotly`.
2. **Traer los datos desde Google Drive.** Se copian el CSV mensual y el logo de Danu. Si el CSV no se encuentra, la celda pide subirlo manualmente.
3. **Escribir la aplicación.** El comando `%%writefile` guarda todo el código en `app.py`.
4. **Verificar los archivos.** Se revisan el tamaño de `app.py` y las dimensiones de la base (21,840 × 20).
5. **Lanzar la app.** Se ejecuta `streamlit run app.py` y se publica con un túnel (`localtunnel`, con `cloudflared` como alternativa) para abrirla desde el navegador.

**Estructura del código (`app.py`)**

- **Carga y preparación de datos.** La función `cargar_datos` lee la base y prepara las variables del tablero:
  - el número de mes;
  - un índice de tiempo;
  - nombres en español de regiones, categorías y subcategorías;
  - los meses de inventario (días de cobertura ÷ 30.4);
  - el valor del inventario (stock restante × precio).

  Usa `@st.cache_data`, así que el archivo se lee una sola vez.
- **Modelo de pronóstico.** La función `entrenar_y_pronosticar` reproduce la **Red Neuronal (MLP) seleccionada en la Etapa 5.1**:
  - Variables de entrada: `units_expected`, `percentage`, `static_price`, mes, región y subcategoría (one-hot).
  - Arquitectura: `StandardScaler` + MLP con una capa de 64 neuronas, `alpha=0.001`, `learning_rate_init=0.001` y *early stopping*.
  - Entrenamiento: partición 70/30 estratificada con `random_state=42`.
  - Objetivo: el nivel de sobrestock del trimestre siguiente, en 4 niveles por cuartiles.
  - Resultado: el modelo calcula para cada producto-región y mes el nivel pronosticado y la probabilidad de cada nivel.
  - Se guarda con `@st.cache_resource`, así que se entrena una sola vez por sesión y no cada vez que se mueve un filtro.
- **Reglas de acción.** El nivel pronosticado se cruza con la demanda esperada (terciles de `units_expected`):
  - **Reducir compras:** nivel Alto, o Crítico con demanda baja.
  - **Transferir:** Crítico con demanda media o alta.
  - **Reabastecer:** Bajo con demanda alta.
  - **Mantener:** el resto de los casos.

  Para cada transferencia, la función `destinos` busca el mismo producto en otra región con nivel Bajo pronosticado. Da prioridad a la región que no necesita reabastecer y que tiene menor cobertura. Si ninguna región cumple, recomienda liquidar.
- **Filtros e interacción.** Los filtros usan componentes nativos de Streamlit:
  - `selectbox` para región, producto, categoría y subcategoría;
  - `date_input` para el rango de fechas;
  - `segmented_control` y `toggle` para la lista de prioridades;
  - `tabs` para las pestañas.

  Viven en `st.session_state`, lo que permite encadenarlos y limpiarlos con un botón. Cada cambio vuelve a calcular las vistas al instante.
- **Visualización.** Las tarjetas, tablas, etiquetas de nivel y barras se construyen con HTML y CSS propios (`st.html`), para tener un diseño corporativo con la paleta de Nexxus. Las gráficas de evolución mensual usan **Plotly**, que permite ver el valor de cada mes al pasar el cursor.
- **Reglas de cálculo.**
  - Ventas, unidades y cumplimiento se **acumulan** en el rango de fechas.
  - El inventario se toma **solo del último mes** del rango, para no sumar el mismo inventario varias veces.
  - Los niveles del Diagnóstico son los **observados**; los del Plan de acción son los **pronosticados** para el trimestre siguiente.

## 1.4 Insights más importantes del Tablero

1. **Más de la mitad de los producto-región necesita una acción correctiva.** Con el pronóstico del trimestre siguiente al cierre de diciembre 2025:
   - **395** producto-región deben **reducir compras** ($31.0 M de inventario).
   - **117** deben **transferir** inventario ($14.7 M).

   Juntos son 512 de 910 (56%) y **$45.7 M** de inventario por liberar. Solo **140** necesitan reabastecerse ($17.0 M), y se concentran en Ciudad de México y Monterrey.
2. **El inventario por liberar está solo en cuatro regiones.** Bajío ($13.2 M), Noroeste ($11.5 M), Sureste ($11.1 M) y Sur ($10.0 M) concentran todo el inventario con acción de reducir o transferir. Ciudad de México, Monterrey y Guadalajara no tienen inventario por liberar.
3. **Ciudad de México es el destino natural de las transferencias.** De las 117 transferencias recomendadas, 113 van a Ciudad de México y 4 a Monterrey. En el destino, el mismo producto se vende en 2 a 5 meses; en el origen tarda de 8 a 22 meses. Por ejemplo, las Botas P107 del Sureste pasarían de 17.4 a 3.5 meses de cobertura.
4. **El calzado concentra el mayor valor en riesgo.**
   - **Botas** y **tenis** encabezan la lista de prioridades por valor de inventario (hasta $526 K por producto-región).
   - Son también las subcategorías que más venden: $53.3 M y $47.1 M.
   - Tienen el menor cumplimiento (14.6%) y la mayor cobertura: 8.9 meses los tenis, 9.7 meses las botas y 10.0 meses las bolsas.
   - **58 de 112** producto-región de tenis están en Alto o Crítico.
5. **La brecha entre regiones es muy grande.** En Ciudad de México el inventario dura **3.0 meses**, con un cumplimiento de **33.5%** y $112.6 M en ventas. En el Sureste dura **13.4 meses**, con un cumplimiento de **6.7%** y solo $14.8 M en ventas. El Sureste tiene el mayor inventario en Alto y Crítico ($10.9 M), seguido de Noroeste ($9.7 M) y Sur ($9.2 M).
6. **El problema empeora año con año.** De 2024 a 2025:
   - las ventas crecieron solo **2.3%** y las unidades **0.3%**;
   - el valor del inventario al cierre creció **7.6%**;
   - la parte del inventario en niveles Alto y Crítico subió **3.5 puntos**, hasta el **41.0%**;
   - el cumplimiento de venta es de apenas **17.0%** y cayó 5.7% contra el año anterior.

   DanuStore compra más de lo que vende.
7. **La temporada alta de noviembre-diciembre es la única que reduce el sobrestock.** Las ventas mensuales suben de ≈ $12 M a ≈ $16 M en noviembre y diciembre. En esos meses la parte del inventario en Alto y Crítico baja de ≈ 50% a ≈ 33%–41%, y vuelve a subir en enero. Conviene aprovechar esa temporada para liquidar inventario y no pedir más para el inicio del año.
8. **Un mismo producto puede estar en niveles opuestos según la región.** La consulta por producto lo muestra. Las Botas P113 en el Sureste tienen **99%** de probabilidad de estar en nivel Crítico el siguiente trimestre, y el modelo recomienda transferirlas a Ciudad de México. En el Noroeste, los 130 productos quedan en Alto (99) o Crítico (31). Esto confirma que la decisión debe tomarse por **producto y región**, no solo por producto.
