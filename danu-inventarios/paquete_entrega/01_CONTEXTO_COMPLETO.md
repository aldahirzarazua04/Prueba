# CONTEXTO COMPLETO Y DATOS HISTÓRICOS AUTORIZADOS
## Proyecto: Danu Inventarios — DanuStore (2024–2025)

---

## 1. Naturaleza y Entorno Empresarial de DanuStore
**DanuStore** es una empresa mexicana de comercio minorista (*retail*) especializada en la comercialización de prendas de vestir y calzado de moda casual y deportiva. Su modelo de negocio abarca ventas omnicanal en territorio nacional, con una base de clientes registrados cuyas transacciones conforman el conjunto de datos de entrenamiento e investigación disponible.

### Parámetros del Entorno de Datos
- **Periodo Registrado:** Enero 2024 a Diciembre 2025 (24 meses completos).
- **Universo de Análisis:** Ventas exclusivas de clientes registrados en el sistema.
- **Granularidad Original:** Producto × Región × Mes.
- **Catálogo Analizado:** 130 productos únicos (*SKUs representativos*).
- **Cobertura Geográfica:** 7 regiones comerciales en la República Mexicana.
- **Líneas de Negocio:** 4 categorías principales.

---

## 2. El Diagnóstico Global de Inventarios

Durante el periodo 2024–2025, DanuStore enfrentó una severa distorsión entre las compras esperadas (planificadas) y el comportamiento real de la demanda de los consumidores:

1. **Cumplimiento de Ventas:** Las unidades efectivamente vendidas representaron únicamente el **17.0%** de las unidades que la empresa proyectó y ordenó comprar.
2. **Ratio Esperado vs. Vendido:** La relación $\frac{\text{Unidades Esperadas}}{\text{Unidades Vendidas}}$ promedió **5.9×**. Es decir, por cada pieza vendida, la empresa adquirió casi 6 piezas.
3. **Cobertura Real Histórica:** El inventario acumulado alcanzó un promedio de **208 días de cobertura**, contrastando dramáticamente con la meta inicial de planeación de **34 días**.
4. **Rotación Anual:** La rotación del inventario cayó a **1.8 veces al año**, mientras que el estándar de la industria del retail de moda saludable oscila entre **4.0 y 6.0 veces al año**.
5. **Rango Sano de Referencia:** Para la operación de DanuStore, una cobertura saludable oscila entre **60 y 90 días**. El promedio de 208 días representa un estado de sobrestock severo que inmoviliza capital de trabajo y eleva costos de almacenaje.

---

## 3. Desglose Detallado por Región

La distribución del inventario y las ventas no fue homogénea; existen disparidades críticas entre la zona metropolitana central y el sureste del país:

| Región | Cumplimiento (%) | Ratio Esperado / Vendido | Cobertura Real (días) | Nivel de Riesgo | Error WAPE (Random Forest) |
|---|---|---|---|---|---|
| **Ciudad de México (CDMX)** | 33.5% | 3.0× | 113 | 🔴 Sobrestock Moderado | 5.21% |
| **ZM Monterrey** | 22.6% | 4.4× | 165 | 🔴 Sobrestock Alto | 5.78% |
| **ZM Guadalajara** | 17.6% | 5.7× | 205 | 🔴 Sobrestock Alto | 5.83% |
| **Bajío** | 11.5% | 8.7× | 301 | 🔴 Sobrestock Severo | 6.54% |
| **Noroeste** | 8.9% | 11.3× | 374 | 🔴 Sobrestock Crítico | 7.27% |
| **Sur** | 8.4% | 12.0× | 382 | 🔴 Sobrestock Crítico | 7.82% |
| **Sureste** | 6.7% | 15.0× | 478 | 🔴 Sobrestock Extremo | 8.15% |

### Análisis del Desbalance Regional
- **CDMX:** Presenta el mejor desempeño relativo (33.5% de cumplimiento y 113 días de cobertura), siendo la candidata natural para recibir inventario redistribuido.
- **Sureste:** Registra la situación más alarmante de la empresa: cumplimiento de solo 6.7% y **478 días de cobertura** (más de 1.3 años de mercancía almacenada). Urge detener cualquier compra hacia esta región y evaluar traslados hacia el centro.

---

## 4. Desglose Detallado por Categoría

| Categoría | Participación en Ventas (%) | Cumplimiento (%) | Cobertura Histórica (días) |
|---|---|---|---|
| **Casual Wear** | 28.7% | 18.0% | 197 |
| **Footwear** (Calzado) | 26.3% | 15.4% | 230 |
| **Fitness Wear** | 25.0% | 18.0% | 197 |
| **Accessories** | 20.0% | 16.8% | 209 |

*Regla de Trazabilidad Estricta:* Los datos históricos agregados por región y categoría **no autorizan** deducir cruces específicos Región × Categoría ni existencias por producto específico.

---

## 5. Índice de Estacionalidad de la Demanda

El pronóstico histórico que utilizaba DanuStore era plano (lineal) y no consideraba las fluctuaciones de consumo estacional mexicanas. El análisis de los datos reveló el siguiente índice mensual (donde **1.00** representa el mes promedio):

$$\text{Ene: } 0.94 \quad \text{Feb: } 0.85 \quad \text{Mar: } 0.97 \quad \text{Abr: } 0.91 \quad \text{May: } 0.94 \quad \text{Jun: } 1.01$$
$$\text{Jul: } 1.04 \quad \text{Ago: } 1.06 \quad \text{Sep: } 0.90 \quad \text{Oct: } 0.94 \quad \textbf{Nov: } \mathbf{1.22} \quad \textbf{Dic: } \mathbf{1.22}$$

- **Valle de ventas:** Febrero (0.85) y Septiembre (0.90).
- **Pico estacional:** Noviembre (1.22 por Buen Fin) y Diciembre (1.22 por temporada navideña).
- El error de utilizar un pronóstico plano generó compras excesivas en los meses de menor venta y desajustes de suministro en los meses de alta demanda.

---

## 6. Modelo de Pronóstico Evaluado: Random Forest

Para corregir el pronóstico plano, el equipo de analítica evaluó un modelo de Machine Learning basado en **Random Forest** (ensamble de 100 árboles de decisión).

### Atributos del Modelo (*Features*)
1. Ventas de los tres meses anteriores ($t-1, t-2, t-3$).
2. Promedio móvil de dicho periodo trimestral.
3. Mes del año (captura de estacionalidad).
4. Región geográfica.
5. Categoría y subcategoría del producto.

### Resultados de Evaluación (Septiembre–Diciembre 2025)
- **WAPE a un mes:** **5.98%** (frente al **467.95%** de error del pronóstico plano previo).
- **Comparativa con XGBoost:** XGBoost obtuvo un WAPE de 6.58% (Random Forest resultó 0.6% más preciso).
- **Métricas Adicionales:** MAE de **13.31 piezas**, Coeficiente de Determinación $R^2 = 0.988$.

### Desempeño Recursivo por Horizonte
Al proyectar de forma recursiva a varios meses hacia adelante, el error acumulado se comporta de la siguiente forma:
- **Mes 1:** 5.83% WAPE
- **Mes 2:** 9.42% WAPE
- **Mes 3:** 10.94% WAPE
- **Mes 4:** 12.26% WAPE
- **Acumulado 4 meses:** **9.91% WAPE**.  
*(Advertencia técnica: No confundir el 12.26% del mes 4 individual con el 9.91% promedio acumulado).*

### Limitaciones Críticas del Modelo
1. **Repetición en la Base de Datos:** El 76.6% de los registros de ventas de 2025 son réplicas de los registros de 2024 en la base de datos entregada, lo que infla artificialmente las métricas de precisión ($R^2$ y WAPE).
2. **Requerimiento Histórico:** Requiere obligatoriamente un mínimo de 3 meses de ventas previas; no es aplicable a productos de nuevo lanzamiento (*cold-start*).
3. **No es un Motor en Vivo:** Los pronósticos por SKU individual no están exportados ni cargados en el chatbot; el asistente conoce sus indicadores agregados pero no ejecuta inferencias en tiempo real de productos puntuales.
