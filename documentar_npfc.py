# Documenta el notebook UF4.M2.1 (NPFC) con el mismo estilo del notebook de Correlaciones (DanuStore):
# celdas de texto narrativas antes de cada bloque de código y párrafos de interpretación después de los resultados.
# No se modifica ninguna celda de código ni sus salidas.
# Uso: python3 -I documentar_npfc.py entrada.ipynb salida.ipynb
import json, sys

REEMPLAZAR = {}   # índice de celda markdown original -> texto nuevo
ANTES = {}        # índice de celda de código -> texto que se inserta antes
DESPUES = {}      # índice de celda de código -> texto que se inserta después
ELIMINAR = {34}   # celda de código vacía (2.4)

REEMPLAZAR[0] = "# UF4.M2.1 Algoritmos No Supervisados"

REEMPLAZAR[2] = """## Descripción del Problema

El caso de estudio, al igual que en las entregas pasadas, corresponde al **NPFC-Test 23A**, que registra la experiencia de estudiantes durante una prueba digital de aproximadamente 20 minutos, formada por 22 tareas (meditación, matemáticas, estimulación auditiva, concentración, video y preguntas emocionales). Durante la prueba, se capturó un registro por segundo con información multimodal:

- **EEG (diadema Muse 2):** actividad cerebral en 5 bandas (Delta, Theta, Alpha, Beta y Gamma) y 4 electrodos (TP9 y TP10 temporales, AF7 y AF8 frontales).
- **Empatica:** señales fisiológicas (temperatura, EDA y BVP).
- **FlexQuiz:** tipo de tarea y autoevaluaciones de foco, valencia y arousal (escala de 1 a 5).
- **Py-Feat:** emociones detectadas en el rostro.
- **Perfil del participante:** edad, género, horas de sueño, cansancio, estrés y consumo de sustancias.

El problema que atiende el equipo es entender cómo la cantidad de sueño de la noche anterior se relaciona con la concentración de los estudiantes, tanto en lo que reportan (foco autoevaluado), como en su actividad cerebral (ondas theta). En la fase anterior (EDA y prueba de hipótesis) no se encontraron diferencias significativas entre los grupos de sueño, y se observó que las 20 variables de EEG son muy redundantes entre sí.

**Objetivo de la actividad:** aplicar algoritmos de aprendizaje **no supervisado** a la actividad cerebral (EEG) de los participantes, para (1) reducir las 20 variables de EEG con PCA, (2) buscar grupos naturales de actividad cerebral con K-means y clustering jerárquico, y (3) revisar si esos grupos se relacionan con el tipo de tarea o con el grupo de sueño.

## Hipótesis Planteada

- **H₁:** Los participantes que durmieron **menos de 6 horas** la noche anterior se autoevalúan con menor foco y presentan mayor actividad de ondas theta, en comparación con quienes durmieron 6 horas o más.
- **H₀:** No existe diferencia en el foco autoevaluado ni en la actividad theta entre ambos grupos.

Para conectar la hipótesis con el clustering, se toma en cuenta que los algoritmos no saben cuánto durmió cada persona. Por lo tanto, si el sueño realmente cambiara la actividad cerebral, se esperaría que algún grupo encontrado concentrara a los participantes de menos de 6 horas."""

REEMPLAZAR[3] = """# 0. Lectura de Archivos y Bibliotecas

### Bibliotecas

Además de las bibliotecas que se han utilizado previamente en las entregas, como pandas, numpy, matplotlib y seaborn, en esta entrega se agregan algunas otras que permiten realizar la reducción de dimensionalidad y el clustering:

- **adjustText:** para acomodar las etiquetas del biplot y de la gráfica de participantes, para que no se encimen y facilitar la lectura de las gráficas. Como no viene incluida en Colab, se instala primero con `pip`.
- **scikit-learn:** utilizada para la estandarización (`StandardScaler`), el análisis de componentes principales (`PCA`), el algoritmo `KMeans` y las métricas de evaluación (`silhouette_score`, `silhouette_samples` y `adjusted_rand_score`).
- **scipy:** utilizada para calcular las matrices de distancia (`pdist`, `squareform`) y para el clustering jerárquico (`linkage`, `dendrogram`, `fcluster` y `cophenet`)."""

ANTES[6] = """Posteriormente, se conecta Google Drive con Colab, ya que el archivo de datos se encuentra guardado en la carpeta del equipo."""

REEMPLAZAR[7] = """### Lectura del Archivo

Se lee el archivo `NPFC_preprocesado.csv`, que corresponde a la base que se dejó preparada en la actividad pasada. En esta base, cada registro representa a **un participante en una tarea**, con el promedio de las 20 variables de EEG de los segundos que duró la tarea, junto con el tipo de tarea y el grupo de sueño del participante."""

REEMPLAZAR[9] = """#### Info Básica del Archivo

Una vez cargado el archivo, se realiza una revisión rápida del número de registros, variables y participantes, para confirmar que se cargó la base correcta."""

DESPUES[10] = """La base cuenta con **440 registros** (20 participantes × 22 tareas), 24 variables y 20 participantes, lo que coincide con lo trabajado en la actividad pasada."""

REEMPLAZAR[11] = """# 1. Preparación de las Variables

### Definición de Variables de EEG y Distribución de Variables Categóricas

Se comienza armando la lista de las 20 variables de EEG, combinando las 5 bandas con los 4 electrodos (por ejemplo, `Delta_TP9`, `Delta_AF7`, ..., `Gamma_TP10`). Estas son las únicas variables que entran a los algoritmos.

Posteriormente, se revisa cómo está repartida la base en las variables categóricas que se utilizarán para interpretar los grupos, de acuerdo a la hipótesis: el tipo de tarea y el grupo de sueño."""

DESPUES[12] = """Se observa que la base cuenta con 200 registros de autoevaluación, 140 de foco y 100 de emociones. Respecto al sueño, **14 participantes durmieron 6 horas o más y 6 durmieron menos de 6 horas**, lo que se debe tomar en cuenta al interpretar las proporciones de cada grupo."""

REEMPLAZAR[13] = """### Definición de Variables Categóricas y Numéricas

Tomando lo ya declarado en la entrega pasada, se separan las variables en dos listas:

- **Variables categóricas:** `Subject_ID`, `Task_Num`, `Tipo_Tarea` y `Grupo`. Se utilizan únicamente para describir los grupos, pero **no** se usan dentro de los algoritmos.
- **Variables numéricas:** las 20 variables de EEG, que son las que reciben el PCA y los modelos de clustering."""

REEMPLAZAR[15] = """#### Conversión de Variables

Al leer el archivo desde Drive, Colab puede tomar tipos de datos diferentes a los establecidos por el equipo. Por esto, se convierten las variables categóricas al tipo `category`, y se asegura que las variables de EEG sean numéricas con `to_numeric`.

Adicionalmente, se crea una copia del dataframe (`df_original`) antes de estandarizarlo, por si se necesitan los valores originales para explicar algún resultado."""

REEMPLAZAR[17] = """### Estandarización

Tanto el PCA como K-means trabajan con distancias, por lo que, si una variable tuviera valores más grandes que las demás, dominaría el análisis. Por esto, se estandarizan las 20 variables con `StandardScaler`, que a cada valor le resta el promedio de su columna y lo divide entre su desviación estándar (z-scores). De esta forma, todas las variables quedan en la misma escala y pesan igual.

Finalmente, se muestra la media y la desviación estándar de cada variable, para comprobar que la estandarización se realizó correctamente."""

DESPUES[18] = """Todas las variables quedan con **media 0 y desviación estándar 1**, por lo que la estandarización es correcta."""

REEMPLAZAR[19] = """# 2. Reducción de Dimensionalidad por medio de PCA

Como se vio en clase, el análisis de componentes principales (PCA) crea nuevas variables, denominadas componentes principales, que son combinaciones de las variables originales. El primer componente es la dirección en la que los datos varían más, el segundo la siguiente (sin repetir la información del primero), y así sucesivamente.

El objetivo de este análisis es encontrar la mayor representación de los datos con el mínimo número de variables posibles, ya que, como se observó en la matriz de correlación del EDA, muchas variables de EEG representan prácticamente lo mismo."""

REEMPLAZAR[20] = """### 2.1 Aplicación de PCA

Se comienza aplicando el PCA con **todos** los componentes posibles (20), para conocer cuánta varianza explica cada uno. Posteriormente, se arma una tabla con la varianza de cada componente y su varianza acumulada (cuánto de los datos va representando).

NOTA: Para este análisis, el equipo utilizó un criterio del **80% de varianza acumulada**."""

REEMPLAZAR[22] = """Se observa la representación de la varianza de cada componente, junto con su acumulada."""

DESPUES[23] = """El primer componente explica el **31.4%** de la varianza y el segundo el **23.2%**. Con 4 componentes se llega al 78.6%, y con 5 componentes al **85.3%**."""

REEMPLAZAR[24] = """### Scree Plot

Se procede a graficar el Scree Plot, que permite observar de manera más visual cuánto representa cada componente del total. Las barras indican la varianza de cada componente, la línea naranja la varianza acumulada, y la línea gris punteada el criterio del 80%."""

REEMPLAZAR[26] = """Se puede observar que los primeros 4 componentes concentran casi toda la información, y que a partir del quinto componente las barras se aplanan, pues cada componente adicional aporta muy poca varianza. La línea de varianza acumulada cruza el criterio del 80% entre el componente 4 y el 5."""

REEMPLAZAR[27] = """#### Número Óptimo de Componentes

Para no elegir el número de componentes "a ojo", se calcula de manera automática el número mínimo de componentes cuya varianza acumulada alcanza el 80%. Esto se realiza contando cuántos componentes quedan por debajo del criterio, y sumando uno."""

DESPUES[28] = """**Se eligen 5 componentes**, que explican el **85.3%** de la varianza (PC1 = 31.4%, PC2 = 23.2%, PC3 = 13.9%, PC4 = 10.1% y PC5 = 6.7%). Con 4 componentes solo se alcanzaría el 78.6%, por debajo del criterio, mientras que del componente 6 en adelante, cada uno aporta menos del 5%. Esto permite pasar de **20 variables a 5 componentes**, conservando más del 85% de la información.

*(Nota: el mensaje del `print` dice "70%", pero el cálculo utiliza el criterio de 80%.)*"""

REEMPLAZAR[29] = """### 2.2 Aplicación de PCA con el Número Óptimo de Componentes

Una vez determinado el número óptimo, se vuelve a ajustar el PCA, ahora únicamente con los 5 componentes seleccionados. Los nuevos valores de cada registro se guardan en `scores` y en el dataframe `df_pcs`.

Esta es precisamente la **reducción de dimensionalidad**: cada registro deja de estar descrito por 20 variables y pasa a estar descrito por 5 componentes. Sobre estos componentes se entrenan los modelos de clustering."""

DESPUES[30] = """La dimensión de la base pasa de **(440, 20)** a **(440, 5)**."""

REEMPLAZAR[31] = """### 2.3 Visualización de Componentes por medio de Biplot

Se grafica el biplot de PC1 vs PC2, donde cada punto representa a un participante en una tarea (coloreado por tipo de tarea), y cada flecha representa a una variable de EEG. Las coordenadas de las flechas se calculan multiplicando la carga de cada variable por el valor máximo del componente, para que se vean en la misma escala que los puntos.

En un comportamiento promedio, las flechas que crean un ángulo pequeño representan variables muy correlacionadas, las flechas en ángulo recto representan variables sin relación, y las flechas opuestas, una correlación negativa."""

REEMPLAZAR[33] = """### 2.4 Interpretación

Una vez observado el biplot, y tomando en cuenta las cargas de cada componente, se interpreta lo que representa cada uno:

| Componente | Varianza | ¿Qué representa? |
|---|---|---|
| PC1 | 31.4% | Potencia de los electrodos **temporales** (TP9 y TP10) |
| PC2 | 23.2% | Potencia del electrodo **frontal izquierdo AF7** |
| PC3 | 13.9% | Ondas **rápidas** (Beta/Gamma) contra ondas **lentas** |
| PC4 | 10.1% | Ondas lentas del electrodo **frontal derecho AF8** |
| PC5 | 6.7% | Componente menor, sin un patrón claro |

**¿Cuáles pares de variables están más correlacionadas entre sí?** Las bandas del **mismo electrodo**, en especial en AF7: `Delta_AF7` – `Theta_AF7` (0.97), `Theta_AF7` – `Alpha_AF7` (0.96) y `Delta_AF7` – `Alpha_AF7` (0.94). También destacan `Theta_AF8` – `Alpha_AF8` (0.84), `Delta_TP10` – `Theta_TP10` (0.83) y `Delta_TP9` – `Theta_TP9` (0.82). En el biplot, esto se observa en que las flechas de AF7 apuntan juntas hacia PC2, y las de TP9/TP10 hacia PC1. Esta redundancia es justamente la que permite resumir las 20 variables en 5 componentes.

**¿Cuáles son las más diferentes?** Las variables de **electrodos distintos**, principalmente AF7 contra los temporales: `Delta_TP10` – `Delta_AF7` (-0.01), `Theta_TP10` – `Theta_AF7` (-0.03), `Gamma_TP9` – `Delta_AF7` (-0.11) y `Gamma_TP9` – `Theta_AF7` (-0.13). Al tener una correlación cercana a 0, son prácticamente independientes, y en el biplot sus flechas forman ángulos cercanos a 90°.

Adicionalmente, se destacan dos hallazgos:

- **Tipo de tarea:** los colores de autoevaluación, foco y emociones aparecen mezclados, por lo que la actividad cerebral no cambia realmente de acuerdo al tipo de tarea.
- **Grupo atípico:** existe un grupo de 11 registros muy separado hacia abajo (PC2 ≈ -12.5), que pertenece a un mismo participante (**T003-15**), con una señal de AF7 fuera de lo normal."""

REEMPLAZAR[35] = """# 3. Determinación del Número Óptimo de Clusters

A continuación, se determina el número óptimo de clusters tanto para K-means como para el clustering jerárquico, utilizando los componentes principales obtenidos.

Se comienza guardando los 5 componentes en `X`, que es la entrada que reciben K-means y el coeficiente Silhouette."""

REEMPLAZAR[37] = """### 3.1 K-means: Método del Codo (Elbow Plot)

Se entrena K-means para cada valor de k de 2 a 10, y en cada caso se guarda la **WCSS** (la suma de las distancias al cuadrado de cada punto respecto a su centroide), así como el coeficiente **Silhouette**. Se utilizan los mismos parámetros de la entrega pasada (`init='random'`, `n_init=20`, `random_state=123`), donde `n_init=20` repite el algoritmo con 20 inicios distintos y se queda con el mejor, mientras que `random_state` permite que el resultado siempre sea el mismo.

Como se vio en clase, entre más avanza k, más baja la WCSS, y cuando ya no baja tan fuerte, agregar más grupos ya no mejora mucho el modelo. Ese punto es el **codo**. Finalmente, se grafican ambas curvas lado a lado, utilizando el Silhouette como apoyo para ver qué tan separados quedan los grupos."""

REEMPLAZAR[39] = """### Resumen de la Gráfica

Para justificar el codo con números, se arma una tabla con la WCSS, el porcentaje de reducción de la WCSS al agregar un cluster, y el Silhouette de cada k.

Posteriormente, se selecciona k de manera automática: se toma el valor de k **más pequeño** cuyo Silhouette esté a 0.02 o menos del máximo. Esto se realiza con la intención de que, cuando dos opciones son casi igual de buenas, se prefiera la más simple de interpretar."""

REEMPLAZAR[41] = """**Justificación de k = 3:**

- La WCSS baja un **31.2%** al pasar de k = 2 a k = 3, pero solo un 18.8% de 3 a 4 y un 13.5% de 4 a 5. A partir de k = 3 la mejora es mucho menor, por lo que ahí se forma el **codo**.
- El Silhouette de k = 3 (**0.294**) es prácticamente igual al máximo (0.300 con k = 4). Al ser casi igual de buenos, se prefiere el modelo más simple, por lo que se selecciona **k = 3**."""

REEMPLAZAR[42] = """### 3.2 Clustering Jerárquico con dos Distancias

Como se menciona en los requerimientos, se realizan las pruebas con dos tipos de distancia diferentes:

- **Euclidiana:** la distancia en línea recta entre dos puntos. Se utiliza con el enlace **Ward**, que une los grupos que menos aumentan la variación interna.
- **Manhattan:** la suma de las diferencias absolutas en cada componente. Se utiliza con el enlace **promedio** (`average`), ya que Ward solo funciona con la distancia euclidiana.

Se comienza creando un diccionario con ambas configuraciones, y dos diccionarios vacíos donde se guardarán las matrices de enlace (para los dendrogramas) y las matrices de similitud."""

ANTES[44] = """Para el clustering jerárquico, el análisis se realiza **por participante**, y no por tarea. Para esto, se calcula el promedio de cada participante en los 5 componentes, quedando una tabla de 20 participantes × 5 componentes.

Esto se realiza con la intención de que el dendrograma y la matriz de similitud se puedan leer con nombres, y poder observar directamente si las personas con menos horas de sueño quedan juntas. Adicionalmente, se guarda el grupo de sueño de cada participante, y se acortan los nombres (por ejemplo, `T003-00`) para las gráficas."""

DESPUES[44] = """Se obtiene una tabla de **20 × 5**. Desde este punto, destacan dos participantes con valores alejados del resto: T003-10 (PC1 = -4.14) y T003-15 (PC2 muy negativo)."""

ANTES[45] = """### Matriz de Similitud

Para cada distancia, se comienza calculando la distancia entre cada par de participantes, y se convierte en **similitud en porcentaje** con la fórmula `(1 - distancia / distancia máxima) × 100`, donde 100% significa que los participantes son idénticos. Posteriormente, se calcula la matriz de enlace del jerárquico.

Finalmente, se grafica la matriz de similitud, ordenando a los participantes de acuerdo al dendrograma, para que los participantes parecidos queden juntos. Se grafica únicamente el triángulo de abajo, pues la matriz funciona como espejo. Los **bloques más oscuros cerca de la diagonal** representan grupos de participantes parecidos, lo que ayuda a determinar el valor de t."""

DESPUES[45] = """Con la distancia euclidiana se observan **dos bloques principales** de participantes (de T003-00 a T003-33, y de T003-10 a T003-22). Por otro lado, **T003-15 tiene similitudes muy bajas con todos los participantes (de 0% a 29%)**, lo que confirma que es un participante atípico."""

REEMPLAZAR[46] = """### 3.3 Comparación de Distancias y Selección del Valor de t

Para cada distancia, y para cada número de grupos (t de 2 a 6), se calculan tres medidas:

1. **Silhouette:** entre más alto, mejor separados están los grupos.
2. **Correlación cofenética:** qué tan bien respeta el dendrograma las distancias reales entre participantes. Entre más cerca de 1, mejor.
3. **Tamaño de los grupos:** se descartan las soluciones donde un grupo concentra más del 90% de los participantes.

Finalmente, se grafica el Silhouette de cada distancia según el número de grupos."""

DESPUES[47] = """- **Euclidiana:** tiene una correlación cofenética de **0.577**, un Silhouette entre 0.25 y 0.30, y grupos más balanceados (por ejemplo, [11, 9] con t = 2).
- **Manhattan:** tiene una correlación cofenética mucho mayor (**0.863**) y un Silhouette más alto (hasta 0.418), pero con grupos muy desbalanceados ([19, 1] con t = 2 y [2, 17, 1] con t = 3)."""

REEMPLAZAR[48] = """### Consistencia entre Distancias

Para responder si los resultados son consistentes al utilizar diferentes métricas de distancia, se comparan los grupos que forma cada una por medio del **Índice de Rand Ajustado (ARI)**, donde 1 significa que ambas distancias forman exactamente los mismos grupos, y un valor cercano a 0 que coinciden como si fuera al azar."""

DESPUES[49] = """**Los resultados no son consistentes.** El ARI va de **0.02 a 0.17** para t de 2 a 5 (con t = 3 es de 0.10), y únicamente con t = 6 sube a 0.58. Esto indica que las dos distancias agrupan a los participantes de manera muy distinta, lo que a su vez es señal de que la estructura de grupos es débil."""

ANTES[50] = """### Selección de la Distancia y de t

Para seleccionar la distancia y el valor de t con reglas claras, se comienza descartando las soluciones donde un grupo tiene más del 90% de los participantes. Posteriormente, para cada distancia se toma el valor de t más pequeño cuyo Silhouette esté a 0.02 o menos del máximo (misma regla que en K-means).

Finalmente, entre las dos distancias se selecciona la de mayor Silhouette, y en caso de empate, la de mayor correlación cofenética."""

REEMPLAZAR[51] = """**Justificación de la distancia y de t:**

- **Distancia seleccionada: Manhattan.** Tiene un mayor Silhouette (**0.359** contra 0.300 de la euclidiana) y una correlación cofenética mucho mejor (**0.863** contra 0.577), por lo que su dendrograma respeta mejor las distancias reales.
- **t = 3**, ya que con t = 2 un grupo concentra al 95% de los participantes ([19, 1]), por lo que la solución se descarta.
- **Limitación:** con t = 3 los grupos quedan desbalanceados (**2, 17 y 1 participantes**), y el Silhouette alto se debe, en parte, a que T003-15 queda solo. Por otro lado, la distancia euclidiana genera grupos más parejos (11, 8 y 1), aunque con un Silhouette algo menor (0.300)."""

REEMPLAZAR[52] = """# 4. Clustering con K-means (Modelado)

El algoritmo K-means asigna cada observación al centroide más cercano y recalcula los centroides hasta que los grupos ya no cambian. Se entrena sobre los **componentes principales** de los 440 registros, por medio del valor óptimo **k = 3**, y el cluster de cada registro se guarda en la columna `cluster`."""

DESPUES[53] = """Los clusters quedan con **204, 225 y 11** registros. El cluster 2 es muy pequeño, lo que indica que se trata de un grupo de datos atípicos."""

REEMPLAZAR[54] = """### 4.1 Visualización de los Grupos

Se grafican los tres clusters en 2D (PC1 vs PC2), marcando los centroides con una X negra. PC1 resume la potencia de los electrodos temporales, mientras que PC2 resume la señal de AF7."""

REEMPLAZAR[56] = """### Gráfica 3D (PC1, PC2 y PC3)

Agregando el tercer componente, se grafica la misma agrupación en 3D, para observar si los grupos que se traslapan en 2D se separan en otra dirección."""

DESPUES[57] = """Tanto en 2D como en 3D, los clusters 0 y 1 se separan principalmente por **PC1** (izquierda contra derecha), es decir, por la potencia de los electrodos temporales. Por otro lado, el cluster 2 queda aislado muy abajo en **PC2**."""

REEMPLAZAR[58] = """### 4.2 Coeficiente Silhouette

Para cada observación, el Silhouette compara qué tan cerca está de **su propio grupo** contra el **grupo vecino**: un valor cercano a 1 indica que está bien agrupada, cercano a 0 que está en la frontera, y negativo que probablemente está en el grupo equivocado.

Se comienza calculando el Silhouette de cada observación, su promedio general y el promedio por cluster. Finalmente, se grafica una "silueta" por cluster, ordenada de mayor a menor, con una línea roja en el promedio."""

DESPUES[59] = """El Silhouette promedio es de **0.294**, lo que indica una estructura **moderada a débil**, pues los grupos se tocan en las fronteras:

- **Cluster 0:** 0.124, el más débil, ya que muchos de sus puntos están en la frontera con el cluster 1.
- **Cluster 1:** 0.424, bien definido.
- **Cluster 2:** 0.766, muy separado del resto, debido a que corresponde a datos atípicos y no a un estado cerebral común."""

REEMPLAZAR[60] = """### 4.3 Interpretación de los Grupos

Se revisa el perfil de cada grupo, tanto en los componentes principales como en las 20 variables de EEG, por medio de un mapa de calor (rojo = arriba del promedio, azul = abajo del promedio)."""

ANTES[62] = """Posteriormente, se revisa la composición de cada cluster por tipo de tarea y por grupo de sueño, así como el número de tareas de cada participante en cada cluster. Esto permite saber si los clusters se explican por la tarea, por el sueño, o por la persona: si las proporciones son parecidas en todos los clusters, esa variable no es la que forma los grupos."""

REEMPLAZAR[63] = """**Descripción de los grupos de K-means**

| Cluster | Registros | Perfil | Sueño (< 6 h) | Lectura |
|---|---|---|---|---|
| **0** | 204 | PC1 alto (**+2.05**): más potencia en los electrodos temporales | 30% | Alta actividad temporal |
| **1** | 225 | PC1 bajo (**-1.82**): menos potencia en los electrodos temporales | 32% | Baja actividad temporal |
| **2** | 11 | PC2 muy negativo (**-12.5**): señal de AF7 fuera de lo normal | 0% | Las 11 tareas son de **T003-15** (atípico) |

Una vez observadas las tablas, se destacan tres hallazgos:

- **Tipo de tarea:** las proporciones son casi iguales en los clusters 0 y 1 (≈ 45% autoevaluación, 22% emociones y 33% foco), por lo que la tarea no explica los grupos.
- **Sueño:** los clusters 0 y 1 tienen prácticamente la misma proporción (≈ 70% de 6 horas o más y 30% de menos de 6 horas), por lo que el sueño tampoco forma los grupos.
- **Participantes:** varios participantes caen casi completos en un solo cluster (T003-10 y T003-26 tienen sus 22 tareas en el cluster 1, mientras que T003-04 y T003-33 tienen 21 de 22 en el cluster 0). Esto indica que los clusters separan principalmente a **personas** con más o menos potencia temporal, y no a tareas o a horas de sueño."""

REEMPLAZAR[64] = """# 5. Clustering Jerárquico (Modelado)

El clustering jerárquico aglomerativo comienza con cada participante como su propio grupo, y en cada paso une los dos grupos más cercanos, hasta que todos quedan en un solo grupo. El **dendrograma** muestra este proceso: la altura de cada unión es la distancia a la que se unieron los grupos, y un salto grande en la altura indica un buen lugar para cortar.

### 5.1 Dendrogramas

Se grafica el dendrograma de cada distancia, con una línea roja que marca el corte para t = 3 grupos. El corte se calcula como el punto medio entre la altura de la unión t y la t - 1, para que queden exactamente t grupos."""

DESPUES[65] = """- **Euclidiana (Ward):** se forman dos ramas grandes que se unen a una altura de ≈ 10.7. Con el corte en t = 3, quedan grupos de 11 y 8 participantes, y T003-15 solo.
- **Manhattan (promedio):** **T003-15 es el último en unirse** (≈ 11.6), T003-02 y T003-27 forman otro grupo, y los 17 participantes restantes quedan juntos.

En ambas distancias, T003-15 aparece aislado, lo que confirma que es un dato atípico."""

REEMPLAZAR[66] = """### 5.2 Modelo Final con la Distancia y t Seleccionados

Se arma el modelo final con la distancia seleccionada (**Manhattan**, enlace promedio) y **t = 3**. Se calcula su Silhouette, y se muestra el grupo de cada participante junto con su grupo de sueño, para observar directamente si los grupos coinciden con el sueño."""

ANTES[68] = """Posteriormente, se grafica a los 20 participantes en PC1 vs PC2, donde el color representa el grupo jerárquico y la forma del punto el grupo de sueño. El nombre de cada participante aparece junto a su punto, acomodado con `adjustText`."""

REEMPLAZAR[69] = """### 5.3 Interpretación de los Grupos

Se calcula el promedio de cada grupo jerárquico en los componentes principales, y una tabla cruzada con cuántos participantes de cada grupo de sueño hay en cada grupo. Si el sueño explicara la actividad cerebral, los participantes de menos de 6 horas deberían quedar juntos."""

ANTES[71] = """Finalmente, para comparar ambos métodos, se le asigna a cada uno de los 440 registros el grupo jerárquico de su participante, y se cruza con el cluster de K-means. Si un grupo jerárquico cae casi completo en un cluster de K-means, ambos métodos están viendo lo mismo."""

REEMPLAZAR[72] = """**Descripción de los grupos jerárquicos (Manhattan, t = 3, Silhouette = 0.359)**

| Grupo | Participantes | Perfil | Sueño |
|---|---|---|---|
| **1** | T003-02 y T003-27 | PC3 alto (**+2.45**) y PC2 alto (+1.54): más ondas rápidas y más señal en AF7 | 2 de menos de 6 h |
| **2** | 17 participantes | Cerca de 0 en todos los componentes: el perfil "promedio" | 13 de 6 h o más y 4 de menos de 6 h |
| **3** | T003-15 | PC2 muy bajo (**-6.44**): señal de AF7 atípica | 1 de 6 h o más |

- **¿Los grupos se relacionan con el sueño?** No de manera clara. Los dos participantes del grupo 1 durmieron menos de 6 horas, pero se trata únicamente de 2 personas, mientras que los otros 4 participantes de menos de 6 horas quedan en el grupo grande junto con casi todos.
- **¿Coinciden con K-means?** Únicamente en el caso atípico: el grupo 3 (T003-15) coincide con el cluster 2 de K-means. Por otro lado, el grupo 2 se reparte entre los clusters 0 y 1 (157 y 217 registros), ya que el jerárquico compara el promedio de cada persona, mientras que K-means compara cada tarea por separado."""

REEMPLAZAR[73] = """# 6. Conclusiones

1. **PCA:** las 20 variables de EEG se redujeron a **5 componentes (85.3% de la varianza)**. La redundancia viene de los electrodos, pues las bandas de un mismo electrodo están muy correlacionadas (hasta 0.97 en AF7), mientras que AF7 y los electrodos temporales son prácticamente independientes (r ≈ 0).
2. **K-means:** se eligió **k = 3** (codo en 3 y Silhouette de 0.294, casi igual al de k = 4). Los clusters 0 y 1 separan a participantes con más o menos potencia temporal, mientras que el cluster 2 corresponde a las tareas atípicas de T003-15. El Silhouette indica una estructura moderada a débil.
3. **Jerárquico:** se eligió la distancia **Manhattan con t = 3** (Silhouette de 0.359 y cofenética de 0.863). Las distancias euclidiana y Manhattan **no fueron consistentes** (ARI = 0.10 con t = 3). Los grupos quedan desbalanceados (2, 17 y 1): un perfil promedio con casi todos, un par con más ondas rápidas, y T003-15 aislado.
4. **Relación con la hipótesis:** en K-means, la proporción de participantes de menos de 6 horas es casi igual en los grupos principales (≈ 30%), y en el jerárquico, 4 de los 6 participantes con menos sueño quedan en el grupo grande. El EEG **no separa** a quienes durmieron menos de 6 horas, lo que coincide con la prueba de hipótesis de la fase anterior, por lo que **no hay evidencia a favor de H₁**.
5. **Limitaciones:** la muestra es de solo 20 participantes; T003-15 tiene una señal irregular en AF7 que forma un grupo aparte; los Silhouette son moderados (estructura de grupos débil); y, al no estar el EEG normalizado por participante, los grupos reflejan principalmente diferencias entre personas, más que estados de concentración.

## Referencias

Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS Inc.

Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*(1), 193–218. https://doi.org/10.1007/BF01908075

Morán-Mirabal, L. F., Güemes-Frese, L. E., Favarony-Avila, M., Torres-Rodríguez, S. N., & Ruiz-Ramirez, J. A. (2025). NPFC-Test: A multimodal dataset from an interactive digital assessment using wearables and self-reports. *Data, 10*(7), 103. https://doi.org/10.3390/data10070103

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.

Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7"""


def md(texto):
    return {"cell_type": "markdown", "metadata": {}, "source": texto}

with open(sys.argv[1]) as f:
    nb = json.load(f)

celdas = []
for i, c in enumerate(nb["cells"]):
    if i in ELIMINAR:
        continue
    if i in ANTES:
        celdas.append(md(ANTES[i]))
    if i in REEMPLAZAR:
        assert c["cell_type"] == "markdown", i
        c = dict(c, source=REEMPLAZAR[i])
    celdas.append(c)
    if i in DESPUES:
        celdas.append(md(DESPUES[i]))

for i in list(ANTES) + list(DESPUES):
    assert nb["cells"][i]["cell_type"] == "code", i

nb["cells"] = celdas
with open(sys.argv[2], "w") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("celdas:", len(celdas))
