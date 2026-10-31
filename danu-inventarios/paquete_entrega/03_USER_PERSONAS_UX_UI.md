# USER PERSONAS, DISEÑO UX Y UI
## Proyecto: Danu Inventarios v2.0 — DanuStore

---

## 1. User Personas

### Persona 1: Laura Méndez — Planeadora de Compras de Moda Casual
- **Rol:** Planeadora de Abastecimiento y Compras en Oficinas Centrales de DanuStore.
- **Perfil y Contexto:** Licenciada en Administración de Empresas con 4 años de experiencia en compras de retail. Gestiona las órdenes de compra para las líneas Casual Wear y Fitness Wear.
- **Responsabilidades Diarias:**
  - Determinar los volúmenes de pedido trimestrales y mensuales con proveedores textiles.
  - Asegurar niveles de servicio sin exceder los presupuestos de capital de trabajo.
  - Analizar pronósticos de venta y calcular stock de seguridad.
- **Puntos de Dolor (*Pain Points*):**
  - Pierde horas procesando hojas de cálculo complejas para determinar si un pedido generará sobrestock.
  - El pronóstico anterior plano le provocaba ordenar producto en meses de baja demanda (febrero/septiembre).
  - Incertidumbre sobre qué fórmulas exactas aplicar cuando cambian las tendencias de venta diaria.
- **Necesidades y Objetivos:**
  - Simular rápidamente escenarios: *"Si vendo 20 unidades al día y tengo 1,200, ¿cuánto debo pedir para 90 días?"*.
  - Visualizar en segundos el semáforo de riesgo y la fórmula matemática aplicada sin navegar reportes extensos.
  - Contar con un asistente que verifique la coherencia de sus cifras y advierta sobre entradas en tránsito.

---

### Persona 2: Roberto Garza — Gerente Regional de Operaciones (Zona Norte y Occidente)
- **Rol:** Gerente Regional Comercial y de Operaciones.
- **Perfil y Contexto:** Ingeniero Industrial con 8 años en retail y distribución en centros urbanos (Monterrey, Guadalajara, Noroeste).
- **Responsabilidades Diarias:**
  - Supervisar el cumplimiento de metas de venta y la rotación de producto en las tiendas de su región.
  - Identificar bodegas saturadas y proponer transferencias interregionales de mercancía.
  - Evaluar la confiabilidad de los pronósticos de ventas suministrados por planeación central.
- **Puntos de Dolor (*Pain Points*):**
  - Falta de visibilidad comparativa inmediata entre regiones (ej. saber cómo está Monterrey respecto a CDMX o Bajío).
  - Asistentes o herramientas que confunden datos históricos con existencias en vivo de tiendas.
  - Desconocimiento técnico sobre qué tan confiable es el modelo Random Forest para los meses 3 y 4.
- **Necesidades y Objetivos:**
  - Preguntar en lenguaje natural: *"¿Cómo está Sureste?"* y obtener cumplimiento, cobertura y ratio en una tarjeta clara.
  - Entender el WAPE del modelo predictivo para sustentar propuestas de redistribución de producto.
  - Certeza de que el asistente no alucina inventario por tienda ni inventa existencias de SKUs inexistentes.

---

## 2. Arquitectura de Información y Flujo de Usuario

```
[Inicio de Sesión en la Aplicación]
          │
          ├──> [Sidebar Lateral Izquierdo]
          │       ├─ Identidad DanuStore (v2.0)
          │       ├─ Botón "Nueva Conversación" (aislamiento de sesión)
          │       ├─ Menú de Navegación (4 Vistas)
          │       └─ Historial de Sesión (Temporal)
          │
          └──> [Área Principal de Contenido]
                  ├─ Tab 1: Chat Asistente IA (KPIs, Markdown, Acordeón de Fórmulas)
                  ├─ Tab 2: Indicadores Regionales (Tablas 7 regiones, categorías y estacionalidad)
                  ├─ Tab 3: Calculadora de Pedidos (Interactiva con validación oficial)
                  └─ Tab 4: Guía y Reglas (Semáforos, WAPE y límites autorizados)
```

---

## 3. Sistema de Diseño Visual (UI)

- **Paleta de Color Empresarial:**
  - **Fondo Primario:** Azul marino profundo / pizarra oscura (`bg-slate-900`, `bg-slate-950`), transmitiendo sobriedad analítica y confort visual para largas sesiones de trabajo.
  - **Color de Acento Principal:** Azul corporativo DanuStore (`bg-blue-600`, `#2563eb`), utilizado en botones de acción primaria, bordes interactivos y burbujas de mensaje del usuario.
  - **Paleta Semafórica de Cobertura (Accesible):**
    - 🔴 **Rojo (Sobrestock >90 días):** `bg-red-500/15`, texto `text-red-400`, borde `border-red-500/30`.
    - 🟢 **Verde (Sano 60–90 días):** `bg-emerald-500/15`, texto `text-emerald-400`, borde `border-emerald-500/30`.
    - 🟡 **Amarillo (Revisar 30–59 días):** `bg-amber-500/15`, texto `text-amber-400`, borde `border-amber-500/30`.
    - ⚪ **Gris (Faltante <30 días):** `bg-slate-700/30`, texto `text-slate-300`, borde `border-slate-700`.
  - **Tipografía:** Sistema de fuentes sans-serif moderno e hiperlegible (`font-sans`, Inter / System UI), con soporte monoespaciado (`font-mono`) para fórmulas matemáticas, porcentajes y WAPE.

---

## 4. Componentes Clave de Interfaz

1. **Pantalla de Bienvenida con 4 Tarjetas Sugeridas:**
   - *Cobertura en Sureste* (Diagnóstico regional rápido).
   - *Cálculo de Cobertura y Pedido* (Simulación cuantitativa directa).
   - *Pronóstico Random Forest* (Explicación técnica de Machine Learning).
   - *Comparación Regional* (Contraste entre CDMX y Sureste).
2. **Tarjetas de Indicadores KPI en Respuestas:**
   - Bloque superior que despliega de 2 a 4 tarjetas condensadas: Cobertura Actual, Inventario Objetivo, Pedido Orientativo y Cumplimiento.
3. **Acordeón Desplegable de Fórmulas:**
   - Elemento `<details>` que permite expandir y contraer la demostración aritmética paso a paso, manteniendo el mensaje limpio para lectura ejecutiva.
4. **Burbujas de Mensaje Diferenciadas:**
   - Asistente: Fondo `slate-950` con borde sutil, avatar institucional y botón *"Copiar respuesta"*.
   - Usuario: Fondo azul corporativo `blue-600`, texto blanco y alineación derecha.
5. **Barra de Entrada Fija con Protección Concurrente:**
   - Área de texto con autoajuste, soporte de `Enter` para enviar y `Shift + Enter` para salto de línea.
   - Estado de deshabilitación (`disabled={isLoading}`) mientras el modelo procesa la respuesta, impidiendo llamadas concurrentes o duplicadas.

---

## 5. Cuadro Comparativo de Experiencia: Versión 1.0 vs. Versión 2.0

| Elemento de Experiencia | Versión 1.0 (Inicial) | Versión 2.0 (Optimizada) |
|---|---|---|
| **Formato de Resultados** | Texto plano en un solo bloque sin diferenciación visual. | **Tarjetas KPI**, semáforos de color con etiquetas y acordeón de fórmulas. |
| **Copiado de Información** | El usuario debía seleccionar el texto manualmente con el cursor. | **Botón "Copiar respuesta"** con confirmación visual de copiado instantáneo. |
| **Control de Envío** | Permitía clics repetidos provocando llamadas duplicadas a la API. | **Campo y botón bloqueados** (`disabled`) durante el procesamiento. |
| **Memoria de Diálogo** | Pérdida de variables o desbordamiento de contexto en charlas largas. | **Ventana deslizante de 12 mensajes** con seguimiento estricto de variables. |
| **Manejo de Errores** | Exponía errores crudos `SyntaxError: Unexpected token '<'`. | **Mensaje amigable y profesional**: *"El asistente está temporalmente ocupado..."*. |
| **Navegación Complementaria** | Vistas estáticas sin validación. | **4 pestañas funcionales auditadas** (Chat, Dashboard, Calculadora y Guía). |
