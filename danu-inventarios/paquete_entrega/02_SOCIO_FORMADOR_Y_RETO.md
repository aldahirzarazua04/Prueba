# SOCIO FORMADOR Y RETO ACADÉMICO
## Proyecto: Danu Inventarios — DanuStore

---

## 1. El Socio Formador: DanuStore
**DanuStore** es una empresa mexicana del sector retail enfocada en la venta de ropa, calzado y accesorios. Como parte de su estrategia comercial, atiende diferentes zonas socioeconómicas y centros urbanos de México mediante tiendas físicas y plataformas digitales, canalizando sus promociones principalmente a través de su programa de clientes registrados.

---

## 2. El Reto Empresarial: La Crisis de Sobrestock

### Antecedentes del Problema
Históricamente, el departamento de compras y abastecimiento de DanuStore utilizó pronósticos de demanda lineales (planos), fijando metas de venta basadas en intuición o crecimientos uniformes sin considerar la estacionalidad ni la heterogeneidad regional de la demanda mexicana.

### Los Síntomas de la Falla Operativa
1. **Compras Excesivas:** DanuStore adquirió 5.9 veces más mercancía de la que sus clientes registrados compraron en 2024 y 2025.
2. **Capital Inmovilizado:** La cobertura real promedio ascendió a **208 días** (casi 7 meses de stock), cuando la planeación contemplaba mantener **34 días**.
3. **Costos Ocultos:** Mantener inventario excedente en bodega provoca costos financieros de almacenamiento, mermas, obsolescencia por cambio de temporada y necesidad de liquidaciones agresivas con descuento.
4. **Desbalance Territorial Extremo:** Mientras que la Ciudad de México rotó su stock en 113 días, la región Sureste acumuló **478 días** de cobertura con un cumplimiento de ventas de apenas el 6.7%.
5. **Falta de Herramientas Ágiles:** Los planeadores de compras y gerentes de zona carecían de una interfaz interactiva que les permitiera simular pedidos, calcular la cobertura ante cambios de demanda y visualizar el riesgo de sobrestock de manera unificada.

---

## 3. Objetivos del Reto Académico

El reto planteado al equipo de ingeniería y analítica comprendió:

1. **Analizar la Base Histórica (2024–2025):** Interpretar las métricas de cumplimiento, rotación y cobertura para las 7 regiones y 4 categorías principales.
2. **Evaluar Modelos Predictivos:** Comparar el modelo plano anterior contra algoritmos de Machine Learning (Random Forest y XGBoost) que consideren ventas pasadas y estacionalidad.
3. **Diseñar un Asistente Interno Especializado (Danu Inventarios):** Construir una aplicación conversacional basada en modelos de lenguaje (LLM) que actúe como copiloto analítico para los tomadores de decisiones de la empresa.
4. **Incorporar Semáforos y Fórmulas Deterministas:** Estandarizar las reglas de cálculo de cobertura, inventario objetivo y pedido orientativo, mitigando el error humano.
5. **Garantizar Seguridad y Control de Dominio:** Evitar alucinaciones de inventarios en tiempo real, restringir el alcance a temas internos de DanuStore y proteger datos sensibles.

---

## 4. Relación de la Solución con el Problema

| Desafío en DanuStore | Solución en Danu Inventarios v2.0 |
|---|---|
| Compras a ciegas sin considerar inventario actual. | **Calculadora de Pedido Orientativo** que aplica $\max(0, \text{Objetivo} - \text{Disponible})$ y advierte si se debe ordenar cero unidades. |
| Incomprensión de las métricas complejas de Machine Learning. | Explicación en lenguaje natural del **desempeño y limitaciones del modelo Random Forest** (WAPE por horizonte, MAE y WAPE regional). |
| Falta de visibilidad de los desbalances regionales. | **Diagnósticos regionales instantáneos** con semáforos visuales (Rojo, Verde, Amarillo, Gris) y sugerencias orientativas de redistribución de Sureste hacia CDMX. |
| Falta de agilidad para evaluar escenarios de ventas. | **Memoria conversacional** que permite simular incrementos de demanda (ej. +50%) o cambios de stock en segundos. |
| Riesgo de que la IA invente datos inexistentes. | **Frontera de conocimiento estricta:** el asistente declara abiertamente no poseer datos en vivo ni conexión a ERP, protegiendo la veracidad empresarial. |
