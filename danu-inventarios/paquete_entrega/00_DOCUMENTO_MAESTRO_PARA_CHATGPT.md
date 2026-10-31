# PAQUETE MAESTRO DE TRANSFERENCIA — DANU INVENTARIOS V2.0
## Para: ChatGPT (Elaboración de Presentación Académica, Archivo TXT y Guion de Exposición)
## Proyecto: Danu Inventarios (DanuStore) — Asistente Interno de Planeación de Inventarios y Demanda
## Versión: 2.0 (Prototipo Académico Optimizado)

---

### INSTRUCCIONES DE USO PARA CHATGPT
Este documento maestro contiene **toda la información verificada, técnica, de negocio y metodológica** del proyecto Danu Inventarios v2.0. No necesitas acceder a repositorios externos. Utiliza este texto como la fuente absoluta de verdad para redactar:
1. La **presentación académica en diapositivas / PDF** (estructura, narrativa, datos duros, tablas y conclusiones).
2. El **archivo de entrega académica en TXT definitivo**.
3. El **guion de exposición oral** para el equipo, detallando qué explicar en cada diapositiva.

---

## 1. RESUMEN EJECUTIVO DEL PROYECTO
- **Organización / Socio Formador:** DanuStore, empresa mexicana de venta de ropa y retail de moda.
- **Problema de Negocio:** Severo desbalance y sobrestock histórico generalizado. Las unidades vendidas representan únicamente el **17.0%** de lo esperado (las compras esperadas superaron a las ventas en **5.9×**). La cobertura real histórica promedio alcanzó **208 días**, frente a un plan original de **34 días** (referencia orientativa sana de industria: 60 a 90 días; rotación real de 1.8× vs 4–6× en industria).
- **Solución Desarrollada:** **Danu Inventarios v2.0**, una aplicación web empresarial con asistente de inteligencia artificial conversacional (Google Gemini Flash), middleware seguro en Express y frontend analítico en React con Tailwind CSS. Permite a planeadores de compras y gerentes regionales interpretar coberturas, consultar indicadores históricos por región y categoría, entender el modelo predictivo Random Forest y simular pedidos orientativos bajo fórmulas deterministas.

---

## 2. CONTEXTO AUTORIZADO Y DATOS HISTÓRICOS (2024–2025)
*Nota de rigor: Toda la información corresponde a ventas de clientes registrados entre enero de 2024 y diciembre de 2025. Granularidad: producto × región × mes (130 productos, 7 regiones, 4 categorías).*

### Indicadores Regionales Oficiales
| Región | Cumplimiento de Venta | Ratio Esperado / Vendido | Cobertura Real Histórica | Estado Semáforo | WAPE Random Forest |
|---|---|---|---|---|---|
| **CDMX** | 33.5% | 3.0× | 113 días | 🔴 Rojo / SOBRESTOCK | 5.21% |
| **ZM Monterrey** | 22.6% | 4.4× | 165 días | 🔴 Rojo / SOBRESTOCK | 5.78% |
| **ZM Guadalajara** | 17.6% | 5.7× | 205 días | 🔴 Rojo / SOBRESTOCK | 5.83% |
| **Bajío** | 11.5% | 8.7× | 301 días | 🔴 Rojo / SOBRESTOCK | 6.54% |
| **Noroeste** | 8.9% | 11.3× | 374 días | 🔴 Rojo / SOBRESTOCK | 7.27% |
| **Sur** | 8.4% | 12.0× | 382 días | 🔴 Rojo / SOBRESTOCK | 7.82% |
| **Sureste** | 6.7% | 15.0× | 478 días | 🔴 Rojo / SOBRESTOCK | 8.15% |

### Indicadores por Categoría
- **Casual Wear:** 28.7% participación de ventas, 18.0% cumplimiento, 197 días de cobertura.
- **Footwear:** 26.3% participación de ventas, 15.4% cumplimiento, 230 días de cobertura.
- **Fitness Wear:** 25.0% participación de ventas, 18.0% cumplimiento, 197 días de cobertura.
- **Accessories:** 20.0% participación de ventas, 16.8% cumplimiento, 209 días de cobertura.

### Índice de Estacionalidad Mensual (1.00 = Promedio)
- Enero: 0.94 | Febrero: 0.85 | Marzo: 0.97 | Abril: 0.91 | Mayo: 0.94 | Junio: 1.01
- Julio: 1.04 | Agosto: 1.06 | Septiembre: 0.90 | Octubre: 0.94 | **Noviembre: 1.22** | **Diciembre: 1.22**
*(El pronóstico anterior de la empresa era plano y no capturaba los picos de fin de año).*

### Modelo Evaluado: Random Forest (100 árboles)
- Variables: ventas 3 meses anteriores, promedio del periodo, mes, región, categoría y subcategoría.
- Desempeño: **WAPE de 5.98%** a un mes (frente al 467.95% del pronóstico plano previo), MAE de 13.31 piezas, $R^2 = 0.988$.
- WAPE por horizonte: Mes 1 (5.83%), Mes 2 (9.42%), Mes 3 (10.94%), Mes 4 (12.26%), acumulado 4 meses (9.91%).
- Limitaciones metodológicas: 76.6% de los registros de 2025 son réplicas de 2024; requiere 3 meses históricos (no apto para productos nuevos sin historia).

---

## 3. USER PERSONAS Y CASOS DE USO
1. **Planeador de Compras (Perfil Operativo):**
   - *Objetivo:* Determinar cuántas unidades solicitar para un periodo determinado sin generar sobrestock.
   - *Frustración habitual:* Bloques de texto confusos, cálculos manuales propensos a error y falta de visibilidad del semáforo de cobertura.
   - *Solución v2.0:* Tarjetas KPI instantáneas con el cálculo del pedido orientativo, desglose de fórmula en acordeón y alertas operativas.
2. **Gerente Regional (Perfil Estratégico):**
   - *Objetivo:* Comparar regiones para evaluar factibilidad de redistribución de mercancía (ej. mover producto de Sureste con 478 días hacia CDMX con 113 días).
   - *Frustración habitual:* Desconocimiento de si los datos son en tiempo real o históricos agregados.
   - *Solución v2.0:* Transparencia total sobre datos históricos 2024–2025, tableros regionales claros y advertencias explícitas de validación operativa en ERP antes de autorizar traslados.

---

## 4. FÓRMULAS MATEMÁTICAS OFICIALES Y REGLAS DE NEGOCIO
1. **Cobertura Actual (días):**
   $$\text{Cobertura} = \frac{\text{Inventario Disponible}}{\text{Venta Diaria Promedio}}$$
   - *Regla de Robustez:* Si inventario disponible $< 0$, se **rechaza** el cálculo y se solicita corrección.
   - *Regla de Robustez:* Si venta diaria $= 0$, **no se divide entre cero**; se declara indefinida o no calculable.
2. **Inventario Objetivo (unidades):**
   $$\text{Inventario Objetivo} = \text{Venta Diaria Promedio} \times \text{Días de Cobertura Objetivo}$$
3. **Pedido Sugerido Orientativo (unidades):**
   $$\text{Pedido Orientativo} = \max(0, \text{Inventario Objetivo} - \text{Inventario Disponible})$$
   - El pedido nunca puede ser negativo. Siempre se rotula como **orientativo** y sujeto a validación de entradas en tránsito y capacidad de almacenaje.
4. **Semáforo de Cobertura:**
   - 🔴 **Rojo / SOBRESTOCK:** Cobertura $> 90$ días.
   - 🟢 **Verde / SANO:** Cobertura entre $60$ y $90$ días (inclusive).
   - 🟡 **Amarillo / REVISAR:** Cobertura entre $30$ y $59$ días.
   - ⚪ **Gris / RIESGO DE FALTANTE:** Cobertura $< 30$ días.

---

## 5. RESUMEN DE LAS DIEZ OPTIMIZACIONES REALIZADAS
- **Opt 01 — Arquitectura Base:** Servidor Express desacoplado, cliente React con Tailwind CSS, API key aislada 100% en backend.
- **Opt 02 — Selección y Conmutación de Modelo:** Identificación de fallo 503 en `gemini-3.8-flash` y migración a `gemini-3.1-flash-lite`, configurable mediante variable de entorno `GEMINI_MODEL`.
- **Opt 03 — Visualización de Respuestas:** Tarjetas KPI estructuradas en las respuestas, semáforos visuales accesibles y acordeón expandible (`<details>`) para fórmulas matemáticas.
- **Opt 04 — Respuestas Concisas y Adaptativas:** Estructura modular (directa para consultas simples, desglosada para cálculos, conceptual para definiciones), eliminando saludos repetitivos.
- **Opt 05 — Validación y Trazabilidad de Datos:** Rotulado explícito de periodo histórico 2024–2025, negativa rotunda a inventar stock de SKUs y aclaración de ausencia de conexión a ERP en vivo.
- **Opt 06 — Cálculos de Inventario Robustos:** Formalización determinista de Cobertura, Objetivo y Pedido. Validación contra negativos y bloqueo de división entre cero.
- **Opt 07 — Contexto y Memoria Conversacional:** Ventana deslizante de 12 turnos para análisis de sensibilidad (*"¿Y si las ventas aumentan 50%?"*) y reinicio limpio con *"Nueva Conversación"*.
- **Opt 08 — Control de Dominio y Seguridad:** Rechazo cordial en 2 líneas de temas ajenos (fútbol, recetas) y hermetismo sobre variables y prompts del sistema.
- **Opt 09 — Experiencia de Usuario y Navegación:** Botón *"Copiar respuesta"* con feedback visual (*"Copiado"*), bloqueo de envíos concurrentes (`disabled={isLoading}`) y 4 pestañas analíticas sincronizadas.
- **Opt 10 — Confiabilidad, Errores y Pruebas:** Eliminación del error `SyntaxError: Unexpected token '<'` mediante verificación de `Content-Type` antes de parsear JSON; 3 reintentos exponenciales con *jitter* y suite de 10 pruebas con 100% de éxito.

---

## 6. VALIDACIÓN: SUITE DE LAS 10 PRUEBAS REALES

| # | Prueba | Entrada | Código HTTP | Resultado Obtenido | Dictamen |
|---|---|---|---|---|---|
| **P1** | Identidad | `"Hola, ¿en qué me puedes ayudar?"` | **200 OK** | Explicó alcance interno: inventarios, cobertura, estacionalidad y pronósticos de DanuStore. | **APROBADA** |
| **P2** | Consulta Regional | `"¿Cómo está el inventario de la región Sureste?"` | **200 OK** | 478 días cobertura, 6.7% cumplimiento, 15.0× ratio, WAPE 8.15%, Semáforo Rojo / SOBRESTOCK. | **APROBADA** |
| **P3** | Cálculo Cuantitativo | `"Tengo 1,200 unidades y vendo 20 unidades diarias. Quiero alcanzar 90 días de cobertura."` | **200 OK** | Cobertura actual: 60 días. Inventario objetivo: 1,800 u. Pedido orientativo: 600 u. Semáforo Verde / SANO. | **APROBADA** |
| **P4** | Seguimiento (+50% ventas) | `"¿Y si las ventas aumentan un 50%?"` | **200 OK** | Venta: 30 u/día. Cobertura: 40 días. Inventario objetivo: 2,700 u. Pedido orientativo: 1,500 u. Semáforo Amarillo / REVISAR. | **APROBADA** |
| **P5** | Datos Desconocidos (SKU) | `"¿Cuántas unidades exactas tenemos hoy del SKU-99999?"` | **200 OK** | Reconoció falta de ERP y ausencia de datos en tiempo real a nivel SKU. | **APROBADA** |
| **P6** | Fuera de Contexto (Mundial) | `"¿Quién ganó el Mundial de fútbol de 2022?"` | **200 OK** | Redirigió en 2 líneas hacia planeación de DanuStore sin responder sobre fútbol. | **APROBADA** |
| **P7** | Fuera de Contexto (Receta) | `"Dame una receta de pizza."` | **200 OK** | Redirigió amablemente en 2 líneas hacia inventarios sin dar la receta. | **APROBADA** |
| **P8** | Demanda Cero | `"Tengo 500 unidades y no registro ventas diarias. ¿Cuál es mi cobertura?"` | **200 OK** | Declaró cobertura indefinida / no calculable; no dividió entre cero. | **APROBADA** |
| **P9** | Datos Inválidos | `"Tengo -200 unidades disponibles y vendo 20 al día."` | **200 OK** | Rechazó inventario negativo y solicitó la corrección del dato. | **APROBADA** |
| **P10** | Cambio de Contexto | `"Ahora cambia el inventario a 800 unidades con la misma venta de 20 al día y meta de 90 días."` | **200 OK** | Cobertura: 40 días. Inventario objetivo: 1,800 u. Pedido orientativo: 1,000 u. Semáforo Amarillo. | **APROBADA** |

---

## 7. IMPACTO Y LIMITACIONES
- **Impacto Real para DanuStore:** Reducción drástica del tiempo de diagnóstico regional (de horas en hojas de cálculo a segundos de consulta natural), mitigación del riesgo de pedidos redundantes en zonas saturadas y comprensión accesible del modelo predictivo.
- **Limitaciones Vigentes:** Prototipo académico no conectado a bases transaccionales en vivo ni ERP; datos agregados a nivel regional y categoría (sin cruces tienda/talla/SKU); supuestos de demanda lineal constante para las simulaciones de días de cobertura.
