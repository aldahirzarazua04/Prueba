// Genera "Guion_Pitch_Tablero_Equipo6.docx" (Equipo 6, DanuStore) con las capturas de imagenes/
// Uso: node generar_documento.js "salida.docx"
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  LevelFormat, WidthType, ShadingType, BorderStyle, PageBreak, TableOfContents, Footer, PageNumber, VerticalAlign,
} = require("docx");

const IMG = path.join(__dirname, "imagenes");
const OUT = process.argv[2] || path.join(__dirname, "Guion_Pitch_Tablero_Equipo6.docx");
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

// Portada
const centro = (t, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: o.after ?? 200 },
  children: [new TextRun({ text: t, bold: o.bold, size: o.size ?? 24, underline: o.u ? {} : undefined })] });
c.push(new Paragraph({ spacing: { before: 1800 }, children: [] }));
c.push(centro("Instituto Tecnológico y de Estudios Superiores de Monterrey", { bold: true, size: 28, after: 400 }));
c.push(centro("Analítica de datos y herramientas de inteligencia artificial (Gpo 601)", { bold: true, size: 26, after: 600 }));
c.push(centro("Guion del pitch de negocios", { bold: true, size: 32, u: true, after: 200 }));
c.push(centro("Tablero Movimiento de Inventario - DanuStore: pestañas Diagnóstico y Plan de acción", { size: 26, after: 900 }));
c.push(centro("Equipo 6 – Nexxus Consulting", { bold: true, size: 26, after: 300 }));
for (const n of ["Aldahir Zarazúa Núñez | A01571549", "Felix Samuel Vargas Mar | A01410658", "André Alberto Navarro de la Parra | A01278021",
  "Jaime Hernández González | A00840312", "Javier Alejandro Padilla Matus | A01571744"]) c.push(centro(n, { after: 120 }));
c.push(salto());
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Índice", bold: true, size: 28 })] }));
c.push(new TableOfContents("Índice", { hyperlink: true, headingStyleRange: "1-2" }));
c.push(salto());

// ===================== 1. RESUMEN DEL PITCH =====================
c.push(H1("1. Estructura del pitch"));
c.push(P("El pitch se presenta directamente sobre dos pestañas del tablero: **Diagnóstico** (lo que ya pasó) y **Plan de acción** (lo que va a pasar y qué hacer). La idea central es una sola: **DanuStore no tiene un problema de demanda, tiene un problema de compra y distribución, y el tablero le dice qué hacer en cada producto y región.**"));
c.push(P("**Duración:** unos 7:30 minutos con pausas (cerca de 900 palabras habladas), por debajo del límite de 8 minutos. **Audiencia:** dirección general, dirección comercial y equipo de compras de DanuStore."));
c.push(...tabla("Estructura del pitch, tiempos y pantallas del tablero",
  ["Contenido", "Escenas", "Tiempo", "Pestaña y sección", "Quién"],
  [["Introducción / Problemática y audiencia", "1", "0:00 – 1:00", "Diagnóstico: indicadores", "Integrante 1"],
   ["Comentarios del tablero descriptivo", "2 a 5", "1:00 – 3:40", "Diagnóstico: riesgo 2025 contra 2024, compartimentos, mayor sobrestock, desempeño por producto y niveles", "Integrante 2"],
   ["Resultados del modelo", "6", "3:40 – 4:40", "Plan de acción: ¿Hacia dónde va el inventario? y Compartimentos en 3 meses", "Integrante 3"],
   ["Accionable del modelo", "7 a 9", "4:40 – 6:40", "Plan de acción: acciones, distribución regional y simulador", "Integrante 4"],
   ["Conclusiones y recomendaciones", "10", "6:40 – 7:15", "Plan de acción: lista de prioridades", "Integrante 5"],
   ["Material adicional y cierre", "11", "7:15 – 7:30", "Pie de página: Metodología y definiciones", "Integrante 5"]],
  [2.4, 0.8, 1.3, 3.3, 1.2]));
c.push(salto());

// ===================== 2. GUION =====================
c.push(H1("2. Guion con la ubicación de cada dato"));
c.push(P("En cada escena se indica quién habla, en qué pestaña y sección del tablero está la información (con su imagen) y el texto que se dice. Las cifras se dicen redondeadas; la cifra exacta aparece en pantalla."));

c.push(H2("2.1 Introducción / Problemática"));
c.push(...escena(1, "0:00 – 1:00", "El problema y para quién es", "Integrante 1", "Pestaña Diagnóstico, fila de indicadores (parte superior).",
  "01_diag_kpis.png", "Diagnóstico: indicadores del periodo contra el año anterior.", [
  "Buenas tardes. Somos Nexxus Consulting, y esta presentación es para ustedes: la dirección general, la dirección comercial y el equipo de compras de DanuStore. Ustedes deciden qué se compra, cuánto y a qué región se manda.",
  "A primera vista, DanuStore va bien: en dos años vendió 316.8 millones y las ventas crecieron 2.3%. Pero miren lo que no se ve. Se vende solo el 17% de lo que se esperaba vender, una de cada seis piezas. Las unidades vendidas apenas crecieron 0.3%, mientras que el inventario creció 7.6% y cerró el año en 90.4 millones. Y el 41% de ese dinero está en sobrestock alto o crítico: mercancía que tardaría más de ocho meses y medio en venderse. (Pausa.)",
  "En pocas palabras: DanuStore compra más rápido de lo que vende.",
]));

c.push(H2("2.2 Comentarios del tablero descriptivo"));
c.push(...escena(2, "1:00 – 1:40", "No es un caso aislado", "Integrante 2", "Pestaña Diagnóstico, sección \"Inventario en riesgo: 2025 contra 2024\".",
  "02_diag_riesgo_2025_vs_2024.png", "Diagnóstico: riesgo por mes, 2025 contra 2024.", [
  "Y esto no es algo de un mes. Aquí comparamos cada mes de 2025 contra el mismo mes de 2024. En los 12 meses, 2025 tuvo más inventario en riesgo. En promedio, pasamos de 46% a casi 49%. El problema no es puntual: se está acumulando.",
]));
c.push(...escena(3, "1:40 – 2:30", "Dónde está el problema", "Integrante 2",
  "Pestaña Diagnóstico, sección \"Compartimentos: riesgo por región\" y tabla \"Producto–región con mayor sobrestock\".",
  "04_diag_compartimentos.png", "Diagnóstico: porcentaje del inventario en Alto o Crítico por región y meses que le dura el inventario.", [
  "¿Dónde está? Cada región es como un compartimento de un barco, y el agua no entra igual en todos. En Ciudad de México y Monterrey, las regiones que más venden, no hay inventario en riesgo y les dura tres o cuatro meses. En cambio, en el Noroeste está en riesgo el 84%, en el Sur el 92% y en el Sureste el 99%, con inventario para 13 meses.",
  "Y si vemos la lista de los casos con más sobrestock, los primeros ocho están en el Sureste, con productos que tardarían hasta 29 meses en venderse.",
  "Por eso decimos que DanuStore no tiene un problema de demanda. Tiene un problema de distribución: manda mercancía a donde no se vende al mismo ritmo.",
]));
c.push(...figura("05_diag_mayor_sobrestock.png", "Diagnóstico: producto–región con mayor sobrestock (todos en el Sureste).", 6.3));
c.push(...escena(4, "2:30 – 3:10", "Qué es lo que se atora", "Integrante 2",
  "Pestaña Diagnóstico, sección \"Desempeño por región y producto\" (ventas por subcategoría y, dentro de \"Ver detalle por región y por subcategoría\", la tabla Detalle por subcategoría).",
  "06_diag_region_producto.png", "Diagnóstico: inventario en riesgo por región, ventas por subcategoría y detalle por región y subcategoría.", [
  "¿Y qué se atora? No son productos marginales. Tenis y botas son las dos subcategorías que más venden, con 53 y 47 millones. Pero en el detalle vemos que 58 de 112 combinaciones de tenis y 39 de 70 de botas están en sobrestock alto o crítico. Más de la mitad. El riesgo está en los productos que sostienen la venta.",
]));
c.push(...escena(5, "3:10 – 3:40", "Lo que se atora, se queda", "Integrante 2", "Pestaña Diagnóstico, sección \"Inventario por nivel de sobrestock\".",
  "07_diag_niveles.png", "Diagnóstico: valor, cobertura y cumplimiento de venta por nivel de sobrestock.", [
  "Y lo más preocupante: lo que se atora, se queda. Un producto en nivel bajo vende el 32% de lo que se esperaba. Uno en nivel crítico, solo el 7%. Mientras más inventario se acumula, menos sale.",
  "Hasta aquí, lo que ya pasó. Pero ustedes no deciden sobre el pasado: deciden la próxima compra.",
]));

c.push(H2("2.3 El tablero con los resultados del modelo y el accionable"));
c.push(...escena(6, "3:40 – 4:40", "Qué va a pasar si no hacemos nada", "Integrante 3",
  "Pestaña Plan de acción, sección \"¿Hacia dónde va el inventario en 3 meses?\" (mapa y panel Escenario Mar 2026, sin acciones marcadas) y sección \"Compartimentos en 3 meses\".",
  "08_plan_sin_acciones.png", "Plan de acción: hacia dónde va cada región en 3 meses y escenario sin acciones.", [
  "Para saber qué va a pasar, construimos un modelo que revisa cada producto en cada región y anticipa su nivel de sobrestock para los siguientes tres meses. Toma en cuenta la demanda esperada, el precio, la temporada, la región y el tipo de producto, y acierta en 8 de cada 10 casos con datos que nunca había visto.",
  "En este mapa, el círculo hueco es cada región hoy y el círculo de color es dónde va a estar en marzo. Lo que vemos es que las regiones con exceso no se corrigen solas. Si no hacemos nada, en marzo habrá 512 casos en sobrestock alto o crítico y 45.7 millones en riesgo.",
  "Y aquí está el siguiente compartimento en inundarse: el Bajío, que pasa de 47% a 98% de su inventario en riesgo.",
]));
c.push(...figura("09_plan_compartimentos_3_meses.png", "Plan de acción: inventario en Alto o Crítico por región pronosticado a marzo de 2026 (línea punteada = diciembre de 2025).", 6.3));
c.push(...escena(7, "4:40 – 5:30", "Qué hacer en cada caso", "Integrante 4",
  "Pestaña Plan de acción, sección \"Acciones recomendadas\" (tarjetas y Lista de prioridades).",
  "10_plan_acciones.png", "Plan de acción: acciones recomendadas y lista de prioridades.", [
  "La buena noticia es que el tablero no solo avisa: dice qué hacer en cada caso. Reducir compras en 395 casos, sobre todo en el Bajío y el Noroeste. Transferir en 117, que tienen exceso pero sí tienen demanda. Reabastecer en 140, en Ciudad de México y Monterrey. Y mantener en el resto.",
  "Y la lista ya viene ordenada por dinero. Miren la bota P107: mismo producto, decisiones distintas. En el Bajío hay que comprar menos; en el Noroeste, en el Sureste y en el Sur, hay que transferirla a Ciudad de México.",
]));
c.push(...escena(8, "5:30 – 5:55", "A dónde mover el inventario", "Integrante 4",
  "Pestaña Plan de acción, sección \"Distribución regional\" (Inventario por liberar por región y Transferencias recomendadas).",
  "11_plan_distribucion.png", "Plan de acción: inventario por liberar por región y transferencias recomendadas.", [
  "El tablero también dice de dónde a dónde mover. La bota P107 del Sureste tiene inventario para 17 meses; en Ciudad de México se vendería en tres meses y medio.",
]));
c.push(...escena(9, "5:55 – 6:40", "Cuánto hay que actuar", "Integrante 4",
  "Pestaña Plan de acción, simulador de \"¿Hacia dónde va el inventario en 3 meses?\": marcar solo \"Reducir compras\" y mover el control a 50%.",
  "12_plan_simulador_reducir_50.png", "Plan de acción: simulador con Reducir compras al 50% y escenario a marzo de 2026.", [
  "¿Y qué tanto hay que actuar? Para eso está el simulador. Transferir ayuda, pero casi todo tendría que ir a la misma región. Lo que realmente resuelve es comprar menos.",
  "Si reducimos a la mitad las compras de los casos con exceso, los casos en sobrestock bajan de 512 a 119 y el dinero en riesgo baja de 45.7 a 14.7 millones. (Pausa.) Las regiones con exceso se mueven hacia la izquierda, hacia menos meses de inventario.",
]));

c.push(H2("2.4 Conclusiones y recomendaciones"));
c.push(H3("Escena 10. Qué recomendamos (6:40 – 7:15)"));
c.push(dato("Quién habla", "Integrante 5"));
c.push(dato("Dónde está la información", "Pestaña Plan de acción: tarjetas de Acciones recomendadas, Lista de prioridades y simulador (imágenes de las escenas 7 a 9)."));
c.push(new Paragraph({ spacing: { before: 60, after: 60 }, keepNext: true, children: [new TextRun({ text: "Qué se dice:", bold: true })] }));
for (const t of [
  "Concluimos que el sobrestock de DanuStore se puede controlar si se decide con tres meses de anticipación y por región. Recomendamos cuatro cosas.",
  "Uno: comprar con base en lo que se vende, y reducir a la mitad las compras de los 395 casos con exceso. Dos: actuar por región; en Bajío, Noroeste y Sur, comprar menos; en el Sureste, transferir; en Ciudad de México y Monterrey, asegurar el abasto. Tres: empezar por lo que más pesa; los primeros 131 casos de la lista de prioridades concentran la mitad del dinero en riesgo. Y cuatro: revisar el tablero cada cierre de mes y comparar lo que dijo el modelo contra lo que pasó.",
]) c.push(voz(t));

c.push(H2("2.5 Material adicional y cierre"));
c.push(H3("Escena 11. Base de datos y cierre (7:15 – 7:30)"));
c.push(dato("Quién habla", "Integrante 5"));
c.push(dato("Dónde está la información", "Pie de página del tablero, \"Metodología y definiciones\" (fuente de los datos)."));
c.push(new Paragraph({ spacing: { before: 60, after: 60 }, keepNext: true, children: [new TextRun({ text: "Qué se dice:", bold: true })] }));
for (const t of [
  "Todo lo que les mostramos sale de la base que nos compartió DanuStore, data_DanuStore_Equipo6_Mensual: 24 meses de ventas e inventario de 130 productos en 7 regiones, casi 22 mil registros.",
  "DanuStore no necesita vender más. Necesita comprar mejor y mandar cada pieza a donde se vende. Gracias.",
]) c.push(voz(t));
c.push(salto());

// ===================== 3. CONSIDERACIONES =====================
c.push(H1("3. Consideraciones importantes"));
c.push(P("Para ser concretos y mantener la estructura durante el pitch se acordaron las siguientes reglas:"));
c.push(B("**Una escena, una sección del tablero.** Cada integrante habla solo de la sección que está en pantalla. Lo que no aparece en el Diagnóstico o en el Plan de acción se deja para las preguntas."));
c.push(B("**Cifras redondeadas al hablar.** Se dice \"casi 49%\" o \"8 de cada 10\"; la cifra exacta ya se ve en el tablero."));
c.push(B("**Nada técnico.** No se menciona red neuronal, F1, AUC ni cuartiles. El modelo se explica por lo que hace y por qué tan seguido acierta."));
c.push(B("**Frases puente entre integrantes:** \"Y esto no es algo de un mes…\", \"Hasta aquí, lo que ya pasó…\", \"La buena noticia es que…\"."));
c.push(B("**Tablero preparado antes de empezar:** filtros de la barra lateral en Todas, expander \"Ver detalle por región y por subcategoría\" abierto y simulador sin acciones marcadas. En la escena 9 solo se marca \"Reducir compras\" y se mueve el control de 30% a 50%."));
c.push(B("**Ensayo con cronómetro** usando los tiempos de la Tabla 1. Si alguien se pasa, recorta su propia escena, nunca el cierre."));
c.push(NOTA("En el simulador no se deben marcar las tres acciones al mismo tiempo. Con las tres, el panel Escenario mejora, pero el indicador Inventario sano de la pestaña Resumen baja, porque las transferencias llenan las regiones destino por arriba de 6 meses de inventario. Por eso el guion solo usa \"Reducir compras\"."));
c.push(P("La sección \"Evolución mensual\" del Diagnóstico no se usa en el guion, pero sirve para responder si preguntan por la temporada: en noviembre y diciembre el sobrestock parece bajar, pero en enero regresa a más de 50%."));
c.push(...figura("03_diag_evolucion_mensual.png", "Diagnóstico: ventas e inventario en riesgo por mes (apoyo para preguntas).", 6.3));
// ---------- documento ----------
const lista = (ref) => ({ reference: ref, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
  style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] });
const doc = new Document({
  creator: "Equipo 6 – Nexxus Consulting",
  title: "Guion del pitch del tablero Equipo 6",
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
