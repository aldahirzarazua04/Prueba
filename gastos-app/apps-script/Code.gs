/**
 * Control de Gastos — backend en Google Apps Script.
 *
 * - Crea (una sola vez) el archivo "Control de Gastos" en tu Google Drive.
 * - Agrega una pestaña por mes ("Octubre 2026", "Noviembre 2026", ...).
 * - Mantiene una pestaña "Resumen" con gastos e inversiones de cada mes por categoría.
 * - Tarjetas de crédito con día de corte y de pago; cada compra calcula cuándo se paga.
 * - Compras a meses sin intereses: un pago por mes en las pestañas correspondientes.
 * - Gastos fijos (suscripciones, renta, gimnasio…): se registran solos cada mes en su día.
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
  SCHEMA: '3',
};

const MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio',
  'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];

const HEADERS = ['Fecha', 'Descripción', 'Categoría', 'Monto', 'Método', 'Tipo', 'MSI', 'Pagar el', 'Notas', 'ID', 'Plan'];
const COL = { DATE: 1, DESC: 2, CAT: 3, AMOUNT: 4, METHOD: 5, TYPE: 6, MSI: 7, DUE: 8, NOTES: 9, ID: 10, PLAN: 11 };
const VISIBLE_COLS = 9;   // A:I visibles; J (ID) y K (Plan) ocultas
const PANEL_COL = 13;     // Panel lateral en M:P

const TYPE_EXPENSE = 'Gasto';
const TYPE_INVEST = 'Inversión';
const MSI_OPTIONS = [3, 6, 9, 12, 18, 24];

// Config M:T: gastos fijos. "Último registrado" (AAAA-MM) evita duplicar o recrear cargos borrados.
const REC_COL = 13;
const REC_HEADERS = ['ID gasto fijo', 'Gasto fijo', 'Monto', 'Día del mes', 'Categoría', 'Método', 'Desde', 'Último registrado'];
const REC_NOTE = 'Gasto fijo';

// Emoji | Categoría | Presupuesto mensual | Tipo (editable después en la pestaña Config).
const DEFAULT_CATEGORIES = [
  ['🍔', 'Comida', 4000, TYPE_EXPENSE],
  ['🛒', 'Súper', 3000, TYPE_EXPENSE],
  ['🚗', 'Transporte', 2000, TYPE_EXPENSE],
  ['🏠', 'Vivienda', 8000, TYPE_EXPENSE],
  ['💡', 'Servicios', 1500, TYPE_EXPENSE],
  ['📱', 'Suscripciones', 500, TYPE_EXPENSE],
  ['💊', 'Salud', 1000, TYPE_EXPENSE],
  ['🎉', 'Ocio', 1500, TYPE_EXPENSE],
  ['🛍️', 'Compras', 2000, TYPE_EXPENSE],
  ['📦', 'Otros', 1000, TYPE_EXPENSE],
  ['📈', 'Inversión', 0, TYPE_INVEST],
  ['🐷', 'Ahorro', 0, TYPE_INVEST],
];
const DEFAULT_METHODS = ['Efectivo', 'Débito', 'Transferencia'];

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
  ensureMonthSheet_(ss, now.getFullYear(), now.getMonth(), getConfig_(ss));
  rebuildSummary_(ss);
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
  if (/\/dev$/.test(url)) {
    Logger.log('⚠️ Este enlace termina en /dev y no sirve en el iPhone. Copia la URL que termina en /exec ' +
      'desde Implementar → Gestionar implementaciones y agrégale ?k=%s', token);
  }
  Logger.log('📱 App para el iPhone (ábrela en Safari y "Agregar a inicio"):\n%s?k=%s', url, token);
  Logger.log('⚡ URL para el Atajo (POST JSON): %s', url);
  Logger.log('🔑 Token para el Atajo: %s', token);
}

/** Reconstruye Resumen y los paneles de cada mes (úsalo si cambiaste categorías o tarjetas en Config). */
function rebuildSummary() {
  const ss = getSpreadsheet_();
  refreshMonthSheets_(ss, getConfig_(ss));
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
    .setFaviconUrl('https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f4b8.png');
}

/**
 * Endpoint del Atajo. Cuerpo JSON:
 * { "token": "...", "monto": 1200, "categoria": "Ocio", "descripcion": "Boletos concierto",
 *   "metodo": "BBVA", "msi": 6, "notas": "", "fecha": "2026-11-06" }
 * También acepta los nombres en inglés (amount, category, description, method, months, notes, date).
 */
function doPost(e) {
  try {
    let body = {};
    if (e && e.postData && e.postData.contents) {
      try { body = JSON.parse(e.postData.contents); } catch (err) { body = {}; }
    }
    const p = Object.assign({}, (e && e.parameter) || {}, body);
    if (!isAuthorized_(p.token)) throw new Error('Token inválido');
    applyRecurring_(getSpreadsheet_());

    const saved = addExpense_({
      amount: pick_(p.monto, p.amount),
      category: pick_(p.categoria, p.category),
      description: pick_(p.descripcion, p.description, p.comercio, p.merchant),
      method: pick_(p.metodo, p.method, p.tarjeta, p.card),
      msi: pick_(p.msi, p.meses, p.months),
      notes: pick_(p.notas, p.notes),
      date: pick_(p.fecha, p.date),
    });
    const ss = getSpreadsheet_();
    const cfg = getConfig_(ss);
    const sh = getMonthSheet_(ss, saved.y, saved.m);
    const month = monthFrom_(cfg, sh ? readMonth_(sh, ymKey_(saved.y, saved.m)) : [], saved.y, saved.m);

    let msg = saved.n > 1
      ? '✅ ' + money_(saved.amount) + ' a ' + saved.n + ' MSI (' + money_(saved.monthly) + '/mes) en ' + saved.category
      : '✅ ' + money_(saved.amount) + ' en ' + saved.category;
    if (saved.type === TYPE_INVEST) msg += ' (inversión)';
    if (saved.due) msg += '\n💳 Se paga el ' + shortDate_(saved.due);
    msg += '\nGastado en ' + month.label + ': ' + money_(month.total);
    return json_({ ok: true, mensaje: msg, total_mes: month.total, invertido_mes: month.invested, pagar_el: saved.due });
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
  applyRecurring_(ss);
  const cfg = getConfig_(ss);
  const now = new Date();
  return Object.assign({
    categories: cfg.categories,
    methods: cfg.methods,
    cards: cfg.cards,
    currency: CONFIG.CURRENCY,
    sheetUrl: ss.getUrl(),
    msiOptions: MSI_OPTIONS,
  }, bundle_(ss, cfg, now.getFullYear(), now.getMonth()));
}

function api_add(k, expense) {
  auth_(k);
  const saved = addExpense_(expense || {});
  const ss = getSpreadsheet_();
  return bundle_(ss, getConfig_(ss), saved.y, saved.m);
}

function api_month(k, ym) {
  auth_(k);
  const p = parseYm_(ym);
  const ss = getSpreadsheet_();
  const sh = getMonthSheet_(ss, p.y, p.m);
  return monthFrom_(getConfig_(ss), sh ? readMonth_(sh, ym) : [], p.y, p.m);
}

/** Borra un gasto. Con all=true y si es parte de un plan a meses, borra todos sus pagos. */
function api_delete(k, ym, id, all) {
  auth_(k);
  const p = parseYm_(ym);
  const ss = getSpreadsheet_();
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = getMonthSheet_(ss, p.y, p.m);
    const row = sh ? findRow_(sh, id) : null;
    if (row && all && row.plan) {
      listMonthSheets_(ss).forEach(function (ms) {
        deleteRowsWhere_(ms.sheet, function (r) { return String(r[COL.PLAN - 1]) === row.plan; });
      });
    } else if (row) {
      deleteRowsWhere_(sh, function (r) { return String(r[COL.ID - 1]) === String(id); });
    }
  } finally {
    lock.releaseLock();
  }
  return bundle_(ss, getConfig_(ss), p.y, p.m);
}

/** Agrega o actualiza una tarjeta de crédito (por nombre). */
function api_saveCard(k, card) {
  auth_(k);
  card = card || {};
  const name = safeText_(card.name, 30);
  const cutDay = parseInt(card.cutDay, 10);
  const payDay = parseInt(card.payDay, 10);
  const limit = card.limit === '' || card.limit == null ? 0 : parseAmount_(card.limit);
  if (!name) throw new Error('Escribe el nombre de la tarjeta');
  if (!(cutDay >= 1 && cutDay <= 31)) throw new Error('El día de corte debe ser del 1 al 31');
  if (!(payDay >= 1 && payDay <= 31)) throw new Error('El día de pago debe ser del 1 al 31');
  if (!(limit >= 0)) throw new Error('Límite inválido');

  const ss = getSpreadsheet_();
  if (getConfig_(ss).methods.some(function (m) { return m.toLowerCase() === name.toLowerCase(); })) {
    throw new Error('Ya existe un método de pago llamado "' + name + '"');
  }
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = ss.getSheetByName(CONFIG.CONFIG_SHEET);
    const last = lastRowInCol_(sh, 8);
    const names = last > 1 ? sh.getRange(2, 8, last - 1, 1).getValues() : [];
    const idx = names.findIndex(function (r) { return String(r[0]).trim().toLowerCase() === name.toLowerCase(); });
    const row = idx >= 0 ? idx + 2 : Math.max(last, 1) + 1;
    // Al actualizar se conserva el nombre original para no separar la tarjeta de sus gastos.
    sh.getRange(row, 8, 1, 4).setValues([[idx >= 0 ? String(names[idx][0]).trim() : name, cutDay, payDay, limit]]);
    SpreadsheetApp.flush();
    refreshMonthSheets_(ss, getConfig_(ss));
  } finally {
    lock.releaseLock();
  }
  return api_bootstrap(k);
}

function api_removeCard(k, name) {
  auth_(k);
  const ss = getSpreadsheet_();
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = ss.getSheetByName(CONFIG.CONFIG_SHEET);
    const last = lastRowInCol_(sh, 8);
    const names = last > 1 ? sh.getRange(2, 8, last - 1, 1).getValues() : [];
    const idx = names.findIndex(function (r) { return String(r[0]).trim().toLowerCase() === String(name).trim().toLowerCase(); });
    if (idx >= 0) sh.getRange(idx + 2, 8, 1, 4).deleteCells(SpreadsheetApp.Dimension.ROWS);
    SpreadsheetApp.flush();
    refreshMonthSheets_(ss, getConfig_(ss));
  } finally {
    lock.releaseLock();
  }
  return api_bootstrap(k);
}

/** Agrega o edita (si trae id) un gasto fijo mensual. */
function api_saveRecurring(k, rec) {
  auth_(k);
  rec = rec || {};
  const name = safeText_(rec.name, 40);
  const amount = parseAmount_(rec.amount);
  const day = parseInt(rec.day, 10);
  if (!name) throw new Error('Escribe el nombre del gasto fijo');
  if (!(amount > 0) || amount > 1e9) throw new Error('Monto inválido');
  if (!(day >= 1 && day <= 31)) throw new Error('El día debe ser del 1 al 31');
  const category = safeText_(rec.category, 40) || 'Suscripciones';
  const method = safeText_(rec.method, 30);

  const ss = getSpreadsheet_();
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = ss.getSheetByName(CONFIG.CONFIG_SHEET);
    const existing = rec.id ? getConfig_(ss).recurring.find(function (x) { return x.id === String(rec.id); }) : null;
    if (existing) {
      sh.getRange(existing.row, REC_COL + 1, 1, 5).setValues([[name, amount, day, category, method]]);
    } else {
      const t = parseYmd_(today_());
      const since = rec.includeThisMonth ? ymdStr_(t.y, t.m, 1) : today_();
      const id = 'f' + Utilities.getUuid().replace(/-/g, '');
      const row = Math.max(lastRowInCol_(sh, REC_COL + 1), 1) + 1;
      sh.getRange(row, REC_COL, 1, REC_HEADERS.length).setValues([[id, name, amount, day, category, method, since, '']]);
    }
    SpreadsheetApp.flush();
  } finally {
    lock.releaseLock();
  }
  return api_bootstrap(k);
}

/** Quita un gasto fijo; los cargos ya registrados se conservan. */
function api_removeRecurring(k, id) {
  auth_(k);
  const ss = getSpreadsheet_();
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const rec = getConfig_(ss).recurring.find(function (x) { return x.id === String(id); });
    if (rec) {
      ss.getSheetByName(CONFIG.CONFIG_SHEET).getRange(rec.row, REC_COL, 1, REC_HEADERS.length)
        .deleteCells(SpreadsheetApp.Dimension.ROWS);
    }
  } finally {
    lock.releaseLock();
  }
  return api_bootstrap(k);
}

/** Todo lo que la app necesita para refrescar sus pantallas. */
function bundle_(ss, cfg, y, m) {
  const all = allItems_(ss);
  const today = today_();
  return {
    today: today,
    recurring: cfg.recurring.map(function (r) { return recurringInfo_(r, today); }),
    cards: cfg.cards,
    month: monthFrom_(cfg, all.items, y, m),
    summary: summaryFrom_(all.months, all.items),
    cardsInfo: cfg.cards.map(function (c) { return cardInfo_(c, all.items, today, cfg.recurring); }),
    msi: msiPlans_(all.items, today),
  };
}

/* ------------------------------------------------------------------ */
/* Lógica de datos                                                     */
/* ------------------------------------------------------------------ */

function addExpense_(input) {
  const amount = parseAmount_(input.amount);
  if (!(amount > 0) || amount > 1e9) throw new Error('Monto inválido');

  let dateStr = today_();
  if (input.date) {
    const d = parseDate_(input.date);
    if (!d) throw new Error('Fecha inválida (usa AAAA-MM-DD)');
    dateStr = ymdStr_(d.getFullYear(), d.getMonth(), d.getDate());
  }

  const ss = getSpreadsheet_();
  const cfg = getConfig_(ss);

  const rawCat = String(input.category || '').trim();
  const cat = cfg.categories.find(function (c) { return c.name.toLowerCase() === rawCat.toLowerCase(); });
  const category = cat ? cat.name : (rawCat ? safeText_(rawCat, 40) : 'Otros');
  const type = cat ? cat.type : TYPE_EXPENSE;

  const options = cfg.methods.concat(cfg.cards.map(function (c) { return c.name; }));
  const rawMethod = String(input.method || '').trim();
  const method = options.find(function (m) { return m.toLowerCase() === rawMethod.toLowerCase(); }) ||
    (rawMethod ? safeText_(rawMethod, 30) : options[0] || '');
  const card = cfg.cards.find(function (c) { return c.name === method; });

  let n = parseInt(input.msi, 10);
  if (!(n > 1)) n = 1;
  if (n > 48) throw new Error('Máximo 48 meses');

  // Pagos iguales; el último absorbe los centavos de redondeo.
  const monthly = Math.floor(Math.round(amount * 100) / n) / 100;
  const lastPay = round2_(amount - monthly * (n - 1));
  const baseId = 'g' + Utilities.getUuid().replace(/-/g, '').slice(0, 9); // con letra: Sheets no lo vuelve número
  const plan = n > 1 ? baseId : '';
  const description = safeText_(input.description, 120);
  const notes = safeText_(input.notes, 200);
  const start = parseYmd_(dateStr);

  const groups = {};
  for (let i = 0; i < n; i++) {
    const ds = ymdStr_(start.y, start.m + i, start.d);
    const p = parseYmd_(ds);
    const key = ymKey_(p.y, p.m);
    if (!groups[key]) groups[key] = { y: p.y, m: p.m, rows: [] };
    groups[key].rows.push([
      dateFromStr_(ds),
      description,
      category,
      i === n - 1 ? lastPay : monthly,
      method,
      type,
      n > 1 ? (i + 1) + '/' + n : '',
      card ? dateFromStr_(dueForDate_(card, ds)) : '',
      notes,
      n > 1 ? baseId + '-' + (i + 1) : baseId,
      plan,
    ]);
  }

  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    writeGroups_(ss, cfg, groups);
  } finally {
    lock.releaseLock();
  }
  return {
    y: start.y, m: start.m, amount: amount, category: category, type: type, n: n,
    monthly: monthly, method: method, due: card ? dueForDate_(card, dateStr) : '',
  };
}

/** Escribe filas agrupadas por mes ({'2026-11': {y, m, rows}}); el llamador debe tener el lock. */
function writeGroups_(ss, cfg, groups) {
  let created = false;
  Object.keys(groups).sort().forEach(function (key) {
    const g = groups[key];
    const res = ensureMonthSheet_(ss, g.y, g.m, cfg);
    created = created || res.created;
    const sh = res.sheet;
    const row = lastRowInCol_(sh, COL.ID) + 1;
    const needed = row + g.rows.length - 1;
    if (needed > sh.getMaxRows()) sh.insertRowsAfter(sh.getMaxRows(), Math.max(200, needed - sh.getMaxRows()));
    sh.getRange(row, 1, g.rows.length, HEADERS.length).setValues(g.rows);
  });
  if (created) rebuildSummary_(ss, cfg);
  SpreadsheetApp.flush();
}

/**
 * Registra los cargos de gastos fijos que ya tocaban (desde su "Desde" o el último registrado hasta hoy).
 * Avanza "Último registrado", así un cargo borrado a mano no se vuelve a crear.
 */
function applyRecurring_(ss) {
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const cfg = getConfig_(ss);
    if (!cfg.recurring.length) return;
    const today = today_();
    const t = parseYmd_(today);
    const current = t.y * 12 + t.m;
    const groups = {};
    const sh = ss.getSheetByName(CONFIG.CONFIG_SHEET);
    cfg.recurring.forEach(function (r) {
      // Filas escritas a mano en Config: se les asigna ID y empiezan a contar desde hoy.
      if (!r.id) {
        r.id = 'f' + Utilities.getUuid().replace(/-/g, '');
        sh.getRange(r.row, REC_COL).setValue(r.id);
      }
      if (!r.since) {
        r.since = today;
        sh.getRange(r.row, REC_COL + 6).setValue(today);
      }
      const since = parseYmd_(r.since);
      let k = since.y * 12 + since.m;
      if (r.last) {
        const l = parseYm_(r.last);
        k = Math.max(k, l.y * 12 + l.m + 1);
      }
      k = Math.max(k, current - 23); // como máximo dos años hacia atrás
      let done = r.last;
      for (; k <= current; k++) {
        const y = Math.floor(k / 12), m = k % 12;
        const ds = ymdStr_(y, m, r.day);
        if (ds > today) break;
        if (ds < r.since) continue;
        const cat = cfg.categories.find(function (c) { return c.name === r.category; });
        const card = cfg.cards.find(function (c) { return c.name === r.method; });
        const key = ymKey_(y, m);
        if (!groups[key]) groups[key] = { y: y, m: m, rows: [] };
        groups[key].rows.push([dateFromStr_(ds), r.name, r.category, r.amount, r.method,
          cat ? cat.type : TYPE_EXPENSE, '', card ? dateFromStr_(dueForDate_(card, ds)) : '',
          REC_NOTE, 'r' + r.id + '-' + key.replace('-', ''), '']);
        done = key;
      }
      if (done !== r.last) sh.getRange(r.row, REC_COL + 7).setValue(done);
    });
    if (Object.keys(groups).length) writeGroups_(ss, cfg, groups);
  } finally {
    lock.releaseLock();
  }
}

/** Próximo cargo de un gasto fijo y si ya se registró este mes. */
function recurringInfo_(r, today) {
  const t = parseYmd_(today);
  const thisMonth = ymKey_(t.y, t.m);
  const ds = ymdStr_(t.y, t.m, r.day);
  const done = r.last === thisMonth;
  return {
    id: r.id, name: r.name, amount: r.amount, day: r.day, category: r.category, method: r.method,
    doneThisMonth: done,
    next: done || ds < today || ds < (r.since || today) ? ymdStr_(t.y, t.m + 1, r.day) : ds,
  };
}

function monthFrom_(cfg, items, y, m) {
  const ym = ymKey_(y, m);
  const its = items.filter(function (it) { return it.ym === ym; });
  its.sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });

  const byCat = {}, byMethod = {};
  let total = 0, invested = 0;
  its.forEach(function (it) {
    byCat[it.category] = (byCat[it.category] || 0) + it.amount;
    if (it.method) byMethod[it.method] = (byMethod[it.method] || 0) + it.amount;
    if (it.type === TYPE_INVEST) invested += it.amount; else total += it.amount;
  });

  const byCategory = cfg.categories.map(function (c) {
    return { name: c.name, emoji: c.emoji, budget: c.budget, type: c.type, total: round2_(byCat[c.name] || 0) };
  });
  Object.keys(byCat).forEach(function (name) {
    if (!cfg.categories.some(function (c) { return c.name === name; })) {
      byCategory.push({ name: name, emoji: '🏷️', budget: 0, type: TYPE_EXPENSE, total: round2_(byCat[name]) });
    }
  });

  return {
    ym: ym,
    label: monthName_(y, m),
    total: round2_(total),
    invested: round2_(invested),
    budget: round2_(cfg.categories.reduce(function (s, c) { return s + (c.type === TYPE_EXPENSE ? c.budget : 0); }, 0)),
    byCategory: byCategory,
    byMethod: Object.keys(byMethod).map(function (k) { return { name: k, total: round2_(byMethod[k]) }; })
      .sort(function (a, b) { return b.total - a.total; }),
    items: its,
  };
}

function summaryFrom_(months, items) {
  const acc = {};
  items.forEach(function (it) {
    const a = acc[it.ym] || (acc[it.ym] = { total: 0, invested: 0 });
    if (it.type === TYPE_INVEST) a.invested += it.amount; else a.total += it.amount;
  });
  return months.map(function (ms) {
    const ym = ymKey_(ms.y, ms.m);
    const a = acc[ym] || { total: 0, invested: 0 };
    return { ym: ym, label: ms.name, total: round2_(a.total), invested: round2_(a.invested) };
  });
}

/**
 * Estado de una tarjeta como lista de cortes ("estados de cuenta") que aún no se pagan:
 * cada uno con su fecha de corte, fecha límite de pago, monto y movimientos (compras, MSI y gastos fijos).
 * Los gastos fijos de los próximos meses se incluyen como estimados (projected).
 */
function cardInfo_(card, items, today, recurring) {
  const t = parseYmd_(today);
  const nextCut = cutForDate_(card, today);
  const nc = parseYmd_(nextCut);
  const lastCut = ymdStr_(nc.y, nc.m - 1, card.cutDay);
  const stmts = {};
  const stmt = function (cut) {
    if (!stmts[cut]) {
      const c = parseYmd_(cut);
      stmts[cut] = { cut: cut, from: addDays_(ymdStr_(c.y, c.m - 1, card.cutDay), 1), due: dueForCut_(card, cut), amount: 0, items: [] };
    }
    return stmts[cut];
  };
  const add = function (entry) {
    const s = stmt(cutForDate_(card, entry.date));
    if (s.due < today) return false;
    s.amount += entry.amount;
    s.items.push(entry);
    return true;
  };

  let committed = 0;
  items.forEach(function (it) {
    if (it.method !== card.name) return;
    const ok = add({ date: it.date, description: it.description || it.category, category: it.category,
      amount: it.amount, msi: it.msi, fixed: it.id.charAt(0) === 'r', projected: false });
    if (ok) committed += it.amount;
  });
  (recurring || []).forEach(function (r) {
    if (r.method !== card.name) return;
    for (let i = 0; i < 6; i++) {
      const ds = ymdStr_(t.y, t.m + i, r.day);
      if (ds <= today || (r.last && ds.slice(0, 7) <= r.last) || (r.since && ds < r.since)) continue;
      add({ date: ds, description: r.name, category: r.category, amount: r.amount, msi: '', fixed: true, projected: true });
    }
  });
  stmt(nextCut);
  if (dueForCut_(card, lastCut) >= today) stmt(lastCut);

  const statements = Object.keys(stmts).sort()
    .map(function (k) {
      const s = stmts[k];
      s.amount = round2_(s.amount);
      s.open = s.cut >= today; // el periodo sigue abierto (aún no llega el corte)
      s.projected = s.items.some(function (it) { return it.projected; });
      s.items.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
      return s;
    })
    .filter(function (s) { return s.due >= today; })
    .slice(0, 8);

  return {
    name: card.name, cutDay: card.cutDay, payDay: card.payDay, limit: card.limit,
    lastCut: lastCut, nextCut: nextCut,
    committed: round2_(committed),
    available: card.limit ? round2_(card.limit - committed) : null,
    statements: statements,
  };
}

/** Planes a meses sin intereses que aún tienen pagos pendientes. */
function msiPlans_(items, today) {
  const plans = {};
  items.forEach(function (it) {
    if (!it.plan) return;
    (plans[it.plan] || (plans[it.plan] = [])).push(it);
  });
  return Object.keys(plans).map(function (id) {
    const its = plans[id].sort(function (a, b) { return a.date < b.date ? -1 : 1; });
    const pending = its.filter(function (it) { return it.date > today; });
    const total = its.reduce(function (s, it) { return s + it.amount; }, 0);
    const n = parseInt(String(its[0].msi).split('/')[1], 10) || its.length;
    const last = parseYmd_(its[its.length - 1].date);
    return {
      plan: id,
      description: its[0].description || its[0].category,
      category: its[0].category,
      method: its[0].method,
      monthly: its[0].amount,
      total: round2_(total),
      n: n,
      paid: its.length - pending.length,
      remaining: round2_(pending.reduce(function (s, it) { return s + it.amount; }, 0)),
      nextDate: pending.length ? pending[0].date : '',
      ends: monthName_(last.y, last.m),
      ym: its[0].ym,
      firstId: its[0].id,
    };
  }).filter(function (p) { return p.remaining > 0; })
    .sort(function (a, b) { return a.nextDate < b.nextDate ? -1 : 1; });
}

function allItems_(ss) {
  const months = listMonthSheets_(ss);
  let items = [];
  months.forEach(function (ms) { items = items.concat(readMonth_(ms.sheet, ymKey_(ms.y, ms.m))); });
  return { months: months, items: items };
}

function readMonth_(sh, ym) {
  const last = lastRowInCol_(sh, COL.ID);
  if (last < 2) return [];
  const tz = Session.getScriptTimeZone();
  const fmt = function (v) { return v instanceof Date ? Utilities.formatDate(v, tz, 'yyyy-MM-dd') : String(v); };
  return sh.getRange(2, 1, last - 1, HEADERS.length).getValues()
    .filter(function (r) { return r[COL.ID - 1] !== '' && r[COL.AMOUNT - 1] !== ''; })
    .map(function (r) {
      return {
        ym: ym,
        date: fmt(r[COL.DATE - 1]),
        description: String(r[COL.DESC - 1]),
        category: String(r[COL.CAT - 1]),
        amount: Number(r[COL.AMOUNT - 1]) || 0,
        method: String(r[COL.METHOD - 1]),
        type: normalizeType_(r[COL.TYPE - 1]),
        msi: String(r[COL.MSI - 1]),
        due: fmt(r[COL.DUE - 1]),
        notes: String(r[COL.NOTES - 1]),
        id: String(r[COL.ID - 1]),
        plan: String(r[COL.PLAN - 1]),
      };
    });
}

function findRow_(sh, id) {
  const last = lastRowInCol_(sh, COL.ID);
  if (last < 2) return null;
  const vals = sh.getRange(2, COL.ID, last - 1, 2).getValues();
  const idx = vals.findIndex(function (r) { return String(r[0]) === String(id); });
  return idx < 0 ? null : { row: idx + 2, plan: String(vals[idx][1]) };
}

/** Borra (de abajo hacia arriba) las filas A:K que cumplan la condición, sin mover el panel lateral. */
function deleteRowsWhere_(sh, predicate) {
  const last = lastRowInCol_(sh, COL.ID);
  if (last < 2) return;
  const vals = sh.getRange(2, 1, last - 1, HEADERS.length).getValues();
  for (let i = vals.length - 1; i >= 0; i--) {
    if (predicate(vals[i])) sh.getRange(i + 2, 1, 1, HEADERS.length).deleteCells(SpreadsheetApp.Dimension.ROWS);
  }
}

/* ------------------------------------------------------------------ */
/* Tarjetas: fechas de corte y pago                                    */
/* ------------------------------------------------------------------ */

/** Corte al que entra una compra: el del mes si es el día de corte o antes; si no, el del mes siguiente. */
function cutForDate_(card, dateStr) {
  const p = parseYmd_(dateStr);
  const cutThis = ymdStr_(p.y, p.m, card.cutDay);
  return dateStr <= cutThis ? cutThis : ymdStr_(p.y, p.m + 1, card.cutDay);
}

/** Fecha límite de pago de una compra. */
function dueForDate_(card, dateStr) {
  return dueForCut_(card, cutForDate_(card, dateStr));
}

/** El pago vence el día de pago posterior al corte (mismo mes si el día de pago es mayor, si no el siguiente). */
function dueForCut_(card, cutStr) {
  const c = parseYmd_(cutStr);
  return card.payDay > card.cutDay ? ymdStr_(c.y, c.m, card.payDay) : ymdStr_(c.y, c.m + 1, card.payDay);
}

/* ------------------------------------------------------------------ */
/* Archivo de Sheets y pestañas                                        */
/* ------------------------------------------------------------------ */

function getSpreadsheet_() {
  const props = PropertiesService.getScriptProperties();
  const id = props.getProperty('SPREADSHEET_ID');
  if (id) {
    let ss = null;
    try { ss = SpreadsheetApp.openById(id); } catch (err) { /* borrado: se crea otro */ }
    if (ss) {
      if (props.getProperty('SCHEMA') !== CONFIG.SCHEMA) migrate_(ss);
      return ss;
    }
  }
  const ss = SpreadsheetApp.create(CONFIG.SPREADSHEET_NAME);
  ss.setSpreadsheetLocale(CONFIG.LOCALE);
  ss.setSpreadsheetTimeZone(Session.getScriptTimeZone());
  ss.getSheets()[0].setName(CONFIG.SUMMARY_SHEET);
  buildConfigSheet_(ss);
  props.setProperty('SPREADSHEET_ID', ss.getId());
  props.setProperty('SCHEMA', CONFIG.SCHEMA);
  rebuildSummary_(ss);
  return ss;
}

/** Actualiza un archivo creado con la versión 1 (sin tipo, tarjetas ni MSI) sin perder datos. */
function migrate_(ss) {
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const props = PropertiesService.getScriptProperties();
    if (props.getProperty('SCHEMA') === CONFIG.SCHEMA) return;

    const sh = ss.getSheetByName(CONFIG.CONFIG_SHEET);
    if (!sh) {
      buildConfigSheet_(ss);
    } else if (sh.getRange(1, 4).getValue() !== 'Tipo') {
      const lastCat = lastRowInCol_(sh, 2);
      const cats = lastCat > 1 ? sh.getRange(2, 1, lastCat - 1, 3).getValues()
        .filter(function (r) { return String(r[1]).trim() !== ''; })
        .map(function (r) { return [r[0], r[1], r[2], /inver|ahorr/i.test(r[1]) ? TYPE_INVEST : TYPE_EXPENSE]; }) : [];
      DEFAULT_CATEGORIES.forEach(function (d) {
        if (d[3] === TYPE_INVEST && !cats.some(function (c) { return String(c[1]).toLowerCase() === d[1].toLowerCase(); })) cats.push(d);
      });
      const lastMethod = lastRowInCol_(sh, 5);
      const methods = (lastMethod > 1 ? sh.getRange(2, 5, lastMethod - 1, 1).getValues() : [])
        .map(function (r) { return String(r[0]).trim(); })
        .filter(function (m) { return m && m !== 'Tarjeta'; });
      if (methods.indexOf('Débito') < 0) methods.push('Débito');
      writeConfig_(sh, cats, methods, [], []);
    } else if (sh.getRange(1, REC_COL).getValue() !== REC_HEADERS[0]) {
      writeRecurringHeader_(sh);
    }

    const cfg = getConfig_(ss);
    listMonthSheets_(ss).forEach(function (ms) {
      if (ms.sheet.getRange(1, COL.ID).getValue() !== 'ID') upgradeMonthSheet_(ss, ms.sheet, cfg);
    });
    rebuildSummary_(ss, cfg);
    props.setProperty('SCHEMA', CONFIG.SCHEMA);
  } finally {
    lock.releaseLock();
  }
}

/** Pasa una pestaña de mes del formato v1 (A:G) al v2 (A:K) conservando sus gastos. */
function upgradeMonthSheet_(ss, sh, cfg) {
  const last = lastRowInCol_(sh, 7);
  const old = last > 1 ? sh.getRange(2, 1, last - 1, 7).getValues() : [];
  sh.getBandings().forEach(function (b) { b.remove(); });
  sh.setConditionalFormatRules([]);
  sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).clearDataValidations();
  sh.clear();
  sh.showColumns(1, sh.getMaxColumns());
  formatMonthSheet_(ss, sh, cfg);
  const rows = old.filter(function (r) { return r[6] !== '' && r[3] !== ''; }).map(function (r) {
    const cat = cfg.categories.find(function (c) { return c.name === String(r[2]); });
    return [r[0], r[1], r[2], r[3], r[4], cat ? cat.type : TYPE_EXPENSE, '', '', r[5], r[6], ''];
  });
  if (rows.length) sh.getRange(2, 1, rows.length, HEADERS.length).setValues(rows);
}

function buildConfigSheet_(ss) {
  const sh = ss.insertSheet(CONFIG.CONFIG_SHEET);
  writeConfig_(sh, DEFAULT_CATEGORIES, DEFAULT_METHODS, [], []);
  return sh;
}

/** Config: A:D categorías (con Tipo), F métodos de pago, H:K tarjetas de crédito, M:T gastos fijos. */
function writeConfig_(sh, cats, methods, cards, recurring) {
  sh.getRange(1, 1, sh.getMaxRows(), sh.getMaxColumns()).clearDataValidations();
  sh.clear();
  sh.getRange(1, 1, 1, 4).setValues([['Emoji', 'Categoría', 'Presupuesto mensual', 'Tipo']]);
  if (cats.length) sh.getRange(2, 1, cats.length, 4).setValues(cats);
  sh.getRange(1, 6).setValue('Métodos de pago');
  if (methods.length) sh.getRange(2, 6, methods.length, 1).setValues(methods.map(function (m) { return [m]; }));
  sh.getRange(1, 8, 1, 4).setValues([['Tarjeta de crédito', 'Día de corte', 'Día límite de pago', 'Límite de crédito']]);
  if (cards.length) sh.getRange(2, 8, cards.length, 4).setValues(cards);
  writeRecurringHeader_(sh);
  if (recurring.length) sh.getRange(2, REC_COL, recurring.length, REC_HEADERS.length).setValues(recurring);

  styleHeader_(sh.getRange(1, 1, 1, 4));
  styleHeader_(sh.getRange(1, 6));
  styleHeader_(sh.getRange(1, 8, 1, 4));
  sh.getRange('C2:C').setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange('K2:K').setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange('A:A').setHorizontalAlignment('center');
  sh.getRange('I:J').setHorizontalAlignment('center');
  sh.getRange('D2:D').setDataValidation(SpreadsheetApp.newDataValidation()
    .requireValueInList([TYPE_EXPENSE, TYPE_INVEST], true).build());
  sh.getRange('I2:J').setDataValidation(SpreadsheetApp.newDataValidation()
    .requireNumberBetween(1, 31).setAllowInvalid(false).build());
  sh.setColumnWidth(1, 60).setColumnWidth(2, 150).setColumnWidth(3, 160).setColumnWidth(4, 100)
    .setColumnWidth(5, 24).setColumnWidth(6, 150).setColumnWidth(7, 24)
    .setColumnWidth(8, 160).setColumnWidth(9, 100).setColumnWidth(10, 130).setColumnWidth(11, 130);
  sh.setFrozenRows(1);
  sh.setTabColor('#9ca3af');
}

/** Encabezado y formato de la tabla de gastos fijos (M:T) y la nota de ayuda (V1). */
function writeRecurringHeader_(sh) {
  sh.getRange(1, REC_COL, 1, REC_HEADERS.length).setValues([REC_HEADERS]);
  styleHeader_(sh.getRange(1, REC_COL, 1, REC_HEADERS.length));
  sh.getRange(2, REC_COL + 2, sh.getMaxRows() - 1, 1).setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange(2, REC_COL + 3, sh.getMaxRows() - 1, 1).setHorizontalAlignment('center');
  sh.getRange(2, REC_COL + 6, sh.getMaxRows() - 1, 2).setNumberFormat('@');
  sh.getRange(2, REC_COL, sh.getMaxRows() - 1, 1).setNumberFormat('@');
  sh.setColumnWidth(REC_COL + 1, 150).setColumnWidths(REC_COL + 2, 6, 110);
  sh.hideColumns(REC_COL);
  sh.getRange('V1').setValue('💡 Edita aquí categorías, presupuestos, tipo (Gasto/Inversión), métodos, tarjetas y ' +
    'gastos fijos. Luego ejecuta rebuildSummary() en Apps Script.').setFontColor('#6b7280').setFontStyle('italic');
}

function getConfig_(ss) {
  const sh = ss.getSheetByName(CONFIG.CONFIG_SHEET) || buildConfigSheet_(ss);
  const lastCat = lastRowInCol_(sh, 2);
  const categories = lastCat > 1 ? sh.getRange(2, 1, lastCat - 1, 4).getValues()
    .filter(function (r) { return String(r[1]).trim() !== ''; })
    .map(function (r) {
      return { emoji: String(r[0] || '🏷️'), name: String(r[1]).trim(), budget: Number(r[2]) || 0, type: normalizeType_(r[3]) };
    }) : [];
  const lastMethod = lastRowInCol_(sh, 6);
  const methods = (lastMethod > 1 ? sh.getRange(2, 6, lastMethod - 1, 1).getValues() : [])
    .map(function (r) { return String(r[0]).trim(); })
    .filter(String);
  const lastCard = lastRowInCol_(sh, 8);
  const cards = (lastCard > 1 ? sh.getRange(2, 8, lastCard - 1, 4).getValues() : [])
    .filter(function (r) { return String(r[0]).trim() !== ''; })
    .map(function (r) {
      return {
        name: String(r[0]).trim(),
        cutDay: Math.min(31, Math.max(1, parseInt(r[1], 10) || 1)),
        payDay: Math.min(31, Math.max(1, parseInt(r[2], 10) || 1)),
        limit: Number(r[3]) || 0,
      };
    });
  const lastRec = lastRowInCol_(sh, REC_COL + 1);
  const tz = Session.getScriptTimeZone();
  const text = function (v) { return v instanceof Date ? Utilities.formatDate(v, tz, 'yyyy-MM-dd') : String(v).trim(); };
  const recurring = (lastRec > 1 ? sh.getRange(2, REC_COL, lastRec - 1, REC_HEADERS.length).getValues() : [])
    .map(function (r, i) {
      return {
        row: i + 2,
        id: String(r[0]).trim(),
        name: String(r[1]).trim(),
        amount: Number(r[2]) || 0,
        day: Math.min(31, Math.max(1, parseInt(r[3], 10) || 1)),
        category: String(r[4]).trim() || 'Suscripciones',
        method: String(r[5]).trim(),
        since: /^\d{4}-\d{2}-\d{2}$/.test(text(r[6])) ? text(r[6]) : '',
        last: /^\d{4}-\d{2}$/.test(text(r[7])) ? text(r[7]) : '',
      };
    })
    .filter(function (r) { return r.name && r.amount > 0; });
  return { categories: categories, methods: methods.length ? methods : DEFAULT_METHODS.slice(), cards: cards, recurring: recurring };
}

function getMonthSheet_(ss, y, m) {
  return ss.getSheetByName(monthName_(y, m));
}

/** Devuelve la pestaña del mes; si no existe la crea (sin reconstruir el Resumen). */
function ensureMonthSheet_(ss, y, m, cfg) {
  const name = monthName_(y, m);
  const sh = ss.getSheetByName(name);
  if (sh) return { sheet: sh, created: false };
  const created = ss.insertSheet(name, monthInsertIndex_(ss, y * 12 + m));
  formatMonthSheet_(ss, created, cfg);
  return { sheet: created, created: true };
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

function formatMonthSheet_(ss, sh, cfg) {
  sh.getRange(1, 1, 1, HEADERS.length).setValues([HEADERS]);
  const banding = sh.getRange(1, 1, sh.getMaxRows(), VISIBLE_COLS).applyRowBanding();
  banding.setHeaderRowColor(CONFIG.ACCENT).setFirstRowColor('#ffffff').setSecondRowColor('#f8f9ff');
  sh.getRange(1, 1, 1, VISIBLE_COLS).setFontColor('#ffffff').setFontWeight('bold');
  sh.setFrozenRows(1);
  sh.setRowHeight(1, 32);
  sh.getRange('A2:A').setNumberFormat('dd/mm/yyyy');
  sh.getRange('D2:D').setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange('H2:H').setNumberFormat('dd/mm/yyyy');
  // Texto plano: "1/6" no debe convertirse en fecha, ni los IDs en números.
  sh.getRange('G2:G').setNumberFormat('@').setHorizontalAlignment('center');
  sh.getRange('J2:K').setNumberFormat('@');
  sh.setColumnWidth(1, 95).setColumnWidth(2, 210).setColumnWidth(3, 130).setColumnWidth(4, 110)
    .setColumnWidth(5, 130).setColumnWidth(6, 90).setColumnWidth(7, 60).setColumnWidth(8, 95)
    .setColumnWidth(9, 160).setColumnWidth(12, 24);
  sh.hideColumns(COL.ID, 2);
  sh.setTabColor(CONFIG.ACCENT);
  writeMonthValidations_(ss, sh, cfg);
  writePanel_(sh, cfg);
}

function writeMonthValidations_(ss, sh, cfg) {
  const catRange = ss.getSheetByName(CONFIG.CONFIG_SHEET).getRange('B2:B');
  sh.getRange('C2:C').setDataValidation(
    SpreadsheetApp.newDataValidation().requireValueInRange(catRange, true).setAllowInvalid(true).build());
  const methods = cfg.methods.concat(cfg.cards.map(function (c) { return c.name; }));
  if (methods.length) {
    sh.getRange('E2:E').setDataValidation(
      SpreadsheetApp.newDataValidation().requireValueInList(methods, true).setAllowInvalid(true).build());
  }
  sh.getRange('F2:F').setDataValidation(
    SpreadsheetApp.newDataValidation().requireValueInList([TYPE_EXPENSE, TYPE_INVEST], true).setAllowInvalid(true).build());
}

/** Reescribe paneles y validaciones de todas las pestañas de mes (tras cambiar categorías o tarjetas). */
function refreshMonthSheets_(ss, cfg) {
  listMonthSheets_(ss).forEach(function (ms) {
    writeMonthValidations_(ss, ms.sheet, cfg);
    writePanel_(ms.sheet, cfg);
  });
}

/** Panel lateral (M:P): gasto por categoría vs. presupuesto, totales y gasto por método/tarjeta. */
function writePanel_(sh, cfg) {
  const range = sh.getRange(1, PANEL_COL, sh.getMaxRows(), 4);
  range.clear();
  const q = function (s) { return '"' + String(s).replace(/"/g, '""') + '"'; };

  const rows = [['Categoría', 'Monto', 'Presupuesto', '% usado']];
  cfg.categories.forEach(function (c) {
    const r = rows.length + 1;
    const isExpense = c.type === TYPE_EXPENSE;
    rows.push([c.emoji + ' ' + c.name,
      '=SUMIF($C:$C,' + q(c.name) + ',$D:$D)',
      isExpense ? '=IFERROR(VLOOKUP(' + q(c.name) + ',Config!$B:$C,2,FALSE),0)' : '',
      isExpense ? '=IF(O' + r + '>0,N' + r + '/O' + r + ',"")' : '']);
  });
  const g = rows.length + 1;
  rows.push(['Total gastos', '=SUMIF($F:$F,' + q(TYPE_EXPENSE) + ',$D:$D)',
    '=SUMIF(Config!$D:$D,' + q(TYPE_EXPENSE) + ',Config!$C:$C)', '=IF(O' + g + '>0,N' + g + '/O' + g + ',"")']);
  rows.push(['Total inversión', '=SUMIF($F:$F,' + q(TYPE_INVEST) + ',$D:$D)', '', '']);
  rows.push(['', '', '', '']);
  const mh = rows.length + 1;
  rows.push(['Método / Tarjeta', 'Monto', '', '']);
  const methods = cfg.methods.concat(cfg.cards.map(function (c) { return c.name; }));
  methods.forEach(function (m) {
    const isCard = cfg.cards.some(function (c) { return c.name === m; });
    rows.push([(isCard ? '💳 ' : '') + m, '=SUMIF($E:$E,' + q(m) + ',$D:$D)', '', '']);
  });

  sh.getRange(1, PANEL_COL, rows.length, 4).setValues(rows);
  styleHeader_(sh.getRange(1, PANEL_COL, 1, 4));
  styleHeader_(sh.getRange(mh, PANEL_COL, 1, 4));
  sh.getRange(2, PANEL_COL + 1, rows.length - 1, 2).setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange(2, PANEL_COL + 3, g - 1, 1).setNumberFormat('0%');
  sh.getRange(g, PANEL_COL, 2, 4).setFontWeight('bold').setBackground(CONFIG.ACCENT_SOFT);
  sh.getRange(g, PANEL_COL, 1, 4)
    .setBorder(true, null, null, null, null, null, CONFIG.ACCENT, SpreadsheetApp.BorderStyle.SOLID);
  sh.setColumnWidth(PANEL_COL, 170).setColumnWidths(PANEL_COL + 1, 3, 105);

  const pct = sh.getRange(2, PANEL_COL + 3, g - 1, 1);
  sh.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThan(1)
      .setBackground('#fee2e2').setFontColor('#b91c1c').setRanges([pct]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThanOrEqualTo(0.8)
      .setBackground('#fef3c7').setFontColor('#b45309').setRanges([pct]).build(),
  ]);
}

/** Reescribe la pestaña Resumen: una fila por mes, gastos, inversión y una columna por categoría. */
function rebuildSummary_(ss, cfg) {
  cfg = cfg || getConfig_(ss);
  const sh = ss.getSheetByName(CONFIG.SUMMARY_SHEET) || ss.insertSheet(CONFIG.SUMMARY_SHEET, 0);
  sh.getCharts().forEach(function (c) { sh.removeChart(c); });
  sh.getBandings().forEach(function (b) { b.remove(); });
  sh.setConditionalFormatRules([]);
  sh.clear();

  const catsG = cfg.categories.filter(function (c) { return c.type === TYPE_EXPENSE; });
  const catsI = cfg.categories.filter(function (c) { return c.type === TYPE_INVEST; });
  const cats = catsG.concat(catsI);
  const months = listMonthSheets_(ss).reverse(); // cronológico
  const HEAD = 8;
  const first = HEAD + 1;
  const last = HEAD + Math.max(months.length, 1);
  const FIXED = 5;
  const lastCol = FIXED + cats.length;
  const q = function (s) { return '"' + String(s).replace(/"/g, '""') + '"'; };

  sh.getRange('A1').setValue('💸 Resumen de gastos e inversiones').setFontSize(20).setFontWeight('bold').setFontColor('#111827');
  sh.getRange('A2').setValue('Se actualiza solo. Categorías, presupuestos y tarjetas: pestaña Config. ' +
    'Los meses futuros aparecen cuando tienes pagos a meses sin intereses.').setFontColor('#6b7280');

  const range = function (col) { return col + first + ':' + col + last; };
  const kpis = [
    ['Total gastado', '=SUM(' + range('B') + ')', CONFIG.CURRENCY_FORMAT],
    ['Total invertido', '=SUM(' + range('C') + ')', CONFIG.CURRENCY_FORMAT],
    ['Mes con más gasto', '=IFERROR(INDEX(' + range('A') + ',MATCH(MAX(' + range('B') + '),' + range('B') + ',0)),"-")', 'General'],
    ['Presupuesto mensual', '=SUMIF(Config!D:D,' + q(TYPE_EXPENSE) + ',Config!C:C)', CONFIG.CURRENCY_FORMAT],
  ];
  kpis.forEach(function (kpi, i) {
    const col = 1 + i * 2;
    sh.getRange(4, col).setValue(kpi[0]).setFontColor('#6b7280').setFontSize(9);
    sh.getRange(5, col).setFormula(kpi[1]).setNumberFormat(kpi[2]).setFontSize(16).setFontWeight('bold').setFontColor(CONFIG.ACCENT);
    sh.getRange(4, col, 2, 2).setBackground(CONFIG.ACCENT_SOFT);
  });

  const header = ['Mes', 'Gastos', 'Inversión', 'Presupuesto', 'Diferencia']
    .concat(cats.map(function (c) { return c.emoji + ' ' + c.name; }));
  sh.getRange(HEAD, 1, 1, header.length).setValues([header]);

  if (months.length) {
    const rows = months.map(function (ms, i) {
      const r = first + i;
      const s = "'" + ms.name.replace(/'/g, "''") + "'!";
      return ['=HYPERLINK("#gid=' + ms.sheet.getSheetId() + '","' + ms.name + '")',
        '=SUMIF(' + s + '$F:$F,' + q(TYPE_EXPENSE) + ',' + s + '$D:$D)',
        '=SUMIF(' + s + '$F:$F,' + q(TYPE_INVEST) + ',' + s + '$D:$D)',
        '=SUMIF(Config!$D:$D,' + q(TYPE_EXPENSE) + ',Config!$C:$C)',
        '=D' + r + '-B' + r]
        .concat(cats.map(function (c) {
          return '=SUMIF(' + s + '$C:$C,' + q(c.name) + ',' + s + '$D:$D)';
        }));
    });
    sh.getRange(first, 1, rows.length, header.length).setValues(rows);
  }

  const table = sh.getRange(HEAD, 1, last - HEAD + 1, header.length);
  table.applyRowBanding().setHeaderRowColor(CONFIG.ACCENT).setFirstRowColor('#ffffff').setSecondRowColor('#f8f9ff');
  sh.getRange(HEAD, 1, 1, header.length).setFontColor('#ffffff').setFontWeight('bold').setWrap(true);
  sh.getRange(first, 2, last - HEAD, lastCol - 1).setNumberFormat(CONFIG.CURRENCY_FORMAT);
  sh.getRange(first, 2, last - HEAD, 2).setFontWeight('bold');
  sh.getRange(first, 3, last - HEAD, 1).setFontColor('#16a34a');
  const diff = sh.getRange(first, 5, last - HEAD, 1);
  sh.setConditionalFormatRules([
    SpreadsheetApp.newConditionalFormatRule().whenNumberLessThan(0).setFontColor('#dc2626').setRanges([diff]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenNumberGreaterThanOrEqualTo(0).setFontColor('#16a34a').setRanges([diff]).build(),
  ]);
  sh.setColumnWidth(1, 150).setColumnWidths(2, lastCol - 1, 115);
  sh.setRowHeight(HEAD, 36);
  sh.setFrozenColumns(1);
  sh.setTabColor('#111827');
  sh.setHiddenGridlines(true);

  if (months.length && catsG.length) {
    const chart = sh.newChart()
      .setChartType(Charts.ChartType.COLUMN)
      .addRange(sh.getRange(HEAD, 1, last - HEAD + 1, 1))
      .addRange(sh.getRange(HEAD, FIXED + 1, last - HEAD + 1, catsG.length))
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

function normalizeType_(v) {
  return /inver/i.test(String(v)) ? TYPE_INVEST : TYPE_EXPENSE;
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

function ymKey_(y, m) {
  return y + '-' + ('0' + (m + 1)).slice(-2);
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

function daysIn_(y, m) {
  return new Date(y, m + 1, 0).getDate();
}

/** Arma "AAAA-MM-DD"; el mes puede desbordarse (13 → enero siguiente) y el día se ajusta al fin de mes. */
function ymdStr_(y, m, d) {
  const first = new Date(y, m, 1, 12);
  const yy = first.getFullYear(), mm = first.getMonth();
  const dd = Math.min(d, daysIn_(yy, mm));
  return yy + '-' + ('0' + (mm + 1)).slice(-2) + '-' + ('0' + dd).slice(-2);
}

function parseYmd_(s) {
  const p = String(s).split('-');
  return { y: Number(p[0]), m: Number(p[1]) - 1, d: Number(p[2]) };
}

function addDays_(s, n) {
  const p = parseYmd_(s);
  const d = new Date(p.y, p.m, p.d + n, 12);
  return ymdStr_(d.getFullYear(), d.getMonth(), d.getDate());
}

function dateFromStr_(s) {
  const p = parseYmd_(s);
  return new Date(p.y, p.m, p.d, 12);
}

function today_() {
  return Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
}

function shortDate_(s) {
  const p = parseYmd_(s);
  return ('0' + p.d).slice(-2) + '/' + ('0' + (p.m + 1)).slice(-2) + '/' + p.y;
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
