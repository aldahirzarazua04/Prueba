# Casos hispanos (España, México, LatAm) de analítica predictiva / IA en inventario de moda + estadísticas de contexto

Nota metodológica: WebFetch falló por DNS en todos los dominios (analyticalways.com, mckinsey.com, chainstoreage.com, nextail.co, marketing4ecommerce.mx), así que los datos proceden de extractos de resultados de búsqueda (WebSearch) y no de la lectura completa de las páginas. Casi todos los resultados de casos son **autodeclarados por el proveedor (vendor-reported)**; no se encontró verificación independiente de ninguno. Fecha de investigación: octubre 2026.

## 1. ¿Qué pymes o medianas de moda en España/LatAm tienen resultados documentados con herramientas de forecasting/IA de inventario?

### Takeaway
El proveedor con más casos hispanos cuantificados de moda pyme/mediana es **Analyticalways** (Renatta&Go y Blue Banana en España; Shoulder en Brasil; cartera de calzado en México: Flexi, Charly, Birkenstock, Converse, Crocs, Batta, Ay Güey). Nextail tiene clientes españoles (Pepe Jeans, Amichi) pero sin cifras públicas por marca española; Datup, Singuli, Onebeat no arrojaron casos de moda hispana con cifras.

### Cited Findings

**Tabla de casos**

| Empresa | País | Tamaño | Problema | Herramienta / método | Resultados | Fuente | ¿Vendor? |
|---|---|---|---|---|---|---|---|
| Renatta&Go (moda femenina y accesorios) | España | Pyme/mediana; 26 puntos de venta | Ventas perdidas por rotura + overstock en tiendas | Analyticalways, módulo In-season (gestión de inventario/reposición con IA) | Sep 2022–sep 2023: −37% ventas perdidas; −31% overstock en tiendas; +3% "Design Variation"; impacto estimado 184 K€ por reducción de ventas perdidas y 118 K€ por reducción de promociones innecesarias | [Analyticalways – Renatta&Go](https://analyticalways.com/casos-de-exito-retail/moda/renattago/) | Sí |
| Blue Banana (moda/lifestyle DNVB) | España | Mediana; ~24 M€ ventas 2024, 48 puntos de venta a fin 2024 | Overstock y ventas perdidas en red física en expansión | Analyticalways (reposición/traspasos entre tiendas) | −6% overstock; −28% ventas perdidas; impacto en margen 490 K€; 150 K€ en ventas por traspasos anuales (sin fecha exacta del periodo en el extracto) | [Analyticalways – Blue Banana](https://analyticalways.com/casos-de-exito-retail/moda/bluebanana/); tamaño: [FashionUnited ES](https://fashionunited.es/noticias/empresas/blue-banana-cierra-ejercicio-disparando-ventas-un-24-por-ciento-hasta-los-24-millones-de-euros/2025010844769), [Merca2](https://www.merca2.es/2026/01/09/blue-banana-frenazo-inversores-2341972/) | Sí |
| Shoulder (moda femenina) | Brasil | Mediana (cadena de tiendas) | Overstock / ventas perdidas | Analyticalways (ROIvolution) | −31% overstock; +4 M USD por reducción de ventas perdidas; abrió 10 tiendas nuevas sin aumentar stock medio | [Analyticalways – Shoulder](https://analyticalways.com/casos-de-exito-retail/moda/shoulder/); [blog caso Shoulder](https://analyticalways.com/blog/casos-de-exito-es/caso-exito-shoulder-roivolution/) | Sí (fuente en portugués/español, no es país hispanohablante) |
| Castañer (calzado) | España | Mediana | Planificación y reposiciones | Analyticalways | Solo mención cualitativa, sin cifras en el extracto | [Analyticalways – Accesorios/relacionados](https://analyticalways.com/casos-de-exito-retail/accesorios/) | Sí |
| Hites (tienda departamental, incluye calzado/moda) | Chile | Grande | — | Analyticalways | Listado como cliente, sin cifras en extracto | [Analyticalways – casos](https://analyticalways.com/casos-de-exito-retail/accesorios/) | Sí |
| Flexi, Charly, Batta, Ay Güey (calzado/moda mexicanas) + Birkenstock, Converse, Crocs (operaciones en México) | México | Medianas/grandes (Flexi, Charly); Ay Güey es marca pyme | Qué comprar, dónde distribuir, cuándo reponer | Analyticalways (IA + consultoría; pronósticos LSTM con bandas de incertidumbre, reasignación de stock entre nodos; "la IA propone, el operador decide") | **Sin cifras por marca**. La empresa afirma genéricamente "reducir inventario hasta 40% y aumentar ventas hasta 25%" | [Ecosistema Startup – Analyticalways IA recorta 40%](https://ecosistemastartup.com/analyticalways-ia-recorta-40-inventario-en-retail-mexicano/); [Ecosistema Startup – hasta 40% menos inventario](https://ecosistemastartup.com/ia-en-retail-hasta-40-menos-inventario-y-25-mas-ventas/); [Revista Economía](https://www.revistaeconomia.com/lideres-del-retail-mexicano-se-reunen-en-ciudad-de-mexico-para-hablar-del-futuro-de-la-inteligencia-artificial-en-el-sector/) | Sí (evento organizado por el proveedor) |
| El Palacio de Hierro (grandes almacenes de lujo, moda) | México | Grande | Sobrantes y agotados por tienda | Planificación de inventario con datos/IA (presentado en AI Retail Night de Analyticalways, CDMX, ~200 directivos) | Sin cifras; cita de María Devesa Sanz: "Lo más importante es usar los datos para tomar mejores decisiones" | [Ecosistema Startup – AI Retail Night](https://ecosistemastartup.com/ai-retail-night-4-claves-de-ia-en-el-retail-mexicano/) | Evento del proveedor |
| Pepe Jeans | España | Grande/mediana internacional | Cobertura de stock en tienda | Nextail (predicción de demanda + reposición) | Cualitativo: Javier Figar (Pepe Jeans) afirma que la predicción de demanda permite reducir la cobertura en tienda y aumentar ventas; sin % publicado | [Nota de prensa Nextail (ES, PDF)](https://offers.nextail.co/hubfs/Press%20Releases/Word%20Economic%20Forum%20Announcement%20-%20Spanish.pdf); [Valencia Plaza](https://valenciaplaza.com/el-foro-economico-mundial-reconoce-a-nextail-como-pionero-tecnologico-por-impulsar-modelos-sostenibles-de-consumo) | Sí |
| Amichi | España | Pyme/mediana (cadena de moda) | — | Nextail | Solo mencionada como cliente, sin cifras | [Valencia Plaza – Nextail](https://valenciaplaza.com/nextail-retail) | Prensa |
| Librerías Gandhi (**no es moda**, referencia metodológica) | México | Mediana/grande | Excedentes y disponibilidad SKU | Onebeat (reposición/asignación diaria SKU-tienda con ML) | En 6 meses: −36% excedentes de inventario; disponibilidad media de SKU de 62% a 86%; −8% valor total de inventario en tienda | [Portal ERP México](https://portalerp.com/mx/noticia/librerias-gandhi-mejora-su-eficiencia-operativa-con-machine-learning) | Sí |

**Otros datos de proveedores (no hispanos, pero útiles como benchmark)**
- Nextail afirma que sus clientes ven ventas +5–10% y reducción de cobertura de stock en tienda del 30% en los primeros 30 días (afirmación de la empresa, 2018) — [Tech.eu](https://tech.eu/2018/06/27/spanish-startup-nextail-raises-10-million-for-its-intelligence-platform-for-fast-fashion-retailers/)
- Nextail–Guess: −7,5% cobertura de tienda, +5 pp venta a precio completo — [casestudies.com Guess](https://www.casestudies.com/company/nextail-labs/case-study/guess-boosts-full-price-sell-through-by-5pp-with-nextail-labs)
- Nextail–Gina Tricot: +9,6% rotación (sell-through), −13% roturas de stock, −50% tiempo de reposición — [casestudies.com Gina Tricot](https://www.casestudies.com/company/nextail-labs/case-study/gina-tricot-cuts-replenishment-time-by-50-with-nextail-labs)
- Nextail–Mountain Warehouse: +13 pp sell-through fin de temporada — [casestudies.com Mountain Warehouse](https://www.casestudies.com/company/nextail-labs/case-study/mountain-warehouse-boosts-end-of-season-sell-through-by-13pp-with-nextail-labs)
- Onebeat–Aramis Group (moda masculina, Brasil): +60% rotación de inventario (titular, sin detalle) — [casestudies.com Onebeat](https://www.casestudies.com/company/onebeat)
- Nextail fue reconocida como "Technology Pioneer" por el Foro Económico Mundial — [Valencia Plaza](https://valenciaplaza.com/el-foro-economico-mundial-reconoce-a-nextail-como-pionero-tecnologico-por-impulsar-modelos-sostenibles-de-consumo)

**Datup (Colombia)**: startup de Bogotá fundada en 2019, planificación de demanda e inventario con IA; ~2,8 M USD captados (AWS Generative AI Accelerator, Rockstart); en 2020 implementada en 10 empresas (BPO, industrial, salud) con despliegue en ~5 semanas. **No se encontraron casos de moda** — [Semana](https://www.semana.com/empresas-colombianas-que-desarrollan-soluciones-basadas-en-big-data/293213/); [StartUs Insights](https://www.startus-insights.com/innovators-guide/colombian-startups/); [CB Insights](https://www.cbinsights.com/compare/datup-vs-guac)

**Casos anónimos/dudosos (no usar como evidencia firme)**
- Blog Magokoro: "tienda de moda mexicana con 15 tiendas + online", forecasting IA desde julio 2025, −28% stock muerto, stockouts de 12% a 3%. Anónimo, sin fuente primaria, contenido de proveedor — [Magokoro](https://www.magokoro.mx/blog/ia-retail-tiendas-mexico-casos-exito)
- Zara 2022: 87% precisión de demanda y −20% sobrestock gracias a IA (citado por blog de UNIR, sin fuente primaria) — [UNIR](https://www.unir.net/revista/ingenieria/reto-prever-demanda-black-friday-navidad/)
- Revista Negocios: pymes españolas con IA logran −20–35% sobrestock y −15–25% roturas (sin fuente identificada) — [Revista Negocios](https://revistanegocios.es/como-usar-ia-aumentar-ventas-negocio-2026/)

### Inferences
- Renatta&Go es el mejor caso "pyme española de moda" con números: tamaño claro (26 tiendas), periodo definido (12 meses), varios KPI y su traducción a euros. Blue Banana es el mejor caso de marca mediana española conocida.
- Los resultados típicos declarados por proveedores para moda se agrupan en: −6% a −31% overstock, −13% a −37% roturas/ventas perdidas, +5–13 pp sell-through. Útil como rango orientativo, siempre marcándolo como vendor-reported.
- En México, la adopción documentada está concentrada en calzado (Flexi, Charly, Batta), coherente con el clúster de León/Guanajuato, pero no hay cifras públicas por marca.
- Que Blue Banana haya mostrado frenazo y caída de márgenes en 2025 (Merca2) indica que la optimización de inventario no compensa por sí sola problemas de costes de expansión — conviene matizar si se usa como caso.

### Gaps
- No se pudo leer íntegra ninguna ficha de caso (WebFetch falló), por lo que no se verificó la metodología de cálculo de los % de Analyticalways.
- Discrepancia sobre el origen de Analyticalways: Ecosistema Startup la describe como "compañía francesa fundada en 2015"; por conocimiento previo (no verificado aquí) se la asocia a Valencia, España. Verificar.
- No se encontraron casos cuantificados en moda hispana para Datup, Singuli, Intuendi, Woodmac u Onebeat.
- No hay casos de moda con cifras en Colombia, Perú, Argentina o Chile (más allá de la mención de Hites).
- Nextail: no se encontró un caso público con % para una marca española (Pepe Jeans, Amichi).

## 2. ¿Qué resultados cuantificados obtuvieron?

### Takeaway
Ver tabla anterior. Resumen: Renatta&Go −37% ventas perdidas y −31% overstock (≈302 K€ de impacto estimado); Blue Banana −6% overstock, −28% ventas perdidas, +490 K€ margen; Shoulder −31% overstock y +4 M USD; Gandhi (no moda, México) −36% excedentes y disponibilidad 62%→86%. Todo autodeclarado por el proveedor.

### Cited Findings
- Renatta&Go: −37% ventas perdidas, −31% overstock en tiendas, 184 K€ + 118 K€ de impacto (sep 2022–sep 2023) — [Analyticalways](https://analyticalways.com/casos-de-exito-retail/moda/renattago/)
- Blue Banana: −6% overstock, −28% ventas perdidas, 490 K€ margen, 150 K€ ventas por traspasos anuales — [Analyticalways](https://analyticalways.com/casos-de-exito-retail/moda/bluebanana/)
- Shoulder: −31% overstock, +4 M USD por menos ventas perdidas, 10 tiendas nuevas sin subir stock medio — [Analyticalways](https://analyticalways.com/casos-de-exito-retail/moda/shoulder/)
- Analyticalways (genérico, México): hasta −40% inventario y +25% ventas — [Ecosistema Startup](https://ecosistemastartup.com/analyticalways-ia-recorta-40-inventario-en-retail-mexicano/)
- Librerías Gandhi (Onebeat): −36% excedentes, disponibilidad SKU 62%→86%, −8% valor inventario en tienda, en 6 meses — [Portal ERP](https://portalerp.com/mx/noticia/librerias-gandhi-mejora-su-eficiencia-operativa-con-machine-learning)
- Nextail (genérico): ventas +5–10%, −30% cobertura en 30 días — [Tech.eu](https://tech.eu/2018/06/27/spanish-startup-nextail-raises-10-million-for-its-intelligence-platform-for-fast-fashion-retailers/)

### Inferences
- Para una pyme, la métrica más comunicable es "ventas perdidas recuperadas en €" y "% overstock en tienda", que son las que reporta Analyticalways.

### Gaps
- Ningún caso con auditoría independiente o datos en cuentas anuales.
- No se encontraron cifras de exactitud de inventario (inventory accuracy, p. ej. RFID) en pymes de moda hispanas.

## 3. Cifras de contexto: overstock y distorsión de inventario en moda

### Takeaway
State of Fashion 2025 (BoF–McKinsey) estima 2.500–5.000 millones de prendas excedentes en 2023 (70.000–140.000 M USD); IHL Group cifra la distorsión de inventario global (roturas + excesos) en ~1,77 billones USD (≈6,5% de ventas), con ~1,2 billones por roturas y ~562–572 mil millones por excesos. Antes de la pandemia solo ~60% de prendas se vendía a precio completo.

### Cited Findings
- State of Fashion 2025: 2,5–5 mil millones de artículos excedentes en 2023, valorados en 70–140 mil millones USD — [GoCirculaire (resumen SoF 2025)](https://journal.gocirculaire.com/redefining-responsibility-sustainability-insights-from-the-state-of-fashion-2025/); [CFDA](https://cfda.com/resources/sustainability-resource-hub/library-lexicon-annex/the-state-of-fashion-report-2025-mckinsey-company-and-bof-insights/); [McKinsey DE nota de prensa](https://www.mckinsey.com/de/news/presse/2024-11-11-state-of-fashion-2025) (fuentes secundarias; no se leyó el PDF original)
- SoF 2025 señala la reducción de overstock y el uso de datos/IA en planificación, precios y devoluciones como prioridades — [Le New Black](https://lenewblack.com/en/blog/the-state-of-fashion-2025_2393)
- Pre-pandemia, solo ~60% de las prendas se vendía a precio completo (BoF–McKinsey, 2021) — [BoF](https://www.businessoffashion.com/reports/retail/the-year-ahead-less-is-more-changing-consumer-behaviour-brands-profitability-strategy); [McKinsey charts](https://www.mckinsey.com/featured-insights/week-in-charts/for-the-fashion-industry-and-fashionistas-everywhere-less-is-the-new-more)
- McKinsey: inventarios de retailers en EE. UU. subieron 78 mil millones USD hasta ~740 mil millones en 2022 (no específico de moda) — [McKinsey](https://mckinsey.com.br/industries/retail/our-insights/thinking-beyond-markdowns-to-tackle-retails-inventory-glut)
- IHL Group (estudio 2023): distorsión total 1,77 billones USD, −172 mil millones vs año anterior; roturas 68,2% (1,2 billones), excesos 31,8% (562 mil millones); proveedores principal causa (418 mil millones); robo/ORC 379 mil millones; ≈6,5% de ventas retail globales — [Chain Store Age](https://chainstoreage.com/study-global-retail-losses-due-inventory-distortion-hit-177-trillion); [IHL](https://www.ihlservices.com/product/fixing-inventory-distortion-whos-winning-whos-failing-whats-working/)
- Otra página IHL cita 1,2 billones roturas y 572 mil millones excesos (edición posterior); IHL indica que existe un estudio 2026 — [IHL](https://www.ihlservices.com/?p=40466)
- Estimaciones secundarias (no verificadas en McKinsey): 30–40% del inventario de ropa en EE. UU. se vende con descuento; ~500 mil millones USD destruidos al año por sobreproducción y rebajas — [Wharton Baker Retail](https://bakerretail.wharton.upenn.edu/news/hitting-the-mark-why-markdowns-matter-more-than-ever/); [ProfitPeak](https://profitpeak.io/blog/the-inventory-decisions-that-cost-fashion-brands-the-most-margin)
- Dead stock 20–30% del inventario en moda/deporte; write-offs formales 1–10% — [Eightx](https://eightx.co/blog/average-dead-stock-markdown-rate-by-vertical) (blog, no académico)
- Inventario muerto cuesta hasta 50 mil millones USD/año al retail en EE. UU. — [Kaizen Institute](https://kaizen.com/es/insights-es/reset-fashion-de-stock-muerto-a-personalizacion-total/)
- México: Liverpool vio su inventario subir 15,8% y su margen caer 2,2 puntos al debilitarse el consumo de moda — [Modaes](https://www.modaes.com/empresas/liverpool-pierde-impulso-en-moda-puede-el-ecommerce-y-el-credito-salvar-el-gran-almacen)

### Inferences
- El dato más sólido y citable es SoF 2025 (2,5–5 mil millones de prendas / 70–140 mil millones USD) e IHL (1,77 billones; roturas > excesos). El hecho de que las roturas pesen más que los excesos en IHL refuerza el mensaje "desajuste stock-demanda", no solo "exceso".

### Gaps
- Las cifras IHL son para todo el retail, no solo moda; no se obtuvo el desglose por "soft goods/apparel".
- No se verificó la cifra de cifras del estudio IHL 2026.
- El "hasta 40% de producción no vendida" circula sin fuente primaria; no usar.
- Cifra de "87.000 millones de pesos de sobrestock en México según INEGI" (blog Magokoro) no verificada — descartar.

## 4. Programas públicos de apoyo a pymes (relevante)

### Takeaway
En España, Kit Digital financió soluciones de "gestión de procesos" (que incluyen inventario) con bonos de 2.000–12.000 € (segmentos I–III) y 25.000/29.000 € para medianas (IV y V); las convocatorias cerraron en 2025. En México no hay un programa público específico de inventario/IA; existen iniciativas de digitalización y formación.

### Cited Findings
- Kit Digital: bono de 2.000 a 12.000 € según tamaño/segmento (pymes y autónomos); categoría "gestión de procesos" cubre ERP/planificación y procesos de inventario con trazabilidad — [Billin](https://www.billin.net/?p=29019); [Cegid](https://www.cegid.com/ib/es/kit-digital-ayudas-subvenciones-pymes-autonomos/categoria-gestion-procesos/); [La Moncloa](https://www.lamoncloa.gob.es/serviciosdeprensa/notasprensa/asuntos-economicos/paginas/2023/280223-como-solicitar-kit-digital.aspx)
- Segmentos IV (50–<100 empleados, 25.000 €) y V (100–<250, 29.000 €): plazo 12 dic 2024 – 30 jun 2025; segmentos I–III cerraban 31 oct 2025 — [Acelerapyme Soria (nota Red.es)](https://acelerapyme.dipsoria.es/storage/2024/12/NdP-Kit-Digital-para-medianas-empresas-1.pdf); [Cecobi](https://www.cecobi.es/wp-content/uploads/2024/12/CIRCULAR-89.-KIT-DIGITAL-NUEVOS-SEGMENTOS.pdf)
- México: "PyMEs Digitales" (Secretaría de Economía + Microsoft) con autodiagnóstico, catálogo de soluciones y financiación (plataforma MPYMEX) — [Cluster Industrial](https://clusterindustrial.com.mx/secretaria-de-economia-y-microsoft-mexico-impulsaran-desarrollo-de-mipymes/)
- México: Secretaría de Economía + AWS para formar a 450.000 personas en IA en 3 años (2025), con foco en pymes — [IT Sitio](https://www.itsitio.com/mx/?p=179548)
- México: "Crece tu mipyme con pagos digitales" (piloto dic 2025, 700.000 comercios; 1 millón de mipymes en 2026) — [DPL News](https://dplnews.com/?p=299351)
- Chile: programa "Digitaliza tu Pyme" (mencionado, no detallado) — [Dipres](https://www.dipres.gob.cl/597/articles-244199_doc_pdf.pdf)

### Inferences
- Para una pyme española en oct 2026, Kit Digital probablemente ya no está abierto (cerró 2025); verificar si hay prórroga o programas autonómicos/Acelera pyme sucesores.

### Gaps
- No se verificó si existe una nueva convocatoria de Kit Digital o programa sucesor en 2026.
- No se encontraron programas públicos en México/LatAm específicos para software de previsión de demanda o inventario.
