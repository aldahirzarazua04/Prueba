// Genera "TI3002C_Etapa 6.2_Dashboard_6.docx" (Equipo 6, DanuStore) con las capturas de imagenes/
// Uso: node generar_documento.js "salida.docx"
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  LevelFormat, WidthType, ShadingType, BorderStyle, PageBreak, TableOfContents, Footer, PageNumber, VerticalAlign,
} = require("docx");

const IMG = path.join(__dirname, "imagenes");
const OUT = process.argv[2] || path.join(__dirname, "TI3002C_Etapa 6.2_Dashboard_6.docx");
const FONT = "Times New Roman";
const PAGE_W = 12240, MARGIN = 1440, CONTENT = PAGE_W - 2 * MARGIN;

// ---------- utilidades ----------
function runs(text, base = {}) {
  // **negrita** y `código`
  const out = [];
  const re = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else out.push(new TextRun({ ...base, text: t.slice(1, -1), font: "Consolas", size: (base.size || 24) - 3 }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}
const P = (t, opt = {}) => new Paragraph({ children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 160, line: 300 }, ...opt });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const B = (t, lvl = 0) => new Paragraph({ numbering: { reference: "vinetas", level: lvl }, children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 80, line: 300 } });
const N = (t, ref) => new Paragraph({ numbering: { reference: ref, level: 0 }, children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 80, line: 300 } });
const NOTA = (t) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 160, line: 300 },
  shading: { fill: "EEF2F7", type: ShadingType.CLEAR, color: "auto" }, indent: { left: 200, right: 200 },
  children: [new TextRun({ text: "NOTA: ", bold: true }), ...runs(t)] });
const salto = () => new Paragraph({ children: [new PageBreak()] });

let nTabla = 0, nFig = 0;
function caption(prefix, t) {
  return new Paragraph({ alignment: AlignmentType.LEFT, spacing: { before: 120, after: 80 }, keepNext: true,
    children: [new TextRun({ text: `${prefix}. `, bold: true, size: 22 }), ...runs(t, { size: 22 })] });
}
const borde = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
const bordes = { top: borde, bottom: borde, left: borde, right: borde };
function tabla(titulo, encabezado, filas, anchosRel) {
  nTabla += 1;
  const total = anchosRel.reduce((a, b) => a + b, 0);
  const anchos = anchosRel.map((w) => Math.floor((w / total) * CONTENT));
  anchos[anchos.length - 1] += CONTENT - anchos.reduce((a, b) => a + b, 0);
  const celda = (txt, i, head, ultima = false) => new TableCell({
    width: { size: anchos[i], type: WidthType.DXA }, borders: bordes, verticalAlign: VerticalAlign.CENTER,
    shading: head ? { fill: "1F3864", type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(txt).split("\n").map((linea) => new Paragraph({ spacing: { after: 0 }, keepNext: !ultima,
      children: runs(linea, head ? { bold: true, color: "FFFFFF", size: 20 } : { size: 20 }) })),
  });
  const t = new Table({
    width: { size: CONTENT, type: WidthType.DXA }, columnWidths: anchos,
    rows: [new TableRow({ tableHeader: true, children: encabezado.map((h, i) => celda(h, i, true)) }),
      ...filas.map((f, k) => new TableRow({ cantSplit: true, children: f.map((c, i) => celda(c, i, false, k === filas.length - 1)) }))],
  });
  return [caption(`Tabla ${nTabla}`, titulo), t, new Paragraph({ spacing: { after: 120 }, children: [] })];
}
function figura(archivo, titulo, anchoPulg = 6.5) {
  nFig += 1;
  const buf = fs.readFileSync(path.join(IMG, archivo));
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const wpx = Math.round(anchoPulg * 96), hpx = Math.round((wpx * h) / w);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 0 },
      children: [new ImageRun({ type: "png", data: buf, transformation: { width: wpx, height: hpx },
        altText: { title: titulo, description: titulo, name: archivo } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
      children: [new TextRun({ text: `Figura ${nFig}. `, bold: true, size: 20 }), ...runs(titulo, { size: 20 })] }),
  ];
}
// Lista "número del recuadro: descripción"
const recuadros = (items) => items.map(([n, t]) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 80, line: 300 },
  indent: { left: 360 }, children: [new TextRun({ text: `${n}. `, bold: true, color: "C00000" }), ...runs(t)] }));

// ---------- contenido ----------
const c = [];

// Portada
const centro = (t, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: o.after ?? 200 },
  children: [new TextRun({ text: t, bold: o.bold, size: o.size ?? 24, underline: o.u ? {} : undefined })] });
c.push(new Paragraph({ spacing: { before: 1800 }, children: [] }));
c.push(centro("Instituto Tecnológico y de Estudios Superiores de Monterrey", { bold: true, size: 28, after: 400 }));
c.push(centro("Analítica de datos y herramientas de inteligencia artificial (Gpo 601)", { bold: true, size: 26, after: 600 }));
c.push(centro("Etapa 6.2. Dashboard", { bold: true, size: 32, u: true, after: 200 }));
c.push(centro("Reto DanuStore: tablero de movimiento de inventario", { size: 26, after: 900 }));
c.push(centro("Equipo 6 – Nexxus Consulting", { bold: true, size: 26, after: 300 }));
for (const n of ["Aldahir Zarazúa Núñez | A01571549", "Felix Samuel Vargas Mar | A01410658", "André Alberto Navarro de la Parra | A01278021",
  "Jaime Hernández González | A00840312", "Javier Alejandro Padilla Matus | A01571744"]) c.push(centro(n, { after: 120 }));
c.push(new Paragraph({ spacing: { before: 700 }, children: [] }));
c.push(centro("Campus Monterrey", { after: 300 }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Fecha de entrega: ", bold: true }), new TextRun("23 de noviembre de 2026")] }));
c.push(salto());

// Índice
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Índice", bold: true, size: 28 })] }));
c.push(new TableOfContents("Índice", { hyperlink: true, headingStyleRange: "1-2" }));
c.push(salto());

// ===================== 1. INTRODUCCIÓN =====================
c.push(H1("1. Introducción"));
c.push(H2("1.1 Objetivo general del proyecto"));
c.push(P("El objetivo del proyecto es ayudar a DanuStore a reducir el sobrestock de su inventario. Para lograrlo se construyó un tablero en Streamlit que junta dos cosas: lo que pasó con las ventas y el inventario en 2024 y 2025 (parte descriptiva) y lo que se espera que pase en los próximos tres meses según el modelo de Machine Learning de la Etapa 5.1 (parte predictiva). Con ambas partes, el tablero no solo muestra el problema, sino que propone qué hacer con cada producto en cada región."));
c.push(P("El tablero se llama **Movimiento de Inventario - DanuStore** y está organizado en cuatro pestañas: **Resumen**, **Plan de acción**, **Diagnóstico** y **Explorar**. Se pensó para que un gerente de compras o un gerente regional pueda revisarlo en pocos minutos cada mes y tomar decisiones con base en datos."));

c.push(H2("1.2 Problema"));
c.push(P("DanuStore compra y distribuye su inventario con base en un pronóstico interno (`units_expected`) que sobreestima la demanda. Como resultado, se vende solo una parte pequeña de lo que se espera y el inventario se acumula, sobre todo en las regiones que menos venden. En el periodo analizado se vendió en promedio el **17.0%** de las unidades esperadas y el **41.0%** del valor del inventario al cierre de diciembre de 2025 estaba en niveles de sobrestock Alto o Crítico."));
c.push(P("El problema tiene dos costos para la empresa. Por un lado, hay dinero detenido en mercancía que tardará muchos meses en venderse. Por otro lado, las regiones que sí venden (Ciudad de México y Monterrey) podrían quedarse sin piezas mientras otras regiones tienen de más. Por eso mismo el tablero busca responder tres preguntas: dónde está el sobrestock, hacia dónde va en los próximos tres meses y qué acción conviene tomar."));

c.push(H2("1.3 Variables utilizadas"));
c.push(P("Se utilizó la base mensual `data_DanuStore_Equipo6_Mensual.csv`, que tiene **21,840 registros** (7 regiones × 130 productos × 24 meses, de enero de 2024 a diciembre de 2025). En la Tabla 1 se describen las variables que se usan dentro del tablero."));
c.push(...tabla("Variables de la base que se utilizan en el tablero",
  ["Variable", "Descripción", "Uso en el tablero"],
  [["`region`", "Región de venta (7 regiones)", "Filtro, agrupación y destino de transferencias"],
   ["`category`, `subcategory`", "Categoría (4) y subcategoría (13) del producto", "Filtros, agrupación y variable del modelo"],
   ["`product_id`", "Identificador del producto (130)", "Filtro y consulta por producto"],
   ["`month`, `year`", "Mes y año del registro", "Rango de fechas, mes base y variable del modelo"],
   ["`units_expected`", "Unidades que se esperaba vender en el mes", "Demanda esperada, cumplimiento y variable del modelo"],
   ["`units_sold`", "Unidades vendidas en el mes", "Unidades vendidas y cumplimiento de venta"],
   ["`sales_amount`", "Monto de venta del mes ($)", "Ventas del periodo y ventas por mes"],
   ["`static_price`", "Precio de lista del producto ($)", "Valor del inventario y variable del modelo"],
   ["`percentage`", "Stock asignado ÷ unidades esperadas", "Variable del modelo"],
   ["`Stock_Restante_Mensual`", "Unidades que quedan al cierre del mes", "Valor del inventario y simulador de transferencias"],
   ["`Dias_Cobertura_Inventario`", "Días que tardaría en venderse el inventario", "Cobertura en meses y nivel de sobrestock"]],
  [2.4, 3.2, 3.4]));
c.push(P("Además, se calcularon dos variables nuevas. La **cobertura en meses** (`meses_inv` = días de cobertura ÷ 30.4) y el **valor del inventario** (`valor_inv` = stock restante × precio de lista). Con la cobertura se definieron los cuatro niveles de sobrestock usando los cuartiles de toda la base, igual que en la Etapa 5.1 (Tabla 2)."));
c.push(...tabla("Niveles de sobrestock definidos con los cuartiles de la cobertura",
  ["Nivel", "Cobertura del inventario", "Interpretación"],
  [["Bajo", "≤ 5.4 meses", "El inventario rota bien; puede faltar mercancía"],
   ["Medio", "5.4 a 8.8 meses", "Nivel aceptable, se monitorea"],
   ["Alto", "8.8 a 12.6 meses", "Exceso de inventario"],
   ["Crítico", "> 12.6 meses", "Inventario que tardará más de un año en venderse"]],
  [1.6, 2.6, 4.8]));
c.push(salto());

// ===================== 2. DASHBOARD DESCRIPTIVO =====================
c.push(H1("2. Dashboard descriptivo"));
c.push(P("La parte descriptiva del tablero corresponde a la pestaña **Diagnóstico** y a los indicadores históricos del **Resumen**. La historia que se quiere contar es sencilla: **DanuStore vende cada vez menos de lo que espera vender, el inventario crece más rápido que las ventas y el exceso se queda en las regiones con menor rotación.** Cada sección de la pestaña se lee de arriba hacia abajo y responde una pregunta: cómo va el negocio, en qué nivel está el inventario, cómo ha cambiado mes a mes y en qué regiones y productos se concentra."));
c.push(P("En los datos históricos se encontraron los siguientes problemas:"));
c.push(B("**Bajo cumplimiento de venta:** en 2024 y 2025 se vendió el **17.0%** de las unidades esperadas y el cumplimiento bajó **5.7%** contra el año anterior."));
c.push(B("**El inventario crece más que las ventas:** las ventas subieron **2.3%** ($316.8 M en el periodo), mientras que el valor del inventario al cierre subió **7.6%** ($90.4 M)."));
c.push(B("**Más inventario en riesgo:** el valor en Alto y Crítico pasó a **41.0%** del total, **3.5 puntos porcentuales** más que en diciembre de 2024."));
c.push(B("**Concentración regional:** Sureste, Noroeste, Sur y Bajío tienen **$36.2 M** en Alto y Crítico, mientras que Ciudad de México y Monterrey no tienen inventario en esos niveles."));
c.push(B("**Estacionalidad:** las ventas suben en noviembre y diciembre, pero en enero el porcentaje del inventario en Alto o Crítico vuelve a pasar de **50%**."));

c.push(H2("2.1 Distribución de elementos"));
c.push(P("En la Figura 1 se muestra la estructura general del tablero, que es la misma en las cuatro pestañas. Los números de los recuadros rojos se explican debajo de cada figura."));
c.push(...figura("01_general.png", "Estructura general del tablero: barra lateral, encabezado y pestañas.", 6.5));
c.push(...recuadros([
  ["1", "**Barra lateral con filtros (sidebar).** Tiene cuatro listas desplegables: Región, Categoría, Subcategoría y Producto, además del Rango de fechas y el botón **Limpiar filtros**, que regresa todo a su valor inicial. Los filtros aplican a todas las pestañas al mismo tiempo."],
  ["2", "**Recuadro de contexto.** Indica el mes base (el último mes del rango de fechas, Dic 2025), el trimestre que se pronostica (a Mar 2026) y cuántas combinaciones producto–región quedan con los filtros (910)."],
  ["3", "**Encabezado** con el nombre del tablero y el logotipo."],
  ["4", "**Pestañas** Resumen, Plan de acción, Diagnóstico y Explorar."],
]));
c.push(P("La pestaña Diagnóstico se divide en cuatro bloques numerados. El primero tiene los KPIs y la lista de producto–región con mayor sobrestock (Figura 2)."));
c.push(...figura("03_diag_kpis_lista.png", "Diagnóstico: KPIs históricos y lista de producto–región con mayor sobrestock.", 6.3));
c.push(...recuadros([
  ["1", "**Cinco KPIs:** Ventas ($316.8 M), Unidades vendidas (4.53 M uds), Cumplimiento de venta (17.0%), Valor del inventario al cierre ($90.4 M) e Inventario en Alto y Crítico (41.0% del valor). Cada uno muestra su variación contra el año anterior con flecha y color (verde si mejora, rojo si empeora)."],
  ["2", "**Botón tipo interruptor (toggle) Ver todas.** Por defecto la tabla muestra los primeros casos; al activarlo muestra las 910 combinaciones."],
  ["3", "**Tabla de mayor sobrestock**, ordenada de mayor a menor cobertura. Incluye el nivel, la cobertura, la variación contra el mes anterior, el valor del inventario y el cumplimiento de venta."],
]));
c.push(NOTA("Los KPIs de ventas, unidades y cumplimiento se acumulan en el rango de fechas. El inventario no se acumula: se toma solo del último mes del rango para no sumar el mismo stock varias veces."));

c.push(H2("2.2 Explicación de las gráficas"));
c.push(P("En la Tabla 3 se resumen las gráficas y tarjetas de la parte descriptiva, con su tipo, variables, objetivo y unidades."));
c.push(...tabla("Gráficas de la parte descriptiva (pestaña Diagnóstico)",
  ["Gráfica", "Tipo", "Variables", "Objetivo", "Unidades"],
  [["KPIs", "Tarjetas con indicador y variación", "Ventas, unidades, cumplimiento, valor del inventario, % en Alto/Crítico", "Ver de un vistazo cómo va el negocio contra el año anterior", "$ M, M uds, %, pp"],
   ["Producto–región con mayor sobrestock", "Tabla ordenada", "Producto, región, nivel, cobertura, variación, valor, cumplimiento", "Ubicar los casos más graves", "Meses, $ K, %"],
   ["Inventario por nivel de sobrestock", "Tarjetas por nivel", "Número de producto–región, valor, % del total, cobertura mediana, cumplimiento", "Ver cuánto dinero hay en cada nivel", "Casos, $ M, %, meses"],
   ["Ventas e inventario en riesgo por mes", "Barras y línea con doble eje", "Ventas por mes y % del valor del inventario en Alto/Crítico", "Relacionar la temporada de ventas con el sobrestock", "$ M (eje izquierdo) y % (eje derecho)"],
   ["Inventario en Alto y Crítico por región", "Barras horizontales", "Región y valor del inventario en Alto/Crítico", "Identificar las regiones con más exceso", "$ M"],
   ["Ventas por subcategoría", "Barras horizontales", "Subcategoría y monto de venta acumulado", "Ver qué productos mueven más dinero", "$ M"],
   ["Detalle por región y por subcategoría", "Tablas dentro de un expander", "Ventas, cumplimiento, inventario, cobertura, nivel predominante y casos en Alto/Crítico", "Consultar el detalle sin saturar la pantalla", "$ M, %, meses, casos"]],
  [2.0, 1.6, 2.4, 2.2, 1.4]));
c.push(P("En la Figura 3 se observan las tarjetas por nivel y la gráfica mensual. Se observa que el nivel Bajo concentra **$30.0 M** (33.2% del valor) con un cumplimiento de **32.4%**, mientras que el nivel Crítico tiene **$12.8 M** con un cumplimiento de solo **7.4%**. Es decir, entre más sobrestock tiene un producto, menos se vende de lo esperado."));
c.push(...figura("04_diag_niveles_tendencia.png", "Diagnóstico: inventario por nivel de sobrestock y evolución mensual.", 6.3));
c.push(...recuadros([
  ["1", "**Tarjetas por nivel** (Bajo, Medio, Alto y Crítico) con el rango de meses, el número de producto–región, el valor del inventario, la cobertura mediana y el cumplimiento de venta."],
  ["2", "**Gráfica de doble eje.** Las barras son las ventas mensuales en $ M (eje izquierdo) y la línea es el % del valor del inventario en Alto o Crítico (eje derecho). En noviembre y diciembre las ventas llegan a cerca de **$16 M** y la línea baja a **32.8%** (2024) y **37.0%** (2025); en enero de 2025 sube otra vez a **54.3%**."],
]));
c.push(P("En la Figura 4 se presenta el desempeño por región y por producto."));
c.push(...figura("05_diag_region_producto.png", "Diagnóstico: inventario en Alto y Crítico por región y ventas por subcategoría.", 6.3));
c.push(...recuadros([
  ["1", "**Barras de inventario en Alto y Crítico por región.** El Sureste encabeza con **$10.9 M**, seguido de Noroeste ($9.7 M), Sur ($9.2 M), Bajío ($6.4 M) y ZM Guadalajara ($889 K). Ciudad de México y Monterrey no aparecen porque no tienen inventario en esos niveles."],
  ["2", "**Barras de ventas por subcategoría.** Tenis ($53.3 M) y Botas ($47.1 M) son las subcategorías que más venden; Cinturones es la que menos ($8.1 M)."],
  ["3", "**Expander Ver detalle por región y por subcategoría**, que abre dos tablas con ventas, cumplimiento, inventario, cobertura y nivel predominante."],
]));

c.push(H2("2.3 Explicación técnica en Streamlit"));
c.push(P("El tablero se programó en un solo archivo `app.py` que se escribe y se ejecuta desde Google Colab. Se utilizó `st.set_page_config(layout=\"wide\")` para aprovechar todo el ancho de la pantalla. La estructura de la parte descriptiva es la siguiente:"));
c.push(B("**Barra lateral:** `with st.sidebar` con cuatro `st.selectbox` (región, categoría, subcategoría y producto), un `st.date_input` para el rango de fechas y un `st.button` con `on_click` que limpia los filtros. Las opciones de subcategoría y producto se ajustan según la categoría elegida."));
c.push(B("**Pestañas:** `st.tabs([\"Resumen\", \"Plan de acción\", \"Diagnóstico\", \"Explorar\"])`."));
c.push(B("**Rejillas de tarjetas:** los KPIs y las tarjetas por nivel se construyen como HTML con CSS Grid y se muestran con `st.html`. Así todas las tarjetas de una fila tienen la misma altura y quedan alineadas."));
c.push(B("**Columnas y contenedores:** `st.columns(2)` para poner dos gráficas lado a lado y `st.container(border=True)` para enmarcar la tabla de mayor sobrestock junto con su `st.toggle`."));
c.push(B("**Gráficas:** la gráfica mensual se hizo con Plotly (`go.Bar` y `go.Scatter` con eje secundario) y se muestra con `st.plotly_chart`. Las barras horizontales por región y subcategoría se dibujan en HTML para que coincidan en tamaño con las tarjetas."));
c.push(B("**Detalle:** `st.expander` para las tablas por región y subcategoría y para la sección de Metodología y definiciones al final de la página."));
c.push(B("**Rendimiento:** `@st.cache_data` en la carga del CSV para que el archivo se lea una sola vez."));
c.push(...tabla("Componentes de Streamlit en la parte descriptiva",
  ["Componente", "Dónde se usa", "Para qué"],
  [["`st.sidebar`, `st.selectbox`, `st.date_input`", "Barra lateral", "Filtros globales por región, categoría, subcategoría, producto y fecha"],
   ["`st.button(on_click=...)`", "Barra lateral", "Limpiar filtros"],
   ["`st.tabs`", "Debajo del encabezado", "Separar las cuatro vistas del tablero"],
   ["`st.html`", "KPIs, tarjetas, tablas y barras", "Diseño propio con CSS Grid"],
   ["`st.columns`, `st.container(border=True)`", "Bloques de la pestaña", "Acomodar gráficas lado a lado y enmarcar secciones"],
   ["`st.toggle`", "Tabla de mayor sobrestock", "Mostrar la lista completa"],
   ["`st.plotly_chart`", "Evolución mensual", "Gráfica interactiva con doble eje"],
   ["`st.expander`", "Detalle y metodología", "Ocultar información secundaria"],
   ["`@st.cache_data`", "Carga de datos", "Evitar leer el CSV en cada interacción"]],
  [3.0, 2.6, 3.4]));
c.push(salto());

// ===================== 3. DASHBOARD PREDICTIVO =====================
c.push(H1("3. Dashboard predictivo/modelado"));
c.push(P("La parte predictiva corresponde a las pestañas **Plan de acción** y **Explorar**, y a la parte superior del **Resumen**. Su objetivo es anticipar el nivel de sobrestock de cada producto–región en el trimestre siguiente al mes base y convertir ese pronóstico en una acción concreta: **reducir compras**, **transferir**, **reabastecer** o **mantener**. Con los filtros por defecto, el mes base es diciembre de 2025 y el pronóstico corresponde al trimestre que termina en marzo de 2026."));
c.push(P("Cabe mencionar que el tablero también incluye un simulador. Con él se puede ver qué pasaría con el inventario si se aplican una o varias de las acciones recomendadas, y con qué intensidad."));

c.push(H2("3.1 Modelos utilizados y variables de entrenamiento"));
c.push(P("Se utilizó la **Red Neuronal (MLP)** seleccionada en la Etapa 5.1, ya que fue el modelo con mejores resultados para pronosticar el nivel de sobrestock. El modelo se entrena dentro del tablero al iniciar la aplicación y se guarda en memoria con `@st.cache_resource`, por lo que no se vuelve a entrenar en cada interacción."));
c.push(...tabla("Configuración del modelo de Red Neuronal",
  ["Elemento", "Valor"],
  [["Algoritmo", "`MLPClassifier` de scikit-learn dentro de un `Pipeline` con `StandardScaler`"],
   ["Arquitectura", "1 capa oculta de 64 neuronas, activación ReLU, optimizador Adam"],
   ["Hiperparámetros", "alpha = 0.001, learning_rate_init = 0.001, max_iter = 500, early_stopping (10% de validación, 10 iteraciones sin mejora)"],
   ["Partición", "70% entrenamiento y 30% prueba, estratificada, random_state = 42"],
   ["Variables de entrada", "`units_expected`, `percentage`, `static_price`, `mes`, y `region` y `subcategory` en variables dummy (22 columnas en total)"],
   ["Variable objetivo", "Nivel de sobrestock promedio de los tres meses siguientes (t+1 a t+3): Bajo, Medio, Alto o Crítico"],
   ["Desempeño (Etapa 5.1)", "F1 macro 0.818, AUC 0.955 y F1 de 0.837 en la prueba con meses futuros"]],
  [2.4, 6.6]));
c.push(P("Con las probabilidades que entrega el modelo se calcularon tres resultados más que se usan en el tablero:"));
c.push(N("**Cobertura esperada en tres meses (`meses_fut`).** Es el promedio de la cobertura típica de cada nivel ponderado por la probabilidad del modelo: Σ P(nivel k) × cobertura mediana del nivel k. Sirve para dibujar hacia dónde se mueve cada punto en el mapa.", "calc"));
c.push(N("**Demanda esperada en terciles.** Las unidades esperadas se dividen en Baja (≤ 990 uds/mes), Media (990 a 1,380) y Alta (> 1,380).", "calc"));
c.push(N("**Acción recomendada.** Se obtiene al cruzar el nivel pronosticado con la demanda esperada, según las reglas de la Tabla 6.", "calc"));
c.push(...tabla("Reglas para asignar la acción recomendada",
  ["Acción", "Regla", "Qué se recomienda hacer", "Casos (Dic 2025)"],
  [["Reducir compras", "Alto, o Crítico con demanda baja", "Pausar o reducir el próximo pedido y activar promociones", "395 ($31.0 M)"],
   ["Transferir", "Crítico con demanda media o alta", "Mover inventario a regiones de mayor rotación antes de comprar", "117 ($14.7 M)"],
   ["Reabastecer", "Bajo con demanda alta", "Asegurar el próximo pedido para evitar faltantes", "140 ($17.0 M)"],
   ["Mantener", "El resto (Bajo o Medio)", "Conservar el nivel de compra y monitorear", "258 ($27.8 M)"]],
  [1.7, 2.4, 3.2, 1.7]));
c.push(P("Para la acción de transferir, el tablero elige la región destino buscando el mismo producto en otra región donde el modelo pronostica nivel Bajo, dando prioridad a las que necesitan reabastecer y luego a las de menor cobertura. Por último, el simulador aplica los siguientes supuestos:"));
c.push(B("**Reducir compras:** la cobertura esperada baja en el porcentaje elegido (de 0% a 80%, por defecto 30%)."));
c.push(B("**Transferir:** cada origen envía el porcentaje elegido de su inventario (de 0% a 100%, por defecto 50%), empezando por los de mayor valor. Cada destino solo recibe lo que puede vender sin pasar a nivel Alto (8.8 meses); lo que no cabe pasa a la siguiente región destino."));
c.push(B("**Reabastecer:** la cobertura sube al menos al límite entre Bajo y Medio (5.4 meses)."));
c.push(NOTA("El simulador es una aproximación con reglas sencillas. Sirve para comparar escenarios, no para calcular el pedido exacto de cada tienda."));

c.push(H2("3.2 Visualizaciones utilizadas y sus unidades"));
c.push(P("En la Tabla 7 se resumen las visualizaciones de la parte predictiva. Después se explica cada pantalla con su captura."));
c.push(...tabla("Visualizaciones de la parte predictiva",
  ["Visualización", "Tipo", "Variables", "Unidades"],
  [["Inventario sano (North Star)", "Tarjeta con 4 valores y mini tendencia", "% del valor del inventario con cobertura ≤ 6 meses: hoy, sin acciones, con acciones y meta", "% y pp"],
   ["KPIs del Resumen", "Tarjetas", "Ventas, inventario al cierre, % en Alto/Crítico, valor en riesgo en Mar 2026, casos que requieren acción", "$ M, %, pp, casos"],
   ["¿Hacia dónde van las regiones?", "Mapa de cuadrantes (dispersión con flechas)", "Cobertura (eje X), demanda esperada (eje Y, escala logarítmica), valor (tamaño), nivel (color)", "Meses, uds/mes, $"],
   ["Inventario que requiere acción por región", "Barras horizontales apiladas", "Región y valor por acción recomendada", "$ M"],
   ["Top 5 a atender", "Tabla", "Producto, región, nivel, acción, valor", "$ K"],
   ["Acciones recomendadas", "Tarjetas por acción", "Casos, valor, regiones principales", "Casos, $ M"],
   ["Lista de prioridades", "Tabla con selector", "Producto, región, nivel, acción, valor, cobertura", "$ K, meses"],
   ["¿Hacia dónde va el inventario en 3 meses?", "Mapa de cuadrantes o ranking de puntos", "Cobertura hoy, sin acciones y con acciones; demanda; valor", "Meses, uds/mes, $"],
   ["Escenario Mar 2026", "Panel comparativo", "Casos en Alto/Crítico, valor en riesgo, cobertura promedio", "Casos, $ M, meses"],
   ["Inventario por liberar y transferencias", "Barras horizontales y tabla", "Región, valor por liberar, origen, destino, cobertura", "$ M, meses"],
   ["Consulta por producto y por región", "Tarjetas, barra de probabilidad y tabla", "Nivel pronosticado, probabilidad por nivel, acción", "%, casos"]],
  [2.3, 2.0, 3.3, 1.4]));

c.push(H3("Resumen"));
c.push(P("El Resumen junta en una sola pantalla lo más importante del tablero (Figura 5)."));
c.push(...figura("02_resumen.png", "Pestaña Resumen.", 5.9));
c.push(...recuadros([
  ["1", "**Inventario sano (North Star).** Porcentaje del valor del inventario que se vende en 6 meses o menos. Hoy es **38.5%**, sin acciones bajaría a **25.5%** en marzo de 2026 y la meta es **50%**."],
  ["2", "**KPIs:** Ventas del periodo ($316.8 M), Inventario al cierre ($90.4 M), En Alto y Crítico hoy (41.0%), En riesgo en Mar 2026 (**$45.7 M**, 23.4% más que hoy) y Requieren acción (**652 casos** con $62.7 M de inventario)."],
  ["3", "**Mapa de cuadrantes.** Cada región aparece como un círculo hueco (hoy) y uno relleno (en tres meses), unidos por una flecha. El corte vertical está en 8.8 meses y el horizontal en 990 uds/mes, lo que forma cuatro cuadrantes: Alta rotación (reabastecer), Exceso con salida (transferir), Equilibrado (mantener) y Estancado (reducir compras)."],
  ["4", "**Barras apiladas** con el valor en $ M que requiere cada acción por región."],
  ["5", "**Tendencia mensual** de ventas y % en Alto/Crítico (la misma gráfica del Diagnóstico)."],
  ["6", "**Top 5 a atender:** los cinco casos con más valor por reducir compras o transferir. Botas P107 aparece tres veces (Bajío $526 K, Noroeste $355 K y Sureste $332 K)."],
]));

c.push(H3("Plan de acción"));
c.push(P("La primera sección del Plan de acción muestra cuántos casos hay en cada acción y la lista de prioridades (Figura 6)."));
c.push(...figura("06_plan_acciones.png", "Plan de acción: tarjetas de acciones recomendadas y lista de prioridades.", 6.3));
c.push(...recuadros([
  ["1", "**Tarjetas por acción** con los niveles que la activan, el número de producto–región, el valor del inventario, qué hacer y las dos regiones principales."],
  ["2", "**Selector de lista** (Prioridades, Reducir compras, Transferir, Reabastecer o Mantener). Prioridades junta los casos de reducir compras y transferir: **512 producto–región**."],
  ["3", "**Interruptor Ver todas** para mostrar la lista completa."],
  ["4", "**Tabla de prioridades** ordenada por valor del inventario, con la acción y la región destino cuando se trata de una transferencia."],
]));
c.push(P("La segunda sección es el simulador. En la Figura 7 se muestra con las tres acciones activadas y los valores por defecto."));
c.push(...figura("07_plan_simulador.png", "Plan de acción: simulador y mapa de cuadrantes con las acciones aplicadas.", 5.9));
c.push(...recuadros([
  ["1", "**Ver por:** cambia la gráfica entre Región, Subcategoría o Producto–región."],
  ["2", "**Simulador:** tres casillas (Reducir compras, Transferir y Reabastecer) y dos deslizadores para la intensidad. Debajo de cada casilla se indica a cuántos casos aplica."],
  ["3", "**Mapa de cuadrantes** con tres posiciones por región: hoy, sin acciones y con las acciones marcadas, de color según el nivel en marzo de 2026."],
  ["4", "**Escenario Mar 2026:** compara sin acciones (tachado) contra con acciones. Los casos en Alto o Crítico pasan de **512 a 80**, el valor en riesgo de **$45.7 M a $5.6 M** y la cobertura promedio de **8.9 a 7.0 meses**. Se transfieren **$7.3 M** y solo $13 K se quedan sin destino con capacidad."],
  ["5", "**Expander Cómo leer esta gráfica** con la explicación de los símbolos."],
]));
c.push(P("Al elegir Producto–región en Ver por, el mapa cambia a un ranking de puntos (Figura 8)."));
c.push(...figura("08_plan_ranking.png", "Plan de acción: ranking de producto–región en la vista Producto–región.", 5.9));
c.push(...recuadros([
  ["1", "**Ordenar por** (valor del inventario, mayor mejora, mayor deterioro o impacto de las acciones) y casilla **Ver 40** para pasar de 15 a 40 casos."],
  ["2", "**Ranking.** Cada renglón es un producto–región con su cobertura hoy, sin acciones y con acciones; a la derecha se muestra el cambio en meses y el valor. Por ejemplo, Botas P107 en Bajío baja **4.0 meses** de cobertura con las acciones."],
  ["3", "**Panel de escenario**, igual que en la vista por región."],
]));
c.push(P("La tercera sección muestra la distribución regional de las acciones (Figura 9)."));
c.push(...figura("09_plan_distribucion.png", "Plan de acción: inventario por liberar por región y transferencias recomendadas.", 6.3));
c.push(...recuadros([
  ["1", "**Inventario por liberar por región** (reducir compras más transferir): Bajío $13.2 M, Noroeste $11.5 M, Sureste $11.1 M y Sur $10.0 M."],
  ["2", "**Transferencias recomendadas:** 117 casos con origen, destino, valor y cobertura del origen y del destino. De ellos, **113 van a Ciudad de México** y 4 a Monterrey."],
]));

c.push(H3("Explorar"));
c.push(P("La pestaña Explorar permite consultar el pronóstico de un caso específico (Figura 10) o de una región completa (Figura 11)."));
c.push(...figura("10_explorar_producto.png", "Explorar: consulta por producto.", 6.3));
c.push(...recuadros([
  ["1", "**Selectores** de producto, región y mes base."],
  ["2", "**Resultado del pronóstico:** nivel pronosticado, acción recomendada y el porqué (cobertura en el mes base, demanda esperada y, si ya existe, el nivel observado). En el ejemplo, Botas P113 en el Sureste tiene **17.5 meses** de cobertura, demanda alta de 1,521 uds y se recomienda transferir a Ciudad de México."],
  ["3", "**Probabilidad por nivel** en una barra apilada. El modelo pronostica Crítico con **99%** de probabilidad."],
]));
c.push(...figura("11_explorar_region.png", "Explorar: consulta por región.", 6.3));
c.push(...recuadros([
  ["1", "**Selectores** de región y mes base."],
  ["2", "**Productos por nivel de sobrestock** pronosticado. En el Noroeste ningún producto queda en Bajo o Medio: 99 en Alto (76%) y 31 en Crítico (24%)."],
  ["3", "**Lista de productos de la región** ordenada de mayor a menor nivel, con su acción recomendada."],
]));

c.push(H2("3.3 Interactividad entre las gráficas"));
c.push(P("Las gráficas del tablero están conectadas entre sí. Se utilizaron los siguientes tipos de interacción:"));
c.push(B("**Filtros globales.** Cualquier cambio en la barra lateral recalcula todas las pestañas: KPIs, mapas, listas, simulador y consultas. El último mes del rango de fechas se vuelve el mes base del pronóstico."));
c.push(B("**Clic para filtrar.** En el Resumen, al dar clic en una región del mapa o en una barra de acciones, esa región se pone en el filtro de la barra lateral. Al hacerlo, el mapa y las barras bajan de nivel y muestran las subcategorías de esa región."));
c.push(B("**Simulador.** Al marcar una casilla o mover un deslizador cambian al mismo tiempo el mapa (o el ranking) y el panel de escenario."));
c.push(B("**Controles segmentados.** Ver por cambia la gráfica entre región, subcategoría y producto–región; el selector de la lista de prioridades cambia qué acción se muestra."));
c.push(B("**Interruptores y casillas.** Ver todas y Ver 40 amplían las tablas y el ranking sin salir de la pantalla."));
c.push(B("**Tooltips.** Al pasar el mouse por un punto del mapa se ve la cobertura hoy, sin acciones y con acciones, la demanda y el valor."));
c.push(B("**Consultas.** En Explorar, cambiar el producto, la región o el mes base actualiza el resultado y la barra de probabilidad."));

c.push(H2("3.4 Propuesta de valor y acciones con los resultados"));
c.push(P("El tablero se propone como una herramienta de revisión mensual del inventario. Al cierre de cada mes se actualiza la base, el modelo pronostica el siguiente trimestre y cada área recibe una lista de acciones. Con los resultados de diciembre de 2025 se proponen las siguientes acciones:"));
c.push(N("**Correo mensual al área de compras** con los 395 casos de Reducir compras ($31.0 M), ordenados por valor. El objetivo es pausar o reducir el próximo pedido, empezando por Bajío y Noroeste.", "prop"));
c.push(N("**Órdenes de transferencia para logística** con los 117 casos de Transferir ($14.7 M). Casi todos tienen como destino Ciudad de México, por lo que se puede planear un solo flujo de envío desde Sureste, Noroeste y Sur.", "prop"));
c.push(N("**Promociones en las regiones con inventario estancado.** Para los productos en Crítico con demanda baja (cuadrante Estancado) se propone enviar correos con descuentos a los clientes de esas regiones, ya que transferirlos no tiene sentido si tampoco se venden en otro lado.", "prop"));
c.push(N("**Alerta de reabastecimiento** a los gerentes de Ciudad de México y Monterrey con los 140 casos de Reabastecer ($17.0 M) para no perder ventas por falta de piezas.", "prop"));
c.push(N("**Reporte del Top 5 a la dirección** con el seguimiento del indicador Inventario sano contra la meta de 50%.", "prop"));
c.push(P("Según el simulador, si se aplican las tres acciones con los valores por defecto, el valor del inventario en riesgo bajaría de **$45.7 M a $5.6 M** en marzo de 2026 y los casos en Alto o Crítico de **512 a 80**."));
c.push(NOTA("Se detectó una inconsistencia en el indicador Inventario sano. Con las tres acciones activadas el panel de escenario mejora, pero el North Star baja de 25.5% (sin acciones) a **14.7%** (con acciones). Al revisar el cálculo se encontró que las transferencias llenan las regiones destino hasta 8.8 meses de cobertura (límite de Alto), por arriba de los 6 meses que el North Star considera sanos. Ciudad de México, Monterrey y Guadalajara pasan de Bajo a Medio y salen del inventario sano, aunque reciben el exceso de otras regiones. Por eso mismo se recomienda alinear ambos criterios, ya sea limitando las transferencias a 6 meses en el destino o midiendo el North Star como el % del valor fuera de Alto y Crítico."));

c.push(H2("3.5 Explicación técnica en Streamlit"));
c.push(P("La parte predictiva usa la misma barra lateral y las mismas pestañas de la parte descriptiva. Los componentes adicionales son los siguientes:"));
c.push(...tabla("Componentes de Streamlit en la parte predictiva",
  ["Componente", "Dónde se usa", "Para qué"],
  [["`@st.cache_resource`", "Entrenamiento del modelo", "Entrenar la red neuronal una sola vez y reutilizarla"],
   ["`st.plotly_chart(on_select=..., selection_mode=\"points\")`", "Mapa y barras del Resumen", "Detectar el clic en una región y filtrar el tablero"],
   ["`st.session_state`", "Filtros y callback `filtrar_por_clic`", "Guardar la región elegida y los valores de los filtros"],
   ["`st.segmented_control`", "Ver por y Lista de prioridades", "Cambiar de vista con botones en lugar de listas"],
   ["`st.checkbox`, `st.slider(disabled=...)`", "Simulador y Ver 40", "Activar acciones y elegir su intensidad; el deslizador se bloquea si la acción no está marcada"],
   ["`st.columns([2.3, 1])`, `st.columns(3)`", "Mapa con panel de escenario y simulador", "Dar más espacio a la gráfica que al panel"],
   ["`st.container(border=True)`", "Lista de prioridades y simulador", "Enmarcar cada bloque"],
   ["`st.selectbox`", "Explorar y Ordenar por", "Elegir producto, región, mes base y orden"],
   ["`st.html`", "North Star, tarjetas, escenario y tablas", "Tarjetas con diseño propio"],
   ["`st.expander`", "Cómo leer esta gráfica", "Explicar el mapa sin ocupar espacio"]],
  [3.4, 2.6, 3.0]));
c.push(P("Las gráficas de cuadrantes y el ranking se construyeron con `plotly.graph_objects` (`go.Scatter` con la demanda en escala logarítmica, flechas con `add_annotation` y cuadrantes y líneas de corte con `add_shape`). El simulador se programó en la función `simular()`, que recibe las acciones marcadas y los porcentajes, y regresa la cobertura con acciones, el valor transferido y el valor sin destino."));
c.push(salto());

// ===================== 4. INSIGHTS =====================
c.push(H1("4. Insights y hallazgos importantes"));
c.push(P("Dentro del tablero se encontraron los siguientes hallazgos. Cada insight incluye una imagen de evidencia tomada directamente del tablero, con la información que lo sustenta."));
c.push(H2("4.1 Insight 1: Se compra cada vez más, pero se vende lo mismo"));
c.push(P("**Insight:** Dentro del tablero se encontró que de 2024 a 2025 las ventas crecieron **2.3%**, mientras que el valor del inventario al cierre creció **7.6%**. Además, el cumplimiento de venta es de solo **17.0%** y bajó **5.7%** contra el año anterior. Se observa que el inventario crece más rápido que las ventas, lo que confirma que el origen del sobrestock está en la planeación de compras."));
c.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 0 }, children: [new TextRun({ text: "Imagen de evidencia (Insight 1):", bold: true })] }));
c.push(...figura("12_insight_compras_vs_ventas.png", "Evidencia del Insight 1: ventas, cumplimiento de venta y valor del inventario contra el año anterior (Diagnóstico).", 5.2));
c.push(H2("4.2 Insight 2: El sobrestock va a crecer si no se hace nada"));
c.push(P("**Insight:** El 41.0% del valor del inventario ya está en Alto o Crítico y el modelo pronostica que el valor en riesgo llegará a **$45.7 M** en marzo de 2026, **23.4%** más que hoy. Al mismo tiempo, el inventario sano bajaría de **38.5% a 25.5%**. No obstante, el tablero muestra que el problema se puede atacar: hay **652 casos** con una acción recomendada que suman $62.7 M de inventario."));
c.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 0 }, children: [new TextRun({ text: "Imagen de evidencia (Insight 2):", bold: true })] }));
c.push(...figura("13_insight_riesgo_crece.png", "Evidencia del Insight 2: indicador Inventario sano y KPIs del Resumen.", 6.5));
c.push(H2("4.3 Insight 3: El problema es regional"));
c.push(P("**Insight:** Sureste, Noroeste, Sur y Bajío concentran **$36.2 M** en Alto y Crítico, mientras que Ciudad de México y Monterrey tienen **$0**. La diferencia también se ve en la rotación: Ciudad de México vende el **33.5%** de lo esperado con 3.0 meses de cobertura, y el Sureste solo el **6.7%** con 13.4 meses. En el Noroeste, el modelo pronostica que ningún producto quedará en Bajo o Medio. Por eso mismo, las zonas metropolitanas son el destino natural del inventario que sobra: 113 de las 117 transferencias van a Ciudad de México."));
c.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 0 }, children: [new TextRun({ text: "Imagen de evidencia (Insight 3):", bold: true })] }));
c.push(...figura("14_insight_regional.png", "Evidencia del Insight 3: inventario en Alto y Crítico por región (Diagnóstico) y productos por nivel en el Noroeste (Explorar).", 6.5));
c.push(H2("4.4 Insight 4: Tenis y botas, los que más venden también tienen más exceso"));
c.push(P("**Insight:** Tenis ($53.3 M) y Botas ($47.1 M) generan casi un tercio de las ventas, pero al cierre de 2025 tienen **58 de 112** y **39 de 70** producto–región en Alto o Crítico, respectivamente, con un cumplimiento conjunto de **14.6%**. Además, ocho de los diez casos con más valor por atender son botas, y Botas P107 aparece tres veces en el Top 5. Esto indica que el exceso no se debe a que el producto no se venda, sino a que se asigna más de lo que cada región puede vender."));
c.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 0 }, children: [new TextRun({ text: "Imagen de evidencia (Insight 4):", bold: true })] }));
c.push(...figura("15_insight_tenis_botas.png", "Evidencia del Insight 4: ventas y sobrestock de tenis y botas (Diagnóstico) y Top 5 a atender (Resumen).", 6.5));
c.push(H2("4.5 Insight 5: La temporada alta esconde el problema"));
c.push(P("**Insight:** En noviembre y diciembre las ventas llegan a cerca de **$16 M** por mes y el porcentaje en Alto o Crítico baja a 32.8% (2024) y 37.0% (2025). Sin embargo, en enero de 2025 regresó a **54.3%**. Se observa que el fin de año hace ver mejor el inventario, pero no lo resuelve, por lo que no conviene comprar para enero con base en las ventas de diciembre."));
c.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 0 }, children: [new TextRun({ text: "Imagen de evidencia (Insight 5):", bold: true })] }));
c.push(...figura("16_insight_temporada.png", "Evidencia del Insight 5: ventas y % del inventario en Alto o Crítico por mes (Diagnóstico).", 6.5));
c.push(H2("4.6 Insight 6: Aplicar las tres acciones reduce casi todo el riesgo"));
c.push(P("**Insight:** Con el simulador se encontró que, al aplicar reducir compras (30%), transferir (50%) y reabastecer, los casos en Alto o Crítico bajarían de **512 a 80** y el valor en riesgo de **$45.7 M a $5.6 M** en marzo de 2026. Se transferirían **$7.3 M** de inventario y solo $13 K no tendrían una región destino con capacidad."));
c.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 0 }, children: [new TextRun({ text: "Imagen de evidencia (Insight 6):", bold: true })] }));
c.push(...figura("17_insight_simulador.png", "Evidencia del Insight 6: simulador con las tres acciones y escenario a marzo de 2026 (Plan de acción).", 6.3));
c.push(H2("4.7 Insight 7: El indicador North Star necesita ajustarse"));
c.push(P("**Insight:** Cabe mencionar que, con las mismas tres acciones, el indicador Inventario sano baja a **14.7%** en lugar de subir. Esto pasa porque las transferencias llenan las regiones destino hasta 8.8 meses de cobertura, por arriba de los 6 meses que el indicador considera sanos. El hallazgo muestra que el North Star y la regla de transferencias usan criterios distintos y se deben alinear antes de presentar la meta de 50% al socio formador."));
c.push(new Paragraph({ keepNext: true, spacing: { before: 120, after: 0 }, children: [new TextRun({ text: "Imagen de evidencia (Insight 7):", bold: true })] }));
c.push(...figura("18_insight_north_star.png", "Evidencia del Insight 7: indicador Inventario sano (Resumen) contra el escenario con acciones (Plan de acción).", 6.3));
c.push(salto());

// ===================== 5. CONCLUSIONES =====================
c.push(H1("5. Conclusiones generales de la actividad"));
c.push(P("Con esta actividad se logró pasar de los modelos de la Etapa 5 a una herramienta que DanuStore podría usar cada mes. El tablero cuenta una historia completa: primero muestra el problema con datos históricos (Diagnóstico), después anticipa cómo va a estar el inventario en tres meses (Resumen y Plan de acción) y, por último, permite revisar cada caso a detalle (Explorar)."));
c.push(P("Se concluye que el sobrestock de DanuStore no es un problema de todos los productos por igual, sino de la forma en que se asigna el inventario entre regiones. Las regiones metropolitanas venden y tienen inventario sano, mientras que el Sureste, el Noroeste, el Sur y el Bajío acumulan casi todo el exceso. Por eso mismo, las acciones con mayor efecto son reducir compras en esas regiones y transferir el exceso hacia Ciudad de México y Monterrey."));
c.push(P("En cuanto a la parte técnica, Streamlit permitió construir un tablero interactivo con poco código adicional: filtros globales en la barra lateral, pestañas, gráficas que filtran con un clic y un simulador que responde al momento. El uso de caché fue clave para que el modelo se entrene una sola vez y el tablero responda rápido."));
c.push(P("No obstante, se identificaron puntos por mejorar. El simulador usa reglas sencillas y no considera costos de envío ni capacidad de las tiendas, y el indicador Inventario sano debe alinearse con la regla de transferencias. Como siguiente paso se propone conectar el tablero a la base actualizada de cada mes y automatizar el envío de las listas de acciones por correo."));
c.push(salto());

// ===================== 6. CONTRIBUCIÓN INDIVIDUAL =====================
c.push(H1("6. Contribución individual"));
c.push(NOTA("Esta sección es una propuesta para que el equipo la revise. Cada integrante debe validar o corregir su contribución antes de la entrega."));
c.push(...tabla("Contribución individual de cada integrante (propuesta por validar)",
  ["Integrante", "Contribución"],
  [["Aldahir Zarazúa Núñez", "Integración del código del tablero y adaptación para que lea los archivos desde Google Drive en Colab. Propuestas de mejora de diseño a partir de la retroalimentación de los evaluadores. Documentación del código y redacción de este documento con las capturas del tablero."],
   ["Jaime Hernández González", "Desarrollo de la versión final del tablero: pestaña Resumen, indicador Inventario sano, mapa de cuadrantes, simulador de acciones y ranking por producto–región."],
   ["Javier Alejandro Padilla Matus", "Primera versión del tablero en Streamlit e integración del modelo de Red Neuronal de la Etapa 5.1 para el pronóstico del sobrestock."],
   ["Felix Samuel Vargas Mar", "Por confirmar: revisión de los hallazgos del tablero y apoyo en la redacción de insights y conclusiones."],
   ["André Alberto Navarro de la Parra", "Por confirmar: pruebas del tablero con distintos filtros y revisión de las cifras contra la base de datos."]],
  [2.6, 6.4]));

// ---------- documento ----------
const lista = (ref) => ({ reference: ref, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
  style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] });
const doc = new Document({
  creator: "Equipo 6 – Nexxus Consulting",
  title: "TI3002C Etapa 6.2 Dashboard Equipo 6",
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 30, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 240, after: 200 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: "vinetas", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    lista("calc"), lista("prop"),
  ] },
  features: { updateFields: true },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 15840 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } }, titlePage: true },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 20 })] })] }) },
    children: c,
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("OK", OUT, nTabla, "tablas", nFig, "figuras"); });
