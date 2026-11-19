// Captura las dos pestañas a 2x y obtiene las coordenadas de los elementos a recuadrar.
const { chromium } = require('playwright');
const fs = require('fs');

const FINDER = `
window.__q = (txt, root=document) => {            // elementos cuyo texto propio es exactamente txt
  const out = [];
  root.querySelectorAll('*').forEach(e => {
    const own = [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
    if (own === txt) out.push(e);
  });
  return out;
};
window.__card = (title) => {                       // tarjeta (div con borde redondeado) que contiene el título
  const t = __q(title).find(e => e.offsetParent !== null);
  return t ? t.closest('div[style*="border-radius:12px"]') : null;
};
window.__r = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return [b.left + scrollX, b.top + scrollY, b.right + scrollX, b.bottom + scrollY]; };
window.__union = (els) => { const rs = els.filter(Boolean).map(__r).filter(Boolean); if (!rs.length) return null;
  return [Math.min(...rs.map(r=>r[0])), Math.min(...rs.map(r=>r[1])), Math.max(...rs.map(r=>r[2])), Math.max(...rs.map(r=>r[3]))]; };
window.__row = (card, firstCell) => { if (!card) return null;
  return [...card.querySelectorAll('tr')].find(tr => tr.cells.length && tr.cells[0].innerText.trim() === firstCell) || null; };
window.__rowAny = (card, txt) => { if (!card) return null;
  return [...card.querySelectorAll('tr')].find(tr => [...tr.cells].some(td => td.innerText.trim() === txt)) || null; };
window.__bar = (card, label) => { if (!card) return null; const s = __q(label, card)[0]; return s ? s.parentElement : null; };
`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 3900 }, deviceScaleFactor: 2 });
  await p.goto('http://localhost:8501', { waitUntil: 'networkidle', timeout: 120000 });
  await p.waitForSelector('text=Acciones recomendadas', { timeout: 180000 });
  await p.waitForTimeout(4000);
  await p.addScriptTag({ content: FINDER });
  const out = {};

  // ---------- Plan de acción ----------
  out.plan = await p.evaluate(() => {
    const res = __card('Resultado del pronóstico'), prob = __card('Probabilidad por nivel');
    const pillCrit = __q('Crítico', res).find(e => e.tagName === 'SPAN');
    const accion = __q('Transferir a Ciudad de México', res)[0];
    const accionBox = accion ? accion.closest('div[style*="border-left:4px"]') : null;
    const p99 = __q('99%', prob)[0];
    const colCrit = p99 ? p99.parentElement : null;
    const ejeCrit = __q('Crítico', prob)[0];
    const reg = __card('Productos por nivel de sobrestock');
    const n99 = __q('99', reg)[0], n31 = __q('31', reg)[0];
    const ejeAlto = __q('Alto', reg)[0], ejeCritR = __q('Crítico', reg)[0];
    const lista = __card('Productos de la región');
    return {
      consulta_producto: { crop: [__r(res), __r(prob)], boxes: [__union([pillCrit ? pillCrit.parentElement : null]), __r(accionBox), __union([colCrit, ejeCrit])] },
      consulta_region: { crop: [__r(reg), __r(lista)], boxes: [__union([n99 && n99.parentElement, ejeAlto, n31 && n31.parentElement, ejeCritR])] },
    };
  });
  await p.screenshot({ path: 'cap_plan.png' });

  // ---------- Diagnóstico ----------
  await p.getByRole('tab', { name: 'Diagnóstico' }).click();
  await p.waitForTimeout(8000);
  await p.addScriptTag({ content: FINDER });
  out.diag = await p.evaluate(() => {
    const kpiAlto = __card('Inventario en Alto y Crítico'), kpiCum = __card('Cumplimiento de venta'), kpiInv = __card('Valor del inventario al cierre');
    const kpiVentas = __card('Ventas');
    const nivAlto = __q('Nivel Alto')[0]?.closest('div[style*="border-radius:12px"]');
    const nivCrit = __q('Nivel Crítico')[0]?.closest('div[style*="border-radius:12px"]');
    const nivBajo = __q('Nivel Bajo')[0]?.closest('div[style*="border-radius:12px"]');
    // tabla de mayor sobrestock: primera tabla con encabezado "Variación"
    const tabla = [...document.querySelectorAll('table')].find(t => [...t.querySelectorAll('th')].some(th => th.innerText.trim().toLowerCase() === 'variación'));
    const filas = tabla ? [...tabla.querySelectorAll('tbody tr')].slice(0, 7) : [];
    const resumen = __card('Resumen por región'), altoReg = __card('Inventario en niveles Alto y Crítico por región');
    const ventasSub = __card('Ventas por subcategoría'), detalle = __card('Detalle por subcategoría');
    const charts = [...document.querySelectorAll('.stPlotlyChart')];
    const pts = charts.map(c => [...c.querySelectorAll('path.point')]);
    const nd = (arr, i, j) => __union([arr[i], arr[j]]);
    return {
      kpis: { crop: [__r(kpiVentas), __r(kpiAlto)], boxes: [__r(kpiCum), __r(kpiInv), __r(kpiAlto)] },
      niveles: { crop: [__r(nivBajo), __r(nivCrit)], boxes: [__r(nivAlto), __r(nivCrit)], extra: [__r(nivBajo)] },
      top_sureste: { crop: [__r(tabla ? tabla.closest('div[data-testid="stVerticalBlockBorderWrapper"]') || tabla : null)], boxes: [__union(filas)] },
      regiones: { crop: [__r(altoReg), __r(resumen)],
                  boxes: [__union([__bar(altoReg, 'Sureste'), __bar(altoReg, 'Noroeste'), __bar(altoReg, 'Sur')]), __r(__row(resumen, 'Ciudad de México')), __r(__row(resumen, 'Sureste'))] },
      calzado: { crop: [__r(ventasSub), __r(detalle)],
                 boxes: [__union([__bar(ventasSub, 'Tenis'), __bar(ventasSub, 'Botas')]), __union([__rowAny(detalle, 'Tenis'), __rowAny(detalle, 'Botas')])] },
      temporada: { crop: [__r(charts[0]), __r(charts[1])],
                   boxes: [nd(pts[0], 10, 11), nd(pts[0], 22, 23), nd(pts[1], 10, 11), nd(pts[1], 22, 23)], npts: pts.map(a => a.length) },
    };
  });
  await p.screenshot({ path: 'cap_diag.png' });
  fs.writeFileSync('rects.json', JSON.stringify(out, null, 1));
  await b.close();
})();
