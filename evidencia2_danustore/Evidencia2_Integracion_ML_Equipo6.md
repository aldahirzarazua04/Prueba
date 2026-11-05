---
title: "Evidencia 2 – Integración de la investigación y generación de modelos de ML"
subtitle: "DanuStore · Objetivo 1: recomendación de productos basada en inventario"
author: "Equipo 6 – Nexxus Consulting"
lang: es-MX
---

> **Nota para el equipo.** Este documento integra el trabajo individual disponible de **Aldahir Zarazúa Núñez (A01571549)**: el avance 5.1 (*Investigación de modelos de ML*) y el avance 5.2 (*Código ML – Modelos de clustering*). Las filas marcadas como *[pendiente]* en las tablas de aportaciones son para agregar lo que haya entregado cada integrante; el resto del texto ya está redactado como trabajo de equipo.

# a) Investigación de modelos de ML

## a.1 Problema que se busca resolver

DanuStore es una empresa mexicana del sector *retail* dedicada a la venta de ropa. Cuenta con un catálogo de 130 productos divididos en cuatro categorías (Fitness Wear, Casual Wear, Accessories y Footwear) y vende en siete regiones del país: Ciudad de México, Zona Metropolitana de Monterrey, Zona Metropolitana de Guadalajara, Bajío, Noroeste, Sur y Sureste. Dentro del reto planteado por Danu Analítica, el equipo trabaja el Objetivo 1, que consiste en recomendar productos con base en el inventario disponible. La meta de este objetivo es reducir el sobrestock de la empresa y mejorar la rotación de su inventario, de manera que se minimicen los costos de almacenamiento y el riesgo de que los productos se vuelvan obsoletos antes de venderse, algo especialmente delicado en la industria de la moda, donde las colecciones pierden valor con el paso de las temporadas.

Para entender el problema se trabajó con la base mensual de la empresa, que contiene 21,840 registros de producto-región-mes correspondientes a 2024 y 2025. A partir de este análisis y de las pruebas estadísticas realizadas en etapas anteriores se identificaron cuatro hallazgos que, en conjunto, explican el origen del sobreinventario.

El primer hallazgo es que el inventario permanece demasiado tiempo en las tiendas y almacenes. La mediana de los días de cobertura es de 266.6 días, lo que significa que un producto típico de DanuStore tardaría casi nueve meses en venderse por completo con el ritmo de venta actual. Para una empresa de ropa, donde las tendencias cambian de una temporada a otra, este tiempo representa un riesgo alto de que la mercancía termine liquidándose con pérdidas.

El segundo hallazgo es que la empresa vende muy poco de lo que espera vender. La mediana del cumplimiento de la venta esperada es de apenas 12.01%; es decir, de cada 100 unidades que DanuStore planeaba vender, en realidad solo se venden alrededor de 12. Esta brecha tan grande entre lo esperado y lo real es la causa directa de que se acumule inventario mes con mes.

El tercer hallazgo es que el pronóstico de la empresa no sigue el comportamiento real de las ventas. Entre 2024 y 2025, las unidades esperadas y el stock aumentaron de forma significativa (p < 0.001), mientras que las ventas se mantuvieron prácticamente sin cambios (p = 0.799). Además, las ventas sí presentan variaciones significativas según el mes del año (p < 0.001), pero el pronóstico no refleja esa estacionalidad (p = 0.958). En otras palabras, la empresa aumentó su inventario esperando un crecimiento que no ocurrió y planea igual todos los meses aunque la demanda cambie.

El cuarto hallazgo es que la región tiene un papel determinante en el problema, ya que explica el 88.7% de la variación del cumplimiento. Mientras que en Ciudad de México se cumple el 33.75% de la venta esperada, en el Sureste el cumplimiento cae hasta 6.72%. Esto indica que la empresa asigna inventario de forma muy parecida a regiones que tienen niveles de demanda muy diferentes.

Con base en estos hallazgos, el problema que se busca resolver es que DanuStore planea su inventario con un pronóstico que está muy por encima de la demanda real, que no considera los cambios entre meses y que no distingue entre regiones. Por ello, el proyecto propone utilizar modelos de aprendizaje automático con dos propósitos complementarios: por un lado, pronosticar de mejor manera la demanda de cada producto en cada región; por otro, identificar qué productos y regiones presentan mayor riesgo de sobrestock. Con esta información, la empresa podrá decidir qué productos recomendar, cuáles reducir o dejar de surtir y cuáles conviene mover a otra región donde tengan mejor salida.

## a.2 Casos similares en la industria

### Caso 1: Zara (Inditex)

Zara, la marca principal del grupo español Inditex, es un referente mundial de la llamada moda rápida. Trabaja con colecciones de vida muy corta y enfrentaba dos problemas muy parecidos a los de DanuStore. El primero era decidir cada semana cuántas unidades de cada artículo y de cada talla enviar a cada una de sus tiendas; el segundo era reducir el inventario sobrante al final de cada temporada, cuyos precios de liquidación se definían de forma manual hasta 2007. Para resolver ambos problemas, Zara trabajó junto con investigadores del MIT y de UCLA en el diseño de un proceso analítico para cada uno (Caro y Gallien, 2010, 2012; Caro et al., 2010).

En el problema del reparto, las variables utilizadas fueron las ventas históricas, las solicitudes que hacía cada gerente de tienda, el inventario disponible por talla tanto en la tienda como en el almacén central, y la política de exhibición de cada tienda (Caro et al., 2010). En el problema de las rebajas se usaron las ventas de la temporada regular, los descuentos aplicados, el país de cada tienda y las ventas de las dos liquidaciones anteriores (Caro y Gallien, 2012).

En cuanto a los modelos, para el reparto se combinaron tres piezas: un modelo de regresión que pronostica la demanda como una combinación lineal ponderada de las ventas históricas y la solicitud del gerente, un modelo estocástico que estima las ventas reales que se pueden lograr según el inventario disponible por talla, y un modelo de optimización (programación entera mixta) que decide cuántas unidades enviar a cada tienda. Para las rebajas se utilizó una regresión log-lineal en dos etapas que estima la elasticidad de las ventas al descuento con una constante por país, conectada a un optimizador de precios. En este caso no se usaron modelos de clasificación ni de *clustering*, pero ambos procesos se evaluaron con experimentos controlados, comparando un grupo de tiendas que utilizó el nuevo sistema contra un grupo de control.

Los resultados fueron muy favorables. El nuevo sistema de reparto aumentó las ventas entre 3% y 4%, lo que equivale a unos 275 millones de dólares adicionales en 2007, y además redujo los traspasos de mercancía entre tiendas (Caro y Gallien, 2010). Por su parte, el nuevo proceso de rebajas, probado en Bélgica e Irlanda en 2008, incrementó cerca de 6% los ingresos por liquidación (Caro y Gallien, 2012). Gracias a estos resultados, Zara adoptó ambos procesos a nivel mundial.

### Caso 2: Empresa de ropa en Brasil

Investigadores de la Fundação Getulio Vargas (FGV) estudiaron a una empresa brasileña mediana de ropa, cuyo nombre no se publica, que pronosticaba sus ventas con un promedio móvil para planear su inventario. Esta situación es muy similar a la de DanuStore, que utiliza la variable `units_expected` como su pronóstico de ventas (Lourenço et al., 2025). Aunque los resúmenes publicados no incluyen la lista completa de variables, sí se menciona que los modelos se entrenaron con el historial de ventas de la empresa.

En este estudio se compararon tres modelos de regresión: el promedio móvil que ya usaba la empresa, que corresponde a un método tradicional de series de tiempo; XGBoost, un modelo de aprendizaje automático basado en árboles de decisión con *gradient boosting* (Chen y Guestrin, 2016); y un modelo híbrido que combina ambos enfoques. Tampoco se utilizaron modelos de clasificación ni de *clustering*. Los modelos se evaluaron con el MAPE y con el error absoluto y total en unidades.

Los resultados mostraron que XGBoost redujo en 82% el error total en unidades frente al promedio móvil a lo largo de tres rondas de prueba, aunque en algunos casos el MAPE empeoró (Januário, 2023). El modelo híbrido superó en muchas ocasiones a los otros dos métodos, por lo que los autores recomiendan combinar ambos enfoques en lugar de reemplazar por completo el método tradicional.

### Aprendizajes para DanuStore

Los dos casos coinciden en una idea central: el mayor beneficio se obtiene al sustituir un pronóstico sencillo, ya sea un promedio móvil o la solicitud manual de un gerente, por un modelo que aprenda del historial real de ventas y que tome decisiones distintas para cada tienda o región. Esta es precisamente la debilidad que se encontró en DanuStore, cuyo pronóstico crece aunque las ventas no lo hagan y trata igual a todas las regiones. Además, ninguno de los dos casos utilizó técnicas de *clustering*, lo que deja una oportunidad para que DanuStore segmente primero sus combinaciones de producto-región y, con base en esa segmentación, defina estrategias diferenciadas antes de tomar decisiones de inventario.

## a.3 Indicadores y criterios de referencia

La industria de la moda cuenta con una gran cantidad de indicadores y criterios de referencia que permiten evaluar qué tan sano está el inventario de una empresa. La siguiente tabla compara los más relevantes con la situación actual de DanuStore.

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

La comparación confirma la magnitud del problema. La rotación de DanuStore, de aproximadamente 1.4 vueltas al año, está muy por debajo del rango de 4 a 8 vueltas que se considera adecuado en la moda, e incluso por debajo de H&M, que es una de las empresas con menor rotación del sector. Lo mismo ocurre con los días de cobertura: mientras que la industria maneja entre 45 y 90 días, DanuStore se encuentra en 266.6 días, casi el triple del límite superior. El porcentaje de venta también refleja esta situación, ya que la empresa vende alrededor de 11% de su inventario disponible al mes, cuando la referencia es vender entre 60% y 80% por temporada.

Por otro lado, algunos indicadores no aplican o no se pueden calcular con la información disponible. El GMROI no se puede obtener porque la base no incluye el costo de los productos, y los indicadores de nivel de servicio y quiebres de stock no son un problema en DanuStore, ya que la empresa nunca se queda sin producto; de hecho, su problema es el opuesto. Los indicadores de error de pronóstico, como el WAPE, el MAE y el RMSE, serán los que se utilicen para evaluar si un modelo de aprendizaje automático pronostica mejor que el método actual de la empresa.

Además de estos indicadores, se definieron rangos para clasificar el estado de cada producto según sus días de cobertura. Estos rangos sirven para traducir el resultado de los modelos en decisiones concretas y, como se verá en la sección b, se utilizaron después para nombrar a los grupos obtenidos con el *clustering*.

| Estado | Días de cobertura | Acción sugerida |
|---|---|---|
| Riesgo de desabasto | Menos de 30 | Reabastecer |
| Saludable | 30 a 90 | Mantener |
| Baja rotación | 90 a 180 | Venta cruzada o detener compras |
| Sobrestock | Más de 180 | Descuento dirigido, liquidación |

## a.4 Modelos propuestos

### Modelo 1: Random Forest de regresión

El primer modelo propuesto es un Random Forest de regresión, cuyo propósito es pronosticar cuántas unidades se venderán de cada producto en cada región y mes. Random Forest construye un conjunto de *B* árboles de decisión, donde cada árbol T_b se entrena con una muestra aleatoria de los registros y, en cada división, solo considera una parte de las variables disponibles. El pronóstico final es el promedio de las predicciones de todos los árboles, ŷ(x) = (1/B) Σ T_b(x), lo que reduce el error y el sobreajuste que tendría un solo árbol (Breiman, 2001). Para construir cada árbol, el algoritmo elige las divisiones que generan la mayor reducción del error cuadrático, comparando el error del nodo padre contra el error ponderado de los dos nodos que se forman: Δ = MSE_padre − (n_L/n · MSE_L + n_R/n · MSE_R).

Para evaluar este modelo se utilizaría principalmente el WAPE, complementado con el MAE y el RMSE. El modelo se consideraría adecuado si su error es menor que el del pronóstico actual de la empresa (`units_expected`). Una vez obtenido el pronóstico, a cada valor se le sumaría un inventario de seguridad, con z = 1.65 para un nivel de servicio de 95%, con el fin de obtener un stock objetivo para cada producto-región. Todo el inventario que se encuentre por encima de ese stock objetivo se consideraría exceso: Exceso = max(0, Stock − (ŷ + z·σ)). De esta forma, el modelo no solo indica cuánto se venderá, sino también cuánto inventario sobra en cada caso.

### Modelo 2: K-means sobre las combinaciones producto-región

El segundo modelo propuesto es K-means, un algoritmo no supervisado que busca agrupar las 910 combinaciones de producto-región en segmentos con un comportamiento similar, sin necesidad de una variable objetivo. En la propuesta original, para cada combinación se calcularían, a partir de los 24 meses de historial, la venta promedio mensual, el coeficiente de variación de las ventas, los días de cobertura promedio, el cumplimiento promedio de la venta esperada y el precio de referencia. Como estas variables se encuentran en unidades distintas, se estandarizarían con *z-scores* antes de aplicar el modelo, y a los días de cobertura se les aplicaría un logaritmo para reducir el efecto de los valores extremos.

K-means asigna cada combinación al grupo cuyo centroide está más cerca y después recalcula los centroides como el promedio de los puntos de cada grupo, repitiendo el proceso hasta que los grupos dejan de cambiar (MacQueen, 1967). El algoritmo busca minimizar la suma de las distancias al cuadrado entre cada punto y el centroide de su grupo, J = Σ_k Σ_{x∈C_k} ‖x − μ_k‖². El número de grupos se elegiría con el método del codo, que observa en qué punto la inercia deja de disminuir de forma importante, y con el coeficiente de silueta, s(i) = (b(i) − a(i)) / max(a(i), b(i)), donde a(i) es la distancia promedio de un punto a los de su propio grupo y b(i) la distancia promedio al grupo más cercano. Valores cercanos a 1 indican grupos bien separados (Rousseeuw, 1987).

### Conclusiones y limitantes de la propuesta

Ambos modelos atienden directamente la causa del sobreinventario identificada en el análisis: un pronóstico que no sigue el comportamiento de las ventas, de los meses ni de las regiones. Random Forest permite conocer cuánto se venderá y qué variables influyen más en las ventas, mientras que K-means permite identificar qué grupos de producto-región presentan el problema y qué estrategia aplicar a cada uno. En conjunto, ambos modelos generan una lista de acciones ordenada por prioridad, que es justamente lo que busca el Objetivo 1 del reto.

Sin embargo, existen algunas limitantes que se deben considerar. La base solo cuenta con 24 meses de historial y no incluye información de costos, tallas, promociones ni tiempos de reabastecimiento; además, todavía falta confirmar si el stock registrado corresponde al inicio o al final de cada mes. En el caso de Random Forest, el modelo no puede pronosticar productos nuevos que no tengan ventas previas, ni valores fuera del rango que observó durante el entrenamiento. En el caso de K-means, el número de grupos debe definirse previamente, el modelo es sensible a la escala de las variables y a los valores extremos, y supone que los grupos tienen una forma aproximadamente esférica, por lo que sus resultados deben validarse siempre con una interpretación de negocio.

## a.5 Aportaciones individuales integradas (5.1)

| Integrante | Aportación principal | Qué se integró |
|---|---|---|
| Aldahir Zarazúa Núñez | Diagnóstico del problema, casos Zara y FGV, tabla de indicadores, rangos de cobertura, propuesta Random Forest + K-means | Secciones a.1 a a.4 |
| *[Integrante 2 – pendiente]* | | |
| *[Integrante 3 – pendiente]* | | |

# b) Generación de modelos de aprendizaje automático (código ML)

En el avance 5.2 se implementó la parte de *clustering* propuesta en la investigación del avance 5.1 y se comparó contra un segundo modelo no supervisado, el agrupamiento jerárquico, con el fin de confirmar que la segmentación obtenida no dependiera de un solo algoritmo. El código se desarrolló en Google Colab con las librerías scikit-learn y SciPy, y se encuentra en el notebook `TI3002C_Etapa_5_1_CodigoML_Equipo_6_AldahirZarazuaNunez_2.ipynb`.

## b.1 Preparación de los datos

El punto de partida fue la base mensual de DanuStore, con 21,840 registros y 20 columnas. Como las decisiones de inventario se toman por producto en cada región y no por mes, se resumieron los 24 meses de historial de cada combinación en un solo registro. El resultado fue una tabla de 910 registros, que corresponde a los 130 productos multiplicados por las 7 regiones, y que no presentó valores nulos.

Para cada producto-región se calcularon nueve variables numéricas: la venta promedio mensual, las unidades esperadas promedio, el stock promedio, el cumplimiento promedio de la venta esperada, los días de cobertura promedio, el precio, el monto vendido promedio, la tasa de recompra y el coeficiente de variación de las ventas, que mide qué tan estables son las ventas de un mes a otro. Al revisar la estadística descriptiva se observó que la cobertura va desde menos de 100 hasta más de 600 días, lo que confirma la presencia de valores extremos, mientras que la tasa de recompra casi no varía, ya que se mantiene alrededor de 99.8%.

## b.2 Selección de variables

Para decidir qué variables utilizar en los modelos se analizaron primero las correlaciones. Se eligió la correlación de Spearman porque fue la que mejor funcionó en la etapa 4.3, dado que los datos tienen valores extremos y no todas las relaciones son lineales. El análisis mostró que varias variables repiten prácticamente la misma información: el cumplimiento y la cobertura tienen una correlación de aproximadamente −0.99, lo cual tiene sentido porque mientras más se vende, mayor es el cumplimiento y menor el tiempo que tarda el inventario en venderse; las unidades esperadas y el stock tienen una correlación de aproximadamente 0.98, ya que la empresa asigna su inventario con base en el pronóstico; y la venta promedio se relaciona fuertemente con el cumplimiento y la cobertura (≈ 0.89). Además, el monto vendido es simplemente la venta multiplicada por el precio, y la tasa de recompra no se relaciona con ninguna otra variable.

Para confirmar esta redundancia se aplicó un Análisis de Componentes Principales (PCA) sobre las nueve variables estandarizadas. Con solo tres componentes se explica aproximadamente el 81% de la información total. El primer componente (PC1) agrupa las ventas, el cumplimiento, la cobertura, el stock y el pronóstico, por lo que representa qué tan rápido se vende el inventario; el segundo componente (PC2) está dominado por el precio, con una carga cercana a 0.71; y el tercero (PC3) corresponde principalmente a la recompra.

Con base en estos resultados se decidió trabajar con tres variables, cada una representando una idea distinta. Los días de cobertura se conservaron como el indicador directo del sobreinventario y como representante del PC1; el precio se conservó como representante del PC2, ya que indica cuánto vale cada pieza; y el stock promedio se incluyó porque, para el Objetivo 1, es importante que el tamaño del inventario forme parte del modelo. Las tres variables tienen poca relación entre sí: la cobertura y el stock tienen una correlación moderada (≈ −0.52) y el precio casi no se relaciona con ninguna, por lo que ninguna idea se cuenta dos veces dentro del modelo.

| Variable | Decisión | Motivo |
|---|---|---|
| `cobertura_prom` | Se usa (con logaritmo) | Indicador directo del sobrestock; representa a PC1 |
| `precio` | Se usa | Representa a PC2 |
| `stock_prom` | Se usa (con logaritmo) | Tamaño del inventario, necesario para el Objetivo 1 |
| `venta_prom`, `cumplimiento_prom` | Se eliminan | Repiten la información de la cobertura |
| `esperado_prom` | Se elimina | Casi idéntica al stock |
| `cv_ventas`, `monto_prom`, `recompra_prom` | Se eliminan | Aportan poco, son derivadas o casi no varían |

Es importante aclarar que las variables eliminadas no se perdieron, ya que se utilizaron más adelante para interpretar los grupos formados. Antes de entrenar los modelos se aplicó un logaritmo a la cobertura y al stock, porque ambas tienen valores muy extremos y K-means es sensible a ellos. Después, las tres variables se estandarizaron con `StandardScaler`; este paso es necesario porque ambos modelos agrupan por distancia, y sin la estandarización el stock, que va de 450 a más de 2,000 piezas, pesaría mucho más que el precio o la cobertura. No fue necesario codificar variables categóricas, ya que la región y la categoría solo se usaron para interpretar los resultados.

Esta selección representa un ajuste respecto a lo planteado en la investigación del avance 5.1, donde se proponía usar la venta promedio, el coeficiente de variación, la cobertura, el cumplimiento y el precio. Al revisar las correlaciones se encontró que varias de esas variables decían lo mismo, por lo que se redujo el conjunto a tres variables independientes y se agregó el stock, que no estaba en la propuesta original pero que resulta clave para tomar decisiones de inventario.

## b.3 Modelos e hiperparámetros

Se entrenaron dos modelos de *clustering*. El primero fue K-means, que elige *k* centros, asigna cada producto-región al centro más cercano, recalcula los centros como el promedio de su grupo y repite el proceso hasta que los grupos ya no cambian. El segundo fue el agrupamiento jerárquico, que inicia con cada producto-región como un grupo individual y va uniendo los dos grupos más parecidos hasta formar un solo grupo; el resultado se representa en un dendrograma, que se corta en el número de grupos deseado.

Para cada modelo se utilizaron tres hiperparámetros y, con ellos, se armaron tres ajustes distintos. En K-means, los hiperparámetros fueron el número de grupos (`n_clusters`), la forma de elegir los centros iniciales (`init`, ya sea `k-means++`, que elige centros separados entre sí, o `random`, que los elige al azar) y el número de veces que se repite el algoritmo con distintos inicios para quedarse con el mejor (`n_init`). En el jerárquico, los hiperparámetros fueron el número de grupos en que se corta el dendrograma (`t`), la forma de medir la distancia entre dos grupos al unirlos (`method`) y la forma de medir la distancia entre dos puntos (`metric`).

| Modelo | Ajuste A | Ajuste B | Ajuste C |
|---|---|---|---|
| K-means (`n_clusters`, `init`, `n_init`) | `k-means++`, 10 | `random`, 20 | `k-means++`, 50 |
| Jerárquico (`t`, `method`, `metric`) | `ward`, `euclidean` | `average`, `cityblock` | `complete`, `cosine` |

Todos los ajustes se probaron con un número de grupos de 2 a 10, utilizando las mismas variables estandarizadas y `random_state=123` para que los resultados se puedan repetir. Cabe destacar que K-means y el ajuste A del jerárquico (`ward` con distancia euclidiana) buscan el mismo objetivo, que es formar grupos con la menor variación posible dentro de cada uno, por lo que representan la comparación más justa entre ambos modelos.

Para elegir el número de grupos se combinaron varios criterios. En el método del codo, la curva no es tan marcada, pero la suma de distancias dentro de los grupos (WCSS) baja de manera importante al pasar de 2 a 3 grupos, de aproximadamente 1,720 a 1,260, y a partir de ahí disminuye más despacio. La silueta más alta de K-means también se obtuvo con k = 3 (≈ 0.35), por lo que ambos criterios coinciden. En el jerárquico, el dendrograma muestra que las líneas verticales más largas están en las últimas uniones, y al cortarlo en tres grupos se obtiene la división más clara; además, el ajuste ward alcanza su silueta más alta justo en k = 3. Por último, tres grupos son precisamente los que se necesitan para el Objetivo 1, ya que permiten distinguir entre productos con mejor rotación, rotación intermedia y sobrestock. Por todas estas razones se trabajó con k = 3.

## b.4 Comparación y selección del mejor modelo

Los seis ajustes se compararon con k = 3 utilizando tres métricas de validación interna. La silueta mide qué tan bien ubicado está cada punto en su grupo y va de −1 a 1, donde un valor más alto es mejor. El índice de Calinski-Harabasz mide qué tan separados están los grupos entre sí, y también un valor más alto es mejor. El índice de Davies-Bouldin mide qué tan parecido es cada grupo a su grupo más cercano, por lo que en este caso un valor más bajo es mejor. Para elegir el mejor ajuste se siguieron dos reglas: primero, se descartaron los ajustes que tuvieran algún grupo con menos del 5% de los datos (menos de 46 producto-región), porque un grupo tan pequeño no sirve para tomar decisiones; después, de los ajustes restantes, se eligió el de mayor silueta.

| Modelo | Ajuste | Silhouette ↑ | Calinski-Harabasz ↑ | Davies-Bouldin ↓ | Grupo más pequeño |
|---|---|---|---|---|---|
| **K-means** | **C** | **0.352** | **528.9** | **1.027** | 169 |
| K-means | A | 0.351 | 528.9 | 1.032 | 173 |
| K-means | B | 0.351 | 528.9 | 1.032 | 173 |
| Jerárquico | A | 0.328 | 449.3 | 1.097 | 171 |
| Jerárquico | C | 0.318 | 449.1 | 1.111 | 165 |
| Jerárquico | B | 0.301 | 366.2 | 1.062 | 48 |

Los resultados muestran que los tres ajustes de K-means son los mejores en las tres métricas, con una silueta de aproximadamente 0.35, el mayor índice de Calinski-Harabasz y el menor índice de Davies-Bouldin, por lo que K-means resultó ser el mejor modelo. Entre los tres ajustes de K-means casi no hay diferencia, ya que la silueta solo cambia en el tercer decimal, pero el ajuste C (`k-means++` con `n_init=50`) es el que obtuvo la silueta más alta, con 0.352. Dentro del agrupamiento jerárquico, el mejor fue el ajuste A (ward con distancia euclidiana), con una silueta de 0.328, ligeramente por debajo de K-means. Los ajustes B y C del jerárquico quedaron más abajo; en particular, el ajuste B estuvo cerca de ser descartado, ya que su grupo más pequeño tiene 48 producto-región, apenas por encima del límite de 46. Al graficar las métricas para distintos números de grupos se observó además que K-means supera al jerárquico en la silueta y en Calinski-Harabasz para casi cualquier valor de k, por lo que su ventaja no depende de haber elegido tres grupos.

Como los tres ajustes de K-means quedaron prácticamente empatados, se revisó cuál de ellos era más estable. Para ello se volvió a entrenar cada ajuste cambiando la semilla aleatoria de 0 a 9 y se comparó cada resultado contra el del ajuste C mediante el Índice de Rand Ajustado (ARI), donde un valor de 1 indica que las dos agrupaciones son idénticas. Los tres ajustes resultaron muy estables, con valores de ARI superiores a 0.98 en todas las semillas, lo que significa que solo cambian de grupo unos cuantos producto-región que se encuentran en la frontera. Sin embargo, el ajuste C fue el único que produjo exactamente el mismo resultado con las diez semillas (ARI = 1.000), lo que, sumado a que tiene la silueta más alta, lo confirma como el mejor ajuste.

También se comparó si K-means y el agrupamiento jerárquico encontraban los mismos grupos. El ARI entre el K-means C y el jerárquico ward fue de 0.656, lo que indica que ambos modelos encontraron grupos parecidos, aunque no idénticos. Como se observó en el biplot, ambos modelos identifican casi igual al grupo de productos de precio alto, y la diferencia se concentra en la frontera entre los dos grupos de precio normal.

Finalmente, se analizó la calidad del modelo final. K-means necesitó 8 iteraciones para que los grupos dejaran de cambiar, con una WCSS final de 1,260.2. Al calcular la silueta de cada producto-región, solo 16 de las 910 combinaciones (≈ 2%) obtuvieron un valor negativo, es decir, que se parecen más a otro grupo que al suyo; de ellas, 13 pertenecen al grupo de precio alto, que es el menos definido. Por lo tanto, el modelo final seleccionado fue **K-means con el ajuste C (`n_clusters=3`, `init='k-means++'`, `n_init=50`)**.

## b.5 Interpretación de los clusters

Para interpretar los resultados se asignó a cada producto-región el grupo obtenido con el modelo final y los grupos se ordenaron de menor a mayor cobertura, de modo que el cluster 0 es el de mejor rotación y el cluster 2 el de peor rotación. Después se les asignó un nombre según los rangos de días de cobertura definidos en la investigación del avance 5.1.

| Cluster | Nombre | Producto-región | ¿Quiénes son? | Venta/mes | Cumplimiento | Cobertura | Precio | Stock |
|---|---|---|---|---|---|---|---|---|
| 0 | Baja rotación | 322 (35%) | CDMX, Monterrey y Guadalajara (≈ 93%); precio normal | ≈ 377 | ≈ 25% | ≈ 159 días | ≈ 69 | ≈ 1,761 |
| 1 | Sobrestock de precio alto | 169 (19%) | Productos caros (67% Footwear) en las 7 regiones | ≈ 169 | ≈ 13% | ≈ 336 días | ≈ 155 | ≈ 1,417 |
| 2 | Sobrestock severo | 419 (46%) | Bajío, Noroeste, Sur y Sureste (≈ 93%); precio normal | ≈ 93 | ≈ 10% | ≈ 370 días | ≈ 66 | ≈ 1,025 |

El cluster 0, llamado de baja rotación, agrupa 322 combinaciones (35% del total) y es el grupo con mejor desempeño de la empresa. Es el único con ventas y cumplimiento altos, con una venta promedio de 377 unidades al mes y un cumplimiento de 25%, y tiene la cobertura más baja, de aproximadamente 159 días. Está formado casi en su totalidad (≈ 93%) por combinaciones de Ciudad de México, Monterrey y Guadalajara, y el resto pertenece al Bajío. También es el grupo con el mayor stock, de unas 1,761 piezas, ya que son las regiones a las que más inventario se envía. Un aspecto relevante es que las ventas no se utilizaron para formar los grupos y, aun así, este grupo las tiene claramente más altas, lo que confirma que la cobertura y el stock sí resumen el comportamiento de venta. A pesar de ser el mejor grupo, su cobertura sigue por encima de los 90 días considerados saludables, por lo que también presenta exceso de inventario.

El cluster 1, llamado sobrestock de precio alto, es el más pequeño, con 169 combinaciones (19%). Lo que más lo distingue es su precio, de aproximadamente 155, más del doble que el de los otros dos grupos. Está compuesto en 67% por productos de la categoría Footwear, como botas y *sneakers*, y a diferencia de los otros grupos incluye combinaciones de las siete regiones en proporciones parecidas, ya que reúne a los productos caros sin importar dónde se vendan. Sus ventas, cumplimiento y stock son intermedios, pero su cobertura, de unos 336 días, ya se encuentra en nivel de sobrestock. Es también el grupo menos definido, con una silueta promedio de 0.24, porque reúne productos caros con coberturas muy distintas: algunos se venden bien y otros no.

El cluster 2, llamado sobrestock severo, es el más grande, con 419 combinaciones (46%), y concentra la situación más grave. Tiene las ventas más bajas (≈ 93 unidades al mes), el cumplimiento más bajo (≈ 10%) y el stock más bajo (≈ 1,025 piezas), pero al mismo tiempo la cobertura más alta, de unos 370 días, además de las ventas más inestables. Esto significa que, aunque es el grupo con menos inventario, ese inventario sigue siendo demasiado para lo poco que vende. Está formado casi por completo (≈ 93%) por combinaciones del Bajío, Noroeste, Sur y Sureste.

En conjunto, la interpretación muestra que ningún grupo alcanza una cobertura saludable, lo que confirma que el sobreinventario de DanuStore es un problema general de la empresa. Sin embargo, el problema es mucho más grave en las regiones con menores ventas y en los productos de precio alto, y dos de cada tres combinaciones de producto-región se encuentran en sobrestock. Estos resultados también confirman lo encontrado en la etapa 4.3: entre los productos de precio normal, la región es lo que más separa a los grupos, mientras que en los productos caros el precio los separa sin importar la región. El problema, por lo tanto, no es solo cuánto inventario hay, sino cuánto inventario hay en comparación con lo que realmente se vende en cada región.

Para visualizar los grupos se elaboró un biplot con PCA, que resume las tres variables en dos componentes que explican el 85% de la información, por lo que la gráfica representa bien los datos. En el biplot, la flecha del precio apunta hacia arriba, la de la cobertura hacia la derecha y la del stock hacia la izquierda. Por ello, el cluster 1 se ubica en la parte superior, el cluster 0, con mucho stock y poca cobertura, a la izquierda, y el cluster 2, con mucha cobertura, a la derecha, con una separación muy clara entre los tres.

## b.6 Aplicación al Objetivo 1

Para llevar los resultados al Objetivo 1 se propuso una acción para cada grupo y se estimó el dinero detenido en inventario, calculado como el inventario que sobra multiplicado por el precio: max(0, stock promedio − venta promedio) × precio. Como la base de datos no incluye el costo de los productos, se utilizó el precio de venta, por lo que este monto debe tomarse solo como una referencia para comparar los grupos entre sí.

| Cluster | Acción propuesta | Dinero detenido | % del total | Promedio por producto-región |
|---|---|---|---|---|
| 0 – Baja rotación | Venta cruzada y frenar nuevas compras | ≈ $31.1 M | 34.7% | ≈ $96 mil |
| 1 – Sobrestock de precio alto | Descuentos dirigidos y traspaso a zonas metropolitanas | ≈ $33.1 M | 37.0% | ≈ $196 mil |
| 2 – Sobrestock severo | Liquidación y dejar de surtir | ≈ $25.4 M | 28.3% | ≈ $61 mil |

Para el cluster 0 se propone aplicar venta cruzada y frenar nuevas compras. Estas combinaciones son las que mejor se venden, por lo que no conviene liquidarlas, pero sí dejar de enviarles más inventario hasta que su cobertura baje a niveles saludables y aprovechar su flujo de clientes para impulsar otros productos. Aunque es el grupo con mejor rotación, concentra el 34.7% del dinero detenido, ya que las zonas metropolitanas son las que reciben los inventarios más grandes.

Para el cluster 1 se proponen descuentos dirigidos y el traspaso de mercancía hacia las zonas metropolitanas, donde se vende mejor. Este grupo, a pesar de ser el más pequeño, es el que más dinero tiene detenido en total (37.0%), porque cada pieza vale más del doble que en los otros grupos. La diferencia es todavía mayor al analizar el promedio por producto-región: el cluster 1 tiene alrededor de $196 mil detenidos por combinación, el doble que el cluster 0 y más del triple que el cluster 2. Por ello, es el grupo donde los descuentos y traspasos tendrían el mayor impacto económico y debería atenderse con prioridad.

Para el cluster 2 se propone liquidar el inventario y dejar de surtir estas combinaciones, o reducir drásticamente lo que se envía. Son productos que se venden muy poco en regiones de baja demanda, por lo que seguir enviándoles inventario solo aumenta el riesgo de obsolescencia. Aunque su dinero detenido promedio es el más bajo, al ser el grupo más numeroso representa el 28.3% del total.

## b.7 Relación entre la investigación (5.1) y el código (5.2)

La implementación del avance 5.2 retoma directamente lo propuesto en la investigación del avance 5.1. El modelo K-means sobre las 910 combinaciones de producto-región, con estandarización y logaritmo en la cobertura, se implementó tal como se planeó y resultó ser el mejor modelo de segmentación. Los criterios para elegir el número de grupos, el método del codo y la silueta, también se aplicaron, y además se complementaron con los índices de Calinski-Harabasz y Davies-Bouldin, con el análisis del dendrograma y con el Índice de Rand Ajustado para evaluar la estabilidad. Los rangos de cobertura definidos en la investigación (30, 90 y 180 días) se utilizaron para nombrar a los clusters y como líneas de referencia en el análisis visual.

La principal diferencia entre ambos avances está en las variables del modelo, que se redujeron de cinco a tres después de revisar las correlaciones y el PCA, como se explicó en la sección b.2. Por otro lado, el Random Forest de regresión propuesto en la investigación todavía no se ha implementado. Este modelo es el siguiente paso del proyecto, ya que permitirá pronosticar la demanda de cada producto-región, compararla contra el pronóstico actual de la empresa mediante el WAPE, el MAE y el RMSE, y calcular el stock objetivo y el exceso de inventario de cada combinación.

## b.8 Conclusiones y siguientes pasos

A partir del análisis de correlaciones y del PCA se identificó que varias variables repetían la misma información, por lo que el modelo se construyó con tres variables que describen aspectos distintos del inventario: qué tan lento se vende (cobertura), cuánto vale cada pieza (precio) y qué tan grande es el inventario (stock). Con estas variables, K-means con tres grupos resultó ser el mejor modelo de segmentación, con una silueta de 0.352 y un índice de Davies-Bouldin de 1.03, por encima del agrupamiento jerárquico con el método ward (silueta de 0.328). El ajuste seleccionado (`k-means++` con `n_init=50`) además demostró ser completamente estable ante cambios en la semilla aleatoria, y ambos modelos encontraron grupos parecidos, con un ARI de 0.66.

Los tres grupos obtenidos traducen el diagnóstico del problema en acciones concretas para el Objetivo 1. Las combinaciones de mejor rotación en las tres zonas metropolitanas requieren frenar compras y aplicar venta cruzada; los productos de precio alto, principalmente calzado, requieren descuentos dirigidos y traspasos, y son la prioridad porque concentran la mayor parte del dinero detenido; y las combinaciones de baja venta en el Bajío, Noroeste, Sur y Sureste requieren liquidación y dejar de surtir.

Como siguiente paso se implementará el Random Forest propuesto en la investigación para pronosticar la demanda, medir su error frente al pronóstico actual de la empresa y usar ese pronóstico para calcular el stock objetivo y el exceso de cada producto-región, de manera que se puedan priorizar las acciones dentro de cada cluster. Entre las limitantes del trabajo actual destacan que el dinero detenido se calculó con el precio de venta y no con el costo, que solo se cuenta con 24 meses de historial y que el grupo de precio alto es el menos definido, por lo que sus recomendaciones deben revisarse caso por caso.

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
