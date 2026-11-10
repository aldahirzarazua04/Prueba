/* Utilidades compartidas de los tableros DanuStore: tokens de color, formatos, chips y ECharts. */
(function () {
  const D = window.DANU;
  const MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"];
  const REG_CORTO = {
    "Bajío": "Bajío", "Ciudad de México": "CDMX", "Noroeste": "Noroeste", "Sur": "Sur", "Sureste": "Sureste",
    "Zona Metropolitana de Guadalajara": "ZM Guadalajara", "Zona Metropolitana de Monterrey": "ZM Monterrey"
  };
  const CAT_ES = { "Accessories": "Accesorios", "Casual Wear": "Casual", "Fitness Wear": "Fitness", "Footwear": "Calzado" };

  function tok() {
    const cs = getComputedStyle(document.documentElement);
    const g = (n) => cs.getPropertyValue(n).trim();
    return {
      bg: g("--bg"), surface: g("--surface"), surface2: g("--surface-2"), line: g("--line"),
      ink: g("--ink"), ink2: g("--ink-2"), ink3: g("--ink-3"), accent: g("--accent"), accentSoft: g("--accent-soft"),
      s: [g("--s1"), g("--s2"), g("--s3")],
      seq: [g("--seq-1"), g("--seq-3"), g("--seq-5"), g("--seq-7")],
      lvl: [g("--good"), g("--warn"), g("--serious"), g("--crit")],
      fontBody: g("--font-body"), fontDisplay: g("--font-display")
    };
  }

  const nf0 = new Intl.NumberFormat("es-MX", { maximumFractionDigits: 0 });
  const nf1 = new Intl.NumberFormat("es-MX", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const fmt = {
    int: (v) => nf0.format(v),
    d1: (v) => nf1.format(v),
    pct: (v, d = 1) => (v * 100).toFixed(d) + "%",
    money: (v) => {
      const a = Math.abs(v);
      if (a >= 1e6) return "$" + nf1.format(v / 1e6) + " M";
      if (a >= 1e3) return "$" + nf0.format(v / 1e3) + " mil";
      return "$" + nf0.format(v);
    },
    month: (t) => { const [y, m] = D.dims.months[t].split("-"); return MESES[+m - 1] + " " + y; },
    monthShort: (t) => { const [y, m] = D.dims.months[t].split("-"); return MESES[+m - 1] + " " + y.slice(2); }
  };

  /* Chips de filtro. opts: {el, items:[{v,label,dot}], multi:false, value, onChange} */
  function chips(opts) {
    const el = opts.el; el.innerHTML = "";
    const lbl = document.createElement("span"); lbl.className = "lbl"; lbl.textContent = opts.label; el.appendChild(lbl);
    const all = { v: null, label: "Todas" };
    const btns = [];
    [all, ...opts.items].forEach((it) => {
      const b = document.createElement("button"); b.type = "button"; b.className = "chip";
      b.id = (opts.id || "f") + "-" + (it.v === null ? "all" : it.v);
      if (it.dot) { const d = document.createElement("span"); d.className = "dot"; d.style.background = it.dot; b.appendChild(d); }
      b.appendChild(document.createTextNode(it.label));
      b.addEventListener("click", () => opts.onChange(it.v === opts.get() ? null : it.v));
      btns.push([b, it.v]); el.appendChild(b);
    });
    return { sync() { const cur = opts.get(); btns.forEach(([b, v]) => b.setAttribute("aria-pressed", String(v === cur))); } };
  }

  /* Gráficas ECharts que se redibujan al cambiar el tema o el tamaño */
  const charts = [];
  function chart(id, build) {
    const el = document.getElementById(id);
    const c = echarts.init(el, null, { renderer: "canvas" });
    const entry = { c, build };
    charts.push(entry);
    return entry;
  }
  function drawAll() { const t = tok(); charts.forEach((e) => e.c.setOption(e.build(t), { notMerge: true })); }
  function drawOne(e) { e.c.setOption(e.build(tok()), { notMerge: true }); }
  window.addEventListener("resize", () => charts.forEach((e) => e.c.resize()));
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", drawAll);
  new MutationObserver(drawAll).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });

  /* Piezas de estilo comunes para los ejes y el tooltip */
  function base(t) {
    return {
      textStyle: { fontFamily: t.fontBody, color: t.ink2 },
      animationDuration: 300,
      tooltip: {
        backgroundColor: t.surface, borderColor: t.line, textStyle: { color: t.ink, fontSize: 12, fontFamily: t.fontBody },
        extraCssText: "box-shadow:0 4px 14px rgba(0,0,0,.12);border-radius:8px;"
      }
    };
  }
  function axis(t, extra) {
    return Object.assign({
      axisLine: { lineStyle: { color: t.line } }, axisTick: { show: false },
      axisLabel: { color: t.ink3, fontSize: 11 }, splitLine: { lineStyle: { color: t.line, opacity: 0.6 } },
      nameTextStyle: { color: t.ink3, fontSize: 11 }
    }, extra || {});
  }

  window.DanuUI = { D, MESES, REG_CORTO, CAT_ES, tok, fmt, chips, chart, drawAll, drawOne, base, axis };
})();
