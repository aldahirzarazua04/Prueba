// Documento Word: Explicación del layout, gráficas, botones y filtros del tablero
const fs = require("fs");
const path = require("path");
const { Document, Packer, Paragraph, TextRun, ImageRun, AlignmentType, LevelFormat } = require("docx");

const IMG = "/home/user/Prueba/danustore/tablero/imagenes_layout";
const OUT = process.argv[2];
const FONT = "Times New Roman";

function runs(text, base = {}) {          // **negrita**
  const out = [], re = /(\*\*[^*]+\*\*)/g; let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    out.push(new TextRun({ text: m[0].slice(2, -2), bold: true, ...base }));
    last = m.index + m[0].length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}
const P = (t) => new Paragraph({ children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 160, line: 276 } });
const B = (t) => new Paragraph({ numbering: { reference: "vinetas", level: 0 }, children: runs(t), alignment: AlignmentType.JUSTIFIED, spacing: { after: 80, line: 276 } });
const T = (t) => new Paragraph({ keepNext: true, spacing: { before: 240, after: 120 }, children: [new TextRun({ text: t, bold: true })] });
let n = 0;
function fig(archivo, titulo, ancho = 6.3) {
  n += 1;
  const buf = fs.readFileSync(path.join(IMG, archivo + ".png"));
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  let wpx = Math.round(ancho * 96), hpx = Math.round(wpx * h / w);
  const maxH = Math.round(7.2 * 96); if (hpx > maxH) { wpx = Math.round(wpx * maxH / hpx); hpx = maxH; }
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
      children: [new ImageRun({ type: "png", data: buf, transformation: { width: wpx, height: hpx }, altText: { title: titulo, description: titulo, name: archivo } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 220 },
      children: [new TextRun({ text: `Figura ${n}. `, bold: true, size: 20 }), new TextRun({ text: titulo, italics: true, size: 20 })] }),
  ];
}

const c = [];
c.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Explicación del layout, gráficas, botones y filtros del tablero", bold: true, size: 28 })] }));
c.push(P("El tablero \"Movimiento de Inventario - DanuStore\" se diseñó para leerse de arriba hacia abajo, de la información general a la consulta particular. Todo el tablero mantiene el mismo formato visual:"));
c.push(B("**Colores:** cada nivel de sobrestock conserva siempre su color (verde para Bajo, amarillo para Medio, naranja para Alto y rojo para Crítico), y cada acción recomendada tiene un color propio."));
c.push(B("**Distribución:** cada sección se presenta en tarjetas blancas sobre un fondo gris claro y se divide en dos columnas, con la vista general a la izquierda y el detalle a la derecha."));
c.push(B("**Encabezados:** cada sección inicia con un número, un ícono, un título y una breve descripción de lo que muestra."));
c.push(P("En las figuras, los números de los recuadros rojos corresponden a los números entre paréntesis del texto."));

c.push(T("Encabezado, filtros y pestañas"));
c.push(P("En la parte superior se encuentra el encabezado (1), con el logo de Nexxus Consulting y el nombre del tablero, que identifica la herramienta y a sus autores. Justo debajo se ubica la barra de filtros (2), que permanece visible y afecta a todo el tablero. Los filtros son:"));
c.push(B("**Región:** permite elegir una de las siete regiones o todas."));
c.push(B("**Producto, Categoría y Subcategoría:** permiten enfocar el análisis en un tipo de producto o en un producto específico."));
c.push(B("**Rango de fechas:** permite elegir cualquier periodo entre enero de 2024 y diciembre de 2025."));
c.push(P("El último mes del rango funciona como mes base: con él se toma el inventario al cierre y se hace el pronóstico del trimestre siguiente. Además, el botón de Limpiar (3) regresa todos los filtros a su estado inicial con un solo clic."));
c.push(...fig("layout_01_encabezado_filtros_pestanas", "Encabezado (1), barra de filtros (2), botón Limpiar (3) y pestañas del tablero (4)."));
c.push(P("Los filtros son listas desplegables y están conectados entre sí: al elegir una categoría, en Subcategoría y Producto solo aparecen las opciones de esa categoría. Esto evita combinaciones que no existen y facilita encontrar un producto. Por último, el contenido se divide en dos pestañas (4). \"Plan de acción\" es predictiva e indica qué hacer con cada producto-región; \"Diagnóstico\" es descriptiva y muestra la situación actual del inventario."));
c.push(...fig("layout_02_filtro_desplegado", "Filtro de Región desplegado con las siete regiones disponibles.", 5.6));

c.push(T("Pestaña \"Plan de acción\""));
c.push(P("La primera sección, \"Acciones recomendadas\", presenta cuatro tarjetas (1), una por cada acción: Reducir compras, Transferir, Reabastecer y Mantener. Cada tarjeta muestra:"));
c.push(B("los niveles de sobrestock que activan la acción;"));
c.push(B("el número de producto-región que la requieren;"));
c.push(B("el valor de su inventario;"));
c.push(B("qué se debe hacer;"));
c.push(B("las regiones donde más se presenta."));
c.push(P("Debajo se encuentra la lista de prioridades, que se controla con un selector de botones (2). La opción \"Prioridades\" muestra juntos los casos de reducir compras y transferir; las demás opciones filtran la lista por una sola acción. El interruptor \"Ver todas\" (3) cambia la tabla (4) de los 12 casos más importantes a la lista completa, que se recorre con una barra de desplazamiento. La tabla indica para cada caso el producto, la región, el nivel de sobrestock pronosticado, la acción recomendada, el valor del inventario y la cobertura en meses. Se ordena por valor del inventario, para atender primero los casos con más dinero detenido."));
c.push(...fig("layout_03_plan_acciones_recomendadas", "Sección de Acciones recomendadas: tarjetas por acción (1), selector de la lista (2), interruptor Ver todas (3) y lista de prioridades (4).", 6.0));
c.push(P("La sección \"Distribución regional\" tiene dos partes. Las barras horizontales (1) muestran el inventario por liberar en cada región, ordenado de mayor a menor. La tabla de transferencias recomendadas (2) indica:"));
c.push(B("el producto a mover;"));
c.push(B("la región de origen y la región de destino;"));
c.push(B("el valor del inventario;"));
c.push(B("cómo cambiaría la cobertura al mover el producto (por ejemplo, de 10.7 a 3.5 meses)."));
c.push(...fig("layout_04_plan_distribucion_regional", "Sección de Distribución regional: inventario por liberar por región (1) y transferencias recomendadas (2)."));
c.push(P("La sección \"Consulta de pronósticos\" permite revisar casos específicos y tiene dos partes:"));
c.push(B("**Consulta por producto:** con tres listas desplegables (1) se elige un producto, una región y un mes base. La tarjeta de resultado (2) muestra el nivel de sobrestock pronosticado, la acción recomendada y las razones de esa recomendación: cobertura, demanda esperada y nivel observado. La gráfica de barras de probabilidad (3) muestra qué tan seguro está el modelo de cada nivel y resalta el más probable."));
c.push(B("**Consulta por región:** se elige una región y un mes base (1). La gráfica de barras (2) muestra cuántos productos quedan en cada nivel de sobrestock, y la tabla (3) lista todos los productos de esa región con su nivel y su acción recomendada."));
c.push(...fig("layout_05_plan_consulta_producto", "Consulta por producto: selectores (1), resultado del pronóstico (2) y probabilidad por nivel (3)."));
c.push(...fig("layout_06_plan_consulta_region", "Consulta por región: selectores (1), productos por nivel de sobrestock (2) y productos de la región (3)."));

c.push(T("Pestaña \"Diagnóstico\""));
c.push(P("La pestaña inicia con cinco indicadores clave (1): ventas, unidades vendidas, cumplimiento de venta, valor del inventario al cierre y porcentaje del inventario en niveles Alto y Crítico. Cada indicador se compara contra el año anterior con una flecha y un color: verde cuando el indicador mejora y rojo cuando empeora. Por ejemplo, un aumento en el inventario se marca en rojo, aunque la flecha apunte hacia arriba."));
c.push(P("Debajo se encuentra la sección \"Producto-región con mayor sobrestock\". Igual que en el Plan de acción, el interruptor \"Ver todas\" (2) permite pasar de los 12 primeros casos a la lista completa de 910. La tabla (3) se ordena por cobertura e incluye:"));
c.push(B("el nivel de sobrestock observado;"));
c.push(B("la variación contra el mes anterior, en rojo si la cobertura aumentó y en verde si disminuyó;"));
c.push(B("el valor del inventario;"));
c.push(B("el cumplimiento de venta."));
c.push(...fig("layout_07_diag_indicadores_lista", "Indicadores clave (1), interruptor Ver todas (2) y lista de producto-región con mayor sobrestock (3).", 6.0));
c.push(P("La sección \"Inventario por nivel de sobrestock\" presenta cuatro tarjetas, una por nivel: Bajo (1), Medio (2), Alto (3) y Crítico (4). Cada tarjeta indica el rango de meses que define el nivel, el número de producto-región, el valor del inventario, su porcentaje del total, la cobertura mediana y el cumplimiento de venta. Esto permite comparar los cuatro niveles de un vistazo."));
c.push(...fig("layout_08_diag_niveles", "Tarjetas de inventario por nivel de sobrestock: Bajo (1), Medio (2), Alto (3) y Crítico (4)."));
c.push(P("La sección \"Evolución mensual\" contiene dos gráficas de línea:"));
c.push(B("**Ventas por mes (1):** el monto de venta mensual, en millones."));
c.push(B("**Inventario en niveles Alto y Crítico por mes (2):** su porcentaje del valor total del inventario."));
c.push(P("Las dos gráficas son interactivas, ya que se realizaron con Plotly:"));
c.push(B("**Cuadro de información (3):** al pasar el cursor sobre un punto, aparece el mes y su valor exacto (por ejemplo, diciembre de 2024 con $16.0 M en ventas)."));
c.push(B("**Barra de herramientas:** aparece en la esquina superior derecha y permite hacer zoom, mover la gráfica, regresar a la vista original y descargar la gráfica como imagen."));
c.push(...fig("layout_09_diag_evolucion_mensual", "Evolución mensual: ventas por mes (1), inventario en niveles Alto y Crítico por mes (2) y cuadro de información al pasar el cursor (3)."));
c.push(P("La sección \"Desempeño por región\" muestra, en barras horizontales (1), el valor del inventario en niveles Alto y Crítico de cada región. Junto a ellas, la tabla de resumen (2) indica las ventas, el cumplimiento, el inventario, la cobertura y el nivel de sobrestock predominante de cada región."));
c.push(...fig("layout_10_diag_region", "Desempeño por región: inventario en niveles Alto y Crítico por región (1) y resumen por región (2)."));
c.push(P("De la misma forma, la sección \"Desempeño por producto\" presenta las ventas por subcategoría en barras horizontales (1) y una tabla de detalle (2). La tabla agrupa las subcategorías por categoría e indica cuántos producto-región de cada una se encuentran en niveles Alto o Crítico."));
c.push(...fig("layout_11_diag_producto", "Desempeño por producto: ventas por subcategoría (1) y detalle por subcategoría (2)."));

c.push(T("Pie de página"));
c.push(P("Al final del tablero se incluye una nota que explica:"));
c.push(B("los cortes de cada nivel de sobrestock (Bajo hasta 5.4 meses, Medio de 5.4 a 8.8, Alto de 8.8 a 12.6 y Crítico más de 12.6);"));
c.push(B("las reglas que definen cada acción recomendada;"));
c.push(B("la forma en que se calculan las cifras;"));
c.push(B("la fuente de los datos."));
c.push(P("Esta nota permite que cualquier persona de DanuStore entienda cómo leer el tablero sin necesidad de conocer el modelo que hay detrás."));
c.push(...fig("layout_12_pie_de_pagina", "Pie de página con los cortes de cada nivel, las reglas de las acciones y la forma de cálculo."));

const doc = new Document({
  creator: "Equipo 6 – Nexxus Consulting",
  title: "Explicación del layout del tablero",
  styles: { default: { document: { run: { font: FONT, size: 24 } } } },
  numbering: { config: [{ reference: "vinetas", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } }, children: c }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("OK", n, "figuras"); });
