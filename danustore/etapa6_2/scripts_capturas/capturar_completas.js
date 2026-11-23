const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 5200 }, deviceScaleFactor: 2 });
  await p.goto('http://localhost:8504', { waitUntil: 'networkidle', timeout: 120000 });
  await p.waitForSelector('text=Movimiento de Inventario - DanuStore', { timeout: 240000 });
  await p.waitForTimeout(12000);
  const tabs = [['Resumen', '1_Resumen'], ['Plan de acción', '2_Plan_de_accion'], ['Diagnóstico', '3_Diagnostico'], ['Explorar', '4_Explorar']];
  for (const [t, f] of tabs) {
    await p.getByRole('tab', { name: t, exact: true }).click(); await p.waitForTimeout(8000);
    // altura real del contenido (pestaña visible + pie de página)
    const h = await p.evaluate(() => {
      const m = document.querySelector('[data-testid="stMain"]') || document.body;
      let max = 0; m.querySelectorAll('*').forEach(e => { if (e.offsetParent !== null) { const r = e.getBoundingClientRect(); if (r.height > 0 && r.bottom > max && r.bottom < 5200) max = r.bottom; } });
      return Math.ceil(max) + 30;
    });
    await p.screenshot({ path: `full_${f}.png`, clip: { x: 0, y: 0, width: 1600, height: Math.min(h, 5200) } });
    console.log(f, h);
  }
  await b.close();
})();
