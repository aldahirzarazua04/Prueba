// Capturas para la sección 4 (insights) del documento de la Etapa 6.2
const { chromium } = require('playwright');
const fs = require('fs');
const H = fs.readFileSync('capturar.js', 'utf8').match(/const H = `([\s\S]*?)`;/)[1];

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1800, height: 4300 }, deviceScaleFactor: 2 });
  await p.goto('http://localhost:8504', { waitUntil: 'networkidle', timeout: 120000 });
  await p.waitForSelector('text=Movimiento de Inventario - DanuStore', { timeout: 240000 });
  await p.waitForTimeout(12000);
  const R = {};
  const prep = async () => { await p.addScriptTag({ content: H }); };
  const tab = async (n) => { await p.getByRole('tab', { name: n, exact: true }).click(); await p.waitForTimeout(7000); await prep(); };

  // ---------- Resumen: North Star y KPIs (insight 2 y 7) ----------
  await prep();
  R.i2 = await p.evaluate(() => {
    const ns = __q('Inventario sano')[0].closest('div[style*="grid-template-columns:1.25fr"]');
    const kt = ['Ventas del periodo', 'Inventario al cierre', 'En Alto y Crítico hoy', 'Requieren acción'].map(t => __q(t)[0]);
    kt.push(__q('En riesgo en', document, true)[0]);
    const kpis = kt.map(e => e && e.closest('div[style*="min-height:112px"]'));
    const celda = t => __q(t, ns)[0].parentElement;
    return { crop: __u([ns, ...kpis]), boxes: [__u([celda('Hoy'), celda('Sin acciones')]), __r(kpis[4]), __r(kpis[3])] };
  });
  R.i4b = await p.evaluate(() => {
    const top = __card('Top 5 a atender');
    const filas = [...top.querySelectorAll('tr')].filter(tr => tr.innerText.includes('P107'));
    return { crop: __r(top), boxes: filas.map(__r) };
  });
  R.i7a = await p.evaluate(() => {
    const ns = __q('Inventario sano')[0].closest('div[style*="grid-template-columns:1.25fr"]');
    const celda = t => __q(t, ns)[0].parentElement;
    return { crop: __r(ns), boxes: [__r(celda('Sin acciones')), __r(celda('Con acciones'))] };
  });
  await p.screenshot({ path: 'ins_resumen.png' });

  // ---------- Diagnóstico (insights 1, 3, 4 y 5) ----------
  await tab('Diagnóstico');
  await p.locator('[data-testid="stExpander"] summary', { hasText: 'Ver detalle por región' }).click();
  await p.waitForTimeout(4000); await prep();
  R.diag = await p.evaluate(() => {
    const kpi = t => __q(t).map(e => e.closest('div[style*="min-height:112px"]')).find(Boolean);
    const ks = ['Ventas', 'Unidades vendidas', 'Cumplimiento de venta', 'Valor del inventario al cierre', 'Inventario en Alto y Crítico'].map(kpi);
    const reg = __card('Inventario en Alto y Crítico por región'), sub = __card('Ventas por subcategoría');
    const tReg = __card('Resumen por región'), tSub = __card('Detalle por subcategoría');
    const fila = (card, t) => [...card.querySelectorAll('tr')].find(tr => tr.querySelector('td') && [...tr.querySelectorAll('td')].some(td => td.innerText.trim() === t));
    const barra = (card, t) => __q(t, card)[0].parentElement;
    // Gráfica mensual: coordenadas de los meses con el eje de Plotly
    const gd = __vis('.stPlotlyChart')[0].querySelector('.js-plotly-plot');
    const L = gd._fullLayout, xa = L.xaxis, ya = L.yaxis, gb = gd.getBoundingClientRect();
    const xpx = lab => gb.left + scrollX + xa._offset + xa.d2p(lab);
    const paso = xa.d2p('Feb 2024') - xa.d2p('Ene 2024');
    const banda = (a, z) => [xpx(a) - paso * .5, gb.top + scrollY + ya._offset - 4, xpx(z) + paso * .5, gb.top + scrollY + ya._offset + ya._length + 4];
    return {
      i1: { crop: __u(ks), boxes: [__r(ks[0]), __r(ks[2]), __r(ks[3])] },
      i3: { reg: __r(reg), tReg: __r(tReg), crop: __u([reg, tReg]), boxes: [__r(reg), __r(fila(tReg, 'Ciudad de México')), __r(fila(tReg, 'Sureste'))] },
      i4: { sub: __r(sub), tSub: __r(tSub), crop: __u([sub, tSub]), boxes: [__u([barra(sub, 'Tenis'), barra(sub, 'Botas')]), __r(fila(tSub, 'Tenis')), __r(fila(tSub, 'Botas'))] },
      i5: { crop: __r(gd.closest('.stPlotlyChart')), boxes: [banda('Nov 2024', 'Dic 2024'), banda('Ene 2025', 'Ene 2025'), banda('Nov 2025', 'Dic 2025')] },
    };
  });
  await p.screenshot({ path: 'ins_diag.png' });

  // ---------- Explorar: región Noroeste (insight 3, complemento) ----------
  await tab('Explorar');
  R.i3b = await p.evaluate(() => {
    const cnt = __card('Productos por nivel de sobrestock');
    return { crop: __r(cnt), boxes: [] };
  });
  await p.screenshot({ path: 'ins_explorar.png' });

  // ---------- Plan de acción con las 3 acciones (insights 6 y 7) ----------
  await tab('Plan de acción');
  for (const t of ['Reducir compras', 'Transferir', 'Reabastecer']) {
    await p.locator('[data-testid="stCheckbox"]', { hasText: t }).first().click(); await p.waitForTimeout(4000);
  }
  await p.waitForTimeout(4000); await prep();
  R.plan = await p.evaluate(() => {
    const labV = __q('Ver por')[0]; const contM = __borde(labV);
    const cbs = ['Reducir compras', 'Transferir', 'Reabastecer'].map(t => __vis('[data-testid="stCheckbox"]').find(e => e.innerText.includes(t)));
    const sims = cbs.map(c => { let e = c; while (e && !(parseFloat(getComputedStyle(e).borderTopWidth) > 0 && e.getBoundingClientRect().width > 200)) e = e.parentElement; return e; });
    const esc = __card('Escenario', true);
    const mapa = __vis('.stPlotlyChart')[0];
    return { i6: { crop: __u([...sims, mapa, esc]), boxes: [__u(sims), __r(esc)] }, i7b: { crop: __r(esc), boxes: [] } };
  });
  await p.screenshot({ path: 'ins_plan.png' });

  fs.writeFileSync('rects_insights.json', JSON.stringify(R, null, 1));
  await b.close();
})();
