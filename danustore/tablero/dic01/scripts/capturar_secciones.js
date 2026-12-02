const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 6000 }, deviceScaleFactor: 2 });
  await p.goto('http://localhost:8505', { waitUntil: 'networkidle', timeout: 120000 });
  await p.waitForSelector('[role="tab"]', { timeout: 300000 }); await p.waitForTimeout(15000);
  const bandas = async (titulos) => p.evaluate((titulos) => {
    const panel = document.querySelector('[role="tabpanel"]:not([hidden])');
    const own = e => [...e.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
    const top = t => { const e = [...panel.querySelectorAll('*')].find(x => x.offsetParent && own(x) === t); return e ? e.getBoundingClientRect().top + scrollY : null; };
    const pr = panel.getBoundingClientRect();
    let fin = 0; panel.querySelectorAll('*').forEach(e => { if (e.offsetParent) { const r = e.getBoundingClientRect(); if (r.height > 0) fin = Math.max(fin, r.bottom + scrollY); } });
    const ys = titulos.map(top);
    return { x0: pr.left, x1: pr.right, y0: pr.top + scrollY, fin, ys };
  }, titulos);
  const tomar = async (pref, nombres, titulos, inicioPanel) => {
    const B = await bandas(titulos);
    const lim = [...B.ys, B.fin + 12];
    const out = [];
    if (inicioPanel) out.push([nombres[0], B.y0, B.ys[0] - 14]);
    titulos.forEach((t, i) => out.push([nombres[i + (inicioPanel ? 1 : 0)], B.ys[i] - 14, lim[i + 1] - 14]));
    for (const [n, a, z] of out) await p.screenshot({ path: `sec_${pref}_${n}.png`, clip: { x: B.x0 - 4, y: a, width: B.x1 - B.x0 + 8, height: z - a } });
    console.log(pref, JSON.stringify(out.map(o => [o[0], Math.round(o[2] - o[1])])));
  };
  await p.getByRole('tab', { name: 'Diagnóstico', exact: true }).click(); await p.waitForTimeout(8000);
  await p.locator('[data-testid="stExpander"] summary', { hasText: 'Ver detalle por región' }).click(); await p.waitForTimeout(4000);
  await tomar('diag', ['kpis', 'mayor_sobrestock', 'niveles', 'evolucion', 'riesgo_2025_2024', 'compartimentos', 'region_producto'],
    ['Producto–región con mayor sobrestock', 'Inventario por nivel de sobrestock', 'Evolución mensual', 'Inventario en riesgo: 2025 contra 2024',
     'Compartimentos: riesgo por región', 'Desempeño por región y producto'], true);
  await p.getByRole('tab', { name: 'Plan de acción', exact: true }).click(); await p.waitForTimeout(8000);
  await tomar('plan', ['acciones', 'mapa_sin_acciones', 'distribucion', 'compartimentos_3m'],
    ['Acciones recomendadas', '¿Hacia dónde va el inventario en 3 meses?', 'Distribución regional', 'Compartimentos en 3 meses'], false);
  // Simulador: solo Reducir compras al 50%
  await p.locator('[data-testid="stCheckbox"]', { hasText: 'Reducir compras' }).first().click(); await p.waitForTimeout(5000);
  const s = p.getByRole('slider').first(); await s.focus(); await s.press('ArrowRight'); await p.waitForTimeout(3000); await s.press('ArrowRight'); await p.waitForTimeout(7000);
  console.log('slider', await s.getAttribute('aria-valuenow'));
  await tomar('plan', ['simulador_reducir50', 'x'], ['¿Hacia dónde va el inventario en 3 meses?', 'Distribución regional'], false);
  await b.close();
})();
