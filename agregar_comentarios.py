# Inserta una celda de comentario (markdown) antes de cada celda de código del notebook del equipo.
# Uso: python3 -I comentarios.py entrada.ipynb salida.ipynb
import json, sys, copy

C = {}

C[4] = ("Instala la librería `adjustText`, que no viene incluida en Colab. La opción `-q` hace que la instalación no llene la pantalla de mensajes.",
        "Se usa más adelante para acomodar los nombres de las variables en el biplot y en la gráfica de participantes, para que las etiquetas no se encimen.",
        "Solo instala la librería; no muestra resultados. Hay que correrla cada vez que se abre una sesión nueva de Colab.")

C[5] = ("Importa todas las librerías del notebook: `pandas` y `numpy` para manejar tablas y números, `matplotlib` y `seaborn` para gráficas, `scikit-learn` para estandarizar, PCA, k-means y las métricas (Silhouette y ARI), y `scipy` para las distancias y el clustering jerárquico.",
        "Cargarlas todas al inicio deja claro qué herramientas usa el análisis y evita errores de \"nombre no definido\" más adelante. `warnings.filterwarnings(\"ignore\")` oculta avisos que no afectan los resultados.",
        "No muestra nada; si alguna librería faltara, aquí aparecería el error.")

C[6] = ("Conecta Google Drive con Colab.",
        "El archivo de datos está guardado en Drive; sin montarlo, Colab no puede leerlo.",
        "Pide permiso la primera vez. Si ya estaba conectado, aparece el mensaje *\"Drive already mounted\"*, que no es un error.")

C[8] = ("Lee el archivo `NPFC_preprocesado.csv` y lo guarda en la tabla `df`.",
        "Es la base que dejamos lista en la actividad anterior: una fila por participante y tarea con el promedio de las 20 variables de EEG, el tipo de tarea y el grupo de sueño.",
        "No muestra nada; los datos quedan cargados en `df`. Si la ruta de la carpeta cambia, hay que actualizarla aquí.")

C[10] = ("Muestra cuántas filas, columnas y participantes tiene la base, y las primeras 5 filas con `head()`.",
         "Es una revisión rápida para confirmar que se cargó el archivo correcto y con el tamaño esperado.",
         "**440 filas** (20 participantes x 22 tareas), **24 columnas** y **20 participantes**. Cada fila es un participante en una tarea.")

C[12] = ("Arma la lista de las 20 variables de EEG combinando las 5 bandas (Delta, Theta, Alpha, Beta y Gamma) con los 4 electrodos (TP9, AF7, AF8 y TP10). Después cuenta cuántas filas hay de cada tipo de tarea y cuántos participantes hay en cada grupo de sueño.",
         "Las 20 variables son las que entran a los algoritmos. Los conteos sirven para saber cómo está repartida la base antes de interpretar los grupos.",
         "Autoevaluación 200, Foco 140 y Emociones 100 filas; **14 participantes durmieron 6 h o más y 6 durmieron menos de 6 h**.")

C[14] = ("Separa las columnas en dos listas: **categóricas** (participante, tarea, tipo de tarea y grupo de sueño) y **numéricas** (las 20 de EEG).",
         "Los algoritmos solo trabajan con números, así que solo usan las numéricas. Las categóricas se guardan para describir después qué hay dentro de cada grupo.",
         "No muestra nada; solo crea las dos listas.")

C[16] = ("Convierte las columnas categóricas al tipo `category`, se asegura de que las de EEG sean números (`to_numeric`) y guarda una copia de la tabla original en `df_original`.",
         "Así cada columna tiene el tipo correcto. La copia sirve para regresar a los valores sin estandarizar si se necesitan para explicar resultados.",
         "No muestra nada.")

C[18] = ("Estandariza las 20 variables de EEG con `StandardScaler`: a cada valor le resta el promedio de su columna y lo divide entre su desviación estándar.",
         "PCA y k-means miden distancias; si una variable tuviera números más grandes, dominaría a las demás. Al estandarizar, todas quedan en la misma escala y pesan igual.",
         "Una tabla con **media 0 y desviación 1** en todas las variables, que confirma que la estandarización funcionó.")

C[21] = ("Ajusta un PCA con los 20 componentes posibles y arma la tabla `varianza` con el porcentaje de información (varianza) que explica cada componente y el acumulado.",
         "Primero hay que ver cuánta información guarda cada componente para decidir cuántos conservar.",
         "No muestra nada todavía; la tabla se muestra en la siguiente celda.")

C[23] = ("Muestra la tabla de varianza de cada componente.",
         "Permite ver cuánta información aporta cada componente y desde cuál se llega al criterio elegido.",
         "PC1 explica **31.4%**, PC2 **23.2%**, PC3 13.9% y PC4 10.1%. Con 4 componentes se llega a 78.6% y con 5 a **85.3%**.")

C[25] = ("Dibuja el **scree plot**: las barras son la varianza de cada componente, la línea naranja la varianza acumulada y la línea gris punteada el criterio de 80%.",
         "La gráfica ayuda a ver en qué punto los componentes nuevos ya casi no aportan información (las barras se hacen muy pequeñas).",
         "Barras altas en los primeros 4 componentes y casi planas después. La línea naranja cruza el 80% entre el componente 4 y el 5.")

C[28] = ("Calcula automáticamente el número mínimo de componentes que suman al menos 80% de la varianza y muestra los primeros 8 renglones de la tabla.",
         "Elegir el número con una regla clara (80%) es más fácil de justificar que elegirlo \"a ojo\".",
         "**n_pc = 5** componentes (85.3% de la varianza). *Ojo:* el texto del `print` dice \">= 70%\", pero el código usa 80%; conviene corregir el mensaje para que diga 80%.")

C[30] = ("Vuelve a ajustar el PCA, ahora solo con los 5 componentes elegidos, y guarda los nuevos valores de cada fila en `scores` y en la tabla `df_pcs`.",
         "Esta es la **reducción de dimensionalidad**: cada fila pasa de 20 variables a 5 componentes. Sobre estos 5 componentes se entrenan los modelos de clustering.",
         "Dimensión original (440, 20) → reducida **(440, 5)**, y las primeras filas con los valores de PC1 a PC5.")

C[32] = ("Dibuja el **biplot**: cada punto es un participante en una tarea (coloreado por tipo de tarea) y cada flecha es una variable de EEG.",
         "Sirve para ver dos cosas a la vez: si los tipos de tarea se separan y qué variables definen cada componente. Las flechas que apuntan al mismo lado son variables correlacionadas; en ángulo recto, sin relación; en sentido contrario, opuestas.",
         "Los colores de las tres tareas aparecen mezclados (el EEG no separa las tareas). Las flechas se agrupan por electrodo: las de TP9/TP10 hacia PC1 y las de AF7 hacia PC2, y aparece un grupo de 11 puntos muy separado hacia abajo (PC2 ≈ −12.5), que son tareas del participante T003-15, con una señal de AF7 fuera de lo normal.")

C[34] = ("Esta celda está **vacía**.",
         "Aquí iría la interpretación del PCA: qué representa cada componente y qué pares de variables están más y menos correlacionados.",
         "No hace nada. Se puede borrar o usar para imprimir las cargas de cada componente o la matriz de correlación.")

C[36] = ("Guarda los 5 componentes en `X` como arreglo de `numpy` y muestra su tamaño.",
         "`X` es la entrada que reciben k-means y el Silhouette.",
         "**(440, 5)**: 440 filas y 5 componentes.")

C[38] = ("Entrena k-means 9 veces (k de 2 a 10) y para cada k guarda la **WCSS** (suma de las distancias al cuadrado de cada punto a su centroide) y el **Silhouette**. Luego dibuja las dos curvas lado a lado.",
         "Es el **método del codo**: con más clusters la WCSS siempre baja, pero llega un punto donde agregar otro cluster ya casi no mejora. El Silhouette se usa como apoyo para ver qué tan separados quedan los grupos.",
         "A la izquierda, la curva de WCSS que baja rápido al inicio y luego se aplana (el codo). A la derecha, el Silhouette para cada k.")

C[40] = ("Arma una tabla con la WCSS, cuánto baja la WCSS (%) al agregar un cluster y el Silhouette de cada k. Después elige k: el k más pequeño cuyo Silhouette esté a 0.02 o menos del máximo.",
         "La tabla convierte la gráfica en números, para justificar el codo. La regla de \"el k más chico cercano al máximo\" prefiere el modelo más simple cuando dos opciones son casi igual de buenas.",
         "La WCSS baja **31.2%** de k = 2 a 3 y 18.8% de 3 a 4. El Silhouette más alto es 0.300 (k = 4), pero k = 3 tiene 0.294, casi igual, así que se elige **k = 3**.")

C[43] = ("Define las dos configuraciones del clustering jerárquico: **euclidiana con enlace Ward** y **Manhattan con enlace promedio** (`average`). También crea dos diccionarios vacíos para guardar los enlaces y las matrices de similitud.",
         "La actividad pide comparar las dos distancias. Ward solo funciona con distancia euclidiana, por eso con Manhattan se usa enlace promedio.",
         "No muestra nada.")

C[44] = ("Calcula el **promedio de cada participante** en los 5 componentes (una fila por persona), guarda el grupo de sueño de cada uno y acorta los nombres (por ejemplo `T003-00`).",
         "El jerárquico se hace **por participante** (20 filas) y no por tarea (440 filas). Así el dendrograma y la matriz de similitud se pueden leer con nombres, y se puede ver directamente si las personas con menos sueño quedan juntas.",
         "Una tabla de **20 x 5** con el perfil de cada participante. Destacan T003-10 (PC1 muy bajo, −4.14) y T003-15 (PC2 muy negativo).")

C[45] = ("Para cada distancia: calcula la distancia entre cada par de participantes, la convierte en **similitud en %** (`1 − distancia / distancia máxima`), calcula el enlace del jerárquico y dibuja la matriz de similitud ordenada como el dendrograma (solo la mitad de abajo).",
         "La matriz de similitud muestra qué tan parecidos son los participantes entre sí. Al ordenarla como el dendrograma, los participantes parecidos quedan juntos y se forman **bloques más oscuros**; contar esos bloques ayuda a elegir t.",
         "Dos mapas de calor de 20 x 20 (uno por distancia) con porcentajes de similitud. Los bloques oscuros cerca de la diagonal son los grupos. En la euclidiana se ven dos bloques principales (T003-00 a T003-33 y T003-10 a T003-22), y **T003-15 tiene similitudes muy bajas con todos (0% a 29%)**: es el caso atípico.")

C[47] = ("Para cada distancia y cada t (2 a 6 grupos) calcula: el **Silhouette**, la **correlación cofenética** (qué tan bien respeta el dendrograma las distancias reales) y el tamaño de los grupos. Después grafica el Silhouette contra t.",
         "Con estas tres medidas se elige t y la distancia: buen Silhouette, buena cofenética y grupos de tamaño razonable (que no sea un grupo gigante y varios de una sola persona).",
         "Euclidiana: cofenética **0.577**, Silhouette entre 0.25 y 0.30 y grupos más balanceados (por ejemplo [11, 9]). Manhattan: cofenética **0.863** y Silhouette más alto (hasta 0.418), pero con grupos muy desbalanceados ([19, 1] con t = 2 o [2, 17, 1] con t = 3).")

C[49] = ("Compara, para cada t, los grupos que forma la distancia euclidiana con los que forma la Manhattan usando el **ARI** (Adjusted Rand Index).",
         "Responde la pregunta de la actividad: *¿los resultados son consistentes entre distancias?* Un ARI de 1 significa que forman los mismos grupos y uno cercano a 0, que coinciden como si fuera al azar.",
         "ARI de **0.02 a 0.17** para t de 2 a 5 y 0.58 con t = 6. Es decir, las dos distancias **no son consistentes**: agrupan a los participantes de forma muy distinta.")

C[50] = ("Descarta las soluciones donde un grupo tiene más del 90% de los participantes. Para cada distancia elige el t más pequeño con Silhouette cercano al máximo (a 0.02 o menos) y, entre las dos distancias, se queda con la de mayor Silhouette (y si empatan, con la de mayor cofenética).",
         "Automatiza la elección de la distancia y de t con reglas claras, para que se pueda explicar por qué se eligió.",
         "Euclidiana: t = 3, Silhouette 0.300, grupos [11, 8, 1]. Manhattan: t = 3, Silhouette **0.359**, grupos [2, 17, 1]. Se selecciona **Manhattan con t = 3**. *Ojo:* esa solución tiene un grupo con 17 de los 20 participantes y otro con una sola persona; vale la pena comentarlo en la justificación (ver la nota al final).")

C[53] = ("Entrena el modelo final de k-means con **k = 3** sobre los 5 componentes y guarda el cluster de cada fila en la columna `cluster`.",
         "Es el modelado que pide la actividad: agrupar las 440 observaciones con el k elegido. `n_init=20` lo repite con 20 inicios distintos y se queda con el mejor, y `random_state=123` hace que siempre salga igual.",
         "Cuántas filas quedan en cada cluster: **0 → 204, 1 → 225 y 2 → 11**. El cluster 2 es muy pequeño, lo que indica un grupo de datos atípicos.")

C[55] = ("Grafica los 3 clusters en el plano PC1 vs. PC2, con los centroides marcados con una X negra.",
         "Es la visualización 2D de los grupos que pide la actividad. PC1 resume la potencia de los electrodos temporales y PC2 la señal de AF7.",
         "Los clusters 0 y 1 se separan sobre todo por **PC1** (izquierda contra derecha) y el cluster 2 aparece aislado muy abajo en **PC2**.")

C[57] = ("Grafica los clusters en **3D** usando PC1, PC2 y PC3. *(El título de la celda de arriba dice \"2D\", pero esta gráfica es 3D.)*",
         "Agregar un tercer componente permite ver si los grupos que se traslapan en 2D se separan en otra dirección.",
         "La misma separación: 0 y 1 a lo largo de PC1 y el cluster 2 apartado en PC2.")

C[59] = ("Calcula el **Silhouette de cada observación**, el promedio general y el promedio por cluster, y dibuja la gráfica de Silhouette (una \"silueta\" por cluster, ordenada de mayor a menor).",
         "El Silhouette mide qué tan bien está cada punto en su grupo: cerca de 1 está bien agrupado, cerca de 0 está en la frontera y negativo probablemente está en el grupo equivocado. Es lo que pide la actividad para analizar los grupos.",
         "Silhouette promedio **0.294** (estructura moderada a débil). Por cluster: 0 → **0.124** (el más débil), 1 → **0.424** y 2 → **0.766** (muy separado, porque son datos atípicos).")

C[61] = ("Muestra el promedio de cada cluster en los 5 componentes y un mapa de calor con el promedio de las 20 variables de EEG por cluster (rojo = arriba del promedio, azul = abajo).",
         "Es la base para **describir** cada grupo: en qué componentes y en qué bandas o electrodos está alto o bajo.",
         "Cluster 0: PC1 alto (**+2.05**, más potencia temporal). Cluster 1: PC1 bajo (**−1.82**, menos potencia temporal). Cluster 2: PC2 muy negativo (**−12.5**), es decir, una señal de AF7 fuera de lo normal.")

C[62] = ("Muestra, dentro de cada cluster, qué proporción hay de cada tipo de tarea y de cada grupo de sueño, y cuántas tareas de cada participante quedaron en cada cluster.",
         "Sirve para saber si los clusters se explican por la tarea, por el sueño o por la persona. Si las proporciones son parecidas en todos los clusters, la variable no es la que forma los grupos.",
         "Tipo de tarea y sueño muy parecidos en los clusters 0 y 1 (alrededor de **70% / 30%** de sueño). Las **11 filas del cluster 2 son todas de T003-15**, y varios participantes caen casi completos en un solo cluster (por ejemplo T003-10 y T003-26, con sus 22 tareas en el cluster 1). Los clusters separan sobre todo **personas**, no tareas ni horas de sueño.")

C[65] = ("Dibuja el **dendrograma** de cada distancia con la línea roja de corte en t = 3 grupos.",
         "El dendrograma muestra cómo se van uniendo los participantes; la altura de cada unión es la distancia a la que se juntan. Cortar a una altura da los t grupos, y un salto grande en la altura indica un buen lugar para cortar.",
         "Euclidiana (Ward): dos ramas grandes que se unen a una altura de ≈ 10.7; con el corte en t = 3 quedan 11 participantes, 8 participantes y T003-15 solo. Manhattan (promedio): **T003-15 es el último en unirse** (≈ 11.6), T003-02 y T003-27 forman otro grupo y los demás 17 quedan juntos. Que una persona sola sea un grupo confirma que es un dato atípico.")

C[67] = ("Arma el modelo final del jerárquico con la distancia y el t seleccionados (**Manhattan, enlace promedio, t = 3**), calcula su Silhouette y muestra el grupo de cada participante junto con su grupo de sueño.",
         "Es el modelado jerárquico que pide la actividad, y la tabla permite ver directamente si los grupos coinciden con el sueño.",
         "Silhouette promedio **0.359**. Grupo 1: T003-02 y T003-27 (los dos durmieron menos de 6 h). Grupo 2: 17 participantes. Grupo 3: solo T003-15.")

C[68] = ("Grafica a los 20 participantes en PC1 vs. PC2; el color es el grupo jerárquico y la forma del punto es el grupo de sueño. El nombre de cada participante aparece junto a su punto.",
         "Permite ver de un vistazo dónde queda cada persona y si las personas con menos sueño se juntan en algún grupo.",
         "La mayoría de los participantes juntos al centro (grupo 2), dos separados (grupo 1) y T003-15 muy abajo en PC2 (grupo 3).")

C[70] = ("Muestra el promedio de cada grupo jerárquico en los componentes y una tabla cruzada de cuántos participantes de cada grupo de sueño hay en cada grupo.",
         "Sirve para describir los grupos y para revisar la hipótesis: si el sueño explicara el EEG, los participantes de menos de 6 h deberían quedar juntos.",
         "Grupo 1: PC3 alto (**+2.45**) y PC2 alto, con 2 participantes de menos de 6 h. Grupo 2: cerca de 0 en todo (el perfil promedio), con **13 de 6 h o más y 4 de menos de 6 h**. Grupo 3: PC2 muy bajo (**−6.44**), 1 participante. Las personas de menos de 6 h quedan repartidas, así que el sueño **no forma los grupos**.")

C[71] = ("Le asigna a cada una de las 440 filas el grupo jerárquico de su participante y lo cruza con el cluster de k-means.",
         "Compara los dos métodos: si un grupo jerárquico cae casi completo en un cluster de k-means, los dos están viendo lo mismo.",
         "El grupo jerárquico 3 (T003-15) coincide con el cluster 2 de k-means (11 de sus 22 tareas). El grupo 2 se reparte entre los clusters 0 y 1 (157 y 217 filas), así que el jerárquico por participante no distingue lo que k-means separa por tarea.")

with open(sys.argv[1]) as f:
    nb = json.load(f)

nuevas = []
for i, celda in enumerate(nb["cells"]):
    if celda["cell_type"] == "code" and i in C:
        que, porque, resultado = C[i]
        texto = ("> 💬 **Comentario**\n>\n"
                 "> **¿Qué hace?** " + que + "\n>\n"
                 "> **¿Por qué?** " + porque + "\n>\n"
                 "> **¿Qué resultado se obtiene?** " + resultado)
        nuevas.append({"cell_type": "markdown", "metadata": {}, "source": texto})
    nuevas.append(celda)

faltan = [i for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code" and i not in C]
print("celdas de código sin comentario:", faltan)

nb["cells"] = nuevas
with open(sys.argv[2], "w") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("celdas totales:", len(nuevas))
