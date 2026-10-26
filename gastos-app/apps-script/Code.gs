/**
 * Control de Gastos — backend en Google Apps Script.
 *
 * - Crea (una sola vez) el archivo "Control de Gastos" en tu Google Drive.
 * - Agrega una pestaña por mes ("Octubre 2026", "Noviembre 2026", ...).
 * - Mantiene una pestaña "Resumen" con el total de cada mes por categoría.
 * - Sirve la web app (Index.html) y un endpoint JSON para el Atajo de iPhone.
 *
 * Todas las llamadas exigen el TOKEN que genera setup(); sin él no se lee ni se escribe nada.
 */

const CONFIG = {
  SPREADSHEET_NAME: 'Control de Gastos',
  CURRENCY: 'MXN',
  CURRENCY_FORMAT: '"$"#,##0.00',
  LOCALE: 'es_MX',
  SUMMARY_SHEET: 'Resumen',
  CONFIG_SHEET: 'Config',
  ACCENT: '#4f46e5',
  ACCENT_SOFT: '#eef2ff',
};

const MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio',
  'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];

const HEADERS = ['Fecha', 'Descripción', 'Categoría', 'Monto', 'Método', 'Notas', 'ID'];
const ID_COL = 7;

// Emoji | Categoría | Presupuesto mensual (editable después en la pestaña Config).
const DEFAULT_CATEGORIES = [
  ['🍔', 'Comida', 4000],
  ['🛒', 'Súper', 3000],
  ['🚗', 'Transporte', 2000],
  ['🏠', 'Vivienda', 8000],
  ['💡', 'Servicios', 1500],
  ['📱', 'Suscripciones', 500],
  ['💊', 'Salud', 1000],
  ['🎉', 'Ocio', 1500],
  ['🛍️', 'Compras', 2000],
  ['📦', 'Otros', 1000],
];
const DEFAULT_METHODS = ['Tarjeta', 'Efectivo', 'Transferencia'];

/* ------------------------------------------------------------------ */
/* Funciones que ejecutas tú desde el editor                           */
/* ------------------------------------------------------------------ */

/** Ejecuta esto la primera vez: crea el archivo, la pestaña del mes y tu token. */
function setup() {
  const props = PropertiesService.getScriptProperties();
  if (!props.getProperty('TOKEN')) {
    props.setProperty('TOKEN', Utilities.getUuid().replace(/-/g, ''));
  }
  const ss = getSpreadsheet_();
  const now = new Date();
  getMonthSheet_(ss, now.getFullYear(), now.getMonth(), true);
  Logger.log('✅ Listo. Archivo: %s', ss.getUrl());
  showLinks();
}

/** Después de implementar (Deploy) la web app, ejecuta esto para ver tus enlaces. */
function showLinks() {
  const token = PropertiesService.getScriptProperties().getProperty('TOKEN');
  const url = ScriptApp.getService().getUrl();
  if (!url) {
    Logger.log('⚠️ Aún no hay implementación. Ve a Implementar → Nueva implementación → App web y vuelve a ejecutar showLinks().');
    Logger.log('Token: %s', token);
    return;
  }
  Logger.log('📱 App para el iPhone (ábrela en Safari y "Agregar a inicio"):\n%s?k=%s', url, token);
  Logger.log('⚡ URL para el Atajo (POST JSON): %s', url);
  Logger.log('🔑 Token para el Atajo: %s', token);
}

/** Reconstruye Resumen y el panel de categorías de cada mes (úsalo si cambiaste categorías en Config). */
function rebuildSummary() {
  const ss = getSpreadsheet_();
  const cats = getCategories_(ss);
  listMonthSheets_(ss).forEach(function (ms) { writePanel_(ms.sheet, cats); });
  rebuildSummary_(ss);
}

/** Genera un token nuevo (los enlaces anteriores dejan de funcionar). */
function rotateToken() {
  PropertiesService.getScriptProperties().setProperty('TOKEN', Utilities.getUuid().replace(/-/g, ''));
  showLinks();
}

/* ------------------------------------------------------------------ */
/* Web app y endpoint del Atajo                                        */
/* ------------------------------------------------------------------ */

function doGet(e) {
  const p = (e && e.parameter) || {};
  if (p.action === 'add') return doPost(e);

  if (!isAuthorized_(p.k)) {
    return HtmlService.createHtmlOutput(
      '<div style="font-family:-apple-system,system-ui;padding:40px;text-align:center">' +
      '<div style="font-size:48px">🔒</div><h2>Acceso no autorizado</h2>' +
      '<p style="color:#6b7280">Abre el enlace completo que muestra <b>showLinks()</b>.</p></div>')
      .addMetaTag('viewport', 'width=device-width, initial-scale=1');
  }

  const tpl = HtmlService.createTemplateFromFile('Index');
  tpl.token = p.k;
  return tpl.evaluate()
    .setTitle('Mis Gastos')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover')
    .addMetaTag('apple-mobile-web-app-capable', 'yes')
    .addMetaTag('apple-mobile-web-app-title', 'Gastos')
    .setFaviconUrl('https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f4b8.png');
}

/**
 * Endpoint del Atajo. Cuerpo JSON:
 * { "token": "...", "monto": 120.5, "categoria": "Comida", "descripcion": "Tacos",
 *   "metodo": "Tarjeta", "notas": "", "fecha": "2026-10-26" }
 * También acepta los nombres en inglés (amount, category, description, method, notes, date).
 */
function doPost(e) {
  try {
    let body = {};
    if (e && e.postData && e.postData.contents) {
      try { body = JSON.parse(e.postData.contents); } catch (err) { body = {}; }
    }
    const p = Object.assign({}, (e && e.parameter) || {}, body);
    if (!isAuthorized_(p.token)) throw new Error('Token inválido');

    const saved = addExpense_({
      amount: pick_(p.monto, p.amount),
      category: pick_(p.categoria, p.category),
      description: pick_(p.descripcion, p.description, p.comercio, p.merchant),
      method: pick_(p.metodo, p.method),
      notes: pick_(p.notas, p.notes),
      date: pick_(p.fecha, p.date),
    });
    const month = monthData_(getSpreadsheet_(), saved.y, saved.m);
    return json_({
      ok: true,
      mensaje: '✅ ' + money_(saved.amount) + ' en ' + saved.category +
        '\nTotal de ' + month.label + ': ' + money_(month.total),
      total_mes: month.total,
      presupuesto_mes: month.budget,
    });
  } catch (err) {
    return json_({ ok: false, mensaje: '⚠️ ' + err.message });
  }
}

/* ------------------------------------------------------------------ */
/* API para Index.html (google.script.run)                             */
/* ------------------------------------------------------------------ */

function api_bootstrap(k) {
  auth_(k);
  const ss = getSpreadsheet_();
  const now = new Date();
  return {
    categories: getCategories_(ss),
    methods: getMethods_(ss),
    currency: CONFIG.CURRENCY,
    sheetUrl: ss.getUrl(),
    month: monthData_(ss, now.getFullYear(), now.getMonth()),
    summary: summaryData_(ss),
  };
}

function api_add(k, expense) {
  auth_(k);
  const saved = addExpense_(expense || {});
  const ss = getSpreadsheet_();
  return { month: monthData_(ss, saved.y, saved.m), summary: summaryData_(ss) };
}

function api_month(k, ym) {
  auth_(k);
  const p = parseYm_(ym);
  return monthData_(getSpreadsheet_(), p.y, p.m);
}

function api_delete(k, ym, id) {
  auth_(k);
  const p = parseYm_(ym);
  const ss = getSpreadsheet_();
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = getMonthSheet_(ss, p.y, p.m, false);
    if (sh) {
      const last = lastRowInCol_(sh, ID_COL);
      if (last > 1) {
        const ids = sh.getRange(2, ID_COL, last - 1, 1).getValues();
        const idx = ids.findIndex(function (r) { return String(r[0]) === String(id); });
        // Solo se borran las celdas A:G para no mover el panel lateral de categorías.
        if (idx >= 0) sh.getRange(idx + 2, 1, 1, HEADERS.length).deleteCells(SpreadsheetApp.Dimension.ROWS);
      }
    }
  } finally {
    lock.releaseLock();
  }
  return { month: monthData_(ss, p.y, p.m), summary: summaryData_(ss) };
}

/* ------------------------------------------------------------------ */
/* Lógica de datos                                                     */
/* ------------------------------------------------------------------ */

function addExpense_(input) {
  const amount = parseAmount_(input.amount);
  if (!(amount > 0) || amount > 1e9) throw new Error('Monto inválido');

  const ss = getSpreadsheet_();
  const date = input.date ? parseDate_(input.date) : new Date();
  if (!date) throw new Error('Fecha inválida (usa AAAA-MM-DD)');

  const cats = getCategories_(ss);
  const rawCat = String(input.category || '').trim();
  const cat = cats.find(function (c) { return c.name.toLowerCase() === rawCat.toLowerCase(); });
  const category = cat ? cat.name : (rawCat ? safeText_(rawCat, 40) : 'Otros');

  const methods = getMethods_(ss);
  const rawMethod = String(input.method || '').trim();
  const method = methods.find(function (m) { return m.toLowerCase() === rawMethod.toLowerCase(); }) ||
    (rawMethod ? safeText_(rawMethod, 30) : methods[0] || '');

  const id = Utilities.getUuid().slice(0, 8);
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = getMonthSheet_(ss, date.getFullYear(), date.getMonth(), true);
    const row = lastRowInCol_(sh, ID_COL) + 1;
    if (row > sh.getMaxRows()) sh.insertRowsAfter(sh.getMaxRows(), 200);
    sh.getRange(row, 1, 1, HEADERS.length).setValues([[
      date,
      safeText_(input.description, 120),
      category,
      amount,
      method,
      safeText_(input.notes, 200),
      id,
    ]]);
    SpreadsheetApp.flush();
  } finally {
    lock.releaseLock();
  }
  return { y: date.getFullYear(), m: date.getMonth(), id: id, amount: amount, category: category };
}

function monthData_(ss, y, m) {
  const cats = getCategories_(ss);
  const sh = getMonthSheet_(ss, y, m, false);
  const items = sh ? readMonth_(sh) : [];
  items.sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });

  const totals = {};
  let total = 0;
  items.forEach(function (it) {
    totals[it.category] = (totals[it.category] || 0) + it.amount;
    total += it.amount;
  });

  const byCategory = cats.map(function (c) {
    return { name: c.name, emoji: c.emoji, budget: c.budget, total: round2_(totals[c.name] || 0) };
  });
  Object.keys(totals).forEach(function (name) {
    if (!cats.some(function (c) { return c.name === name; })) {
      byCategory.push({ name: name, emoji: '🏷️', budget: 0, total: round2_(totals[name]) });
    }
  });

  return {
    ym: y + '-' + ('0' + (m + 1)).slice(-2),
    label: monthName_(y, m),
    total: round2_(total),
    budget: round2_(cats.reduce(function (s, c) { return s + c.budget; }, 0)),
    byCategory: byCategory,
    items: items,
  };
}

function summaryData_(ss) {
  return listMonthSheets_(ss).map(function (ms) {
    const total = readMonth_(ms.sheet).reduce(function (s, it) { return s + it.amount; }, 0);
    return { ym: ms.y + '-' + ('0' + (ms.m + 1)).slice(-2), label: ms.name, total: round2_(total) };
  });
}

function readMonth_(sh) {
  const last = lastRowInCol_(sh, ID_COL);
  if (last < 2) return [];
  const tz = Session.getScriptTimeZone();
  return sh.getRange(2, 1, last - 1, HEADERS.length).getValues()
    .filter(function (r) { return r[ID_COL - 1] !== '' && r[3] !== ''; })
    .map(function (r) {
      return {
        date: r[0] instanceof Date ? Utilities.formatDate(r[0], tz, 'yyyy-MM-dd') : String(r[0]),
        description: String(r[1]),
        category: String(r[2]),
        amount: Number(r[3]) || 0,
        method: String(r[4]),
        notes: String(r[5]),
        id: String(r[6]),
      };
    });
}

/* ------------------------------------------------------------------ */
/* Archivo de Sheets y pestañas                                        */
/* ------------------------------------------------------------------ */

function getSpreadsheet_() {
  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('SPREADSHEET_ID');
  if (id) {
    try { return SpreadsheetApp.openById(id); } catch (err) { /* borrado: se crea otro */ }
  }
  const ss = SpreadsheetApp.create(CONFIG.SPREADSHEET_NAME);
  ss.setSpreadsheetLocale(CONFIG.LOCALE);
  ss.setSpreadsheetTimeZone(Session.getScriptTimeZone());
  ss.getSheets()[0].setName(CONFIG.SUMMARY_SHEET);
  buildConfigSheet_(ss);
  props.setProperty('SPREADSHEET_ID', ss.getId());
  rebuildSummary_(ss);
  return ss;
}

function buildConfigSheet_(ss) {
  const sh = ss.insertSheet(CONFIG.CONFIG_SHEET);
  sh.getRange(1, 1, 1, 3).setValues([['Emoji', 'Categoría', 'Presupuesto mensual']]);
  sh.getRange(2, 1, DEFAULT_CATEGORIES.length, 3).setValues(DEFAULT_CATEGORIES);
  sh.getRange(1, 5).setValue('Métodos de pago');
  sh.getRange(2, 5, DEFAULT_METHODS.length, 1).setValues(DEFAULT_METHODS.map(function (m) { return [m]; }));
  styleHeader_(sh.getRange(1, 1, 1, 3));
  styleHeader_(sh.getRange(1, 5));
  sh.getRange('C2:C').setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange('A:A').setHorizontalAlignment('center');
  sh.setColumnWidth(1, 60).setColumnWidth(2, 160).setColumnWidth(3, 170).setColumnWidth(5, 160);
  sh.setFrozenRows(1);
  sh.setTabColor('#9ca3af');
  sh.getRange('G1').setValue('💡 Agrega o cambia categorías y presupuestos aquí. Luego ejecuta rebuildSummary() en Apps Script.')
    .setFontColor('#6b7280').setFontStyle('italic');
  return sh;
}

function getCategories_(ss) {
  const sh = ss.getSheetByName(CONFIG.CONFIG_SHEET) || buildConfigSheet_(ss);
  const last = sh.getLastRow();
  if (last < 2) return [];
  return sh.getRange(2, 1, last - 1, 3).getValues()
    .filter(function (r) { return String(r[1]).trim() !== ''; })
    .map(function (r) {
      return { emoji: String(r[0] || '🏷️'), name: String(r[1]).trim(), budget: Number(r[2]) || 0 };
    });
}

function getMethods_(ss) {
  const sh = ss.getSheetByName(CONFIG.CONFIG_SHEET) || buildConfigSheet_(ss);
  const last = lastRowInCol_(sh, 5);
  if (last < 2) return DEFAULT_METHODS.slice();
  return sh.getRange(2, 5, last - 1, 1).getValues()
    .map(function (r) { return String(r[0]).trim(); })
    .filter(String);
}

function getMonthSheet_(ss, y, m, create) {
  const name = monthName_(y, m);
  let sh = ss.getSheetByName(name);
  if (sh || !create) return sh;
  sh = ss.insertSheet(name, monthInsertIndex_(ss, y * 12 + m));
  formatMonthSheet_(ss, sh, getCategories_(ss));
  rebuildSummary_(ss);
  return sh;
}

/** Orden de pestañas: Resumen, meses del más reciente al más antiguo, Config. */
function monthInsertIndex_(ss, key) {
  const sheets = ss.getSheets();
  for (let i = 0; i < sheets.length; i++) {
    const n = sheets[i].getName();
    if (n === CONFIG.CONFIG_SHEET) return i;
    const pm = parseMonthName_(n);
    if (pm && pm.y * 12 + pm.m < key) return i;
  }
  return sheets.length;
}

function formatMonthSheet_(ss, sh, cats) {
  sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]);
  const banding = sh.getRange(1, 1, sh.getMaxRows(), 6).applyRowBanding();
  banding.setHeaderRowColor(CONFIG.ACCENT).setFirstRowColor('#ffffff').setSecondRowColor('#f8f9ff');
  sh.getRange(1, 1, 1, 6).setFontColor('#ffffff').setFontWeight('bold');
  sh.setFrozenRows(1);
  sh.setRowHeight(1, 32);
  sh.getRange('A2:A').setNumberFormat('dd/mm/yyyy');
  sh.getRange('D2:D').setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.setColumnWidth(1, 95).setColumnWidth(2, 220).setColumnWidth(3, 140)
    .setColumnWidth(4, 110).setColumnWidth(5, 115).setColumnWidth(6, 180).setColumnWidth(8, 24);
  sh.hideColumns(ID_COL);
  sh.setTabColor(CONFIG.ACCENT);

  const catRange = ss.getSheetByName(CONFIG.CONFIG_SHEET).getRange('B2:B');
  sh.getRange('C2:C').setDataValidation(
    SpreadsheetApp.newDataValidation().requireValueInRange(catRange, true).setAllowInvalid(true).build());
  writePanel_(sh, cats);
}

/** Panel lateral (I:L) del mes; se puede reescribir cuando cambian las categorías. */
function writePanel_(sh, cats) {
  sh.getRange(1, 9, sh.getMaxRows(), 4).clear();

  // Panel lateral (I:L): gastado vs. presupuesto por categoría.
  const rows = cats.map(function (c, i) {
    const r = i + 2;
    return [c.emoji + ' ' + c.name,
      '=SUMIF($C:$C,"' + c.name.replace(/"/g, '""') + '",$D:$D)',
      '=IFERROR(VLOOKUP("' + c.name.replace(/"/g, '""') + '",Config!$B:$C,2,FALSE),0)',
      '=IF(K' + r + '>0,J' + r + '/K' + r + ',"")'];
  });
  const t = rows.length + 2;
  rows.push(['Total', '=SUM($D$2:$D)', '=SUM(K2:K' + (t - 1) + ')', '=IF(K' + t + '>0,J' + t + '/K' + t + ',"")']);
  sh.getRange(1, 9, 1, 4).setValues([['Categoría', 'Gastado', 'Presupuesto', '% usado']]);
  sh.getRange(2, 9, rows.length, 4).setValues(rows);
  styleHeader_(sh.getRange(1, 9, 1, 4));
  sh.getRange(2, 10, rows.length, 2).setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange(2, 12, rows.length, 1).setNumberFormat('0%');
  sh.getRange(t, 9, 1, 4).setFontWeight('bold').setBackground(CONFIG.ACCENT_SOFT)
    .setBorder(true, null, null, null, null, null, CONFIG.ACCENT, SpreadsheetApp.BorderStyle.SOLID);
  sh.setColumnWidth(9, 160).setColumnWidths(10, 3, 105);

  const pct = sh.getRange(2, 12, rows.length, 1);
  sh.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThan(1)
      .setBackground('#fee2e2').setFontColor('#b91c1c').setRanges([pct]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThanOrEqualTo(0.8)
      .setBackground('#fef3c7').setFontColor('#b45309').setRanges([pct]).build(),
  ]);
}

/** Reescribe la pestaña Resumen con una fila por mes y una columna por categoría. */
function rebuildSummary_(ss) {
  const sh = ss.getSheetByName(CONFIG.SUMMARY_SHEET) || ss.insertSheet(CONFIG.SUMMARY_SHEET, 0);
  sh.getCharts().forEach(function (c) { sh.removeChart(c); });
  sh.getBandings().forEach(function (b) { b.remove(); });
  sh.setConditionalFormatRules([]);
  sh.clear();

  const cats = getCategories_(ss);
  const months = listMonthSheets_(ss).reverse(); // cronológico
  const HEAD = 8;
  const first = HEAD + 1;
  const last = HEAD + Math.max(months.length, 1);
  const lastCol = 4 + cats.length;

  sh.getRange('A1').setValue('💸 Resumen de gastos').setFontSize(20).setFontWeight('bold').setFontColor('#111827');
  sh.getRange('A2').setValue('Se actualiza solo. Categorías y presupuestos: pestaña Config.').setFontColor('#6b7280');

  const kpis = [
    ['Total acumulado', '=SUM(B' + first + ':B' + last + ')', CONFIG.CURRENCY_FORMAT],
    ['Promedio mensual', '=IFERROR(AVERAGE(B' + first + ':B' + last + '),0)', CONFIG.CURRENCY_FORMAT],
    ['Mes más alto', '=IFERROR(INDEX(A' + first + ':A' + last + ',MATCH(MAX(B' + first + ':B' + last + '),B' + first + ':B' + last + ',0)),"-")', 'General'],
    ['Presupuesto mensual', '=SUM(Config!C2:C)', CONFIG.CURRENCY_FORMAT],
  ];
  kpis.forEach(function (kpi, i) {
    const col = 1 + i * 2;
    sh.getRange(4, col).setValue(kpi[0]).setFontColor('#6b7280').setFontSize(9);
    sh.getRange(5, col).setFormula(kpi[1]).setNumberFormat(kpi[2]).setFontSize(16).setFontWeight('bold').setFontColor(CONFIG.ACCENT);
    sh.getRange(4, col, 2, 2).setBackground(CONFIG.ACCENT_SOFT);
  });

  const header = ['Mes', 'Total', 'Presupuesto', 'Diferencia'].concat(cats.map(function (c) { return c.emoji + ' ' + c.name; }));
  sh.getRange(HEAD, 1, 1, header.length).setValues([header]);

  if (months.length) {
    const rows = months.map(function (ms, i) {
      const r = first + i;
      const q = "'" + ms.name.replace(/'/g, "''") + "'!";
      return ['=HYPERLINK("#gid=' + ms.sheet.getSheetId() + '","' + ms.name + '")',
        '=SUM(' + q + '$D$2:$D)',
        '=SUM(Config!$C$2:$C)',
        '=C' + r + '-B' + r]
        .concat(cats.map(function (c) {
          return '=SUMIF(' + q + '$C:$C,"' + c.name.replace(/"/g, '""') + '",' + q + '$D:$D)';
        }));
    });
    sh.getRange(first, 1, rows.length, header.length).setValues(rows);
  }

  const table = sh.getRange(HEAD, 1, last - HEAD + 1, header.length);
  table.applyRowBanding().setHeaderRowColor(CONFIG.ACCENT).setFirstRowColor('#ffffff').setSecondRowColor('#f8f9ff');
  sh.getRange(HEAD, 1, 1, header.length).setFontColor('#ffffff').setFontWeight('bold').setWrap(true);
  sh.getRange(first, 2, last - HEAD, lastCol - 1).setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange(first, 2, last - HEAD, 1).setFontWeight('bold');
  const diff = sh.getRange(first, 4, last - HEAD, 1);
  sh.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule().whenNumberLessThan(0).setFontColor('#dc2626').setRanges([diff]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThanOrEqualTo(0).setFontColor('#16a34a').setRanges([diff]).build(),
  ]);
  sh.setColumnWidth(1, 150).setColumnWidths(2, lastCol - 1, 115);
  sh.setRowHeight(HEAD, 36);
  sh.setFrozenColumns(1);
  sh.setTabColor('#111827');
  sh.setHiddenGridlines(true);

  if (months.length && cats.length) {
    const chart = sh.newChart()
      .setChartType(Charts.ChartType.COLUMN)
      .addRange(sh.getRange(HEAD, 1, last - HEAD + 1, 1))
      .addRange(sh.getRange(HEAD, 5, last - HEAD + 1, cats.length))
      .setNumHeaders(1)
      .setOption('isStacked', true)
      .setOption('title', 'Gastos por mes y categoría')
      .setOption('legend.position', 'right')
      .setOption('height', 340)
      .setOption('width', 760)
      .setPosition(last + 3, 1, 0, 0)
      .build();
    sh.insertChart(chart);
  }
}

/** Pestañas de meses, de la más reciente a la más antigua. */
function listMonthSheets_(ss) {
  return ss.getSheets()
    .map(function (s) {
      const p = parseMonthName_(s.getName());
      return p ? { sheet: s, name: s.getName(), y: p.y, m: p.m } : null;
    })
    .filter(Boolean)
    .sort(function (a, b) { return (b.y * 12 + b.m) - (a.y * 12 + a.m); });
}

/* ------------------------------------------------------------------ */
/* Utilidades                                                          */
/* ------------------------------------------------------------------ */

function isAuthorized_(k) {
  const t = PropertiesService.getScriptProperties().getProperty('TOKEN');
  return !!t && typeof k === 'string' && k === t;
}

function auth_(k) {
  if (!isAuthorized_(k)) throw new Error('No autorizado');
}

function styleHeader_(range) {
  range.setBackground(CONFIG.ACCENT).setFontColor('#ffffff').setFontWeight('bold').setVerticalAlignment('middle');
}

function monthName_(y, m) {
  return MESES[m] + ' ' + y;
}

function parseMonthName_(name) {
  const parts = String(name).split(' ');
  if (parts.length !== 2 || !/^\d{4}$/.test(parts[1])) return null;
  const m = MESES.indexOf(parts[0]);
  return m < 0 ? null : { y: Number(parts[1]), m: m };
}

function parseYm_(ym) {
  const match = /^(\d{4})-(\d{2})$/.exec(String(ym));
  if (!match || Number(match[2]) < 1 || Number(match[2]) > 12) throw new Error('Mes inválido');
  return { y: Number(match[1]), m: Number(match[2]) - 1 };
}

/** "2026-10-26" → Date a mediodía (evita saltos de día por zona horaria). */
function parseDate_(v) {
  const match = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(v || ''));
  if (!match) return null;
  const d = new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]), 12);
  // Rechaza fechas que no existen (31 de febrero, mes 13) en vez de recorrerlas.
  if (d.getMonth() !== Number(match[2]) - 1 || d.getDate() !== Number(match[3])) return null;
  return d;
}

/** Acepta 120, "120.50", "$1,234.56", "1.234,56", "MX$ 99,90". */
function parseAmount_(v) {
  if (typeof v === 'number') return round2_(v);
  if (/^\s*[-(−]/.test(String(v))) return NaN; // "-50" o "(50)" no son gastos válidos
  let s = String(v || '').replace(/[^\d.,]/g, '');
  const lastComma = s.lastIndexOf(','), lastDot = s.lastIndexOf('.');
  if (lastComma >= 0 && lastDot >= 0) {
    s = lastComma > lastDot ? s.replace(/\./g, '').replace(',', '.') : s.replace(/,/g, '');
  } else if (lastComma >= 0) {
    s = /,\d{1,2}$/.test(s) && s.indexOf(',') === lastComma ? s.replace(',', '.') : s.replace(/,/g, '');
  }
  return round2_(parseFloat(s));
}

/** Recorta y evita que un texto se interprete como fórmula (=, +, -, @). */
function safeText_(v, max) {
  let s = String(v == null ? '' : v).trim().slice(0, max);
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return s;
}

function pick_() {
  for (let i = 0; i < arguments.length; i++) {
    if (arguments[i] !== undefined && arguments[i] !== null && arguments[i] !== '') return arguments[i];
  }
  return '';
}

function lastRowInCol_(sh, col) {
  const n = sh.getLastRow();
  if (n < 1) return 0;
  const vals = sh.getRange(1, col, n, 1).getValues();
  for (let i = n - 1; i >= 0; i--) {
    if (vals[i][0] !== '' && vals[i][0] !== null) return i + 1;
  }
  return 0;
}

function round2_(n) {
  return Math.round(Number(n) * 100) / 100;
}

function money_(n) {
  return '$' + Number(n).toFixed(2).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
