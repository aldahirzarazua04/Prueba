// Genera "Evidencia 2_6.docx" (Equipo 6, DanuStore)
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  LevelFormat, WidthType, ShadingType, BorderStyle, PageBreak, TableOfContents, Footer, PageNumber, VerticalAlign,
} = require("docx");

const IMG = path.join(__dirname, "img");
const OUT = process.argv[2];
const FONT = "Times New Roman";
const PAGE_W = 12240, MARGIN = 1440, CONTENT = PAGE_W - 2 * MARGIN; // 9360 DXA = 6.5"

// ---------- utilidades ----------
function runs(text, base = {}) {
  // **negrita**, `código`, *cursiva*
  const out = [];
  const re = /(\*\*[^*]+\*\*|`[^`]+`|\*[^*\s][^*]*\*)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else if (t.startsWith("`")) out.push(new TextRun({ ...base, text: t.slice(1, -1), font: "Consolas", size: (base.size || 24) - 3 }));
    else out.push(new TextRun({ text: t.slice(1, -1), italics: true, ...base }));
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
const N = (t, ref = "numeros") => new Paragraph({ numbering: { reference: ref, level: 0 }, children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 80, line: 300 } });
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
      children: [new TextRun({ text: `Figura ${nFig}. `, bold: true, size: 20 }), ...runs(titulo, { size: 20, italics: true })] }),
  ];
}

// ---------- contenido ----------
const c = [];

// Portada
const centro = (t, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: o.after ?? 200 },
  children: [new TextRun({ text: t, bold: o.bold, size: o.size ?? 24, underline: o.u ? {} : undefined })] });
c.push(new Paragraph({ spacing: { before: 1800 }, children: [] }));
c.push(centro("Instituto Tecnológico y de Estudios Superiores de Monterrey", { bold: true, size: 28, after: 400 }));
c.push(centro("Analítica de datos y herramientas de inteligencia artificial (Gpo 601)", { bold: true, size: 26, after: 600 }));
c.push(centro("Evidencia 2. Análisis de Aprendizaje Automático", { bold: true, size: 32, u: true, after: 200 }));
c.push(centro("Reto DanuStore: sobrestock de inventario", { size: 26, after: 900 }));
c.push(centro("Equipo 6 – Nexxus Consulting", { bold: true, size: 26, after: 300 }));
for (const n of ["Aldahir Zarazúa Núñez | A01571549", "Felix Samuel Vargas Mar | A01410658", "André Alberto Navarro de la Parra | A01278021",
  "Jaime Hernández González | A00840312", "Javier Alejandro Padilla Matus | A01571744"]) c.push(centro(n, { after: 120 }));
c.push(new Paragraph({ spacing: { before: 700 }, children: [] }));
c.push(centro("Campus Monterrey", { after: 300 }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Fecha de entrega: ", bold: true }), new TextRun("05 de noviembre de 2026")] }));
c.push(salto());

// Índice
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Índice", bold: true, size: 28 })] }));
c.push(new TableOfContents("Índice", { hyperlink: true, headingStyleRange: "1-2" }));
c.push(salto());

// ===================== I. RESUMEN ESTADÍSTICO =====================
c.push(H1("I. Resumen de los mejores resultados estadísticos"));
c.push(P("En los análisis estadísticos del reto (exploración de datos, correlaciones, pruebas de hipótesis y modelos) se encontraron varios hallazgos con valor directo para DanuStore. El socio formador busca entender por qué se acumula inventario y cómo evitarlo, por lo que este resumen se centra en lo que cada resultado significa para la operación de la empresa. Todas las cifras se obtuvieron de la base mensual `data_DanuStore_Equipo6_Mensual.csv` (7 regiones × 130 productos × 24 meses, 2024–2025, 21,840 registros) y se pueden reproducir con el notebook del equipo."));

c.push(H2("1.1 Las ventas reales están muy por debajo de lo esperado"));
c.push(P("DanuStore vende en promedio solo el **15.7%** de las unidades que espera vender (la mediana es de 12.0%). En total, el pronóstico interno `units_expected` es **≈ 5.9 veces** mayor que la venta real. Además, de 2024 a 2025 la demanda esperada creció 6.4% y el stock 6.3%, mientras que las ventas solo crecieron 0.29%: la empresa planea y compra cada vez más, pero vende lo mismo."));
c.push(P("**Implicación de negocio:** el origen del sobrestock está en la planeación. Como el inventario se asigna con base en un pronóstico inflado, cualquier mejora en el pronóstico reduce directamente las compras excesivas."));

c.push(H2("1.2 El inventario tarda meses en venderse"));
c.push(P("La cobertura mediana es de **266.6 días** (≈ 8.8 meses de inventario), contra 45 a 90 días que se consideran sanos en la industria de ropa. Esto equivale a una rotación de ≈ 1.4 vueltas al año (365 ÷ 266.6), cuando el sector maneja entre 3 y 8 vueltas, según las fuentes revisadas por el equipo. Solo el **2.9%** de los registros tiene 3 meses de inventario o menos. El stock que se planea para cubrir ≈ 33 días de la demanda esperada termina durando meses, porque la venta real es mucho menor."));

c.push(H2("1.3 La región explica casi todo el problema"));
c.push(P("La región explica el **88.7%** de la variación del cumplimiento de ventas (η²) y es la variable con mayor relación con el nivel de sobrestock (Chi² ≈ 32,373, p < 0.001). La cobertura mediana va de **109 días en Ciudad de México** y 160 en Monterrey hasta **472 días en el Sureste**. Las ventas también son estacionales: en noviembre y diciembre se vende ≈ 22% más que en un mes promedio, algo que el pronóstico actual no considera."));
c.push(P("**Implicación de negocio:** las zonas metropolitanas (CDMX, Monterrey y Guadalajara) son el destino natural para redistribuir inventario de las regiones que menos venden."));

c.push(H2("1.4 El indicador actual de DanuStore no detecta el sobrestock"));
c.push(P("DanuStore mide su inventario con `percentage` (stock ÷ unidades esperadas). Al compararlo con los meses de inventario reales, los productos que la empresa considera \"normales\" (≤ 105%) terminan con **más** sobrestock Alto o Crítico (64%) que los que marca como \"muy altos\" (> 120%, 31%). Como el denominador es el pronóstico inflado, el indicador no refleja la situación real."));
c.push(...figura("c068_0.png", "Nivel real de sobrestock (cuartiles de meses de inventario) según el porcentaje planeado por DanuStore.", 6.0));

c.push(H2("1.5 Dos de cada tres combinaciones producto-región tienen sobrestock"));
c.push(P("Con la segmentación K-means se encontró que **419 de las 910** combinaciones producto-región (46%) están en sobrestock severo (≈ 370 días de cobertura) y otro **19%** (169) son productos de precio alto con sobrestock (≈ 336 días). El grupo de mejor rotación (322, 35%) tampoco llega a una cobertura saludable (≈ 159 días). El grupo de precio alto es el más pequeño, pero concentra el **37%** del dinero detenido en inventario."));
c.push(...figura("c042_0.png", "Número de combinaciones producto-región por cluster (K-means, k = 3).", 4.6));

c.push(H2("1.6 El sobrestock se puede anticipar con tres meses de ventaja"));
c.push(P("La Red Neuronal (MLP) pronostica el nivel de sobrestock del siguiente trimestre (Bajo, Medio, Alto o Crítico) con un **F1 macro de 0.818 y un AUC de 0.955** (partición 70/30). En la prueba más exigente, con meses futuros que el modelo nunca vio, obtiene un **F1 de 0.837**, y cuando se equivoca solo confunde niveles vecinos."));
c.push(...tabla("Resumen de los principales resultados estadísticos y su significado para DanuStore",
  ["Indicador", "Resultado", "Qué significa para DanuStore"],
  [["Venta real ÷ venta esperada", "15.7% (promedio); 12.0% (mediana)", "El pronóstico interno sobreestima la demanda ≈ 6 veces"],
   ["Crecimiento 2024 → 2025", "Esperado +6.4%, stock +6.3%, ventas +0.29%", "Se compra más cada año sin vender más"],
   ["Cobertura de inventario", "Mediana 266.6 días; 2.9% ≤ 3 meses", "El inventario tarda ≈ 9 meses en venderse (industria: 45–90 días)"],
   ["Peso de la región", "η² = 88.7% del cumplimiento", "Redistribuir hacia CDMX, Monterrey y Guadalajara"],
   ["Indicador `percentage`", "\"Normal\" → 64% Alto/Crítico", "El indicador actual no sirve como alerta"],
   ["Segmentación (K-means)", "46% sobrestock severo; 19% precio alto", "Dos de cada tres producto-región necesitan acción"],
   ["Pronóstico (Red Neuronal)", "F1 0.818 · AUC 0.955 · F1 temporal 0.837", "Se puede actuar con 3 meses de anticipación"]],
  [2.2, 2.6, 3.4]));
c.push(salto());

// ===================== II. SOLUCIÓN DE ML =====================
c.push(H1("II. Solución de Machine Learning"));
c.push(H2("2.1 Código de solución"));
c.push(P("El código completo está en el notebook **Evidencia 2_6.ipynb** (Google Colab), que incluye los modelos seleccionados y su evaluación. Se ejecuta con *Entorno de ejecución → Ejecutar todas* y está organizado así:"));
c.push(B("**Sección 0 · Configuración común:** librerías, conexión con Google Drive y carga de la base mensual."));
c.push(B("**Parte A · Modelos de Clustering:** K-means contra agrupamiento jerárquico (3 ajustes cada uno) para segmentar las 910 combinaciones producto-región, interpretación de los grupos y dinero detenido por grupo."));
c.push(B("**Parte B · Modelos de Clasificación:** definición de los niveles de sobrestock (con apoyo de K-means), Árbol de Decisión contra Red Neuronal (MLP) en tres divisiones de datos, evaluación, validación temporal, matriz de acción y demostración de uso."));
c.push(B("**Conclusiones generales y limitantes.**"));

c.push(H2("2.2 Investigación de modelos de Machine Learning (avance 5.1)"));
c.push(P("En el avance 5.1 cada integrante investigó casos de empresas del sector y propuso modelos para el problema de DanuStore. A continuación se integra lo más relevante de cada investigación."));
c.push(H3("Felix Samuel Vargas Mar"));
c.push(P("Se analizó cómo utilizar Machine Learning para identificar problemas de rotación y exceso de inventario, a partir de casos de empresas del sector de ropa que usan estos modelos para mejorar sus pronósticos de venta y la administración de sus productos. Se propuso utilizar **K-means** para agrupar productos con comportamientos similares y **árboles de decisión** para anticipar problemas de inventario."));
c.push(H3("André Alberto Navarro de la Parra"));
c.push(P("Se identificó un problema de planeación: la cobertura mediana es de 266.59 días y, entre 2024 y 2025, la demanda esperada y el stock aumentaron ≈ 6% mientras las ventas apenas crecieron 0.29%. En el caso de Myntra, XGBoost fue el mejor modelo para pronosticar la demanda (wMAPE de 0.52). Frente a la industria (3 a 6 vueltas al año), DanuStore muestra baja rotación (1.4 vueltas). Se propuso un **XGBoost de regresión** para pronosticar las unidades vendidas por producto, región y mes, evaluado con wMAPE, MAE y RMSE mediante una división temporal. Limitantes: 24 meses de historial, ventas estancadas y falta de datos de promociones y costos."));
c.push(H3("Jaime Hernández González"));
c.push(P("Se encontró que la empresa planea su inventario con un pronóstico propio (`units_expected`) que espera casi seis veces lo que realmente se vende: el stock que se planea para unos 34 días termina alcanzando para unos 208 días (113 en CDMX y hasta 478 en el Sureste). El pronóstico tampoco considera la temporada, aunque las ventas suben ≈ 22% en noviembre y diciembre. En Myntra, los modelos de árboles como XGBoost redujeron el error del pronóstico casi a la mitad frente a un modelo simple, y en una empresa mexicana de ropa deportiva el pronóstico se usó para redistribuir inventario entre tiendas y redujo los faltantes ≈ 29%. Se propusieron **XGBoost y Random Forest** para pronosticar unidades vendidas por producto, región y mes, con validación temporal y el WAPE como métrica principal."));
c.push(H3("Aldahir Zarazúa Núñez"));
c.push(P("Se partió de que la empresa solo vende el 12.01% de lo que espera (mediana), de que su pronóstico no sigue los cambios entre meses y de que la región explica el 88.7% de la variación del cumplimiento. Se revisaron dos casos: Zara utilizó regresión y optimización para decidir cuánto enviar a cada tienda y aumentó sus ventas entre 3% y 4% (Caro y Gallien, 2010), y una empresa de ropa en Brasil que pronosticaba con un promedio móvil redujo 82% su error al cambiarlo por XGBoost. Ninguno de los dos casos usó clustering, lo que abrió la oportunidad de agrupar los producto-región antes de decidir. Con los indicadores de la industria (cobertura de 45 a 90 días y rotación de 4 a 8 vueltas) se definieron los rangos de cobertura del equipo: **saludable de 30 a 90 días, baja rotación de 90 a 180 y sobrestock de más de 180**. Se propusieron un **Random Forest de regresión** para la demanda y un **K-means** para agrupar las 910 combinaciones producto-región."));
c.push(H3("Javier Alejandro Padilla Matus"));
c.push(P("Se revisaron dos casos de uso (Codeben S.A. y Zalando) y variables como los días de cobertura, el *fill rate* y la estacionalidad. Se partió de **K-means y árboles de decisión**, pero la investigación mostró que las **redes neuronales** podían funcionar mejor. Con la información de DanuStore y el *benchmarking* se decidió desarrollar un modelo de árboles y uno de redes neuronales con ≈ 4 niveles de sobrestock, complementado con K-means para respaldar el número de niveles."));
c.push(...tabla("Síntesis de la investigación individual (avance 5.1)",
  ["Integrante", "Modelos propuestos", "Aporte principal a la solución del equipo"],
  [["Felix Samuel Vargas Mar", "K-means, Árbol de Decisión", "Segmentar productos y anticipar problemas de inventario"],
   ["André Navarro", "XGBoost (regresión)", "Diagnóstico de planeación (+6% stock vs +0.29% ventas) y división temporal"],
   ["Jaime Hernández", "XGBoost, Random Forest", "Pronóstico inflado ≈ 6 veces, estacionalidad, validación temporal y línea base"],
   ["Aldahir Zarazúa", "Random Forest, K-means", "Rangos de cobertura (30–90 / 90–180 / > 180 días) y segmentación producto-región"],
   ["Javier Padilla", "Árbol, Red Neuronal, K-means", "Pronóstico por niveles de sobrestock con anticipación"]],
  [2.2, 2.2, 4.4]));

c.push(H2("2.3 Generación de modelos de aprendizaje automático (avance 5.2)"));
c.push(P("En el avance 5.2 cada integrante programó y comparó dos modelos. Los resultados se resumen a continuación."));
c.push(H3("Felix Samuel Vargas Mar · K-means vs agrupamiento jerárquico"));
c.push(P("Se compararon dos modelos no supervisados con una muestra de 2,177 registros. Después del análisis de correlaciones se seleccionaron las unidades vendidas (`units_sold`) y el inventario (`stock`), que dieron la mejor separación entre grupos. K-means con 3 grupos obtuvo una silueta de 0.437, contra 0.423 del jerárquico, y se eligió porque identificó con más claridad tres perfiles: baja rotación y alta cobertura, ventas altas y baja cobertura, y un grupo intermedio."));
c.push(H3("Aldahir Zarazúa Núñez · K-means vs agrupamiento jerárquico"));
c.push(P("Se resumió la base mensual en un registro por producto-región (910). Con la correlación de Spearman y un PCA se vio que varias variables repetían información, por lo que se usaron la cobertura, el precio y el stock (cobertura y stock con logaritmo, todo estandarizado). Se probaron 3 ajustes por modelo y de 2 a 10 grupos; el codo, la silueta y el dendrograma coincidieron en 3 grupos. K-means (`k-means++`, `n_init=50`) obtuvo una silueta de 0.352 contra 0.328 del mejor jerárquico (ward) y fue el único ajuste que dio el mismo resultado con 10 semillas. Los grupos separan las zonas metropolitanas (159 días), los productos caros (336 días, mayoría Footwear) y las regiones con menos ventas (370 días)."));
c.push(H3("Jaime Hernández González · Random Forest vs XGBoost"));
c.push(P("Se pronosticaron las unidades vendidas del siguiente mes con la base mensual, usando como entradas las ventas de los tres meses anteriores, su promedio, el mes, la región, la categoría y la subcategoría, sin variables que contienen la venta a pronosticar. Se probaron tres particiones temporales y tres configuraciones por modelo (18 modelos), con validación en mayo a agosto de 2025. Random Forest (100 árboles, sin límite de profundidad) obtuvo un WAPE de 5.98% (≈ 13 piezas de error), contra 6.58% de XGBoost y 467.95% del pronóstico actual de DanuStore."));
c.push(H3("André Alberto Navarro de la Parra · XGBoost"));
c.push(P("Se desarrolló un XGBoost de regresión para las unidades vendidas del mes siguiente por producto y región, con las unidades esperadas, el stock, el precio, el mes, el año, las ventas del mes anterior, la región y la subcategoría. Se evaluaron tres particiones temporales con ocho configuraciones (24 modelos). La mejor configuración (300 árboles, profundidad 6, tasa de aprendizaje 0.1) obtuvo un wMAPE promedio de 7.8% y un R² de 0.983; el mejor resultado fue en la partición 70/30 (wMAPE de 7.6%)."));
c.push(H3("Javier Alejandro Padilla Matus · Árbol de Decisión vs Red Neuronal"));
c.push(P("Se buscó pronosticar con probabilidades el nivel de sobrestock de los meses siguientes, usando solo la información disponible hasta el mes actual y excluyendo todas las variables calculadas con las ventas para evitar fuga de datos. Se encontró que el indicador `percentage` no detecta el sobrestock real y se usó K-means para confirmar 4 niveles (Bajo, Medio, Alto y Crítico, por cuartiles). Se quitó `stock` por multicolinealidad. Con Grid Search y validación cruzada (40 combinaciones por modelo y tres divisiones), la Red Neuronal superó al Árbol en las tres divisiones; su mejor resultado fue en la partición 70/30 (F1 de 0.82 y AUC de 0.96)."));
c.push(...tabla("Comparación de los modelos generados en el avance 5.2",
  ["Integrante", "Tipo", "Modelos comparados", "Mejor resultado"],
  [["Felix Vargas", "No supervisado", "K-means vs Jerárquico", "K-means, k = 3, silueta 0.437"],
   ["Aldahir Zarazúa", "No supervisado", "K-means vs Jerárquico (6 ajustes)", "K-means C, k = 3, silueta 0.352"],
   ["Jaime Hernández", "Regresión", "Random Forest vs XGBoost", "Random Forest, WAPE 5.98%"],
   ["André Navarro", "Regresión", "XGBoost (8 configuraciones)", "XGBoost, wMAPE 7.6% (70/30)"],
   ["Javier Padilla", "Clasificación", "Árbol de Decisión vs Red Neuronal", "MLP 70/30, F1 0.818, AUC 0.955"]],
  [1.9, 1.6, 2.6, 2.7]));
c.push(salto());

// ===================== III. SELECCIÓN =====================
c.push(H1("III. Selección de modelos para resolver la problemática"));
c.push(H2("3.1 Análisis grupal y decisión"));
c.push(P("Se analizaron los modelos de los cinco integrantes con cuatro criterios: (1) que respondan directamente la pregunta del socio formador, que es el **sobrestock** y no solo la venta; (2) que no usen información futura (sin fuga de datos); (3) que tengan una evaluación sólida y reproducible; y (4) que el resultado se pueda traducir en acciones concretas para DanuStore."));
c.push(...tabla("Evaluación de las propuestas del equipo con los criterios de selección",
  ["Propuesta", "Responde al sobrestock", "Evaluación", "Decisión"],
  [["Regresión de ventas (Random Forest, XGBoost)", "De forma indirecta: pronostica unidades, no el nivel de inventario", "Muy precisa (WAPE 6%–8%)", "No se selecciona como modelo; se retoman la validación temporal y la línea base"],
   ["K-means de producto-región (910 registros)", "Sí: identifica qué grupos tienen sobrestock y cuánto dinero detienen", "Silueta 0.352; estable con 10 semillas", "**Se selecciona** (segmentación)"],
   ["K-means de los meses de inventario", "Sí: define cuántos niveles de sobrestock tiene sentido pronosticar", "Codo, silueta y centroides", "**Se selecciona** (apoyo a la variable objetivo)"],
   ["Red Neuronal (MLP) de niveles", "Sí: pronostica el nivel de sobrestock del próximo trimestre", "F1 0.818, AUC 0.955; F1 temporal 0.837", "**Se selecciona** (pronóstico)"],
   ["Árbol de Decisión y agrupamiento jerárquico", "Sí", "Por debajo de la MLP y de K-means", "Se usan como modelos de comparación"]],
  [2.4, 2.6, 1.9, 2.3]));
c.push(P("La solución elegida combina un **conjunto de ideas** del equipo. K-means responde **dónde** está el sobrestock y **qué estrategia** necesita cada producto-región; la Red Neuronal responde **cuándo actuar**, porque anticipa con tres meses de ventaja el nivel de sobrestock. De los modelos de regresión se retomaron la validación con meses futuros y la comparación contra una línea base; de la investigación, los rangos de cobertura y la regla de no usar variables calculadas con las ventas. El Árbol de Decisión y el agrupamiento jerárquico se mantienen en el código como comparación en igualdad de condiciones."));
c.push(P("Hacía falta un modelo porque el indicador que usa hoy DanuStore (`percentage`) no detecta el sobrestock real: el pronóstico de demanda sobreestima las ventas unas seis veces y, por eso, los productos con un porcentaje \"normal\" terminan con más sobrestock crítico que los que superan el 120%."));

// --- 3.2 K-means segmentación
c.push(H2("3.2 Modelo 1 · K-means para segmentar producto-región"));
c.push(P("**Tipo de modelo:** aprendizaje no supervisado, clustering basado en centroides. **Propósito:** agrupar las 910 combinaciones producto-región según el comportamiento de su inventario para definir una estrategia por grupo."));
c.push(P("**Variables de entrada.** Los 24 meses de cada producto-región se resumieron en un registro. La correlación de Spearman y un PCA mostraron que la información se concentra en dos ideas (qué tan rápido se vende el inventario y el precio), por lo que se eligió una variable por idea y el tamaño del inventario:"));
c.push(...tabla("Variables de entrada del K-means de producto-región",
  ["Variable", "Tratamiento", "Justificación"],
  [["`cobertura_prom` (días)", "Logaritmo + estandarización", "Indicador directo del sobreinventario; representa al PC1"],
   ["`precio`", "Estandarización", "Valor de cada pieza; representa al PC2"],
   ["`stock_prom` (piezas)", "Logaritmo + estandarización", "Tamaño del inventario de cada producto-región"],
   ["Ventas, cumplimiento, pronóstico, monto, recompra", "Excluidas del modelo", "Repiten información (correlación de 0.89 a 0.99) o casi no varían; se usan para interpretar"]],
  [2.6, 2.2, 4.0]));
c.push(P("**Justificación.** K-means forma grupos compactos y fáciles de interpretar a través de sus centroides, es estable y eficiente. Se comparó contra el agrupamiento jerárquico con las mismas variables y el mismo rango de grupos (2 a 10)."));
c.push(...tabla("Hiperparámetros del K-means de producto-región",
  ["Hiperparámetro", "Qué controla", "Valores probados", "Valor elegido"],
  [["`n_clusters`", "Número de grupos", "2 a 10", "3 (codo, silueta y dendrograma coinciden)"],
   ["`init`", "Cómo se eligen los centros iniciales", "`k-means++`, `random`", "`k-means++`"],
   ["`n_init`", "Repeticiones con distintos inicios", "10, 20, 50", "50"],
   ["`random_state`", "Reproducibilidad", "Fijo; estabilidad con semillas 0 a 9", "123"]],
  [1.8, 2.6, 2.2, 2.2]));
c.push(P("**Evaluación.** Se compararon 6 ajustes con k = 3 usando tres métricas internas. Se descartaban los ajustes con algún grupo de menos del 5% de los datos y, de los restantes, ganaba la mayor silueta."));
c.push(...tabla("Comparación de los 6 ajustes de clustering con k = 3",
  ["Ajuste", "Silueta ↑", "Calinski-Harabasz ↑", "Davies-Bouldin ↓", "Grupo más pequeño"],
  [["**K-means C** (`k-means++`, `n_init=50`)", "**0.352**", "**528.9**", "**1.027**", "169"],
   ["K-means A (`k-means++`, `n_init=10`)", "0.351", "528.9", "1.032", "173"],
   ["K-means B (`random`, `n_init=20`)", "0.351", "528.9", "1.032", "173"],
   ["Jerárquico A (ward, euclidiana)", "0.328", "449.3", "1.097", "171"],
   ["Jerárquico C (complete, coseno)", "0.318", "449.1", "1.111", "165"],
   ["Jerárquico B (average, Manhattan)", "0.301", "366.2", "1.062", "48"]],
  [3.2, 1.2, 1.7, 1.5, 1.4]));
c.push(P("K-means C fue el mejor en las tres métricas y el único que dio exactamente el mismo resultado con 10 semillas distintas (ARI = 1). El jerárquico ward encontró grupos parecidos (ARI = 0.656). Solo 16 de 910 producto-región (≈ 2%) tienen silueta negativa."));
c.push(...figura("c053_0.png", "Biplot de los tres grupos de K-means C (izquierda) y del jerárquico ward (derecha).", 6.3));
c.push(...tabla("Perfil de los grupos y estrategia propuesta",
  ["Grupo", "¿Quiénes son?", "Cobertura", "Dinero detenido", "Estrategia"],
  [["0 · Baja rotación (322)", "CDMX, Monterrey y Guadalajara; precio normal", "≈ 159 días", "$31.1 M (35%)", "Venta cruzada y frenar nuevas compras"],
   ["1 · Sobrestock de precio alto (169)", "Productos caros (67% Footwear) en las 7 regiones", "≈ 336 días", "$33.1 M (37%)", "Descuentos dirigidos y traspaso a zonas metropolitanas"],
   ["2 · Sobrestock severo (419)", "Bajío, Noroeste, Sur y Sureste; precio normal", "≈ 370 días", "$25.4 M (28%)", "Liquidación y dejar de surtir"]],
  [2.0, 2.5, 1.3, 1.5, 2.1]));
c.push(P("El dinero detenido se estimó como (stock promedio − venta promedio) × precio. Como la base no incluye costos, se usó el precio de venta y el monto es solo una referencia."));

// --- 3.3 K-means niveles
c.push(H2("3.3 Modelo 2 · K-means para definir los niveles de sobrestock"));
c.push(P("**Tipo de modelo:** clustering no supervisado basado en centroides. **Propósito:** saber en cuántos grupos naturales se dividen los meses de inventario para respaldar el número de niveles de la variable objetivo. No se usa como modelo predictivo."));
c.push(P("**Variable de entrada:** `log(meses_inv)`, donde `meses_inv` son los días de cobertura divididos entre 30.4. Se usó el logaritmo porque la distribución tiene una cola larga y K-means es sensible a los valores extremos."));
c.push(P("**Justificación:** permite fijar k y compararlo con el método del codo y la silueta; sus centroides se leen directamente en meses de inventario; y es eficiente con los 21,840 registros. Con una sola variable, un modelo de mezclas gaussianas no agregaba información y DBSCAN no permite fijar k."));
c.push(...tabla("Hiperparámetros del K-means de niveles",
  ["Hiperparámetro", "Valor", "Justificación"],
  [["`n_clusters` (k)", "Se evaluó de 2 a 7; se eligió 4", "El cambio de pendiente del codo aparece entre k = 3 y k = 4"],
   ["`n_init`", "10", "Diez inicializaciones para evitar mínimos locales"],
   ["`random_state`", "42", "Reproducibilidad"]],
  [2.2, 2.6, 4.0]));
c.push(P("**Evaluación.** La silueta favorece k = 2, pero se descartó porque regresaría a un esquema binario (\"normal\" contra \"sobrestock\") y se perdería detalle, ya que casi todo el inventario está en sobrestock. Con k = 3 se unirían Alto y Crítico, que requieren acciones distintas. Con k = 4 los centroides quedan en **3.7, 6.3, 10.5 y 16.6 meses**."));
c.push(P("**Resultado.** Se definieron cuatro niveles: Bajo, Medio, Alto y Crítico. Los cortes finales son los **cuartiles** de los meses de inventario (≤ 5.4, 5.4–8.8, 8.8–12.6 y > 12.6 meses), que quedan entre centroides consecutivos de K-means. En la variable objetivo cada clase quedó con entre 23% y 28% de los registros, por lo que no se necesitó remuestreo."));
c.push(...figura("c071_0.png", "Método del codo y coeficiente de silueta del K-means de los meses de inventario (zona sombreada: k = 3 y k = 4).", 5.8));

// --- 3.4 MLP
c.push(H2("3.4 Modelo 3 · Red Neuronal (MLP) para pronosticar el nivel de sobrestock"));
c.push(P("**Tipo de modelo:** aprendizaje supervisado, clasificador multiclase. Es un perceptrón multicapa (`MLPClassifier` de scikit-learn) que predice cuatro clases."));
c.push(P("**Variable objetivo:** el nivel de sobrestock del próximo trimestre. Para cada producto-región y mes *t* se calcula el promedio de los meses de inventario de t+1, t+2 y t+3 y se clasifica con los cortes por cuartiles. Se promedia el trimestre para suavizar el ruido de un mes aislado. Se modelaron **19,110 registros** (7 regiones × 130 productos × 21 meses con un trimestre futuro completo)."));
c.push(...tabla("Variables de entrada de la Red Neuronal",
  ["Variable", "Tipo", "Tratamiento"],
  [["`units_expected`", "Numérica", "Estandarizada"],
   ["`percentage` (stock ÷ esperado)", "Numérica", "Estandarizada"],
   ["`static_price`", "Numérica", "Estandarizada"],
   ["`mes` (1–12)", "Numérica", "Estandarizada; captura la estacionalidad"],
   ["`region` (7)", "Categórica", "One-hot (6 columnas)"],
   ["`subcategory` (13)", "Categórica", "One-hot (12 columnas)"]],
  [3.0, 1.8, 4.0]));
c.push(P("En total entran **22 columnas**. Solo se usaron variables que se conocen en el mes *t*, antes de vender. Se excluyeron:"));
c.push(B("Las variables que se calculan a partir de `units_sold` (ventas acumuladas, stock restante, cumplimiento, venta diaria y cobertura), para evitar fuga de datos. Se comprobó que cada una se reconstruye a partir de las ventas con error ≈ 0."));
c.push(B("`stock`, por multicolinealidad: su VIF era de ≈ 64.5 y, al quitarla, todos los VIF bajaron a ≈ 1. La información no se pierde, porque stock = percentage × units_expected."));
c.push(B("`category`, porque `subcategory` está anidada dentro de ella."));
c.push(P("**Justificación.** La MLP aprende relaciones no lineales e interacciones (por ejemplo, región × subcategoría × mes × precio) sin definirlas a mano; da una probabilidad por clase, lo que permite calcular el AUC y mostrar qué tan confiable es cada pronóstico; y su sobreajuste se controla con regularización L2 (`alpha`) y *early stopping*. Para validar la elección se comparó con un Árbol de Decisión en igualdad de condiciones: mismas variables, particiones, validación cruzada y número de combinaciones (40)."));
c.push(P("**Preprocesamiento.** Se aplicó `StandardScaler` dentro de un `Pipeline`, de modo que el escalador se ajusta solo con los datos de entrenamiento. Con la estandarización, el F1 subió de 0.805 a 0.813 en la partición 80/20."));
c.push(P("**Selección de hiperparámetros.** Primero se trazaron curvas de validación para ubicar la zona entre *underfitting* y *overfitting* y centrar los rangos de búsqueda. Después se usó `GridSearchCV` con validación cruzada estratificada de 3 folds sobre el entrenamiento, maximizando el F1 macro (mismo peso a las cuatro clases), con 40 combinaciones en cada división (80/20, 70/30 y 60/40). Se eligió **una sola configuración**: la de mejor F1 promedio en las tres divisiones, de modo que las diferencias entre divisiones se deben a la partición y no al modelo."));
c.push(...tabla("Hiperparámetros de la Red Neuronal",
  ["Hiperparámetro", "Qué controla", "Valores probados", "Valor elegido"],
  [["`hidden_layer_sizes`", "Neuronas y capas ocultas (capacidad)", "(16,), (32,), (64,), (32, 16), (100,)", "(64,)"],
   ["`alpha`", "Regularización L2", "0.0001, 0.001, 0.01, 0.1", "0.001"],
   ["`learning_rate_init`", "Tamaño del paso del optimizador Adam", "0.001, 0.01", "0.001"],
   ["`activation`", "Función de activación", "Fijo", "relu"],
   ["`solver`", "Optimizador", "Fijo", "adam"],
   ["`early_stopping`", "Detiene el entrenamiento cuando la validación deja de mejorar", "Fijo", "True (10% de validación, 10 épocas de paciencia)"],
   ["`max_iter`", "Máximo de épocas", "Fijo", "500"]],
  [2.5, 2.6, 2.3, 1.7]));
c.push(P("Los tamaños de capa probados van de ≈ 0.7 a ≈ 3 veces las 22 entradas; el valor (100,), que es el de scikit-learn por defecto, se incluyó como referencia. La red fue estable: 33 de las 40 combinaciones tuvieron un F1 de validación de 0.815 o más (máximo de 0.818). La configuración elegida obtuvo un F1 promedio de validación cruzada de **0.818**. En el Árbol de Decisión la configuración elegida fue `criterion='entropy'`, `max_depth=12` y `min_samples_leaf=25`."));

// --- 3.5 Evaluación
c.push(H2("3.5 Evaluación de métricas"));
c.push(P("Se usaron Accuracy, Precision, Recall y F1 (promedio *macro*), AUC uno-contra-resto y el **acierto ±1 nivel**, una métrica de negocio: confundir Alto con Crítico es mucho menos grave que confundir Bajo con Crítico."));
c.push(...tabla("Desempeño en el conjunto de prueba (modelos ajustados)",
  ["División", "Modelo", "Accuracy", "Precision", "Recall", "F1 macro", "AUC"],
  [["80/20", "Red Neuronal (MLP)", "0.810", "0.824", "0.809", "0.813", "0.954"],
   ["80/20", "Árbol de Decisión", "0.801", "0.814", "0.802", "0.805", "0.951"],
   ["**70/30**", "**Red Neuronal (MLP)**", "**0.816**", "**0.831**", "**0.814**", "**0.818**", "**0.955**"],
   ["70/30", "Árbol de Decisión", "0.800", "0.816", "0.800", "0.804", "0.950"],
   ["60/40", "Red Neuronal (MLP)", "0.814", "0.832", "0.812", "0.816", "0.953"],
   ["60/40", "Árbol de Decisión", "0.800", "0.815", "0.800", "0.803", "0.948"]],
  [1.1, 2.4, 1.1, 1.1, 1.0, 1.1, 0.9]));
c.push(P("La Red Neuronal superó al Árbol en las tres divisiones; la mejor combinación fue la MLP con la partición 70/30 (F1 macro de 0.818 y AUC de 0.955). Como referencia, una clasificación al azar daría 0.25. Entre divisiones, el F1 de la MLP cambia ≈ 0.5 puntos, por lo que el resultado es estable."));
c.push(...figura("c101_0.png", "Métricas en el conjunto de prueba por división (modelos ajustados).", 6.5));
c.push(...tabla("Impacto del ajuste de hiperparámetros (F1 macro)",
  ["División", "Modelo", "Test base", "Test ajustado", "Brecha train–test base", "Brecha ajustada"],
  [["80/20", "Árbol de Decisión", "0.795", "0.805", "20.5 pts", "2.2 pts"],
   ["80/20", "Red Neuronal", "0.811", "0.813", "1.1 pts", "1.0 pts"],
   ["70/30", "Árbol de Decisión", "0.799", "0.804", "20.1 pts", "2.1 pts"],
   ["70/30", "Red Neuronal", "0.814", "0.818", "0.5 pts", "0.5 pts"],
   ["60/40", "Árbol de Decisión", "0.778", "0.803", "22.2 pts", "2.2 pts"],
   ["60/40", "Red Neuronal", "0.815", "0.816", "0.8 pts", "0.5 pts"]],
  [1.0, 2.0, 1.2, 1.4, 1.9, 1.5]));
c.push(P("Con sus valores por defecto, el Árbol memoriza los datos (F1 de entrenamiento de 1.00 y brecha de 20 a 22 puntos); con el ajuste la brecha baja a ≈ 2 puntos y el F1 de prueba sube hasta 2.5 puntos. La Red Neuronal ya partía bien y, con el ajuste y el *early stopping*, su brecha se mantiene en 1 punto o menos."));
c.push(H3("Hallazgos adicionales"));
c.push(B("**Errores siempre cercanos:** el acierto ±1 nivel fue de 100% en todas las divisiones. Cuando el modelo se equivoca, confunde niveles vecinos (por ejemplo, Alto en lugar de Crítico) y nunca niveles extremos."));
c.push(B("**Validación temporal:** las divisiones anteriores son aleatorias. En la prueba más realista se entrenó con los trimestres que terminan a más tardar en junio de 2025 y se probó con los meses posteriores, que el modelo no había visto."));
c.push(B("**Línea base:** si solo se usa la región (la clase más frecuente de cada región), el F1 es de 0.732. La Red Neuronal aporta ≈ 8 puntos más porque también aprende de la subcategoría, el mes, el precio y la demanda esperada."));
c.push(B("**Horizonte:** pronosticar cada mes por separado (t+1, t+2 o t+3) da un F1 de ≈ 0.67–0.69, contra 0.81 del trimestre completo, lo que confirma que conviene pronosticar el promedio trimestral."));
c.push(...tabla("Validación temporal y comparación con líneas base",
  ["Prueba", "Modelo", "Accuracy", "F1 macro", "AUC"],
  [["Meses futuros (temporal)", "**Red Neuronal (MLP)**", "**0.835**", "**0.837**", "**0.957**"],
   ["Meses futuros (temporal)", "Árbol de Decisión", "0.810", "0.812", "0.954"],
   ["Partición 80/20", "Solo región (línea base)", "0.739", "0.732", "—"],
   ["Partición 80/20", "Azar (25% por clase)", "0.250", "0.250", "0.500"]],
  [2.4, 2.6, 1.3, 1.3, 1.2]));
c.push(...figura("c105_0.png", "Matrices de confusión normalizadas por la clase real (arriba: Árbol de Decisión; abajo: Red Neuronal).", 6.3));

// --- 3.6 Integración
c.push(H2("3.6 Integración de los resultados"));
c.push(P("Los tres modelos se integran en un flujo de decisión mensual para DanuStore:"));
c.push(N("**Segmentar (K-means de producto-región):** cada producto-región recibe su grupo y la estrategia de fondo (venta cruzada, descuentos y traspasos, o liquidación)."));
c.push(N("**Definir niveles (K-means de meses de inventario):** el riesgo se mide en cuatro niveles (Bajo, Medio, Alto y Crítico)."));
c.push(N("**Pronosticar (Red Neuronal):** cada mes se pronostica en qué nivel estará cada producto-región en el siguiente trimestre, con la probabilidad de cada nivel."));
c.push(N("**Actuar (matriz de acción):** el pronóstico se cruza con la demanda esperada para elegir la acción concreta."));
c.push(P("Por ejemplo, los casos con demanda esperada baja y nivel pronosticado Alto o Crítico, que son ≈ 25% del conjunto de prueba, requieren frenar compras, aplicar promociones o transferir inventario a otra región."));
c.push(...figura("c115_0.png", "Matriz de acción: demanda esperada × nivel de sobrestock pronosticado por la Red Neuronal (conjunto de prueba).", 6.3));

// --- 3.7 Limitantes
c.push(H2("3.7 Limitantes"));
c.push(B("Solo hay 24 meses de datos y las ventas de 2025 son muy parecidas a las de 2024, lo que facilita el pronóstico. Los resultados deben validarse con datos nuevos antes de usarse en la operación."));
c.push(B("Las divisiones 80/20, 70/30 y 60/40 son aleatorias y pueden ser algo optimistas; el resultado más confiable es el de la validación temporal (F1 de 0.837)."));
c.push(B("`static_price` es único por producto, por lo que el modelo podría usarlo para reconocer el producto."));
c.push(B("La base solo registra ventas de clientes registrados y no incluye costos, tallas, promociones ni tiempos de reposición; por eso el dinero detenido se calcula con el precio de venta y es solo una referencia."));
c.push(salto());

// ===================== IV. CONCLUSIONES =====================
c.push(H1("IV. Conclusiones generales"));
c.push(P("El análisis confirma que el problema de DanuStore es un **pronóstico de demanda inflado**. Hoy la empresa vende en promedio solo el 15.7% de las unidades que espera y apenas el 2.9% de los registros tiene tres meses de inventario o menos. Además, el indicador que usa (`percentage`) no detecta el sobrestock real: los productos que marca como \"normales\" terminan con más casos críticos que los que marca como \"muy altos\"."));
c.push(P("La región tiene un impacto muy fuerte. Las zonas metropolitanas forman el grupo con mejor rotación, mientras que Bajío, Noroeste, Sur y Sureste concentran el sobrestock severo; aun así, ningún grupo llega a una cobertura saludable, por lo que el problema es general."));
c.push(P("En cuanto a los modelos, K-means fue mejor que el agrupamiento jerárquico (silueta de 0.352 contra 0.328) y dio el mismo resultado con distintas semillas. La Red Neuronal superó al Árbol de Decisión en las tres divisiones; el mejor resultado fue en la partición 70/30 (F1 de 0.818) y, en la prueba más realista, con meses que no había visto, obtuvo un F1 de 0.837. Además, agrega ≈ 8 puntos sobre una regla que solo usa la región y, cuando se equivoca, solo confunde niveles vecinos. El ajuste de hiperparámetros fue clave: con sus valores por defecto, el Árbol memorizaba los datos (F1 de 1.00 en entrenamiento)."));
c.push(P("**Plan de acción recomendado para DanuStore:**"));
c.push(N("Dejar de usar `percentage` como alerta de inventario y sustituirlo por los meses de inventario reales.", "plan"));
c.push(N("Revisar cada mes el pronóstico del modelo y actuar sobre los producto-región con nivel Alto o Crítico.", "plan"));
c.push(N("Aplicar descuentos dirigidos y traspasos a los productos de precio alto, que concentran la mayor parte del dinero detenido (37%).", "plan"));
c.push(N("Redistribuir el inventario de las regiones con sobrestock severo hacia la Zona Metropolitana de Monterrey y la Ciudad de México.", "plan"));
c.push(N("Corregir el pronóstico de demanda (`units_expected`) con las ventas reales y la estacionalidad de noviembre y diciembre, y reducir las compras en consecuencia.", "plan"));
c.push(salto());

// ===================== V. ANEXO =====================
c.push(H1("V. Anexo: participación y aprendizaje"));
c.push(...tabla("Participación y aprendizaje de cada integrante",
  ["Integrante", "Participación", "Aprendizaje"],
  [["Aldahir Zarazúa Núñez", "Integración de los códigos de los modelos seleccionados y evaluación de los resultados. Desarrollo de la codificación de K-means y del clustering jerárquico. Documentación del código y su análisis.",
    "Aprendí cómo se pueden aplicar los modelos de ML y entendí que un mismo modelo (por ejemplo, K-means) puede utilizarse de diferentes formas para obtener distintos resultados. Recalco la necesidad de evaluar y analizar los resultados para observar si se apegan a lo que se busca, y que en cualquier situación se pueden aplicar distintos modelos como los vistos en clase."],
   ["Jaime Hernández González", "Elaboración de las conclusiones generales; investigación de casos, indicadores y benchmarks de la industria para el entregable final. Desarrollo de modelos de pronóstico de ventas con Random Forest y XGBoost.",
    "Aprendí que en datos de tiempo la partición debe respetar el orden de los meses y que toda métrica necesita una línea base para tener sentido. También aprendí que crear buenas variables, como las ventas de meses anteriores, mejora más el modelo que cambiar de algoritmo, y que siempre hay que revisar la calidad de los datos."],
   ["Felix Samuel Vargas Mar", "Desarrollo y comparación de los modelos K-means y agrupamiento jerárquico. Revisión de los modelos seleccionados por el equipo (K-means y Redes Neuronales) y análisis de los principales hallazgos, relacionando los resultados de sobrestock de DanuStore con posibles soluciones para la administración del inventario.",
    "Aprendí que no solo es importante desarrollar modelos de Machine Learning y obtener buenas métricas, sino también saber interpretar los resultados y relacionarlos con las necesidades de una empresa. Comprendí cómo diferentes modelos pueden complementarse para identificar problemas, anticipar riesgos y tomar mejores decisiones."],
   ["André Alberto Navarro de la Parra", "Investigación de casos de retail de moda con XGBoost para pronosticar la demanda. Creación del modelo de regresión con XGBoost, pruebas con distintas particiones e hiperparámetros y análisis de sus métricas. Integración de los avances individuales del equipo en el documento.",
    "Aprendí a respetar el orden temporal en las particiones para evitar la fuga de información del futuro y a ajustar hiperparámetros como el número de árboles y la profundidad. Comprobé que combinar enfoques como clustering y clasificación ofrece una mejor solución al problema."],
   ["Javier Alejandro Padilla Matus", "Creación del modelo de redes neuronales, análisis de las métricas de evaluación y pruebas del modelo (pronósticos). Documentación de los hallazgos, justificación de la selección de modelos y aporte del hallazgo individual.",
    "Aprendí sobre la amplia variedad de modelos que se pueden construir con los algoritmos de Machine Learning y la importancia de seleccionar y evaluar los algoritmos según lo que abarca el problema. Me llevo mucho aprendizaje que aplicaré en mis proyectos personales y profesionales."]],
  [2.0, 3.4, 3.4]));
c.push(salto());

// ===================== VI. REFERENCIAS =====================
c.push(H1("VI. Referencias"));
const refs = [
  "Breiman, L., Friedman, J., Olshen, R. y Stone, C. (1984). *Classification and regression trees*. Wadsworth.",
  "Caro, F. y Gallien, J. (2010). Inventory management of a fast-fashion retail network. *Operations Research, 58*(2), 257–273. https://doi.org/10.1287/opre.1090.0698",
  "Hubert, L. y Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*(1), 193–218.",
  "Kingma, D. P. y Ba, J. (2015). Adam: A method for stochastic optimization. *International Conference on Learning Representations (ICLR)*. https://arxiv.org/abs/1412.6980",
  "MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability, 1*, 281–297.",
  "Material del curso TI3002C (2026). *Analítica de datos CRISP-DM*, *Multicolinealidad*, *Componentes principales* y *Métodos no supervisados*. Tecnológico de Monterrey.",
  "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., … Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.",
  "Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7",
  "Rumelhart, D. E., Hinton, G. E. y Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature, 323*, 533–536. https://doi.org/10.1038/323533a0",
  "Shearer, C. (2000). The CRISP-DM model: The new blueprint for data mining. *Journal of Data Warehousing, 5*(4), 13–22.",
  "Ward, J. H. (1963). Hierarchical grouping to optimize an objective function. *Journal of the American Statistical Association, 58*(301), 236–244.",
];
for (const r of refs) c.push(new Paragraph({ children: runs(r), indent: { left: 720, hanging: 720 }, spacing: { after: 160, line: 300 } }));
c.push(H3("Uso de inteligencia artificial"));
c.push(new Paragraph({ children: runs("Anthropic. (2026). *Claude* [Modelo de lenguaje grande]. Utilizado como apoyo en la estructuración, revisión de la metodología, integración del código y redacción, con supervisión del equipo. https://claude.ai"), indent: { left: 720, hanging: 720 }, spacing: { after: 160, line: 300 } }));

// ---------- documento ----------
const doc = new Document({
  creator: "Equipo 6 – Nexxus Consulting",
  title: "Evidencia 2. Análisis de Aprendizaje Automático",
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 30, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 240, after: 200 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: "1F3864" }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true, italics: true }, paragraph: { spacing: { before: 180, after: 80 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: "vinetas", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } },
      { level: 1, format: LevelFormat.BULLET, text: "◦", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1440, hanging: 360 } } } }] },
    { reference: "numeros", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    { reference: "plan", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
  ] },
  features: { updateFields: true },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 15840 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } }, titlePage: true },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 20 })] })] }) },
    children: c,
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("OK", OUT, nTabla, "tablas", nFig, "figuras"); });
