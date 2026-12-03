// Genera "Guion_Pitch_Olympic_Equipo6.docx" (tablero OLYMPIC, modo presentación) con las capturas de imagenes/
// Uso: node generar_documento.js "salida.docx"
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  LevelFormat, WidthType, ShadingType, BorderStyle, PageBreak, TableOfContents, Footer, PageNumber, VerticalAlign,
} = require("docx");

const IMG = path.join(__dirname, "imagenes");
const OUT = process.argv[2] || path.join(__dirname, "Guion_Pitch_Olympic_Equipo6.docx");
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
const dato = (etq, txt) => new Paragraph({ spacing: { after: 60, line: 280 }, keepNext: true,
  children: [new TextRun({ text: `${etq}: `, bold: true }), ...runs(txt)] });
const voz = (t) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120, line: 300 }, indent: { left: 360, right: 200 },
  shading: { fill: "F3F5F8", type: ShadingType.CLEAR, color: "auto" }, children: runs(t) });
// Escena: título, quién, dónde está la información, imagen y narración
function escena(n, tiempo, titulo, quien, donde, imagen, pie, parrafos, ancho = 6.3) {
  return [H3(`Escena ${n}. ${titulo} (${tiempo})`), dato("Quién habla", quien), dato("Dónde está la información", donde),
    ...figura(imagen, pie, ancho),
    new Paragraph({ spacing: { before: 60, after: 60 }, keepNext: true, children: [new TextRun({ text: "Qué se dice:", bold: true })] }),
    ...parrafos.map(voz)];
}

// ---------- contenido (ver contenido.js) ----------
// Contenido del guion del pitch con el tablero OLYMPIC (modo presentación, 18 pasos)
// Se inserta en generar_guion.js entre los ayudantes y la definición del documento.

// Portada
const centro = (t, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: o.after ?? 200 },
  children: [new TextRun({ text: t, bold: o.bold, size: o.size ?? 24, underline: o.u ? {} : undefined })] });
c.push(new Paragraph({ spacing: { before: 1800 }, children: [] }));
c.push(centro("Instituto Tecnológico y de Estudios Superiores de Monterrey", { bold: true, size: 28, after: 400 }));
c.push(centro("Analítica de datos y herramientas de inteligencia artificial (Gpo 601)", { bold: true, size: 26, after: 600 }));
c.push(centro("Guion del pitch de negocios", { bold: true, size: 32, u: true, after: 200 }));
c.push(centro("Tablero OLYMPIC · Una nueva forma de navegar – DanuStore", { size: 26, after: 900 }));
c.push(centro("Equipo 6 – Nexxus Consulting", { bold: true, size: 26, after: 300 }));
for (const n of ["Aldahir Zarazúa Núñez | A01571549", "Felix Samuel Vargas Mar | A01410658", "André Alberto Navarro de la Parra | A01278021",
  "Jaime Hernández González | A00840312", "Javier Alejandro Padilla Matus | A01571744"]) c.push(centro(n, { after: 120 }));
c.push(salto());
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Índice", bold: true, size: 28 })] }));
c.push(new TableOfContents("Índice", { hyperlink: true, headingStyleRange: "1-2" }));
c.push(salto());

// ===================== 1. ESTRUCTURA =====================
c.push(H1("1. Estructura del pitch"));
c.push(P("El pitch se presenta con el **modo presentación** del tablero OLYMPIC. Se pulsa **Iniciar presentación** (arriba de la Historia o en la barra lateral) y se avanza con **Siguiente**, con las flechas **← →** del teclado o con un clicker. Cada paso cambia solo la pestaña, baja a la sección, aplica los filtros y marca el simulador, así que nadie tiene que buscar nada en pantalla."));
c.push(P("La idea central es una sola: **DanuStore no tiene un problema de demanda, tiene un problema de compra y distribución, y OLYMPIC le dice qué hacer con cada producto en cada región.** La historia usa la metáfora del Titanic: las ventas crecen (la orquesta sigue tocando) mientras el inventario se inunda."));
c.push(P("**Duración:** cerca de 7:30 minutos (unas 1,130 palabras habladas a un ritmo de 150 palabras por minuto), por debajo del límite de 8 minutos. **Audiencia:** dirección general, dirección comercial y equipo de compras de DanuStore. **Expositores:** los que asigna el propio tablero en cada paso (Jaime, Aldahir y Samuel)."));
c.push(...tabla("Estructura del pitch, pasos del modo presentación y tiempos",
  ["Contenido", "Pasos", "Tiempo", "Pestaña", "Quién"],
  [["Introducción / Problemática", "1", "0:00 – 0:35", "Historia", "Jaime"],
   ["Comentarios del tablero descriptivo", "2 a 6", "0:35 – 3:30", "Diagnóstico", "Aldahir"],
   ["Resultados del modelo", "7 y 8", "3:30 – 4:30", "Plan de acción", "Jaime"],
   ["Accionable del modelo", "9 a 15", "4:30 – 6:50", "Plan de acción", "Samuel"],
   ["Conclusiones y recomendaciones", "16 y 17", "6:50 – 7:25", "Plan de acción", "Samuel y Jaime"],
   ["Material adicional y cierre", "18", "7:25 – 7:45", "Historia", "Jaime"]],
  [2.6, 0.8, 1.3, 1.5, 1.4]));
c.push(NOTA("La columna \"Pasos\" corresponde al contador que aparece en la barra de la presentación (1/18, 2/18…). Si se pierde el hilo, basta con ver ese número."));
c.push(salto());

// ===================== 2. GUION =====================
c.push(H1("2. Guion con la ubicación de cada dato"));
c.push(P("En cada paso se indica quién habla, en qué pestaña y sección del tablero está la información (con la imagen de lo que se ve en pantalla) y el texto que se dice. Las cifras se dicen redondeadas; la cifra exacta aparece en pantalla."));

c.push(H2("2.1 Introducción / Problemática"));
c.push(...escena(1, "0:00 – 0:35", "El iceberg", "Jaime", "Pestaña Historia, escena 01 · El iceberg.",
  "01_historia_iceberg.png", "Historia, escena 01: la línea de tiempo del Titanic.", [
  "14 de abril de 1912. A las 11:40 de la noche, el Titanic choca con un iceberg. Después del golpe, todo parecía estar bien. A las 12:45 bajó el primer bote, medio vacío. A las 2:20 se hundió.",
  "Buenas tardes, somos Nexxus Consulting. DanuStore ya chocó con su iceberg. (Pausa.)",
]));

c.push(H2("2.2 Comentarios del tablero descriptivo"));
c.push(...escena(2, "0:35 – 1:20", "Situación actual", "Aldahir", "Pestaña Diagnóstico, fila de indicadores y gráfica Inventario en riesgo · 2025 vs 2024.",
  "02_diag_situacion.png", "Diagnóstico: indicadores de ene 2024 a dic 2025; las variaciones comparan 2025 contra 2024.", [
  "A primera vista, DanuStore va bien: entre 2024 y 2025 vendió **316.8 millones de pesos**, y en 2025 vendió **2.3% más** en pesos que en 2024.",
  "Pero debajo de eso, las piezas vendidas solo crecieron **0.3%** contra 2024, y de las piezas que se esperaba vender solo se vendió el **17%**: una de cada seis. Mientras tanto, el inventario en bodega cerró diciembre de 2025 en **90.4 millones de pesos**, **7.6% más** que en diciembre de 2024. Y el **41% del valor de ese inventario** está en nivel Alto o Crítico: mercancía que tardaría más de **8.8 meses** en venderse.",
  "El iceberg es este: DanuStore compra más de lo que vende.",
]));
c.push(...escena(3, "1:20 – 1:50", "Tendencia: no es un caso aislado", "Aldahir", "Pestaña Diagnóstico, gráfica Inventario en riesgo · 2025 vs 2024 (rojo = 2025, gris = 2024).",
  "03_diag_tendencia.png", "Diagnóstico: % del valor del inventario en nivel Alto o Crítico, mes por mes, 2025 contra 2024.", [
  "Y no es algo de un mes. Rojo es 2025 y gris es 2024: en los **12 de 12 meses**, 2025 tuvo un mayor porcentaje del valor del inventario en riesgo que el mismo mes del año anterior. En promedio pasamos de **46%** del valor del inventario en riesgo en 2024 a casi **49%** en 2025. Diciembre cerró con **41%**, contra **37%** en diciembre de 2024.",
]));
c.push(...escena(4, "1:50 – 2:35", "¿Dónde está el problema?", "Aldahir", "Pestaña Diagnóstico, sección Inventario en riesgo por región (barco por compartimentos, dinero en riesgo y comparativa por región).",
  "04_diag_donde.png", "Diagnóstico: cada región es un compartimento del barco; el agua es el % del valor del inventario de la región en nivel Alto o Crítico.", [
  "Cada región es un compartimento del barco. Ciudad de México y Monterrey, las que más venden, tienen **0% del valor de su inventario** en riesgo: su inventario se vende en **3 a 4.4 meses**.",
  "Del otro lado, en Noroeste está en riesgo el **84% del valor de su inventario**, en Sur el **92%** y en Sureste el **99%**, donde el inventario tarda **13.4 meses** en venderse. Solo esas tres regiones suman **29.8 millones de pesos** de inventario en riesgo.",
  "Por eso decimos que DanuStore no tiene un problema de demanda. Tiene un problema de distribución.",
]));
c.push(...escena(5, "2:35 – 3:10", "¿Qué se está atorando? Calzado", "Aldahir", "Pestaña Diagnóstico, sección Ventas y riesgo por subcategoría, con el filtro Categoría = Calzado (lo aplica la presentación).",
  "05_diag_que_calzado.png", "Diagnóstico: ventas en pesos y % de combinaciones producto–región en riesgo por subcategoría, y ranking de categorías.", [
  "¿Y qué se atora? Lo que más se vende. Calzado es la categoría número uno en sobrestock: **48% de sus combinaciones producto–región** están en Alto o Crítico. Tenis es la subcategoría que más vende, con **53.3 millones de pesos** en dos años, y tiene el **52% de sus combinaciones producto–región** en riesgo. Botas, la segunda en ventas, tiene el **56%**. No es mercancía que nadie quiera: está en el lugar equivocado.",
]));
c.push(...escena(6, "3:10 – 3:30", "Lo que se atora, se queda", "Aldahir", "Pestaña Diagnóstico, sección Cumplimiento de venta por nivel de sobrestock.",
  "06_diag_cumplimiento.png", "Diagnóstico: cumplimiento de venta (unidades vendidas entre unidades esperadas) según el nivel de sobrestock.", [
  "Y lo que se atora, se queda. Donde el sobrestock es Bajo se vende el **32% de las unidades esperadas**; donde es Crítico, solo el **7%**. Hasta aquí, lo que ya pasó. Jaime les va a contar lo que viene.",
]));

c.push(H2("2.3 Resultados del modelo"));
c.push(...escena(7, "3:30 – 4:10", "El reloj: pronóstico a tres meses", "Jaime", "Pestaña Plan de acción, sección Pronóstico de sobrestock a 3 meses (mapa por región e Indicadores pronosticados).",
  "07_plan_reloj.png", "Plan de acción: pronóstico Dic 2025 → Mar 2026 sin acciones.", [
  "Si no hacemos nada, en tres meses el agua sube. Nuestro modelo usa la demanda esperada, el precio, la temporada, la región y el tipo de producto para anticipar el nivel de sobrestock de cada producto en cada región a marzo de 2026. En las pruebas acertó el nivel en **8 de cada 10** casos.",
  "Su respuesta: el valor del inventario en riesgo pasa de **37.0 a 45.7 millones de pesos**, un **23%** más. Las combinaciones producto–región en riesgo suben de **385 a 512**. Y el inventario sano, es decir, el **porcentaje del valor del inventario que se vende en 6 meses o menos**, baja de **38.5%** a **31.3%**, lejos de la meta de **50%**.",
]));
c.push(...escena(8, "4:10 – 4:30", "Compartimentos a 3 meses", "Jaime", "Pestaña Plan de acción, panel Riesgo por región · Mar 2026 · sin acciones (barco a la derecha).",
  "08_plan_compartimentos.png", "Plan de acción: compartimentos del barco en marzo 2026 sin acciones.", [
  "Vean el barco en marzo: en Noroeste, Sur y Sureste el **100% del valor de su inventario** estaría en riesgo. Y el siguiente compartimento en inundarse es el Bajío: pasa de **47%** del valor de su inventario en riesgo hoy a **98%** en marzo. Samuel les va a mostrar cómo evitarlo.",
]));

c.push(H2("2.4 Accionable del modelo"));
c.push(...escena(9, "4:30 – 5:00", "Botas P107: una decisión por región", "Samuel", "Pestaña Plan de acción, mapa Ver por = P107 (lo selecciona la presentación).",
  "09_plan_botas_p107.png", "Plan de acción: el mismo producto, Botas P107, en cada región, con su nivel pronosticado y acción.", [
  "Tomemos Botas P107: un producto, tres decisiones. En el Sureste, el modelo dice **Crítico, con 99% de probabilidad**: se transfiere a Ciudad de México, donde su inventario dura **3.5 meses**. En el Bajío dice **Alto, con 77% de probabilidad**: hay que reducir compras. Y en Ciudad de México dice **Bajo, con 99% de probabilidad**: hay que reabastecer, porque ahí sí se vende.",
]));
c.push(...escena(10, "5:00 – 5:30", "Nuestra solución: Olympic", "Samuel", "Pestaña Plan de acción, sección Olympic · una acción para cada producto en cada región.",
  "10_plan_olympic.png", "Plan de acción: Olympic pronostica, recomienda y simula; abajo, las cuatro acciones.", [
  "Eso es Olympic, en tres pasos. Uno, **pronostica**: **512 combinaciones producto–región** estarán en riesgo en marzo de 2026. Dos, **recomienda**: **652 de las 910 combinaciones** necesitan una acción, y juntas suman **62.7 millones de pesos** de inventario. Reducir compras en **395** combinaciones, transferir en **117** y reabastecer en **140**. Tres, **simula** el resultado antes de mover una pieza.",
]));
c.push(...escena(11, "5:30 – 5:45", "Es para ti, Danu", "Samuel", "Pestaña Plan de acción, sección Vista por región y categoría (filtros Mi región y Mi categoría) y Lista de prioridades.",
  "11_plan_para_danu.png", "Plan de acción: cada director filtra su región y su categoría.", [
  "Y es para ustedes: cada director elige su región y su categoría, y ve solo su parte.",
]));
c.push(...escena(12, "5:45 – 6:00", "Simulador de decisiones", "Samuel", "Pestaña Plan de acción, sección Simulador de escenarios, sin acciones marcadas.",
  "12_plan_simulador.png", "Plan de acción: simulador de escenarios sin acciones.", [
  "Ahora probemos decisiones. Sin hacer nada, en marzo solo el **31.3% del valor del inventario** sería sano y habría **45.7 millones de pesos** de inventario en riesgo.",
]));
c.push(...escena(13, "6:00 – 6:15", "Escenario 1: transferir", "Samuel", "Simulador con Transferir marcado al 50% (lo marca la presentación).",
  "13_sim_transferir.png", "Simulador: escenario Transferir al 50%.", [
  "Primero, que cada una de las **117 combinaciones** en nivel Crítico envíe **la mitad de sus unidades** a las regiones que sí venden. El inventario sano sube a **36.1% del valor del inventario** y el inventario en riesgo baja a **35.2 millones de pesos**. Ayuda, pero no alcanza.",
]));
c.push(...escena(14, "6:15 – 6:30", "Escenario 2: reducir compras 30%", "Samuel", "Simulador con Reducir compras marcado al 30%.",
  "14_sim_reducir_30.png", "Simulador: escenario Reducir compras al 30%.", [
  "Segundo, comprar menos y promocionar en las **395 combinaciones** con exceso, hasta bajar **30%** su inventario esperado. El inventario en riesgo cae a **20.2 millones de pesos**, pero el inventario sano queda en **34.7% del valor**. Todavía falta.",
]));
c.push(...escena(15, "6:30 – 6:50", "Escenario 3: reducir compras 50%", "Samuel", "Simulador con Reducir compras marcado al 50%.",
  "15_sim_reducir_50.png", "Simulador: escenario Reducir compras al 50%, con la meta alcanzada.", [
  "Tercero, bajar **a la mitad (50%)** el inventario esperado de esas mismas 395 combinaciones. El inventario sano llega a **52.7% del valor** y pasa la meta de 50%. El inventario en riesgo baja a **14.7 millones de pesos** y las combinaciones en riesgo, de **512 a 119**. Comprar menos es lo que resuelve.",
]));

c.push(H2("2.5 Conclusiones y recomendaciones"));
c.push(...escena(16, "6:50 – 7:10", "Recomendaciones", "Samuel", "Pestaña Plan de acción, sección Impacto por escenario, columna Recomendaciones.",
  "16_plan_recomendaciones.png", "Plan de acción: comparativa del plan y recomendaciones.", [
  "Recomendamos cuatro cosas. Uno, comprar con base en lo que se vende: bajar a la mitad el inventario de las **395 combinaciones producto–región** con exceso. Dos, actuar por región: Bajío, Noroeste y Sur compran menos; Sureste transfiere; Ciudad de México y Monterrey aseguran abasto. Tres, empezar por lo que más pesa: **131 combinaciones** concentran la mitad del valor del inventario en riesgo. Y cuatro, revisar un solo número cada mes: el **porcentaje del valor del inventario que es sano**, contra la meta de 50%.",
]));
c.push(...escena(17, "7:10 – 7:25", "El impacto del plan", "Jaime", "Pestaña Plan de acción, sección Impacto por escenario (Diferencias y Cambios por región).",
  "17_plan_impacto.png", "Plan de acción: diferencias del plan y cambios por región.", [
  "En resumen: hoy, **38.5%** del valor del inventario es sano y hay **37.0 millones de pesos** en riesgo. En marzo, sin actuar: **31.3%** y **45.7 millones de pesos**. Con el plan: **52.7%** y **14.7 millones de pesos**, es decir, **31 millones de pesos menos** en riesgo que si no hacemos nada.",
]));

c.push(H2("2.6 Material adicional y cierre"));
c.push(...escena(18, "7:25 – 7:45", "Una nueva forma de navegar", "Jaime", "Pestaña Historia, escena 09 · Una nueva forma de navegar (con la fuente de datos al pie).",
  "18_historia_cierre.png", "Historia, escena 09: cierre y fuente de los datos.", [
  "Todo lo que vieron sale de la base de DanuStore: **24 meses** (enero de 2024 a diciembre de 2025), **130 productos** y **7 regiones**, casi **22 mil registros**.",
  "Cuando el Titanic chocó, la orquesta siguió tocando. Hoy, en DanuStore, las ventas siguen creciendo mientras **37 millones de pesos** permanecen atrapados en el inventario. El Titanic tuvo un barco hermano, el Olympic: aprendió de aquella tragedia y siguió navegando durante años. Por eso nuestra solución se llama Olympic.",
  "La pregunta ya no es si hay un iceberg. Es cuánto tiempo más queremos seguir escuchando a la orquesta. Gracias.",
]));
c.push(salto());

// ===================== 3. CONSIDERACIONES =====================
c.push(H1("3. Consideraciones importantes"));
c.push(P("Para ser concretos y mantener la estructura durante el pitch se acordaron las siguientes reglas:"));
c.push(B("**Usar el modo presentación.** Se abre el tablero, se pulsa Iniciar presentación y se avanza con la flecha derecha o el clicker. El paso 1/18 arranca con todos los filtros en Todas y el simulador sin acciones; los pasos 13, 14 y 15 marcan el simulador solos."));
c.push(B("**Una pantalla, un mensaje.** Cada expositor habla solo de lo que está en pantalla en su paso. Lo demás se deja para las preguntas."));
c.push(B("**Cifras redondeadas, pero siempre con su unidad.** Se dice \"casi 49% del valor del inventario\" o \"45.7 millones de pesos\", nunca un número suelto. La Tabla 2 resume qué mide cada cifra."));
c.push(...tabla("Unidades de cada cifra del guion", ["Cifra", "Unidad y qué mide", "Ejemplo"],
  [["Ventas", "Millones de pesos vendidos (sales_amount) de enero 2024 a diciembre 2025; la variación compara 2025 contra 2024", "316.8 millones de pesos; +2.3%"],
   ["Unidades vendidas", "Piezas vendidas; la variación compara 2025 contra 2024", "4.53 millones de piezas; +0.3%"],
   ["Cumplimiento de venta", "% de las unidades esperadas que sí se vendieron (unidades vendidas entre unidades esperadas)", "17%: una de cada seis piezas"],
   ["Inventario al cierre", "Millones de pesos: unidades en bodega por precio de lista, solo en diciembre 2025", "90.4 millones de pesos; +7.6% contra dic 2024"],
   ["Inventario en riesgo", "Millones de pesos del inventario en nivel Alto o Crítico (más de 8.8 meses para venderse)", "37.0 millones de pesos hoy"],
   ["% en riesgo (total o por región)", "% del valor del inventario que está en Alto o Crítico", "41% total; Sureste 99%"],
   ["% en riesgo por categoría o subcategoría", "% de las combinaciones producto–región de esa categoría en Alto o Crítico", "Calzado 48%; Botas 56%"],
   ["Inventario sano", "% del valor del inventario que se vende en 6 meses o menos; meta 50%", "38.5% hoy; 52.7% con el plan"],
   ["Cobertura", "Meses que tardaría en venderse el inventario al ritmo de venta actual", "Sureste 13.4 meses"],
   ["Combinaciones o casos", "Pares producto–región (130 productos por 7 regiones = 910)", "512 en riesgo en marzo"],
   ["Probabilidad", "% de seguridad del modelo en el nivel que pronostica", "Botas P107 Sureste: 99% Crítico"]],
  [2.0, 4.4, 2.2]));
c.push(B("**Nada técnico.** No se menciona red neuronal, F1 ni cuartiles. El modelo se explica por lo que considera y por qué tan seguido acierta."));
c.push(B("**Frases puente entre expositores:** \"Hasta aquí, lo que ya pasó…\" (Aldahir a Jaime) y \"Samuel les va a mostrar cómo evitarlo\" (Jaime a Samuel)."));
c.push(B("**Abrir el tablero antes.** La primera carga entrena el modelo y tarda unos segundos en Colab, o de 30 segundos a 2 minutos con el archivo HTML. Conviene abrirlo y dejarlo en el paso 1 antes de empezar."));
c.push(B("**Ensayo con cronómetro** usando los tiempos de la Tabla 1. Si alguien se pasa, recorta su propio paso, nunca el cierre."));
c.push(NOTA("El tablero asigna los pasos a tres expositores (Jaime, Aldahir y Samuel). Si el equipo decide que hablen los cinco integrantes, se puede pasar a André el bloque 9 a 12 y a Javier el bloque 13 a 16 sin cambiar el guion."));
c.push(...tabla("Preguntas probables y respuesta corta",
  ["Pregunta", "Respuesta", "Dónde está"],
  [["¿Qué tan confiable es el pronóstico?", "Acierta el nivel de sobrestock en 8 de cada 10 registros producto–región–mes que no usó para aprender, y cuando falla se va al nivel de al lado, no de Bajo a Crítico.", "No aparece en pantalla: 81.6% de aciertos con el 30% de prueba (Etapa 5)"],
   ["¿Por qué transferir solo no basta?", "Porque las regiones que venden se llenan rápido: al transferir el 50% de las unidades se mueven 5.8 millones de pesos de inventario y 1.5 millones de pesos ya no encuentran región con espacio.", "Simulador, escenario Transferir"],
   ["¿Por qué 50% y no 30%?", "Con 30% el inventario en riesgo baja a 20.2 millones de pesos, pero el inventario sano queda en 34.7% del valor. Con 50% se pasa la meta: 52.7% del valor.", "Simulador, escenarios 2 y 3"],
   ["¿Por dónde empezamos?", "Por la lista de prioridades: 131 combinaciones producto–región concentran la mitad del valor del inventario en riesgo; la primera es Botas P107 en el Bajío, con 526 mil pesos de inventario.", "Plan de acción, Lista de prioridades"]],
  [2.2, 4.2, 2.0]));
// ---------- documento ----------
const lista = (ref) => ({ reference: ref, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
  style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] });
const doc = new Document({
  creator: "Equipo 6 – Nexxus Consulting",
  title: "Guion del pitch del tablero OLYMPIC Equipo 6",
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
    lista("calc"), lista("prop"), lista("rec"),
  ] },
  features: { updateFields: true },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 15840 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } }, titlePage: true },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 20 })] })] }) },
    children: c,
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("OK", OUT, nTabla, "tablas", nFig, "figuras"); });
