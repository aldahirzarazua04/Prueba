// Capturas del tablero para la explicación del layout (coordenadas en px CSS; capturas a 2x)
const { chromium } = require('playwright');
const fs = require('fs');

const H = `
window.__q = (txt, root=document) => { const o=[]; root.querySelectorAll('*').forEach(e => {
  const own=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('').trim(); if (own===txt) o.push(e); }); return o; };
window.__r = e => { if (!e) return null; const b=e.getBoundingClientRect(); return [b.left+scrollX,b.top+scrollY,b.right+scrollX,b.bottom+scrollY]; };
window.__u = els => { const rs=els.filter(Boolean).map(x=>Array.isArray(x)?x:__r(x)).filter(Boolean); if(!rs.length) return null;
  return [Math.min(...rs.map(r=>r[0])),Math.min(...rs.map(r=>r[1])),Math.max(...rs.map(r=>r[2])),Math.max(...rs.map(r=>r[3]))]; };
window.__card = (t, root=document) => { const e=__q(t, root).find(x=>x.offsetParent!==null); return e? e.closest('div[style*="border-radius:12px"]'):null; };
window.__borde = el => { let e=el; while (e && e!==document.body) { const cs=getComputedStyle(e); if (parseFloat(cs.borderTopWidth)>0 && parseFloat(cs.borderTopLeftRadius)>0 && e.getBoundingClientRect().width>600) return e; e=e.parentElement; } return null; };
window.__vis = sel => [...document.querySelectorAll(sel)].filter(e => e.offsetParent!==null && e.getBoundingClientRect().height>0);
window.__between = (sel, y0, y1) => __vis(sel).filter(e => { const b=e.getBoundingClientRect(); return b.top>=y0-2 && b.bottom<=y1+2; });
`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 3900 }, deviceScaleFactor: 2 });
  await p.goto('http://localhost:8501', { waitUntil: 'networkidle', timeout: 120000 });
  await p.waitForSelector('text=Acciones recomendadas', { timeout: 180000 });
  await p.waitForTimeout(4000);
  await p.addScriptTag({ content: H });
  const R = {};

  // ---------- Encabezado, filtros y pestañas ----------
  R.general = await p.evaluate(() => {
    const enc = __q('Movimiento de Inventario - DanuStore').find(e => e.offsetParent !== null).closest('div[style*="border-radius:12px"]');
    const sels = __vis('[data-testid="stSelectbox"]').slice(0, 4);
    const fecha = __vis('[data-testid="stDateInput"]')[0];
    const limpiar = __vis('[data-testid="stButton"]').find(e => e.innerText.trim() === 'Limpiar');
    const tabs = __vis('[role="tablist"]')[0];
    return { crop: __u([enc, tabs, limpiar]), boxes: [__r(enc), __u([...sels, fecha]), __r(limpiar), __r(tabs)] };
  });

  // ---------- Plan de acción ----------
  R.plan = await p.evaluate(() => {
    const out = {};
    const h1 = __card('Acciones recomendadas');
    const cards = ['Reducir compras', 'Transferir', 'Reabastecer', 'Mantener'].map(t =>
      __q(t).map(e => e.closest('div[style*="border-top:4px"]')).find(Boolean));
    const lab = __q('Lista de prioridades')[0];
    const cont = __borde(lab);
    const seg = lab.closest('[data-testid="stElementContainer"]') || lab.closest('[data-testid="element-container"]');
    const tog = __q('Ver todas', cont)[0].closest('[data-testid="stElementContainer"]') || __q('Ver todas', cont)[0];
    const tabla = cont.querySelector('table');
    out.acciones = { crop: __u([h1, cont]), boxes: [__u(cards), __r(seg), __r(tog), __r(tabla)] };
    const c1 = __card('Inventario por liberar por región'), c2 = __card('Transferencias recomendadas'), h2 = __card('Distribución regional');
    out.distribucion = { crop: __u([h2, c1, c2]), boxes: [__r(c1), __r(c2)] };
    const tp = __q('Consulta por producto')[0], res = __card('Resultado del pronóstico'), prob = __card('Probabilidad por nivel');
    const yp0 = tp.getBoundingClientRect().bottom, yp1 = res.getBoundingClientRect().top;
    const h3 = __card('Consulta de pronósticos');
    out.consulta_producto = { crop: __u([h3, res, prob]), boxes: [__u(__between('[data-testid="stSelectbox"]', yp0, yp1)), __r(res), __r(prob)] };
    const tr = __q('Consulta por región')[0], cnt = __card('Productos por nivel de sobrestock'), lis = __card('Productos de la región');
    const yr0 = tr.getBoundingClientRect().bottom, yr1 = cnt.getBoundingClientRect().top;
    out.consulta_region = { crop: __u([tr, cnt, lis]), boxes: [__u(__between('[data-testid="stSelectbox"]', yr0, yr1)), __r(cnt), __r(lis)] };
    return out;
  });
  await p.screenshot({ path: 'lay_plan.png' });

  // Filtro desplegado (Región)
  await p.locator('[data-testid="stSelectbox"]').first().click();
  await p.waitForTimeout(1200);
  R.dropdown = await p.evaluate(() => {
    const lb = __vis('[role="listbox"]')[0] || __vis('[data-baseweb="popover"]')[0];
    const sel = __vis('[data-testid="stSelectbox"]')[0];
    const fila = __vis('[data-testid="stSelectbox"]').slice(0, 4);
    return { crop: __u([...fila, __vis('[data-testid="stDateInput"]')[0], lb]), boxes: [__u([sel, lb])] };
  });
  await p.screenshot({ path: 'lay_dropdown.png' });
  await p.keyboard.press('Escape');
  await p.waitForTimeout(800);

  // ---------- Diagnóstico ----------
  await p.getByRole('tab', { name: 'Diagnóstico' }).click();
  await p.waitForTimeout(8000);
  await p.addScriptTag({ content: H });
  R.diag = await p.evaluate(() => {
    const out = {};
    const kpis = ['Ventas', 'Unidades vendidas', 'Cumplimiento de venta', 'Valor del inventario al cierre', 'Inventario en Alto y Crítico'].map(t => __card(t));
    const h1 = __card('Producto–región con mayor sobrestock');
    const tabla = [...document.querySelectorAll('table')].find(t => [...t.querySelectorAll('th')].some(th => th.innerText.trim().toLowerCase() === 'variación'));
    const cont = __borde(tabla);
    const tog = __q('Ver todas', cont)[0];
    const togc = tog.closest('[data-testid="stElementContainer"]') || tog;
    out.kpis_lista = { crop: __u([...kpis, h1, cont]), boxes: [__u(kpis), __r(togc), __r(tabla)] };
    const niv = ['Nivel Bajo', 'Nivel Medio', 'Nivel Alto', 'Nivel Crítico'].map(t => __q(t)[0].closest('div[style*="border-radius:12px"]'));
    const h2 = __card('Inventario por nivel de sobrestock');
    out.niveles = { crop: __u([h2, ...niv]), boxes: niv.map(__r) };
    const charts = __vis('.stPlotlyChart'), h3 = __card('Evolución mensual');
    out.evolucion = { crop: __u([h3, ...charts]), boxes: charts.map(__r) };
    const a = __card('Inventario en niveles Alto y Crítico por región'), r = __card('Resumen por región'), h4 = __card('Desempeño por región');
    out.region = { crop: __u([h4, a, r]), boxes: [__r(a), __r(r)] };
    const v = __card('Ventas por subcategoría'), dsub = __card('Detalle por subcategoría'), h5 = __card('Desempeño por producto');
    out.producto = { crop: __u([h5, v, dsub]), boxes: [__r(v), __r(dsub)] };
    const pie = __q('Niveles de sobrestock')[0].closest('div[style*="border-radius:12px"]');
    out.pie = { crop: __u([pie]), boxes: [] };
    // punto de diciembre 2025 en la gráfica de ventas, para el tooltip
    const pts = [...charts[0].querySelectorAll('path.point')];
    const bb = pts[11].getBoundingClientRect();
    out.hover = [bb.left + bb.width / 2, bb.top + bb.height / 2];
    return out;
  });
  await p.screenshot({ path: 'lay_diag.png' });
  await p.mouse.move(R.diag.hover[0], R.diag.hover[1]);
  await p.waitForTimeout(1500);
  R.tooltip = await p.evaluate(() => { const t = document.querySelector('.hoverlayer'); return t ? __r(t) : null; });
  await p.screenshot({ path: 'lay_diag_hover.png' });
  fs.writeFileSync('layout_rects.json', JSON.stringify(R, null, 1));
  await b.close();
})();
