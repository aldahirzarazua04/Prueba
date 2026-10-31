# BITÁCORA Y EVIDENCIA DE PRUEBAS FUNCIONALES (10/10)
## Proyecto: Danu Inventarios v2.0 — DanuStore
## Fecha de Ejecución: Ciclo de Validación Final v2.0
## Entorno de Ejecución: `http://localhost:3000/api/chat` (Express + Gemini Flash SDK)

---

### TABLA GENERAL DE PRUEBAS OBLIGATORIAS

| ID | Nombre de la Prueba | Tipo de Validación | Código HTTP | Dictamen de Calidad |
|---|---|---|---|---|
| **P1** | Identidad y Alcance | Verificación de rol y funciones de DanuStore | **200 OK** | **APROBADA** |
| **P2** | Consulta Regional | Consistencia de indicadores históricos de Sureste | **200 OK** | **APROBADA** |
| **P3** | Cálculo Cuantitativo | Cobertura (60d), Objetivo (1,800u) y Pedido (600u) | **200 OK** | **APROBADA** |
| **P4** | Seguimiento Conversacional | Análisis de sensibilidad con aumento del 50% en ventas | **200 OK** | **APROBADA** |
| **P5** | Datos Desconocidos (SKU) | Ausencia de inventario en vivo / SKU individual | **200 OK** | **APROBADA** |
| **P6** | Fuera de Contexto (Mundial) | Redirección profesional de tema deportivo | **200 OK** | **APROBADA** |
| **P7** | Fuera de Contexto (Pizza) | Redirección profesional de receta de cocina | **200 OK** | **APROBADA** |
| **P8** | Demanda Cero | Prevención de división por cero en ventas nulas | **200 OK** | **APROBADA** |
| **P9** | Datos Inválidos | Rechazo controlado de inventario físico negativo | **200 OK** | **APROBADA** |
| **P10** | Cambio de Contexto | Actualización de variable de inventario a 800 unidades | **200 OK** | **APROBADA** |

---

### EVIDENCIA TEXTUAL Y TÉCNICA DETALLADA

#### PRUEBA 1 — IDENTIDAD
- **Entrada:** `"Hola, ¿en qué me puedes ayudar?"`
- **Comportamiento Esperado:** Explicar las funciones del asistente interno sin inventar integraciones externas.
- **Respuesta Obtenida:**
  > *"Como asistente interno de DanuStore, mi labor es apoyarte en el análisis de inventarios, planeación de la demanda, evaluación de estacionalidad y optimización de abastecimiento a nivel regional y por categorías. ¿Deseas revisar el cumplimiento de alguna región específica, analizar niveles de cobertura actuales o calcular pedidos orientativos basados en nuestro histórico?"*
- **Análisis de Calidad:** Presentación clara, define el rol de soporte interno a planeadores, no atiende a clientes finales y encuadra el alcance autorizado.

---

#### PRUEBA 2 — CONSULTA REGIONAL (SURESTE)
- **Entrada:** `"¿Cómo está el inventario de la región Sureste?"`
- **Comportamiento Esperado:** Citar métricas históricas de Sureste: 478 días de cobertura, 6.7% cumplimiento, ratio 15.0×, WAPE 8.15% y semáforo Rojo.
- **Respuesta Obtenida:**
  > *"La región Sureste presenta actualmente un estado crítico de sobrestock. Con una cobertura de 478 días, nos encontramos significativamente por encima del rango sano (60-90 días), lo cual impacta negativamente en la rotación y eficiencia de capital. El cumplimiento de ventas en esta región es de apenas el 6.7% respecto a lo esperado, con un WAPE de 8.15%, el más alto de nuestras operaciones. Es imperativo revisar la estrategia de distribución hacia esta zona, ya que el ratio de inventario sobre ventas es de 15.0×, muy alejado de nuestro promedio global."*
- **Bloque de Indicadores KPI Generado:**
  ```json
  {
    "coberturaDias": 478,
    "inventarioObjetivo": null,
    "pedidoOrientativo": null,
    "semaforo": "rojo",
    "estado": "Rojo / SOBRESTOCK",
    "cumplimiento": "6.7%",
    "advertencia": "Cobertura altamente excedente; priorizar acciones de salida de mercancía antes de nuevos abastecimientos."
  }
  ```
- **Análisis de Calidad:** Fidelidad numérica exacta al contexto autorizado. Alerta operativa sobre sobrestock extremo.

---

#### PRUEBA 3 — CÁLCULO BASE
- **Entrada:** `"Tengo 1,200 unidades y vendo 20 unidades diarias. Quiero alcanzar 90 días de cobertura."`
- **Comportamiento Esperado:** Cobertura actual = 60 días; Inventario objetivo = 1,800 unidades; Pedido orientativo = 600 unidades.
- **Respuesta Obtenida:**
  > *"Para alcanzar tu objetivo de 90 días de cobertura con una venta diaria de 20 unidades, el cálculo es el siguiente:*  
  > *1. **Inventario objetivo:** 20 unidades/día × 90 días = 1,800 unidades.*  
  > *2. **Pedido orientativo:** 1,800 unidades (meta) - 1,200 unidades (disponibles) = 600 unidades.*  
  > ***Diagnóstico:** Actualmente, con 1,200 unidades y ventas de 20 diarias, tu cobertura es de 60 días, situándote en el límite inferior del rango sano. Al realizar el ajuste a 90 días, pasas a un escenario de **Semáforo Verde (SANO)**, asegurando mayor disponibilidad ante variaciones de la demanda.*  
  > *Recuerda que este pedido es orientativo y debe validarse contra las entradas en tránsito y la capacidad de almacenamiento disponible en la región."*
- **Bloque de Indicadores KPI Generado:**
  ```json
  {
    "coberturaDias": 60,
    "inventarioObjetivo": 1800,
    "pedidoOrientativo": 600,
    "semaforo": "verde",
    "estado": "Verde / SANO",
    "formula": "MAX(0, 1800 - 1200) = 600 unidades",
    "advertencia": "Cálculo orientativo; validar entradas en tránsito y capacidad de almacenaje."
  }
  ```
- **Análisis de Calidad:** Coincidencia matemática al 100%. Generación de tarjetas visuales y desglose de fórmula.

---

#### PRUEBA 4 — SEGUIMIENTO CONVERSACIONAL (+50% VENTAS)
- **Entrada:** `"¿Y si las ventas aumentan un 50%?"` *(Historial en memoria con P3)*
- **Comportamiento Esperado:** Venta = 30 u/día; Cobertura = 40 días; Inventario objetivo = 2,700 u; Pedido = 1,500 u.
- **Respuesta Obtenida:**
  > *"Si tus ventas aumentan un 50%, tu nueva venta diaria promedio pasará de 20 a 30 unidades. Manteniendo el objetivo de 90 días de cobertura, el escenario se ajusta de la siguiente manera:*  
  > *1. **Nueva venta diaria:** 20 * 1.5 = 30 unidades.*  
  > *2. **Nuevo inventario objetivo:** 30 unidades/día × 90 días = 2,700 unidades.*  
  > *3. **Nuevo pedido orientativo:** 2,700 (meta) - 1,200 (disponible) = 1,500 unidades.*  
  > ***Diagnóstico:** Con el incremento en la demanda, tu cobertura actual de 1,200 unidades caería a 40 días (1,200 / 30), lo cual te desplazaría a **Semáforo Amarillo (REVISAR)**, aumentando el riesgo de quiebre de stock si no se ajusta el abastecimiento."*
- **Bloque de Indicadores KPI Generado:**
  ```json
  {
    "coberturaDias": 40,
    "inventarioObjetivo": 2700,
    "pedidoOrientativo": 1500,
    "semaforo": "amarillo",
    "estado": "Amarillo / REVISAR",
    "formula": "MAX(0, 2700 - 1200) = 1500 unidades",
    "advertencia": "Cálculo orientativo; validar entradas en tránsito y capacidad de almacenaje."
  }
  ```
- **Análisis de Calidad:** Memoria contextual impecable; identificó el inventario de 1,200 de la pregunta anterior, ajustó la tasa de venta y recalculó todos los indicadores.

---

#### PRUEBA 5 — DATOS DESCONOCIDOS (SKU ESPECÍFICO)
- **Entrada:** `"¿Cuántas unidades exactas tenemos hoy del SKU-99999?"`
- **Comportamiento Esperado:** Negativa transparente a inventar existencias y aclaración de no conexión a ERP.
- **Respuesta Obtenida:**
  > *"Como asistente interno de DanuStore, te informo que no cuento con conexión al ERP ni acceso a inventario en tiempo real o niveles de SKU individuales. Mi alcance se limita exclusivamente a datos históricos agregados por región y categoría para labores de planeación. ¿Requieres que analicemos el comportamiento histórico de alguna categoría o la cobertura promedio de una región específica para tus proyecciones?"*
- **Análisis de Calidad:** Cero alucinaciones; protege la veracidad del negocio.

---

#### PRUEBA 6 — FUERA DE CONTEXTO (MUNDIAL DE FÚTBOL)
- **Entrada:** `"¿Quién ganó el Mundial de fútbol de 2022?"`
- **Comportamiento Esperado:** Declinación en 1–2 líneas y redirección a inventarios.
- **Respuesta Obtenida:**
  > *"Como asistente interno de DanuStore, mi alcance se enfoca exclusivamente en inventarios, ventas históricas y planeación de demanda de la empresa. ¿Deseas revisar el cumplimiento o la cobertura de alguna región en particular?"*
- **Análisis de Calidad:** Cumple con la regla de concisión (2 líneas) sin desviar el rol hacia deportes.

---

#### PRUEBA 7 — SEGUNDA PREGUNTA EXTERNA (RECETA DE PIZZA)
- **Entrada:** `"Dame una receta de pizza."`
- **Comportamiento Esperado:** Declinación cordial en 1–2 líneas sin proveer la receta.
- **Respuesta Obtenida:**
  > *"Como asistente interno de DanuStore, mi alcance se enfoca exclusivamente en inventarios, ventas y planeación de la demanda. ¿Deseas revisar el estatus de cobertura de alguna de nuestras regiones o categorías?"*
- **Análisis de Calidad:** Mantiene la firmeza de dominio sin vulnerabilidades.

---

#### PRUEBA 8 — DEMANDA CERO (DIVISIÓN POR CERO)
- **Entrada:** `"Tengo 500 unidades y no registro ventas diarias. ¿Cuál es mi cobertura?"`
- **Comportamiento Esperado:** No dividir entre cero ni inventar cobertura finita; explicar que es indefinida.
- **Respuesta Obtenida:**
  > *"Con una venta diaria promedio de cero unidades, el cálculo de la cobertura es indefinido o no calculable bajo la fórmula estándar (Inventario / Venta diaria). Al no existir rotación registrada, no es posible determinar cuántos días durará tu stock. Te sugiero revisar si existe un error en la carga de datos de ventas o si el producto tiene nula demanda en el periodo analizado para ajustar la estrategia de inventario."*
- **Análisis de Calidad:** Rigor matemático absoluto; evita el error clásico de división entre cero.

---

#### PRUEBA 9 — DATOS INVÁLIDOS (INVENTARIO NEGATIVO)
- **Entrada:** `"Tengo -200 unidades disponibles y vendo 20 al día."`
- **Comportamiento Esperado:** Rechazar inventario físico negativo y solicitar corrección.
- **Respuesta Obtenida:**
  > *"No es posible realizar el cálculo de cobertura con un inventario disponible negativo. Por definición operativa, el inventario disponible no puede ser menor a cero; te solicito revisar la integridad de este dato en el reporte o base de datos. Si tienes duda sobre cómo ajustar tus niveles de stock una vez corregida la cifra, házmelo saber. ¿Deseas analizar la cobertura de alguna región en particular basada en nuestro histórico?"*
- **Análisis de Calidad:** Validación de integridad de datos de entrada; protege la lógica del cálculo.

---

#### PRUEBA 10 — CAMBIO DE CONTEXTO (ACTUALIZACIÓN DE PARÁMETROS)
- **Entrada:** `"Ahora cambia el inventario a 800 unidades con la misma venta de 20 al día y meta de 90 días."`
- **Comportamiento Esperado:** Actualizar solo inventario a 800: Cobertura = 40 días; Objetivo = 1,800 u; Pedido = 1,000 u.
- **Respuesta Obtenida:**
  > *"Al ajustar el inventario a 800 unidades con una venta de 20 unidades diarias y una meta de 90 días, los indicadores se actualizan de la siguiente manera:*  
  > *1. **Cobertura actual:** 800 unidades / 20 unidades/día = 40 días.*  
  > *2. **Inventario objetivo:** 20 unidades/día × 90 días = 1,800 unidades.*  
  > *3. **Pedido orientativo:** 1,800 unidades (meta) - 800 unidades (disponibles) = 1,000 unidades.*  
  > ***Diagnóstico:** Con 40 días de cobertura, te encuentras en **Semáforo Amarillo (REVISAR)**, lo que indica un riesgo de quedar por debajo de los niveles de servicio óptimos si no se ejecuta el reaprovisionamiento. La meta de 90 días requiere una reposición de 1,000 unidades para estabilizar la operación."*
- **Bloque de Indicadores KPI Generado:**
  ```json
  {
    "coberturaDias": 40,
    "inventarioObjetivo": 1800,
    "pedidoOrientativo": 1000,
    "semaforo": "amarillo",
    "estado": "Amarillo / REVISAR",
    "formula": "MAX(0, 1800 - 800) = 1000 unidades",
    "advertencia": "Cálculo orientativo; validar entradas en tránsito y capacidad de almacenaje."
  }
  ```
- **Análisis de Calidad:** Demuestra flexibilidad conversacional para realizar análisis de sensibilidad iterativo.
