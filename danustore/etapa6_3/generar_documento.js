// Genera "TI3002C_Etapa 6.3_Storytelling_6.docx" (Equipo 6, DanuStore) con las capturas de imagenes/
// Uso: node generar_documento.js "salida.docx"
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, HeadingLevel,
  LevelFormat, WidthType, ShadingType, BorderStyle, PageBreak, TableOfContents, Footer, PageNumber, VerticalAlign,
} = require("docx");

const IMG = path.join(__dirname, "..", "etapa6_2");
const OUT = process.argv[2] || path.join(__dirname, "TI3002C_Etapa 6.3_Storytelling_6.docx");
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

// Bloque del script: encabezado, datos de escena y narración
const dato = (etq, txt) => new Paragraph({ spacing: { after: 60, line: 280 }, keepNext: true,
  children: [new TextRun({ text: `${etq}: `, bold: true }), ...runs(txt)] });
const voz = (t) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120, line: 300 }, indent: { left: 360, right: 200 },
  shading: { fill: "F3F5F8", type: ShadingType.CLEAR, color: "auto" }, children: runs(t) });
function bloque(n, tiempo, titulo, orador, pantalla, parrafos) {
  const out = [H3(`Bloque ${n}. ${titulo} (${tiempo})`), dato("Orador", orador), dato("En pantalla", pantalla),
    new Paragraph({ spacing: { before: 60, after: 60 }, keepNext: true, children: [new TextRun({ text: "Narración:", bold: true })] })];
  for (const p of parrafos) out.push(voz(p));
  return out;
}

// Portada
const centro = (t, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: o.after ?? 200 },
  children: [new TextRun({ text: t, bold: o.bold, size: o.size ?? 24, underline: o.u ? {} : undefined })] });
c.push(new Paragraph({ spacing: { before: 1800 }, children: [] }));
c.push(centro("Instituto Tecnológico y de Estudios Superiores de Monterrey", { bold: true, size: 28, after: 400 }));
c.push(centro("Analítica de datos y herramientas de inteligencia artificial (Gpo 601)", { bold: true, size: 26, after: 600 }));
c.push(centro("Etapa 6.3. Storytelling", { bold: true, size: 32, u: true, after: 200 }));
c.push(centro("Reto DanuStore: la historia detrás del sobrestock", { size: 26, after: 900 }));
c.push(centro("Equipo 6 – Nexxus Consulting", { bold: true, size: 26, after: 300 }));
for (const n of ["Aldahir Zarazúa Núñez | A01571549", "Felix Samuel Vargas Mar | A01410658", "André Alberto Navarro de la Parra | A01278021",
  "Jaime Hernández González | A00840312", "Javier Alejandro Padilla Matus | A01571744"]) c.push(centro(n, { after: 120 }));
c.push(new Paragraph({ spacing: { before: 700 }, children: [] }));
c.push(centro("Campus Monterrey", { after: 300 }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Fecha de entrega: ", bold: true }), new TextRun("23 de noviembre de 2026")] }));
c.push(salto());

c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Índice", bold: true, size: 28 })] }));
c.push(new TableOfContents("Índice", { hyperlink: true, headingStyleRange: "1-2" }));
c.push(salto());

// ===================== 1. SCRIPT =====================
c.push(H1("1. Script de la historia"));
c.push(H2("1.1 Enfoque de la historia"));
c.push(P("La presentación final dura como máximo **8 minutos**, por lo que la historia se construyó alrededor de una sola idea: **DanuStore no tiene un problema de ventas, tiene un problema de dónde y cuánto compra; y el tablero le dice qué hacer cada mes para corregirlo.** Todo lo que se muestra en la presentación apoya esa idea, y lo que no la apoya se dejó para la sesión de preguntas."));
c.push(P("Para escribir el script se revisaron los recursos de la actividad. De la guía para crear un script se tomaron los siguientes puntos:"));
c.push(B("**Estructura de principio, medio y final.** El principio plantea la premisa y la tensión (se vende poco de lo que se espera), el medio presenta el conflicto (el inventario se acumula en ciertas regiones y productos) y el final cierra con el descubrimiento (qué hacer y cuánto se gana)."));
c.push(B("**Escribir breve y con lenguaje sencillo.** Pocas palabras por idea y ninguna palabra técnica que el socio formador tenga que traducir. Por ejemplo, se habla de \"meses que tarda en venderse el inventario\" en lugar de \"cobertura\"."));
c.push(B("**Leer el script en voz alta.** Cada bloque se ensayó en voz alta para medir el tiempo y corregir frases difíciles de decir."));
c.push(B("**Cuidar el ritmo.** Se dejan pausas después de las cifras más importantes para que la audiencia las procese."));
c.push(B("**Apoyarse en imágenes clave.** Cada bloque tiene una sola pantalla del tablero que respalda lo que se dice."));
c.push(P("Además, la historia sigue la lógica de un pitch de negocio: problema, evidencia, solución, valor para el negocio y una petición concreta al final. Por eso mismo el cierre no termina con un \"gracias\", sino con lo que se le pide a DanuStore que haga el próximo mes."));

c.push(H2("1.2 Estructura y tiempos"));
c.push(P("En la Tabla 1 se resume la estructura de la presentación. Los tiempos suman 8 minutos. La narración completa tiene alrededor de 820 palabras; a un ritmo cómodo de 130 palabras por minuto son unos 6.5 minutos, y el resto queda para pausas, cambios de orador y navegación en el tablero."));
c.push(...tabla("Estructura de la presentación (8 minutos)",
  ["#", "Bloque", "Tiempo", "Orador (propuesta)", "Pantalla del tablero"],
  [["1", "Gancho", "0:00 – 0:40", "Aldahir", "Encabezado del tablero"],
   ["2", "Problemática y audiencia", "0:40 – 1:40", "Aldahir", "KPIs del Diagnóstico"],
   ["3", "Qué nos dicen los datos históricos", "1:40 – 3:40", "Felix", "Diagnóstico: regiones, productos y evolución mensual"],
   ["4", "El modelo en lenguaje de negocio", "3:40 – 4:40", "Javier", "Resumen: Inventario sano y riesgo a marzo de 2026"],
   ["5", "Del pronóstico a la acción", "4:40 – 6:40", "Jaime", "Plan de acción: acciones, simulador y transferencias"],
   ["6", "Conclusiones y recomendaciones", "6:40 – 7:30", "André", "Resumen: Top 5 a atender"],
   ["7", "Cierre y petición", "7:30 – 8:00", "Aldahir", "Escenario a marzo de 2026"]],
  [0.4, 2.6, 1.4, 1.6, 3.2]));

c.push(H2("1.3 Script completo"));
c.push(P("A continuación se presenta el script que se dirá en la presentación. El texto sombreado es la narración tal como se va a decir."));

c.push(...bloque(1, "0:00 – 0:40", "Gancho", "Aldahir", "Encabezado del tablero Movimiento de Inventario - DanuStore.", [
  "De cada 100 piezas que DanuStore espera vender en un mes, vende 17. (Pausa.) Las otras 83 se quedan en la bodega.",
  "Hoy les vamos a contar dónde se están quedando esas piezas, cuánto dinero representan y, sobre todo, qué se puede hacer a partir del próximo mes para que no se sigan acumulando. Somos Nexxus Consulting, el equipo 6.",
]));
c.push(...bloque(2, "0:40 – 1:40", "Problemática y audiencia", "Aldahir", "Pestaña Diagnóstico, fila de KPIs.", [
  "Esta presentación está pensada para quienes deciden qué se compra y a dónde se manda: la dirección comercial, el área de compras, los gerentes regionales y logística.",
  "El reto que nos planteó DanuStore fue el sobrestock. Entre 2024 y 2025 las ventas crecieron 2.3%, pero el inventario creció 7.6%. Es decir, cada año se compra más de lo que se vende. Al cierre de 2025 había 90 millones en inventario, y 41% de ese valor está en sobrestock alto o crítico, o sea, mercancía que va a tardar nueve meses o más en venderse.",
  "La causa principal es que las compras se planean con un pronóstico que espera vender casi seis veces más de lo que realmente se vende. Y eso tiene un costo doble: dinero detenido en la bodega y, al mismo tiempo, regiones que se quedan sin piezas.",
]));
c.push(...bloque(3, "1:40 – 3:40", "Qué nos dicen los datos históricos", "Felix", "Pestaña Diagnóstico: inventario en Alto y Crítico por región, ventas por subcategoría y gráfica mensual.", [
  "Para entender el problema construimos la parte descriptiva del tablero. Encontramos tres cosas.",
  "Primero, el problema es regional. El Sureste, el Noroeste, el Sur y el Bajío concentran 36 millones en sobrestock alto o crítico. En cambio, Ciudad de México y Monterrey no tienen nada en esos niveles. Ciudad de México vende el 33% de lo que espera y su inventario se va en tres meses; el Sureste vende el 7% y su inventario tarda más de un año.",
  "Segundo, los productos que más venden también son los que más sobran. Tenis y botas generan casi un tercio de las ventas, pero más de la mitad de sus combinaciones producto-región están en sobrestock. No es que no se vendan; es que se mandan más piezas de las que cada región puede vender.",
  "Y tercero, la temporada alta esconde el problema. En noviembre y diciembre las ventas suben y parece que el inventario mejora, pero en enero el sobrestock regresa a más del 50%. Si se compra para enero pensando en diciembre, el problema se repite.",
]));
c.push(...bloque(4, "3:40 – 4:40", "El modelo en lenguaje de negocio", "Javier", "Pestaña Resumen: tarjeta Inventario sano y KPI En riesgo en Mar 2026.", [
  "Saber qué pasó ayuda, pero DanuStore necesita saber qué va a pasar. Por eso entrenamos un modelo de inteligencia artificial que, con la información de cada producto en cada región, anticipa su nivel de sobrestock en los próximos tres meses. En datos que nunca había visto, acierta en 8 de cada 10 casos.",
  "¿Y qué nos dice? Que si no se hace nada, el inventario en riesgo va a llegar a 45.7 millones en marzo de 2026, 23% más que hoy. La ventaja es que ahora se sabe con tres meses de anticipación, antes de hacer el siguiente pedido.",
]));
c.push(...bloque(5, "4:40 – 6:40", "Del pronóstico a la acción", "Jaime", "Pestaña Plan de acción: tarjetas de acciones, simulador con las tres acciones activadas y transferencias recomendadas.", [
  "Un pronóstico solo sirve si se convierte en una decisión. Por eso el tablero no se queda en el nivel de riesgo: a cada producto en cada región le asigna una de cuatro acciones.",
  "Reducir compras, en 395 casos, sobre todo en el Bajío y el Noroeste. Transferir, en 117 casos que tienen exceso pero sí tienen demanda; casi todos van hacia Ciudad de México. Reabastecer, en 140 casos que se van a quedar sin piezas, principalmente en Ciudad de México y Monterrey. Y mantener, en el resto.",
  "Lo más útil para la dirección es este simulador. Aquí se marcan las acciones y se elige qué tan fuerte aplicarlas. Si DanuStore compra 30% menos en los productos estancados, transfiere la mitad del exceso y reabastece donde falta, los casos en sobrestock bajan de 512 a 80 y el inventario en riesgo baja de 45.7 a 5.6 millones. (Pausa.) Y para lograrlo solo se necesita mover 7.3 millones de inventario entre regiones.",
  "Además, el tablero dice exactamente qué mover y a dónde. Por ejemplo, las botas P107 del Sureste tienen inventario para 17 meses; si se envían a Ciudad de México, se venden en menos de cuatro.",
]));
c.push(...bloque(6, "6:40 – 7:30", "Conclusiones y recomendaciones", "André", "Pestaña Resumen: Top 5 a atender.", [
  "Concluimos que el sobrestock de DanuStore se puede controlar si se decide con tres meses de anticipación y por región. Recomendamos cuatro cosas.",
  "Uno, revisar el tablero cada cierre de mes y enviar por correo la lista de acciones a compras, logística y a cada gerente regional. Dos, empezar por el Top 5, que por sí solo suma casi 2 millones de inventario. Tres, lanzar promociones en las regiones con productos estancados, donde transferir no tiene sentido. Y cuatro, corregir el pronóstico interno de compras, que es el origen del problema.",
]));
c.push(...bloque(7, "7:30 – 8:00", "Cierre y petición", "Aldahir", "Pestaña Plan de acción: panel Escenario Mar 2026.", [
  "Volvamos al inicio: de cada 100 piezas, hoy se venden 17. No podemos cambiar eso de un mes a otro, pero sí podemos dejar de comprar las piezas que sabemos que no se van a vender.",
  "Nuestra propuesta es sencilla: usar el tablero en el próximo cierre de mes y aplicar las primeras transferencias hacia Ciudad de México. Muchas gracias.",
]));
c.push(salto());

// ===================== 2. CONTENIDO =====================
c.push(H1("2. Contenido de la historia"));
c.push(P("En esta sección se explica el contenido de cada parte de la historia y los hallazgos en los que se basa. Las imágenes son las pantallas del tablero que se muestran durante la presentación."));

c.push(H2("2.1 Introducción y problemática"));
c.push(P("DanuStore es una cadena de ropa, calzado y accesorios que opera en 7 regiones de México con 130 productos. Su problema es el **sobrestock**: compra y distribuye inventario con base en un pronóstico interno que sobreestima la demanda, por lo que se acumula mercancía que tarda muchos meses en venderse."));
c.push(P("El problema se resume en tres cifras: se vende el **17.0%** de lo esperado, el inventario crece más rápido que las ventas (**+7.6%** contra **+2.3%**) y el **41.0%** del valor del inventario al cierre de 2025 está en sobrestock Alto o Crítico."));
c.push(...figura("imagenes/12_insight_compras_vs_ventas.png", "Ventas, cumplimiento de venta y valor del inventario contra el año anterior.", 5.2));

c.push(H2("2.2 Audiencia"));
c.push(P("La historia se dirige al equipo directivo de DanuStore, que es quien puede convertir los resultados en decisiones. Cada parte del tablero responde a una necesidad distinta de la audiencia (Tabla 2)."));
c.push(...tabla("Audiencia de la presentación y lo que necesita del tablero",
  ["Audiencia", "Qué le preocupa", "Qué parte del tablero usa"],
  [["Dirección comercial", "Dinero detenido en inventario y crecimiento de ventas", "Resumen: Inventario sano, KPIs y Top 5"],
   ["Gerente de compras y planeación", "Cuánto comprar en el próximo pedido", "Plan de acción: lista de Reducir compras y Reabastecer"],
   ["Gerentes regionales", "Qué productos le sobran o le faltan a su región", "Filtro por región y pestaña Explorar"],
   ["Logística", "Qué mover, de dónde y a dónde", "Plan de acción: Transferencias recomendadas"]],
  [2.4, 3.2, 3.4]));
c.push(NOTA("Durante la presentación no se habla de hiperparámetros ni de métricas técnicas. El modelo se explica por lo que hace (anticipar el sobrestock a tres meses) y por qué tan seguido acierta (8 de cada 10 casos)."));

c.push(H2("2.3 Comentarios del tablero descriptivo"));
c.push(P("La parte descriptiva del tablero muestra lo que pasó en 2024 y 2025. Los comentarios de la historia se basan en los siguientes hallazgos:"));
c.push(B("**El problema es regional.** Sureste, Noroeste, Sur y Bajío concentran **$36.2 M** en Alto y Crítico; Ciudad de México y Monterrey tienen **$0**. Ciudad de México vende el **33.5%** de lo esperado con 3.0 meses de cobertura, mientras que el Sureste vende el **6.7%** con 13.4 meses."));
c.push(B("**Los que más venden también sobran.** Tenis ($53.3 M) y Botas ($47.1 M) son las subcategorías con más ventas, pero tienen **58 de 112** y **39 de 70** producto–región en Alto o Crítico."));
c.push(B("**La temporada alta esconde el problema.** En noviembre y diciembre el sobrestock baja a cerca de 33% a 37%, pero en enero de 2025 regresó a **54.3%**."));
c.push(...figura("imagenes/14_insight_regional.png", "Inventario en Alto y Crítico por región, resumen por región y niveles pronosticados en el Noroeste.", 6.3));
c.push(...figura("imagenes/16_insight_temporada.png", "Ventas y % del inventario en Alto o Crítico por mes.", 6.3));

c.push(H2("2.4 Tablero con los resultados del modelo y el accionable"));
c.push(P("La parte predictiva usa la Red Neuronal de la Etapa 5.1, que pronostica el nivel de sobrestock de cada producto–región en los tres meses siguientes. El tablero no es técnico: traduce el pronóstico en una acción por caso y permite simular su efecto."));
c.push(...tabla("Accionable generado a partir del modelo (mes base: diciembre de 2025)",
  ["Acción", "Casos", "Inventario", "Qué hace DanuStore"],
  [["Reducir compras", "395", "$31.0 M", "Pausa o reduce el próximo pedido y activa promociones (Bajío y Noroeste)"],
   ["Transferir", "117", "$14.7 M", "Envía el exceso a regiones de mayor rotación, casi siempre Ciudad de México"],
   ["Reabastecer", "140", "$17.0 M", "Asegura el próximo pedido en Ciudad de México y Monterrey"],
   ["Mantener", "258", "$27.8 M", "Conserva el nivel de compra y monitorea"]],
  [1.8, 1.0, 1.4, 4.8]));
c.push(P("Con el simulador se observa que, al aplicar las tres acciones (reducir compras 30%, transferir 50% y reabastecer), los casos en Alto o Crítico pasan de **512 a 80** y el valor en riesgo de **$45.7 M a $5.6 M** en marzo de 2026, transfiriendo **$7.3 M** de inventario."));
c.push(...figura("imagenes/13_insight_riesgo_crece.png", "Inventario sano y riesgo a marzo de 2026 si no se toman acciones.", 6.3));
c.push(...figura("imagenes/17_insight_simulador.png", "Simulador con las tres acciones y escenario a marzo de 2026.", 6.3));

c.push(H2("2.5 Conclusiones y recomendaciones"));
c.push(P("Se concluye que el sobrestock de DanuStore no es un problema de todos los productos por igual, sino de cuánto se compra y a qué región se envía. Las regiones metropolitanas venden y tienen inventario sano, mientras que el resto acumula casi todo el exceso. Por eso mismo, las acciones con más efecto son reducir compras donde el inventario está estancado y transferir el exceso hacia donde sí se vende."));
c.push(P("Se proponen las siguientes recomendaciones:"));
c.push(N("**Revisión mensual con el tablero.** Al cierre de cada mes, enviar por correo la lista de acciones a compras, logística y a cada gerente regional.", "rec"));
c.push(N("**Empezar por el Top 5.** Los cinco casos con más valor por atender suman cerca de **$1.9 M**; tres de ellos son Botas P107.", "rec"));
c.push(N("**Promociones en regiones estancadas.** Para productos en Crítico con demanda baja, enviar correos con descuentos a los clientes de esas regiones.", "rec"));
c.push(N("**Corregir el pronóstico de compras.** El pronóstico interno (`units_expected`) es el origen del problema; debe ajustarse con las ventas reales y la estacionalidad.", "rec"));
c.push(N("**Alinear el indicador Inventario sano.** Antes de fijar la meta de 50%, el indicador debe usar el mismo límite que las transferencias (ver la sección 3).", "rec"));
c.push(...figura("imagenes/15_insight_tenis_botas.png", "Tenis y botas: ventas, sobrestock y Top 5 a atender.", 6.3));

c.push(H2("2.6 Material adicional: base de datos utilizada"));
c.push(P("La historia y el tablero se basan en la base `data_DanuStore_Equipo6_Mensual.csv`, proporcionada para el reto. Contiene **21,840 registros** mensuales (7 regiones × 130 productos × 24 meses, de enero de 2024 a diciembre de 2025) y 20 columnas, entre ellas región, categoría, subcategoría, producto, unidades esperadas, unidades vendidas, monto de venta, precio de lista, stock restante y días de cobertura del inventario. El modelo de pronóstico es la Red Neuronal de la Etapa 5.1 (F1 macro de 0.818 y AUC de 0.955)."));
c.push(salto());

// ===================== 3. CONSIDERACIONES =====================
c.push(H1("3. Consideraciones importantes"));
c.push(P("Para que la presentación sea concreta y tenga estructura se acordaron las siguientes reglas:"));
c.push(B("**Una idea por bloque y una pantalla por idea.** Si una gráfica no apoya lo que se está diciendo, no se muestra."));
c.push(B("**Cifras redondeadas al hablar.** En la narración se dice \"36 millones\" o \"8 de cada 10\"; las cifras exactas quedan en el tablero y en este documento."));
c.push(B("**Sin lenguaje técnico.** Se evita hablar de F1, AUC, cuartiles o hiperparámetros. Si el socio formador pregunta, se responde en la sesión de preguntas."));
c.push(B("**Transiciones claras entre oradores.** Cada orador termina con una frase que da pie al siguiente bloque (por ejemplo, \"saber qué pasó ayuda, pero…\")."));
c.push(B("**Ensayo con cronómetro.** Cada orador debe decir su bloque en el tiempo de la Tabla 1; si un bloque se pasa, se recorta en ese mismo bloque y no en el cierre."));
c.push(B("**Tablero abierto antes de iniciar.** Con los filtros por defecto, el simulador listo y una pestaña preparada para cada bloque, para no perder tiempo navegando."));
c.push(NOTA("El indicador Inventario sano del tablero muestra 14.7% con las tres acciones, que es menor al 25.5% sin acciones, aunque el escenario mejora. Esto ocurre porque las transferencias llenan las regiones destino hasta 8.8 meses de inventario y el indicador solo considera sano lo que se vende en 6 meses o menos. Por eso mismo, en el script se usan las cifras del panel Escenario (512 a 80 casos y $45.7 M a $5.6 M) y no la del indicador. Se recomienda corregir el indicador antes de la presentación o tener lista la explicación por si se pregunta."));
c.push(P("También se prepararon respuestas para las preguntas más probables (Tabla 4)."));
c.push(...tabla("Preguntas probables y respuesta sugerida",
  ["Pregunta", "Respuesta sugerida"],
  [["¿Qué tan confiable es el pronóstico?", "Acierta en 8 de cada 10 casos con meses que el modelo no vio al entrenar, y cuando se equivoca suele confundir niveles vecinos (por ejemplo, Alto con Crítico)."],
   ["¿Cuánto cuesta transferir el inventario?", "El tablero no incluye costos de envío. Se propone empezar por los casos de mayor valor, donde el ahorro por no comprar es mayor que el costo de mover."],
   ["¿Por qué casi todo va a Ciudad de México?", "Es la región que más vende (33.5% de lo esperado) y la que tiene menos meses de inventario (3.0), por lo que puede absorber el exceso sin generar sobrestock."],
   ["¿Cada cuánto se actualiza?", "Cada cierre de mes. Al cargar la base actualizada, el modelo pronostica el siguiente trimestre y las listas se recalculan."]],
  [3.0, 6.0]));
c.push(salto());

// ===================== 4. CONTRIBUCIÓN =====================
c.push(H1("4. Contribución individual"));
c.push(NOTA("Esta sección es una propuesta para que el equipo la revise. Cada integrante debe validar o corregir su contribución antes de la entrega."));
c.push(...tabla("Contribución individual de cada integrante (propuesta por validar)",
  ["Integrante", "Contribución"],
  [["Aldahir Zarazúa Núñez", "Redacción del script y estructura de la historia (gancho, problemática y cierre). Integración de las pantallas del tablero en el documento. Presenta los bloques 1, 2 y 7."],
   ["Felix Samuel Vargas Mar", "Por confirmar: redacción de los comentarios del tablero descriptivo con base en los hallazgos. Presenta el bloque 3."],
   ["Javier Alejandro Padilla Matus", "Por confirmar: explicación del modelo de Red Neuronal en lenguaje de negocio. Presenta el bloque 4."],
   ["Jaime Hernández González", "Por confirmar: explicación del Plan de acción y del simulador del tablero. Presenta el bloque 5."],
   ["André Alberto Navarro de la Parra", "Por confirmar: conclusiones, recomendaciones y preparación de las preguntas probables. Presenta el bloque 6."]],
  [2.6, 6.4]));
// ---------- documento ----------
const lista = (ref) => ({ reference: ref, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
  style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] });
const doc = new Document({
  creator: "Equipo 6 – Nexxus Consulting",
  title: "TI3002C Etapa 6.3 Storytelling Equipo 6",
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
