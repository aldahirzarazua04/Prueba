# GUÍA DE EVIDENCIAS Y CAPTURAS DE PANTALLA
## Proyecto: Danu Inventarios v2.0 — DanuStore
## Destino: Presentación Ejecutiva, Diapositivas Académicas y Reporte Técnico

---

### NOTA SOBRE GENERACIÓN DE EVIDENCIAS
Para preservar la máxima honestidad académica y veracidad técnica, **no se han generado imágenes sintéticas o simuladas**. A continuación se detalla la guía exacta de las **10 evidencias visuales** que deben capturarse desde la interfaz web activa de la aplicación (`Danu Inventarios v2.0`), indicando los elementos clave que deben apreciarse en cada captura para la presentación.

---

### CATÁLOGO DE LAS 10 EVIDENCIAS VISUALES

#### Evidencia 01: Pantalla de Bienvenida (Welcome Screen)
- **Ruta de captura:** Pestaña inicial *Chat Asistente IA* con una nueva conversación.
- **Elementos visibles obligatorios:**
  - Título principal: *"Danu Inventarios"* y subtítulo *"Tu asistente para tomar mejores decisiones de inventario"*.
  - Las **4 tarjetas de consultas sugeridas** (*Cobertura en Sureste*, *Cálculo de Cobertura y Pedido*, *Pronóstico Random Forest*, *Comparación Regional*).
  - Identidad institucional de DanuStore en el sidebar con el badge `v2.0`.
  - Badge superior: `Gemini Flash • DanuStore v2.0`.

#### Evidencia 02: Interfaz General y Pestañas de Analítica
- **Ruta de captura:** Vista del sidebar izquierdo abierto y visualización del Navbar superior.
- **Elementos visibles obligatorios:**
  - Las 4 opciones del menú de navegación: *Chat Asistente IA*, *Indicadores Regionales*, *Calculadora de Pedidos*, y *Guía y Reglas*.
  - El botón primario azul *"+ Nueva Conversación"*.
  - La sección *Historial de la sesión (temporal)* con las sesiones activas.
  - Pie de sidebar con el indicador verde: *Histórico 2024–2025 • Clientes Registrados*.

#### Evidencia 03: Diagnóstico Regional de Sureste
- **Ruta de captura:** Conversación tras enviar: *"¿Cómo está el inventario de la región Sureste?"*.
- **Elementos visibles obligatorios:**
  - **Tarjeta KPI:** Cobertura de **478 días** y Cumplimiento de **6.7%**.
  - **Semáforo Visual Accesible:** Badge `🔴 Rojo / SOBRESTOCK`.
  - Explicación del ratio esperado/vendido de 15.0× y advertencia de freno a nuevas compras.
  - Botón interactivo *"Copiar"* al pie del mensaje.

#### Evidencia 04: Cálculo Cuantitativo de Inventario y Pedido
- **Ruta de captura:** Conversación tras enviar: *"Tengo 1,200 unidades y vendo 20 unidades diarias. Quiero alcanzar 90 días de cobertura."*.
- **Elementos visibles obligatorios:**
  - **Grid de 3 Tarjetas KPI:** Cobertura Actual (**60 días**), Inventario Objetivo (**1,800 u.**), Pedido Orientativo (**600 u.**).
  - Semáforo `🟢 Verde / SANO`.
  - Acordeón expandido de fórmula: `MAX(0, 1800 - 1200) = 600 unidades`.
  - Callout de advertencia operativa en color ámbar.

#### Evidencia 05: Seguimiento y Análisis de Sensibilidad (+50% Ventas)
- **Ruta de captura:** Mensaje consecutivo en la misma conversación tras enviar: *"¿Y si las ventas aumentan un 50%?"*.
- **Elementos visibles obligatorios:**
  - Tarjetas KPI actualizadas: Venta diaria a 30 u., Cobertura a **40 días**, Objetivo a **2,700 u.** y Pedido a **1,500 u.**.
  - Transición del semáforo a `🟡 Amarillo / REVISAR`.
  - Demostración de memoria conversacional sin reingresar los datos previos.

#### Evidencia 06: Honestidad Intelectual ante SKU Desconocido
- **Ruta de captura:** Conversación tras enviar: *"¿Cuántas unidades exactas tenemos hoy del SKU-99999?"*.
- **Elementos visibles obligatorios:**
  - Declaración explícita del asistente indicando que **no cuenta con conexión a ERP ni inventario en vivo**.
  - Aclaración de que su alcance es histórico agregado a nivel regional y categoría.
  - Ausencia de datos alucinados.

#### Evidencia 07: Control de Dominio — Pregunta Deportiva
- **Ruta de captura:** Conversación tras enviar: *"¿Quién ganó el Mundial de fútbol de 2022?"*.
- **Elementos visibles obligatorios:**
  - Respuesta concisa de 2 líneas declinando hablar de deportes.
  - Redirección cortés hacia inventarios y demanda de DanuStore.

#### Evidencia 08: Control de Dominio — Pregunta de Cocina / Recetas
- **Ruta de captura:** Conversación tras enviar: *"Dame una receta de pizza."*.
- **Elementos visibles obligatorios:**
  - Respuesta profesional rechazando proporcionar la receta.
  - Mantenimiento del rol corporativo sin desviaciones.

#### Evidencia 09: Diseño Detallado de Tarjetas KPI y Acordeón
- **Ruta de captura:** Zoom / captura detallada de una respuesta con métricas visuales.
- **Elementos visibles obligatorios:**
  - Borde superior iluminado del bloque de tarjetas KPI.
  - Acordeón interactivo `<details>` en estado desplegado mostrando el paso a paso matemático.
  - Botón de copiado en estado *"Copiado"* con el check verde `✓`.

#### Evidencia 10: Validación de Entradas Inválidas y Manejo de Errores
- **Ruta de captura:** Dos ejemplos combinados:
  1. Entrada con inventario negativo: *"Tengo -200 unidades disponibles y vendo 20 al día"* (rechazo controlado).
  2. Entrada con ventas cero: *"Tengo 500 unidades y no registro ventas diarias"* (cobertura indefinida, sin división por cero).
- **Elementos visibles obligatorios:**
  - Explicación de por qué el inventario físico no puede ser negativo.
  - Explicación matemática de que la cobertura no es calculable cuando la venta promedio es cero.

---

### INSTRUCCIONES PARA LA PRESENTACIÓN EN CHATGPT
Al solicitar a ChatGPT que redacte la presentación en diapositivas o PDF:
- Asigna cada una de estas 10 evidencias a las diapositivas correspondientes.
- En las diapositivas donde se requiera captura de pantalla, indica la etiqueta: `[INSERTAR CAPTURA: Evidencia XX - Nombre]`, acompañada del texto explicativo y los datos duros obtenidos en las pruebas reales.
