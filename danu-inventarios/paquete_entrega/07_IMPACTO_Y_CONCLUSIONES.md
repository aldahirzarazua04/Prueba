# IMPACTO EN EL NEGOCIO, CONCLUSIONES Y LECCIONES TÉCNICAS
## Proyecto: Danu Inventarios v2.0 — DanuStore

---

## 1. Impacto y Beneficios Cuantificables para DanuStore

### A. Para la Organización (Nivel Estratégico)
1. **Mitigación del Riesgo de Capital Inmovilizado:** En una empresa donde el inventario promedio asciende a **208 días** (frente a los 60–90 días sanos), evitar órdenes innecesarias en regiones saturadas como Sureste (478 días) o Sur (382 días) protege directamente el flujo de efectivo y disminuye los costos financieros de almacenamiento.
2. **Visibilidad de la Estacionalidad Real:** Superar el pronóstico plano previo mediante la comprensión del índice estacional (picos de 1.22 en noviembre/diciembre y valles de 0.85 en febrero) previene el desabasto en el Buen Fin y el sobrestock en el primer trimestre.
3. **Cultura de Decisiones Basadas en Datos:** DanuStore pasa de compras intuitivas o aisladas a un marco de planeación asistido por IA, con trazabilidad rigurosa y respaldo en modelos de Machine Learning (Random Forest con 5.98% WAPE).

### B. Para los Usuarios Finales (Nivel Operativo)
- **Planeadores de Compras:** Reducción drástica del tiempo de cálculo manual. En lugar de tabular fórmulas en hojas de cálculo, el planeador obtiene la cobertura actual, el inventario objetivo y la orden sugerida en menos de 5 segundos, con validaciones automáticas que previenen pedidos negativos o divisiones entre cero.
- **Gerentes Regionales:** Capacidad inmediata de contrastar su zona contra el promedio nacional o contra regiones vecinas, facilitando justificaciones operativas para traslados y redistribución de producto hacia el centro del país.

---

## 2. Indicadores Clave para Medir el Éxito (KPIs del Proyecto)

Para evaluar el impacto de la implementación de Danu Inventarios en etapas de producción real, se proponen los siguientes indicadores:

1. **Días de Cobertura Promedio:** Meta de reducción gradual de los 208 días históricos actuales hacia la franja saludable de **75 ± 15 días** en un periodo de 12 meses.
2. **Rotación Anual del Inventario:** Incrementar la rotación de **1.8× al año** hacia el estándar de industria de **3.5× a 4.5× al año**.
3. **Porcentaje de Pedidos con Sobrestock:** Disminución en el número de órdenes de compra emitidas para SKUs o categorías que ya superen los 90 días de inventario en bodega.
4. **Tiempo de Análisis de Sensibilidad:** Reducción del tiempo requerido por los planeadores para simular escenarios de variación de demanda (+20%, +50%) de ~45 minutos por línea a menos de 2 minutos vía conversación.
5. **Tasa de Aceptación de Recomendaciones:** Porcentaje de sugerencias orientativas validadas positivamente por los responsables humanos de compras.

---

## 3. Retos Técnicos Reales y Soluciones Implementadas

Durante el desarrollo en Google AI Studio se enfrentaron tres incidentes técnicos de alta complejidad:

### Incidente 1: Saturación del Modelo (`HTTP 503 UNAVAILABLE`)
- **Desafío:** Las primeras consultas devolvían el error de infraestructura *"This model is currently experiencing high demand"* debido al tráfico del modelo `gemini-3.8-flash`.
- **Solución:** Se implementó una arquitectura resiliente con conmutación al modelo de alta disponibilidad **`gemini-3.1-flash-lite`**, reintentos exponenciales con *jitter* aleatorio y posibilidad de configuración mediante la variable de entorno `GEMINI_MODEL`.

### Incidente 2: Ruptura de Deserialización (`SyntaxError: Unexpected token '<'`)
- **Desafío:** Cuando el gateway de la nube (Nginx/Cloud Run) arrojaba una respuesta HTTP 502/503/504 en formato de página web HTML (`<!DOCTYPE html>...`), el frontend ejecutaba `await response.json()` de manera ciega, provocando que la aplicación colapsara con un error de sintaxis en JavaScript.
- **Solución:** Se implementó un **consumo defensivo de API** en `src/App.tsx`: primero se inspecciona la cabecera `Content-Type` y se lee el cuerpo como texto plano (`response.text()`); solo si es JSON se procesa con `JSON.parse()`. Si es HTML, se captura en silencio para diagnóstico y se muestra al usuario un mensaje cortés y profesional.

### Incidente 3: Alucinación de Existencias en Tiempo Real
- **Desafío:** Modelos de lenguaje sin restricciones suelen inventar cantidades exactas de stock o inventarios por tienda cuando el usuario formula preguntas directas como *"¿Cuántas playeras talla M hay en Mérida?"*.
- **Solución:** Se blindó el prompt del sistema con un **catálogo explícito de "Datos que NO posees"** y una política estricta de honestidad intelectual: el chatbot declara abiertamente que no tiene conexión a ERP ni inventarios en vivo y reconduce la consulta hacia las cifras históricas agregadas por región o categoría.

---

## 4. Conclusiones y Aprendizajes Demostrables

1. **La IA es un Asistente, no una Caja Negra Ejecutora:** En analítica empresarial, la IA no debe autorizar compras ni emitir pedidos automáticamente; su mayor valor reside en estructurar la información, advertir sobre riesgos de sobrestock y agilizar cálculos orientativos para la decisión humana.
2. **Defensividad en Todo el Stack:** En aplicaciones conectadas a LLMs, los errores transitorios y las respuestas inesperadas de infraestructura son inevitables. Diseñar clientes que toleren respuestas no-JSON y servidores con reintentos inteligentes es la diferencia entre un prototipo frágil y una aplicación empresarial confiable.
3. **El Diseño UI Transforma la Adopción:** Pasar de texto corrido a **Tarjetas KPI, Semáforos Visuales Accesibles y Acordeones Desplegables de Fórmulas** aumentó radicalmente la interpretabilidad de las respuestas para los perfiles de negocio.
