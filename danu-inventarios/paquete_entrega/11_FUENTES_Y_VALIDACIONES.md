# FUENTES DE DATOS, TRAZABILIDAD Y CHECKLIST DE VALIDACIÓN
## Proyecto: Danu Inventarios v2.0 — DanuStore

---

## 1. Tabla Maestra de Fuentes de Datos Autorizadas

Todas las métricas y cifras cuantitativas utilizadas por el asistente conversacional proceden del contexto de investigación autorizado de DanuStore. Ninguna de estas cifras ha sido inventada o modificada:

### A. Indicadores Agregados de la Empresa (2024–2025)
- **Periodo Autorizado:** 1 de enero de 2024 al 31 de diciembre de 2025.
- **Población Objetivo:** Únicamente compras registradas de clientes identificados en el programa de lealtad.
- **Cumplimiento Global de Ventas:** $17.0\%$ ($\frac{\text{Unidades Vendidas}}{\text{Unidades Esperadas}} \times 100$).
- **Razón Esperado / Vendido:** $\approx 5.9\times$.
- **Cobertura Real Histórica:** $\approx 208\text{ días}$.
- **Cobertura Planeada Original:** $34\text{ días}$.
- **Rotación Anual Real:** $\approx 1.8\text{ veces al año}$.
- **Referencia Sana de Industria Retail:** $4.0\text{ a }6.0\text{ veces al año}$.
- **Rango de Cobertura Sana Aceptado:** $60\text{ a }90\text{ días}$.

### B. Cifras Oficiales por Región
1. **CDMX:** 33.5% cumplimiento | 3.0× ratio | 113 días cobertura | WAPE 5.21%.
2. **ZM Monterrey:** 22.6% cumplimiento | 4.4× ratio | 165 días cobertura | WAPE 5.78%.
3. **ZM Guadalajara:** 17.6% cumplimiento | 5.7× ratio | 205 días cobertura | WAPE 5.83%.
4. **Bajío:** 11.5% cumplimiento | 8.7× ratio | 301 días cobertura | WAPE 6.54%.
5. **Noroeste:** 8.9% cumplimiento | 11.3× ratio | 374 días cobertura | WAPE 7.27%.
6. **Sur:** 8.4% cumplimiento | 12.0× ratio | 382 días cobertura | WAPE 7.82%.
7. **Sureste:** 6.7% cumplimiento | 15.0× ratio | 478 días cobertura | WAPE 8.15%.

### C. Cifras Oficiales por Categoría
1. **Casual Wear:** 28.7% participación en ventas | 18.0% cumplimiento | 197 días cobertura.
2. **Footwear:** 26.3% participación en ventas | 15.4% cumplimiento | 230 días cobertura.
3. **Fitness Wear:** 25.0% participación en ventas | 18.0% cumplimiento | 197 días cobertura.
4. **Accessories:** 20.0% participación en ventas | 16.8% cumplimiento | 209 días cobertura.

### D. Índice de Estacionalidad de Ventas (Base 1.00 = Mes Promedio)
- Enero: `0.94`
- Febrero: `0.85`
- Marzo: `0.97`
- Abril: `0.91`
- Mayo: `0.94`
- Junio: `1.01`
- Julio: `1.04`
- Agosto: `1.06`
- Septiembre: `0.90`
- Octubre: `0.94`
- Noviembre: `1.22`
- Diciembre: `1.22`

### E. Métricas del Modelo Predictivo Random Forest (100 árboles)
- Evaluación: Septiembre a Diciembre de 2025.
- WAPE a un mes: `5.98%` (frente a `467.95%` del pronóstico plano previo).
- Comparativa XGBoost: `6.58%` WAPE.
- MAE (Error Medio Absoluto): `13.31 piezas`.
- Coeficiente $R^2$: `0.988`.
- WAPE Recursivo Mes 1: `5.83%`.
- WAPE Recursivo Mes 2: `9.42%`.
- WAPE Recursivo Mes 3: `10.94%`.
- WAPE Recursivo Mes 4: `12.26%`.
- WAPE Acumulado 4 meses: `9.91%`.
- Sesgo identificado: `76.6%` de registros 2025 son réplicas de 2024.

---

## 2. Checklist de Validación de las Diez Optimizaciones

| # | Optimización | Archivo / Componente de Implementación | Comprobación Técnica |
|---|---|---|---|
| **01** | Arquitectura Segura | `server.ts` | Clave API nunca enviada al navegador; proxy `/api/chat` en Node.js. |
| **02** | Resiliencia de Modelo | `server.ts` | Fallback a `gemini-3.1-flash-lite`, 3 reintentos con jitter y filtro transitorio. |
| **03** | Visualización (Tarjetas KPI) | `src/App.tsx` | Componente de tarjetas visuales, semáforo accesible y acordeón de fórmulas. |
| **04** | Respuestas Adaptativas | `server.ts` | Prompt estructurado por intención (saludo, cálculo, concepto). |
| **05** | Trazabilidad de Datos | `server.ts`, `src/App.tsx` | Rotulado de periodo 2024–2025 y negativa transparente ante SKUs en vivo. |
| **06** | Fórmulas Deterministas | `server.ts`, `src/App.tsx` | Rechazo de stock negativo, control de división entre cero y pedidos $\ge 0$. |
| **07** | Memoria Conversacional | `server.ts`, `src/App.tsx` | Ventana deslizante de 12 mensajes e historial aislado en *"Nueva Conversación"*. |
| **08** | Control de Dominio | `server.ts` | Declinación en 2 líneas de temas ajenos (fútbol, recetas) y protección de prompt. |
| **09** | UX y Accesibilidad | `src/App.tsx` | Botón copiar con estado, bloqueo de envíos concurrentes y navegación por pestañas. |
| **10** | Manejo de Errores | `src/App.tsx`, `server.ts` | Lectura de texto plano antes de JSON, eliminación de error `<` y suite de 10 pruebas. |

---

## 3. Declaración de Integridad Académica
- Las 10 pruebas documentadas en este paquete corresponden a ejecuciones reales realizadas contra el servidor en vivo en `http://localhost:3000/api/chat`.
- No se han simulado respuestas de la IA ni se han alterado los resultados numéricos para favorecer la evaluación.
- Las limitaciones del sistema (falta de ERP en vivo, granularidad agregada y supuestos de demanda lineal) están debidamente documentadas como restricciones metodológicas del prototipo.
