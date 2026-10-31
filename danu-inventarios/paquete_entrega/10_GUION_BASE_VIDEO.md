# GUION BASE PARA PRESENTACIÓN Y VIDEO DEMOSTRATIVO
## Proyecto: Danu Inventarios v2.0 — Asistente de Planeación para DanuStore
## Tiempo Estimado: 6 a 8 Minutos | Formato: Presentación Ejecutiva y Demostración en Vivo

---

### ESTRUCTURA GENERAL DEL VIDEO

```
[00:00 - 01:15] Bloque 1: Introducción, Socio Formador y la Crisis de Sobrestock
[01:15 - 02:30] Bloque 2: Diagnóstico de Datos y el Modelo Random Forest
[02:30 - 05:00] Bloque 3: Demostración en Vivo de Danu Inventarios v2.0
[05:00 - 06:15] Bloque 4: Arquitectura, Retos Técnicos Superados y Resiliencia
[06:15 - 07:30] Bloque 5: Impacto Operativo, Conclusiones y Cierre
```

---

### GUION LÍNEA POR LÍNEA

#### BLOQUE 1: INTRODUCCIÓN, SOCIO FORMADOR Y LA CRISIS DE SOBRESTOCK (00:00 - 01:15)
- **Visual:** Diapositiva de portada con identidad de DanuStore y Danu Inventarios v2.0.
- **Voz del Expositor:**
  > *"Buen día a todos. Hoy presentamos Danu Inventarios v2.0, una solución de analítica conversacional con Inteligencia Artificial diseñada para resolver una de las problemáticas operativas más críticas en el retail de moda mexicano.*  
  > *Nuestro socio formador es DanuStore, una cadena mexicana de venta de ropa y calzado casual y deportivo. Al analizar los datos históricos de 2024 y 2025 de sus clientes registrados, encontramos un hallazgo alarmante: las ventas reales representaron únicamente el 17% de lo que la empresa esperaba vender. En términos prácticos, por cada pieza vendida se adquirieron casi 6 piezas.*  
  > *Esto disparó la cobertura de inventarios a 208 días promedio, cuando la meta de la empresa era mantener 34 días, provocando capital inmovilizado, bodegas saturadas y riesgo severo de obsolescencia. Para resolver esto, desarrollamos Danu Inventarios."*

---

#### BLOQUE 2: DIAGNÓSTICO DE DATOS Y EL MODELO RANDOM FOREST (01:15 - 02:30)
- **Visual:** Diapositiva con la tabla comparativa regional y la gráfica del índice de estacionalidad.
- **Voz del Expositor:**
  > *"El desbalance territorial era evidente. Mientras que la Ciudad de México registraba 113 días de cobertura, la región Sureste acumuló 478 días, con un cumplimiento de apenas el 6.7%.*  
  > *¿Por qué ocurrió esto? Porque DanuStore utilizaba un pronóstico de demanda plano que ignoraba por completo la estacionalidad mexicana, donde noviembre y diciembre alcanzan picos de 1.22 sobre la media por el Buen Fin y Navidad, mientras febrero y septiembre caen a valles de 0.85.*  
  > *Para corregirlo, se evaluó un modelo de Machine Learning basado en Random Forest de 100 árboles, logrando reducir el error de pronóstico WAPE de un desastroso 467.9% en el modelo plano anterior a solo un 5.98% a un mes. Sin embargo, los planeadores de compras necesitaban una herramienta ágil para interpretar estos números en su día a día. Ahí es donde entra nuestra aplicación."*

---

#### BLOQUE 3: DEMOSTRACIÓN EN VIVO DE DANU INVENTARIOS V2.0 (02:30 - 05:00)
- **Visual:** Grabación de pantalla compartida de la aplicación web navegando en tiempo real.
- **Voz del Expositor:**
  > *(Corte a pantalla de inicio)*  
  > *"Aquí vemos la interfaz de Danu Inventarios v2.0. El diseño es profesional, sobrio en tonos pizarra y azul marino, con una pantalla de bienvenida que ofrece cuatro consultas sugeridas para facilitar la adopción.*  
  > *(Demostración 1: Consulta Regional)*  
  > *Vamos a consultar: '¿Cómo está el inventario de la región Sureste?'. Observen la respuesta: en lugar de un texto denso, la versión 2.0 genera Tarjetas KPI destacando la cobertura de 478 días, el cumplimiento del 6.7% y el semáforo rojo accesible de Sobrestock.*  
  > *(Demostración 2: Simulación Cuantitativa)*  
  > *Ahora hagamos una simulación de compra: 'Tengo 1,200 unidades y vendo 20 unidades diarias. Quiero alcanzar 90 días de cobertura'. El asistente calcula al instante: cobertura actual de 60 días, inventario objetivo de 1,800 unidades y un pedido sugerido de 600 unidades. Además, incluye un acordeón interactivo donde el planeador puede auditar la fórmula matemática aplicada y una advertencia operativa para validar entradas en tránsito.*  
  > *(Demostración 3: Memoria Conversacional)*  
  > *Preguntemos en seguimiento: '¿Y si las ventas aumentan un 50%?'. El asistente recuerda el contexto previo, ajusta la venta diaria a 30 unidades y recalcula automáticamente: la cobertura caería a 40 días, activando el semáforo amarillo de Revisar, con un pedido sugerido de 1,500 unidades.*  
  > *(Demostración 4: Control de Dominio y Datos Desconocidos)*  
  > *Si intentamos preguntar por el inventario de hoy de un SKU inventado como SKU-99999, el sistema declara con total honestidad que no cuenta con ERP en vivo ni inventario actual. Y si preguntamos quién ganó el Mundial de 2022 o una receta de pizza, declina amablemente en dos líneas y regresa a los inventarios de DanuStore."*

---

#### BLOQUE 4: ARQUITECTURA, RETOS TÉCNICOS Y RESILIENCIA (05:00 - 06:15)
- **Visual:** Diapositiva con el diagrama de arquitectura full-stack y bloque de reintentos.
- **Voz del Expositor:**
  > *"Detrás de esta experiencia hay una arquitectura full-stack robusta construida con React, Express y el SDK oficial de Google GenAI.*  
  > *Durante el desarrollo superamos retos técnicos reales. Primero, resolvimos el error HTTP 503 por saturación del modelo experimental migrando hacia gemini-3.1-flash-lite e implementando un algoritmo de reintentos exponenciales con jitter aleatorio y conmutación de contingencia.*  
  > *Segundo, eliminamos las excepciones de sintaxis de JavaScript causadas por respuestas HTML inesperadas de los proxies de la nube, aplicando un consumo defensivo que valida cabeceras y lee texto plano antes de deserializar JSON.*  
  > *Y tercero, garantizamos seguridad total: la clave API nunca llega al navegador del cliente; todas las inferencias se procesan estrictamente en el backend."*

---

#### BLOQUE 5: IMPACTO OPERATIVO, CONCLUSIONES Y CIERRE (06:15 - 07:30)
- **Visual:** Diapositiva de impacto, KPIs de éxito y agradecimientos.
- **Voz del Expositor:**
  > *"¿Qué significa esto para DanuStore?*  
  > *Significa que un análisis de sensibilidad que antes tomaba 45 minutos en hojas de cálculo ahora se realiza en 5 segundos de conversación. Significa que los planeadores no cometerán el error de ordenar mercancía hacia bodegas con 478 días de sobrestock.*  
  > *Reconocemos las limitaciones actuales: este es un prototipo académico basado en datos históricos 2024–2025 y demanda lineal, por lo que toda orden sigue siendo orientativa y sujeta a autorización humana.*  
  > *En conclusión, Danu Inventarios v2.0 demuestra que la Inteligencia Artificial Generativa, cuando está respaldada por reglas de negocio deterministas, arquitectura resiliente y diseño centrado en el usuario, se convierte en un multiplicador directo de la eficiencia operativa. Muchas gracias."*
