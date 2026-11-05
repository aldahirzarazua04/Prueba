---
title: "Evidencia 2 – Integración de la investigación y generación de modelos de ML"
subtitle: "DanuStore · Objetivo 1: recomendación de productos basada en inventario"
author: "Equipo 6 – Nexxus Consulting"
lang: es-MX
---

> **Nota para el equipo.** Este documento integra el trabajo individual disponible de **Aldahir Zarazúa Núñez (A01571549)**: el avance 5.1 (*Investigación de modelos de ML*) y el avance 5.2 (*Código ML – Modelos de clustering*). Las filas marcadas como *[pendiente]* en las tablas de aportaciones son para agregar lo que haya entregado cada integrante; el resto del texto ya está redactado como trabajo de equipo.

# a) Investigación de modelos de ML

## a.1 Problema que se busca resolver

DanuStore es una empresa mexicana de ropa con 130 productos en cuatro categorías (Fitness Wear, Casual Wear, Accessories y Footwear) y ventas en siete regiones del país. El Objetivo 1 del reto planteado por Danu Analítica es recomendar productos con base en el inventario disponible para reducir el sobrestock, mejorar la rotación y bajar los costos de almacenamiento y el riesgo de obsolescencia.

La base mensual tiene 21,840 registros producto-región-mes (2024 y 2025). Las pruebas estadísticas de etapas anteriores dejaron cuatro hallazgos que explican el problema:

| Hallazgo | Evidencia |
|---|---|
| El inventario permanece demasiado tiempo | Mediana de **266.6 días de cobertura**: un producto típico tarda casi nueve meses en venderse |
| Se vende muy poco de lo que se espera | Mediana de **cumplimiento de la venta esperada de 12.01%** |
| El pronóstico no sigue a las ventas | De 2024 a 2025 las unidades esperadas y el stock subieron (p < 0.001) pero las ventas no cambiaron (p = 0.799). Las ventas sí varían por mes (p < 0.001) y el pronóstico no (p = 0.958) |
| La región pesa mucho | La región explica el **88.7%** de la variación del cumplimiento: de 33.75% en Ciudad de México a 6.72% en el Sureste |

En resumen, DanuStore planea su inventario con un pronóstico muy por encima de la demanda real, que no considera los cambios entre meses ni distingue entre regiones. Por eso se buscan modelos de ML que (1) pronostiquen mejor la demanda y (2) identifiquen qué productos y regiones tienen mayor riesgo de sobrestock, para decidir qué recomendar, qué reducir y qué mover de región.

## a.2 Casos similares en la industria

| | **Caso 1: Zara (Inditex)** | **Caso 2: Empresa de ropa en Brasil (FGV)** |
|---|---|---|
| Problema | Decidir cada semana cuántas unidades de cada artículo y talla enviar a cada tienda, y reducir el sobrante al final de temporada | Pronosticaba sus ventas con un promedio móvil para planear inventario, igual que DanuStore usa `units_expected` |
| Variables | Ventas históricas, solicitudes del gerente, inventario por talla en tienda y almacén, política de exhibición; para rebajas: ventas de temporada, descuentos, país y liquidaciones anteriores | Historial de ventas de la empresa (los resúmenes publicados no listan todas las variables) |
| Modelos | Regresión de demanda + modelo estocástico de ventas según inventario + optimización entera mixta; regresión log-lineal para la elasticidad del descuento | Promedio móvil vs. **XGBoost** vs. modelo híbrido |
| Métricas | Experimentos controlados con tiendas de control | MAPE y error absoluto y total en unidades |
| Resultado | Ventas +3% a 4% (≈ 275 millones de dólares en 2007) y menos traspasos; las rebajas optimizadas subieron ≈ 6% los ingresos de liquidación | XGBoost redujo **82%** el error total en unidades frente al promedio móvil; el híbrido fue el mejor en muchas pruebas |

**Lo que se toma para DanuStore:** ambos casos muestran que el mayor beneficio viene de cambiar un pronóstico ingenuo (promedio móvil o solicitud manual) por uno que aprenda del historial real de ventas, y de tomar decisiones distintas por tienda o región. Ninguno de los dos usó clustering, lo cual deja espacio para que DanuStore segmente sus producto-región antes de decidir.

## a.3 Indicadores y criterios de referencia

| Indicador | Fórmula | Referencia en moda | DanuStore |
|---|---|---|---|
| Rotación | Costo de ventas ÷ inventario promedio | 4 a 8 vueltas al año (Inditex ≈ 5.2, H&M ≈ 2.8) | ≈ 1.4 vueltas al año |
| Días de cobertura | Inventario ÷ venta diaria | 45 a 90 días (Inditex ≈ 70, H&M ≈ 130) | 266.6 días |
| Porcentaje de venta (*sell-through*) | Vendido ÷ disponible × 100 | 60% a 80% por temporada | ≈ 11% al mes |
| GMROI | Margen bruto ÷ inventario a costo | 2.5 | No calculable (no hay costos) |
| Nivel de servicio | Demanda surtida ÷ demanda total | 95% | Sin agotamientos |
| WAPE | Σ\|real − pronóstico\| ÷ Σ real | 50% a 100% en artículos nuevos | Cumplimiento de 12.01% |
| RMSE y cuantiles | Castiga errores grandes; rango de demanda | RMSE mucho mayor que MAE = errores grandes en pocos productos | Se medirán con el modelo |
| Quiebres de stock | Veces que falta producto | Aplica cuando se busca surtir toda la demanda | No hay quiebres |

Para clasificar el estado de cada producto según su cobertura se definieron estos rangos, que después se usaron para nombrar los clusters:

| Estado | Días de cobertura | Acción sugerida |
|---|---|---|
| Riesgo de desabasto | Menos de 30 | Reabastecer |
| Saludable | 30 a 90 | Mantener |
| Baja rotación | 90 a 180 | Venta cruzada o detener compras |
| Sobrestock | Más de 180 | Descuento dirigido, liquidación |

## a.4 Modelos propuestos

| | **Modelo 1: Random Forest de regresión** | **Modelo 2: K-means (producto-región)** |
|---|---|---|
| Tipo | Supervisado (regresión) | No supervisado (clustering) |
| Pregunta que responde | ¿Cuánto se va a vender cada producto en cada región y mes? | ¿Qué grupos de producto-región tienen el problema y qué estrategia aplicar a cada uno? |
| Cómo funciona | Promedio de *B* árboles, cada uno entrenado con una muestra aleatoria y un subconjunto de variables: ŷ(x) = (1/B) Σ T_b(x). Cada división busca la mayor reducción del error cuadrático | Asigna cada punto al centroide más cercano y recalcula centroides hasta que no cambian; minimiza J = Σ_k Σ_{x∈C_k} ‖x − μ_k‖² |
| Evaluación | WAPE (principal), MAE y RMSE; debe superar el error de `units_expected` | Método del codo y coeficiente de silueta s(i) = (b(i) − a(i)) / max(a(i), b(i)) |
| Uso en el Objetivo 1 | Stock objetivo = ŷ + z·σ (z = 1.65, nivel de servicio 95%); Exceso = max(0, Stock − (ŷ + z·σ)) | Una estrategia de inventario por grupo |

**Limitantes identificadas:** solo hay 24 meses de historial; la base no incluye costos, tallas, promociones ni tiempos de reabastecimiento; falta confirmar si el stock es de inicio o de fin de mes; Random Forest no puede pronosticar productos nuevos ni valores fuera del rango de entrenamiento; K-means requiere fijar el número de grupos, es sensible a la escala y a valores extremos y supone grupos aproximadamente esféricos.

## a.5 Aportaciones individuales integradas (5.1)

| Integrante | Aportación principal | Qué se integró |
|---|---|---|
| Aldahir Zarazúa Núñez | Diagnóstico del problema, casos Zara y FGV, tabla de indicadores, rangos de cobertura, propuesta Random Forest + K-means | Secciones a.1 a a.4 |
| *[Integrante 2 – pendiente]* | | |
| *[Integrante 3 – pendiente]* | | |

# b) Generación de modelos de aprendizaje automático (código ML)

En el avance 5.2 se implementó la parte de **clustering** propuesta en 5.1 y se comparó contra un segundo modelo no supervisado (agrupamiento jerárquico). El código está en el notebook `TI3002C_Etapa_5_1_CodigoML_Equipo_6_AldahirZarazuaNunez_2.ipynb` (Google Colab, scikit-learn y SciPy).

## b.1 Preparación de los datos

- Se cargó la base mensual (21,840 registros × 20 columnas).
- Como las decisiones de inventario se toman por producto en cada región, los 24 meses se resumieron en **un registro por producto-región**: 130 × 7 = **910 registros**, sin valores nulos.
- Variables calculadas: venta promedio, unidades esperadas promedio, stock promedio, cumplimiento promedio, días de cobertura promedio, precio, monto vendido, tasa de recompra y coeficiente de variación de las ventas.

## b.2 Selección de variables

Se usó la correlación de **Spearman** (hay valores extremos y relaciones no lineales) y un **PCA** sobre las 9 variables numéricas:

- Cumplimiento y cobertura: ρ ≈ −0.99; unidades esperadas y stock: ρ ≈ 0.98; ventas con cumplimiento y cobertura: ≈ 0.89.
- Con 3 componentes se explica ≈ **81%** de la información. PC1 resume qué tan rápido se vende el inventario y PC2 el precio.

| Variable | Decisión | Motivo |
|---|---|---|
| `cobertura_prom` | Se usa (con logaritmo) | Indicador directo del sobrestock; representa a PC1 |
| `precio` | Se usa | Representa a PC2 |
| `stock_prom` | Se usa (con logaritmo) | Tamaño del inventario, necesario para el Objetivo 1 |
| `venta_prom`, `cumplimiento_prom` | Se eliminan | Repiten la información de la cobertura |
| `esperado_prom` | Se elimina | Casi idéntica al stock |
| `cv_ventas`, `monto_prom`, `recompra_prom` | Se eliminan | Aportan poco, son derivadas o casi no varían |

Las variables eliminadas se usaron después para interpretar los grupos. A cobertura y stock se les aplicó logaritmo y las tres variables se estandarizaron con `StandardScaler`, ya que ambos modelos agrupan por distancia.

**Ajuste respecto a 5.1:** en la investigación se planeó usar venta promedio, coeficiente de variación, cobertura, cumplimiento y precio. Al revisar las correlaciones se vio que varias repetían la misma información, así que se redujo a tres variables independientes y se agregó el stock.

## b.3 Modelos e hiperparámetros

Cada modelo se probó con 3 hiperparámetros y 3 ajustes, para k = 2 a 10:

| Modelo | Ajuste A | Ajuste B | Ajuste C |
|---|---|---|---|
| K-means (`n_clusters`, `init`, `n_init`) | `k-means++`, 10 | `random`, 20 | `k-means++`, 50 |
| Jerárquico (`t`, `method`, `metric`) | `ward`, `euclidean` | `average`, `cityblock` | `complete`, `cosine` |

Todos con `random_state=123`. El número de grupos se eligió con el **método del codo** (la WCSS baja de ≈ 1,720 a ≈ 1,260 entre k = 2 y k = 3 y después baja más despacio), la **silueta** (máxima en k = 3 para K-means y para el jerárquico ward) y el **dendrograma**. Se trabajó con **k = 3**.

## b.4 Comparación y selección del mejor modelo (k = 3)

Regla de selección: se descartan ajustes con algún grupo menor al 5% de los datos (< 46 producto-región) y gana la mayor silueta.

| Modelo | Ajuste | Silhouette ↑ | Calinski-Harabasz ↑ | Davies-Bouldin ↓ | Grupo más pequeño |
|---|---|---|---|---|---|
| **K-means** | **C** | **0.352** | **528.9** | **1.027** | 169 |
| K-means | A | 0.351 | 528.9 | 1.032 | 173 |
| K-means | B | 0.351 | 528.9 | 1.032 | 173 |
| Jerárquico | A | 0.328 | 449.3 | 1.097 | 171 |
| Jerárquico | C | 0.318 | 449.1 | 1.111 | 165 |
| Jerárquico | B | 0.301 | 366.2 | 1.062 | 48 |

Comprobaciones adicionales:

- **Estabilidad (ARI con 10 semillas):** los tres ajustes de K-means superan 0.98; solo el ajuste C da exactamente el mismo resultado en las 10 semillas (ARI = 1.000).
- **K-means vs. jerárquico ward:** ARI = 0.656, encuentran grupos parecidos pero no iguales; la diferencia está en la frontera entre los grupos de precio normal.
- **Convergencia:** el modelo final converge en 8 iteraciones (WCSS = 1,260.2).
- **Silueta por observación:** solo 16 de 910 producto-región (≈ 2%) tienen silueta negativa, 13 de ellas en el grupo de precio alto.

**Modelo final: K-means, ajuste C (`n_clusters=3`, `init='k-means++'`, `n_init=50`).**

## b.5 Interpretación de los clusters

Los clusters se ordenaron de menor a mayor cobertura y se nombraron con los rangos de a.3:

| Cluster | Nombre | Producto-región | ¿Quiénes son? | Venta/mes | Cumplimiento | Cobertura | Precio | Stock |
|---|---|---|---|---|---|---|---|---|
| 0 | Baja rotación | 322 (35%) | CDMX, Monterrey y Guadalajara (≈ 93%); precio normal | ≈ 377 | ≈ 25% | ≈ 159 días | ≈ 69 | ≈ 1,761 |
| 1 | Sobrestock de precio alto | 169 (19%) | Productos caros (67% Footwear) en las 7 regiones | ≈ 169 | ≈ 13% | ≈ 336 días | ≈ 155 | ≈ 1,417 |
| 2 | Sobrestock severo | 419 (46%) | Bajío, Noroeste, Sur y Sureste (≈ 93%); precio normal | ≈ 93 | ≈ 10% | ≈ 370 días | ≈ 66 | ≈ 1,025 |

- **Ningún grupo llega a una cobertura saludable** (menos de 90 días): el sobrestock es general, pero es mucho más grave en las regiones de menor venta y en los productos caros.
- Dos de cada tres producto-región están en sobrestock.
- El biplot (PC1 y PC2 explican el 85% de las 3 variables) separa con claridad los tres grupos: precio alto arriba, mucho stock con poca cobertura a la izquierda y cobertura alta a la derecha.
- Se confirma lo visto en la etapa 4.3: la región es lo que más separa a los productos de precio normal, mientras que el precio separa a los productos caros sin importar la región.

## b.6 Aplicación al Objetivo 1

Para cada grupo se propuso una acción y se estimó el **dinero detenido** = max(0, stock promedio − venta promedio) × precio. Como la base no tiene costos se usó el precio de venta, así que el monto es solo una referencia.

| Cluster | Acción propuesta | Dinero detenido | % del total | Promedio por producto-región |
|---|---|---|---|---|
| 0 – Baja rotación | Venta cruzada y frenar nuevas compras | ≈ $31.1 M | 34.7% | ≈ $96 mil |
| 1 – Sobrestock de precio alto | Descuentos dirigidos y traspaso a zonas metropolitanas | ≈ $33.1 M | 37.0% | ≈ $196 mil |
| 2 – Sobrestock severo | Liquidación y dejar de surtir | ≈ $25.4 M | 28.3% | ≈ $61 mil |

El cluster 1, aunque es el más pequeño, concentra la mayor parte del dinero detenido, por lo que es donde los descuentos y traspasos tienen mayor impacto económico.

## b.7 Relación entre la investigación (5.1) y el código (5.2)

| Propuesta en 5.1 | Estado en 5.2 |
|---|---|
| K-means sobre las 910 combinaciones producto-región, con estandarización y logaritmo a la cobertura | **Implementado** y seleccionado como mejor modelo |
| Número de grupos con codo y silueta | **Implementado**; además Calinski-Harabasz, Davies-Bouldin, ARI y dendrograma |
| Rangos de cobertura (30 / 90 / 180 días) | **Usados** para nombrar los clusters y en los boxplots |
| Random Forest de regresión con WAPE, MAE, RMSE y stock objetivo | **Pendiente** – siguiente paso para pronosticar la demanda y calcular el exceso por producto-región |

## b.8 Conclusiones y siguientes pasos

1. **K-means con 3 grupos** es el mejor modelo de segmentación (silueta ≈ 0.352, Davies-Bouldin ≈ 1.03), por encima del jerárquico ward (≈ 0.328), y es estable ante cambios de semilla.
2. Los grupos traducen el diagnóstico en acciones concretas: venta cruzada en las zonas metropolitanas, descuentos y traspasos para los productos caros, y liquidación en las regiones de menor venta.
3. **Siguientes pasos:** implementar el Random Forest propuesto, medir su WAPE contra `units_expected` y usar su pronóstico para calcular el stock objetivo y el exceso de cada producto-región, priorizando dentro de cada cluster.
4. **Limitantes:** el dinero detenido usa precio de venta y no costo; solo hay 24 meses; el cluster 1 es el menos definido (silueta ≈ 0.24) porque reúne productos caros con coberturas muy distintas.

## b.9 Aportaciones individuales integradas (5.2)

| Integrante | Modelos trabajados | Mejor modelo / resultado | Qué se integró |
|---|---|---|---|
| Aldahir Zarazúa Núñez | K-means y agrupamiento jerárquico (3 ajustes cada uno) | K-means C, k = 3, silueta 0.352 | Secciones b.1 a b.8 |
| *[Integrante 2 – pendiente]* | | | |
| *[Integrante 3 – pendiente]* | | | |

# Referencias

- Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324
- Caro, F., & Gallien, J. (2010). Inventory management of a fast-fashion retail network. *Operations Research, 58*(2), 257–273. https://doi.org/10.1287/opre.1090.0698
- Caro, F., & Gallien, J. (2012). Clearance pricing optimization for a fast-fashion retailer. *Operations Research, 60*(6), 1404–1422. https://doi.org/10.1287/opre.1120.1102
- Caro, F., Gallien, J., Díaz, M., García, J., Corredoira, J. M., Montes, M., Ramos, J. A., & Correa, J. (2010). Zara uses operations research to reengineer its global distribution process. *Interfaces, 40*(1), 71–84. https://doi.org/10.1287/inte.1090.0472
- Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. En *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining* (pp. 785–794). ACM. https://doi.org/10.1145/2939672.2939785
- Cleverence. (s.f.). *Retail inventory turnover ratio by industry: Benchmarks, formula, and strategy*. https://www.cleverence.com/articles/for-business/retail-inventory-turnover-ratio-by-industry-5823/
- Finale Inventory. (s.f.). *What is deadstock?* https://www.finaleinventory.com/guides/what-is-deadstock/
- H & M Hennes & Mauritz AB. (2025). *Full-year report 2024*. https://hmgroup.com/wp-content/uploads/2025/01/H-M-Hennes-Mauritz-AB-Full-year-report-2024.pdf
- Heuritech. (s.f.). *Sell-through rate: How to boost sales and streamline your inventory*. https://heuritech.com/articles/sell-through-fashion/
- Januário, L. F. (2023). *Sales forecasting with machine learning: A hybrid approach for the dynamic fashion sector* [Tesis de maestría, Fundação Getulio Vargas]. https://repositorio.fgv.br/items/106ee19d-386a-475a-8437-7095f6940410
- Lourenço, C. E., Januário, L. F., & Santos, V. M. dos. (2025). Optimizing sales forecasting in fashion: A comparative analysis of machine learning and traditional methods. *RELCASI, 17*(1), Artículo 6. https://aisel.aisnet.org/relcasi/vol17/iss1/6
- MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. En *Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability* (Vol. 1, pp. 281–297). University of California Press.
- Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7
