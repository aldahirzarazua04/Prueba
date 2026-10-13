# %% [markdown]
# # PCA y Clustering · NPFC-Test 23A (20 participantes)
# **Caso de estudio:** Evaluando la concentración y la motivación en los estudiantes
# **Fase CRISP-DM:** 3. Preparación de los datos y 4. Modelado (aprendizaje no supervisado)
#
# Este notebook continúa el EDA del equipo (`EDA_NPFC_20_Colab.ipynb`) con el mismo estilo de código.
#
# Pasos:
# - A. Calidad de los datos: revisar y limpiar nulos y duplicados
# - B. Construcción del conjunto preprocesado (una fila por participante y tarea)
# 1. Carga del conjunto preprocesado
# 2. Reducción de dimensionalidad con PCA
# 3. Número óptimo de clusters (k-means y jerárquico)
# 4. Clustering con k-means
# 5. Clustering jerárquico
# 6. Conclusiones
#
# ## 0. Preparar Google Colab

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, silhouette_samples, adjusted_rand_score
from scipy.spatial.distance import pdist, squareform
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster, leaves_list
import warnings
warnings.filterwarnings("ignore")

# %%
from google.colab import drive
drive.mount('/content/drive')

# carpeta del proyecto en Google Drive (Mi unidad > TEC > CONCENTRACION > NPFC)
carpeta = '/content/drive/MyDrive/TEC/CONCENTRACION/NPFC/'

# %%
datos = pd.read_csv(carpeta + 'NPFC_subset_20_subjects.csv')
print("Registros (filas):", datos.shape[0])
print("Variables (columnas):", datos.shape[1])
print("Participantes:", datos["Subject_ID"].nunique())

# %%
# mismas listas de variables que en el EDA
variables_autoreporte = ["Selfreport_valence", "Selfreport_arousal", "Selfreport_focus"]
variables_empatica = ["Temperature", "EDA", "BVP"]
emociones = ["svm_anger", "svm_disgust", "svm_fear", "svm_happiness", "svm_sadness", "svm_surprise", "svm_neutral"]
bandas = ["Delta", "Theta", "Alpha", "Beta", "Gamma"]
electrodos = ["TP9", "AF7", "AF8", "TP10"]
variables_bandas = [b + "_" + i for b in bandas for i in electrodos]
variables_raw = ["RAW_" + i for i in electrodos]

# %% [markdown]
# ## A. Calidad de los datos: nulos y duplicados
# ### A.1 Revisión

# %%
nulos = datos.isnull().sum()
print("Nulos por columna:")
print(nulos[nulos > 0])
print()
print("Filas con al menos un nulo:", datos.isnull().any(axis=1).sum())

# %%
# nulos agrupados por la fuente de donde vienen
fuentes = {"Empatica": variables_empatica,
           "EEG (Muse 2)": ["HeadBandOn"] + variables_bandas + variables_raw,
           "Rostro (SVM)": emociones,
           "Perfil (Age)": ["Age"]}
for fuente in fuentes:
    filas = datos[fuentes[fuente]].isnull().any(axis=1).sum()
    print(fuente, "->", filas, "filas con nulo")

# participantes a los que les falta la edad
sin_edad = datos.groupby("Subject_ID")["Age"].first()
print()
print("Participantes sin edad:", sin_edad[sin_edad.isnull()].index.tolist())

# %%
print("Filas duplicadas completas:", datos.duplicated().sum())
print()
print(datos[datos.duplicated(keep=False)][["Subject_ID", "Timestamp", "Task_Time"]])

# %%
# otros problemas que vimos en el EDA
print(datos["HeadBandOn"].value_counts(dropna=False).head())
print("HeadBandOn distinto de 1 (diadema mal puesta):", ((datos["HeadBandOn"] != 1) & datos["HeadBandOn"].notnull()).sum())
print("Participantes con fecha en otro formato:", datos[datos["Timestamp"].str.contains("/")]["Subject_ID"].unique().tolist())

# %% [markdown]
# ### A.2 Decisiones de limpieza
#
# | Problema | Qué encontramos | Decisión | Por qué |
# |---|---|---|---|
# | Duplicados | 1 fila repetida completa | **Eliminar** | Es el mismo segundo dos veces, no aporta información |
# | Nulos en Empatica (Temperature, EDA, BVP) | 427 filas | **Imputar** con interpolación dentro de cada participante | Son señales continuas medidas cada segundo; el valor faltante queda entre el segundo anterior y el siguiente |
# | Nulos en EEG (bandas, RAW y HeadBandOn) | 74 filas (las mismas en todas las columnas) | **Eliminar** | El EEG es la variable principal del análisis; imputarlo sería inventar actividad cerebral |
# | HeadBandOn distinto de 1 | 16 filas (12 entre 0 y 1 y 4 en 0) | **Eliminar** | La diadema no estaba bien puesta, el EEG de esos segundos no es confiable |
# | Nulos en emociones (SVM) | 6 filas | **Eliminar** | Son muy pocas filas y son valores 0/1 que no se pueden interpolar |
# | Age | 1 participante sin edad | **Imputar** con la mediana de la edad | Es un dato del perfil que no cambia en la prueba y no entra al clustering |
# | Formato de fecha de T003-26 | `16/06/2023 11:30` | **Corregir** con `format="mixed"` | Igual que en el EDA |
# | Canal EEG plano | Un participante con un electrodo que vale siempre lo mismo | **Eliminar al participante** | Es una falla del sensor; con desviación 0 no se puede normalizar |

# %% [markdown]
# ### A.3 Limpieza

# %%
limpio = datos.copy()

# 1) duplicados
antes = len(limpio)
limpio = limpio.drop_duplicates().reset_index(drop=True)
print("1) Duplicados eliminados:", antes - len(limpio))

# 2) fecha con formato mixto (T003-26)
limpio["Timestamp"] = pd.to_datetime(limpio["Timestamp"], format="mixed", dayfirst=True)

# %%
# 3) reconstruccion de las tareas (mismo codigo del EDA, antes de quitar filas)
lista_tareas = [1.1, 2.1, 2.2, 3.1, 3.2, 4.1, 4.2, 5.1, 5.2, 5.3, 5.4, 5.5,
                6.1, 6.2, 7.1, 7.2, 7.3, 7.4, 7.5, 8.1, 8.2, 9.1]
limpio["Task_Time_seg"] = pd.to_timedelta(limpio["Task_Time"]).dt.total_seconds()

numero_tarea = []
participante_anterior = ""
tiempo_anterior = 0
contador = 0
for i in range(len(limpio)):
    participante = limpio["Subject_ID"].iloc[i]
    tiempo = limpio["Task_Time_seg"].iloc[i]
    if participante != participante_anterior:
        contador = 0              # empieza un participante nuevo
    elif tiempo < tiempo_anterior:
        contador = contador + 1   # el tiempo se reinicio, empieza otra tarea
    numero_tarea.append(contador)
    participante_anterior = participante
    tiempo_anterior = tiempo

limpio["Task_Num"] = [lista_tareas[n] for n in numero_tarea]
limpio["Tipo_Tarea"] = limpio["Task_Type"].replace({0: "Autoevaluacion", 1: "Foco", 2: "Emociones"})
print("3) Tareas encontradas por participante:", (pd.Series(numero_tarea).groupby(limpio["Subject_ID"]).max() + 1).unique())

# %%
# 4) imputar Empatica: interpolacion lineal dentro de cada participante
print("4) Nulos en Empatica antes:", limpio[variables_empatica].isnull().any(axis=1).sum())
for columna in variables_empatica:
    limpio[columna] = limpio.groupby("Subject_ID")[columna].transform(lambda x: x.interpolate(limit_direction="both"))
print("   Nulos en Empatica despues:", limpio[variables_empatica].isnull().sum().sum())

# 5) imputar Age con la mediana de las edades (una edad por participante)
mediana_edad = limpio.groupby("Subject_ID")["Age"].first().median()
limpio["Age"] = limpio["Age"].fillna(mediana_edad)
print("5) Edad imputada con la mediana:", mediana_edad)

# 6) eliminar filas sin EEG o con la diadema mal puesta (HeadBandOn = 1 tambien quita los nulos)
antes = len(limpio)
limpio = limpio[limpio["HeadBandOn"] == 1]
print("6) Filas eliminadas sin EEG o con HeadBandOn distinto de 1:", antes - len(limpio))

# 7) eliminar filas sin emociones (SVM)
antes = len(limpio)
limpio = limpio.dropna(subset=emociones)
print("7) Filas eliminadas sin SVM:", antes - len(limpio))

# 8) participantes con un electrodo plano (desviacion = 0 en alguna banda)
desviacion = limpio.groupby("Subject_ID")[variables_bandas].std()
planos = desviacion[(desviacion < 1e-9).any(axis=1)].index.tolist()
antes = len(limpio)
limpio = limpio[~limpio["Subject_ID"].isin(planos)].reset_index(drop=True)
print("8) Participantes con canal EEG plano:", planos, "->", antes - len(limpio), "filas eliminadas")

# %%
print("Nulos restantes:", limpio.isnull().sum().sum())
print("Duplicados restantes:", limpio.duplicated().sum())
print("Registros finales:", len(limpio), " Participantes:", limpio["Subject_ID"].nunique())

# %% [markdown]
# ## B. Construcción del conjunto preprocesado
# Igual que en la fase 3 (preparación):
# - Grupo de sueño: menos de 6 h y 6 h o más.
# - El EEG se **normaliza por participante** (z-score). Así se compara cada persona contra sí misma y no
#   se agrupan personas por tener "más señal" en un electrodo.
# - Se promedian los segundos de cada tarea: **una fila = un participante en una tarea** (como `eeg_tarea` del EDA).
# - El autorreporte en 0 significa "no aplica" (no se preguntó en esa tarea), por eso se promedia solo cuando es distinto de 0.

# %%
poco_sueno = ["Between 4 and 5 hours", "Between 5 and 6 hours"]
limpio["Grupo"] = "6 h o mas"
limpio.loc[limpio["Sleep_Last_Night"].isin(poco_sueno), "Grupo"] = "menos de 6 h"

# z-score del EEG dentro de cada participante
for columna in variables_bandas:
    media = limpio.groupby("Subject_ID")[columna].transform("mean")
    desv = limpio.groupby("Subject_ID")[columna].transform("std")
    limpio[columna] = (limpio[columna] - media) / desv

# una fila por participante y tarea
preprocesado = limpio.groupby(["Subject_ID", "Task_Num"])[variables_bandas].mean().reset_index()
info = limpio.groupby(["Subject_ID", "Task_Num"])[["Tipo_Tarea", "Grupo"]].first().reset_index()
autoreporte = limpio[limpio["Selfreport_focus"] != 0].groupby(["Subject_ID", "Task_Num"])[variables_autoreporte].mean().reset_index()
preprocesado = preprocesado.merge(info, on=["Subject_ID", "Task_Num"])
preprocesado = preprocesado.merge(autoreporte, on=["Subject_ID", "Task_Num"], how="left")

preprocesado.to_csv(carpeta + "NPFC_preprocesado.csv", index=False)
print("Conjunto preprocesado guardado:", preprocesado.shape)

# %% [markdown]
# ## 1. Carga de datos
# Se carga el conjunto preprocesado (limpio, normalizado y con una fila por participante y tarea).

# %%
datos_pre = pd.read_csv(carpeta + "NPFC_preprocesado.csv")
print("Filas (participante x tarea):", datos_pre.shape[0])
print("Participantes:", datos_pre["Subject_ID"].nunique())
print("Nulos en las 20 variables de EEG:", datos_pre[variables_bandas].isnull().sum().sum())
datos_pre.head()

# %% [markdown]
# ## 2. Reducción de dimensionalidad con PCA
# Se usan las 20 variables de EEG (5 bandas x 4 electrodos). Se estandarizan para que todas pesen igual.

# %%
X = StandardScaler().fit_transform(datos_pre[variables_bandas])

pca_completo = PCA()
pca_completo.fit(X)

var_exp = pca_completo.explained_variance_ratio_
acumulada = var_exp.cumsum()
print("Varianza explicada:", var_exp.round(3))
print("Varianza acumulada:", acumulada.round(3))

# %% [markdown]
# ### 2.1 Valor óptimo del número de componentes
# Usamos el mismo criterio del EDA: **el mínimo número de componentes que explique al menos 70% de la varianza**.
# Como apoyo se revisa el criterio de Kaiser (eigenvalor > 1) y el codo del scree plot.

# %%
n_pc = int((acumulada < 0.70).sum() + 1)
kaiser = int((pca_completo.explained_variance_ > 1).sum())
print("Componentes para explicar al menos 70%:", n_pc, "(", round(acumulada[n_pc - 1] * 100, 1), "% )")
print("Componentes con eigenvalor > 1 (Kaiser):", kaiser)

# %%
plt.figure(figsize=(10, 5))
componentes = range(1, len(var_exp) + 1)
barras = plt.bar(componentes, var_exp * 100, color="steelblue", label="Individual")
for barra in barras:
    altura = barra.get_height()
    if altura >= 1:
        plt.text(barra.get_x() + barra.get_width() / 2, altura + 0.5, str(int(round(altura))) + "%", ha="center", fontsize=8)
plt.plot(componentes, acumulada * 100, marker="o", color="darkorange", label="Acumulada")
plt.axhline(70, linestyle="--", color="gray")
plt.axvline(n_pc, linestyle="--", color="red", label="Componentes elegidos: " + str(n_pc))
plt.xlabel("Componentes principales")
plt.ylabel("Varianza explicada (%)")
plt.title("Scree Plot (PCA)")
plt.xticks(componentes)
plt.legend()
plt.show()

# %% [markdown]
# ### 2.2 Aplicar PCA con el número óptimo de componentes

# %%
pca = PCA(n_components=n_pc)
scores = pca.fit_transform(X)
nombres_pc = ["PC" + str(i + 1) for i in range(n_pc)]
print("Forma original:", X.shape, " -> forma reducida:", scores.shape)
print("Varianza explicada con", n_pc, "componentes:", round(pca.explained_variance_ratio_.sum() * 100, 1), "%")

# %% [markdown]
# ### 2.3 Visualizar los componentes seleccionados

# %%
cargas = pd.DataFrame(pca.components_.T, index=variables_bandas, columns=nombres_pc)
plt.figure(figsize=(1.4 * n_pc + 4, 9))
sns.heatmap(cargas, annot=True, cmap="coolwarm", fmt=".2f", center=0)
plt.title("Cargas (loadings) de los componentes principales")
plt.show()

# las 5 variables que mas pesan en cada componente
for pc in nombres_pc:
    top = cargas[pc].abs().sort_values(ascending=False).head(5).index
    print(pc, "(", round(pca.explained_variance_ratio_[nombres_pc.index(pc)] * 100, 1), "% ) ->", [v + " " + str(round(cargas.loc[v, pc], 2)) for v in top])

# %%
# BIPLOT PC1 vs PC2 con el tipo de tarea (mismo codigo del EDA)
plt.figure(figsize=(10, 8))
sns.scatterplot(x=scores[:, 0], y=scores[:, 1], hue=datos_pre["Tipo_Tarea"], palette="Set1", s=80, alpha=0.7)

x_arrow = pca.components_[0, :] * scores[:, 0].max()
y_arrow = pca.components_[1, :] * scores[:, 1].max()
plt.quiver([0] * len(variables_bandas), [0] * len(variables_bandas), x_arrow, y_arrow,
           angles="xy", scale_units="xy", scale=1, color="black", alpha=0.6)
for x, y, var in zip(x_arrow * 1.1, y_arrow * 1.1, variables_bandas):
    plt.text(x, y, var, color="black", fontsize=9)

plt.xlabel("PC1 (" + str(round(pca.explained_variance_ratio_[0] * 100, 1)) + "%)")
plt.ylabel("PC2 (" + str(round(pca.explained_variance_ratio_[1] * 100, 1)) + "%)")
plt.title("Biplot PC1 vs PC2 (cada punto = un participante en una tarea)")
plt.show()

# %%
# vista 3D de los primeros 3 componentes
if n_pc >= 3:
    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(projection="3d")
    colores_tarea = {"Autoevaluacion": "steelblue", "Foco": "darkorange", "Emociones": "seagreen"}
    for tipo in colores_tarea:
        m = (datos_pre["Tipo_Tarea"] == tipo).values
        ax.scatter(scores[m, 0], scores[m, 1], scores[m, 2], s=20, alpha=0.7, color=colores_tarea[tipo], label=tipo)
    ax.set_xlabel("PC1")
    ax.set_ylabel("PC2")
    ax.set_zlabel("PC3")
    ax.set_title("Primeros 3 componentes principales")
    ax.legend()
    plt.show()

# %% [markdown]
# ### 2.4 Interpretación: ¿qué pares de variables están más correlacionados y cuáles son los más diferentes?
# Se calcula la correlación entre cada par de variables y también la correlación que "reconstruye" el PCA con
# los componentes elegidos (producto de las cargas). En el biplot, dos flechas que apuntan hacia el mismo lado
# son variables correlacionadas; flechas en sentido contrario son variables opuestas y flechas en ángulo recto
# son variables que no tienen relación.

# %%
correlacion = datos_pre[variables_bandas].corr()

# correlacion segun los componentes elegidos: cargas x raiz del eigenvalor
cargas_r = pca.components_.T * np.sqrt(pca.explained_variance_)
r_pca = cargas_r @ cargas_r.T

pares = []
for i in range(len(variables_bandas)):
    for j in range(i + 1, len(variables_bandas)):
        pares.append([variables_bandas[i], variables_bandas[j], correlacion.iloc[i, j], r_pca[i, j]])
pares = pd.DataFrame(pares, columns=["Variable 1", "Variable 2", "r", "r segun PCA"])

print("=== Pares MAS correlacionados ===")
print(pares.sort_values("r", ascending=False).head(8).round(3).to_string(index=False))
print()
print("=== Pares MAS diferentes (correlacion mas negativa) ===")
print(pares.sort_values("r").head(8).round(3).to_string(index=False))

# %%
plt.figure(figsize=(14, 11))
sns.heatmap(correlacion, annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1, annot_kws={"size": 7})
plt.title("Matriz de correlacion de las 20 variables de EEG (normalizadas por participante)")
plt.show()

# %% [markdown]
# **Cómo se interpreta:**
# - **Más correlacionados:** las bandas vecinas del **mismo electrodo** (por ejemplo Delta–Theta o Theta–Alpha
#   en AF7, y Beta–Gamma en un mismo electrodo). En el biplot sus flechas apuntan casi al mismo lado. Esto
#   confirma lo que vimos en la multicolinealidad del EDA: hay mucha información repetida entre las 20 variables
#   y por eso tiene sentido reducirlas con PCA.
# - **Más diferentes:** las variables de electrodos distintos (frontales AF7/AF8 vs. temporales TP9/TP10) y las
#   ondas lentas (Delta/Theta) contra las rápidas (Gamma) de un mismo electrodo. Sus correlaciones son cercanas a 0
#   o negativas, y en el biplot sus flechas forman ángulos grandes.
# - Cada componente principal resume un **grupo de electrodos o de bandas** (ver tabla de las 5 variables que más
#   pesan en cada PC). Los valores exactos están en las tablas de arriba.
# - La columna **r segun PCA** es la correlación que se conserva con los componentes elegidos. Si es parecida a `r`,
#   el PCA representa bien ese par; si es mucho menor, parte de esa relación quedó en los componentes descartados.

# %% [markdown]
# ## 3. Número óptimo de clusters
# Los modelos se entrenan sobre los **componentes principales** (`scores`).
#
# ### 3.1 k-means: Elbow plot

# %%
WCSS = []
silueta = []
for k in range(1, 11):
    kmeans = KMeans(n_clusters=k, init="random", n_init=20, random_state=123)
    etiquetas = kmeans.fit_predict(scores)
    WCSS.append(kmeans.inertia_)
    if k >= 2:
        silueta.append(silhouette_score(scores, etiquetas))
    else:
        silueta.append(np.nan)

# el codo es el punto de la curva mas alejado de la recta que une el primer y el ultimo punto
x = (np.arange(1, 11) - 1) / 9
y = (np.array(WCSS) - min(WCSS)) / (max(WCSS) - min(WCSS))
distancia_recta = np.abs(x + y - 1) / np.sqrt(2)
k_optimo = int(np.argmax(distancia_recta) + 1)

tabla_k = pd.DataFrame({"k": range(1, 11), "WCSS": WCSS, "Silhouette": silueta})
tabla_k["Reduccion WCSS (%)"] = (-tabla_k["WCSS"].pct_change() * 100)
print(tabla_k.round(3).to_string(index=False))
print()
print("k optimo segun el codo:", k_optimo)

# %%
plt.figure(figsize=(13, 4.5))
plt.subplot(1, 2, 1)
plt.plot(range(1, 11), WCSS, marker="o")
plt.axvline(k_optimo, linestyle="--", color="red", label="codo: k = " + str(k_optimo))
plt.xlabel("Numero de clusters (k)")
plt.ylabel("WCSS (inercia)")
plt.title("Elbow plot (k-means)")
plt.legend()
plt.subplot(1, 2, 2)
plt.plot(range(2, 11), silueta[1:], marker="o", color="seagreen")
plt.xlabel("Numero de clusters (k)")
plt.ylabel("Silhouette")
plt.title("Silhouette por numero de clusters")
plt.tight_layout()
plt.show()

# %% [markdown]
# **Justificación de k:** se elige el k donde la curva de WCSS "se dobla": antes de ese punto, cada cluster nuevo
# reduce mucho la inercia y después la reducción es pequeña (columna *Reduccion WCSS*). El punto se calcula como
# el más alejado de la recta entre el primer y el último valor de la curva. El Silhouette se usa como apoyo:
# valores cercanos a 0 indican grupos que se traslapan; cercanos a 1, grupos bien separados.

# %% [markdown]
# ### 3.2 Clustering jerárquico: matriz de similitud y número de grupos (t)
# Se calcula la matriz de distancias con **euclidiana** y **Manhattan** (`cityblock`) sobre los componentes.
# La matriz de similitud es `1 - distancia / distancia máxima` y se ordena con el dendrograma: los
# **bloques claros sobre la diagonal** son los grupos.

# %%
metricas = {"Euclidiana": "euclidean", "Manhattan": "cityblock"}
matriz_dist = {}
for nombre in metricas:
    matriz_dist[nombre] = squareform(pdist(scores, metric=metricas[nombre]))
    print(nombre, "-> matriz de distancias", matriz_dist[nombre].shape)

plt.figure(figsize=(14, 6))
for i, nombre in enumerate(metricas):
    D = matriz_dist[nombre]
    orden = leaves_list(linkage(squareform(D), method="average"))
    similitud = 1 - D / D.max()
    plt.subplot(1, 2, i + 1)
    plt.imshow(similitud[orden][:, orden], cmap="viridis")
    plt.colorbar(label="Similitud")
    plt.title("Matriz de similitud ordenada · " + nombre)
    plt.xticks([])
    plt.yticks([])
plt.tight_layout()
plt.show()

# %% [markdown]
# Para elegir t se prueban de 2 a 8 grupos con cada distancia y con dos tipos de enlace (promedio y completo);
# Ward se agrega como referencia (solo funciona con distancia euclidiana). Para cada caso se mide:
# - **Silhouette** con la misma distancia (más alto = grupos mejor separados).
# - **Tamaño del grupo más chico**: si es muy pequeño, el "grupo" son solo unos cuantos datos atípicos.

# %%
modelos = [["Euclidiana", "average"], ["Manhattan", "average"],
           ["Euclidiana", "complete"], ["Manhattan", "complete"],
           ["Euclidiana", "ward"]]
enlaces = {}
resultados = []
for nombre, metodo in modelos:
    D = matriz_dist[nombre]
    enlace = linkage(squareform(D), method=metodo)
    enlaces[nombre + " · " + metodo] = enlace
    for t in range(2, 9):
        grupos = fcluster(enlace, t, criterion="maxclust")
        resultados.append([nombre + " · " + metodo, nombre, t,
                           silhouette_score(D, grupos, metric="precomputed"),
                           np.bincount(grupos)[1:].min()])
resultados = pd.DataFrame(resultados, columns=["Modelo", "Distancia", "t", "Silhouette", "Grupo mas chico"])

print("Silhouette:")
print(resultados.pivot(index="t", columns="Modelo", values="Silhouette").round(3))
print()
print("Tamaño del grupo mas chico:")
print(resultados.pivot(index="t", columns="Modelo", values="Grupo mas chico"))

# %%
plt.figure(figsize=(8, 4.5))
for modelo in enlaces:
    r = resultados[resultados["Modelo"] == modelo]
    plt.plot(r["t"], r["Silhouette"], marker="o", label=modelo)
plt.xlabel("t (numero de grupos)")
plt.ylabel("Silhouette")
plt.title("Silhouette por numero de grupos (jerarquico)")
plt.legend(fontsize=8)
plt.show()

# %% [markdown]
# ### ¿Los resultados son consistentes entre euclidiana y Manhattan?
# Se comparan los grupos que da cada distancia con el mismo enlace usando el **Adjusted Rand Index (ARI)**:
# 1 = los grupos son idénticos, 0 = coinciden como si fuera al azar.

# %%
consistencia = []
for metodo in ["average", "complete"]:
    for t in range(2, 9):
        g_euc = fcluster(enlaces["Euclidiana · " + metodo], t, criterion="maxclust")
        g_man = fcluster(enlaces["Manhattan · " + metodo], t, criterion="maxclust")
        consistencia.append([metodo, t, adjusted_rand_score(g_euc, g_man)])
consistencia = pd.DataFrame(consistencia, columns=["Enlace", "t", "ARI euclidiana vs Manhattan"])
print(consistencia.pivot(index="t", columns="Enlace", values="ARI euclidiana vs Manhattan").round(3))

# %%
# seleccion: mayor Silhouette entre los modelos cuyo grupo mas chico tiene al menos 5% de los datos
minimo = int(0.05 * len(scores))
validos = resultados[resultados["Grupo mas chico"] >= minimo]
if len(validos) == 0:
    validos = resultados
mejor = validos.sort_values("Silhouette", ascending=False).iloc[0]
modelo_h = mejor["Modelo"]
distancia_h = mejor["Distancia"]
t_optimo = int(mejor["t"])
print("Grupos de al menos", minimo, "datos (5%). Mejor modelo de cada tipo:")
print(validos.sort_values("Silhouette", ascending=False).groupby("Modelo").head(1).round(3).to_string(index=False))
print()
print("Seleccion ->", modelo_h, "| t optimo =", t_optimo, "| Silhouette =", round(mejor["Silhouette"], 3))

# %% [markdown]
# **Selección de la distancia y de t:**
# - Si el ARI es alto, euclidiana y Manhattan forman los mismos grupos (resultados consistentes); si es bajo, la
#   métrica cambia los grupos y hay que elegir una.
# - Se elige la combinación con **mayor Silhouette** siempre que **ningún grupo tenga menos del 5% de los datos**.
#   Esto evita elegir particiones donde un "grupo" son 2 o 3 datos atípicos, que suben el Silhouette pero no
#   describen nada.
# - El t elegido también se ve en el dendrograma (sección 5): es donde está el **salto más grande** en la
#   altura de las fusiones, y en la matriz de similitud como bloques sobre la diagonal.

# %% [markdown]
# ## 4. Clustering con k-means (modelado)

# %%
kmeans = KMeans(n_clusters=k_optimo, init="random", n_init=20, random_state=123)
datos_pre["cluster_km"] = kmeans.fit_predict(scores) + 1
centroides = kmeans.cluster_centers_

sil_km = silhouette_score(scores, datos_pre["cluster_km"])
print("k-means con k =", k_optimo, "sobre", n_pc, "componentes principales")
print("Coeficiente Silhouette promedio:", round(sil_km, 3))
print(datos_pre["cluster_km"].value_counts().sort_index())

# %%
# grafica 2D y 3D de los clusters
colores = sns.color_palette("Set1", k_optimo)
fig = plt.figure(figsize=(15, 6))
ax = fig.add_subplot(1, 2, 1)
for c in range(1, k_optimo + 1):
    m = (datos_pre["cluster_km"] == c).values
    ax.scatter(scores[m, 0], scores[m, 1], s=30, alpha=0.7, color=colores[c - 1], label="Cluster " + str(c))
ax.scatter(centroides[:, 0], centroides[:, 1], marker="X", s=250, color="black", label="Centroides")
ax.set_xlabel("PC1")
ax.set_ylabel("PC2")
ax.set_title("k-means en PC1 vs PC2")
ax.legend()

if n_pc >= 3:
    ax3 = fig.add_subplot(1, 2, 2, projection="3d")
    for c in range(1, k_optimo + 1):
        m = (datos_pre["cluster_km"] == c).values
        ax3.scatter(scores[m, 0], scores[m, 1], scores[m, 2], s=20, alpha=0.7, color=colores[c - 1])
    ax3.scatter(centroides[:, 0], centroides[:, 1], centroides[:, 2], marker="X", s=250, color="black")
    ax3.set_xlabel("PC1")
    ax3.set_ylabel("PC2")
    ax3.set_zlabel("PC3")
    ax3.set_title("k-means en PC1, PC2 y PC3")
plt.tight_layout()
plt.show()

# %% [markdown]
# ### 4.1 Coeficiente Silhouette
# Cada dato tiene un Silhouette entre -1 y 1: cerca de 1 está bien dentro de su cluster, cerca de 0 está en la
# frontera entre dos clusters y negativo probablemente está en el cluster equivocado.

# %%
sil_dato = silhouette_samples(scores, datos_pre["cluster_km"])
plt.figure(figsize=(8, 5))
y_inicio = 10
for c in range(1, k_optimo + 1):
    valores = np.sort(sil_dato[datos_pre["cluster_km"] == c])
    plt.fill_betweenx(np.arange(y_inicio, y_inicio + len(valores)), 0, valores, color=colores[c - 1], alpha=0.8)
    plt.text(-0.08, y_inicio + len(valores) / 2, str(c))
    y_inicio = y_inicio + len(valores) + 10
plt.axvline(sil_km, color="red", linestyle="--", label="Promedio = " + str(round(sil_km, 3)))
plt.xlabel("Coeficiente Silhouette")
plt.ylabel("Cluster")
plt.yticks([])
plt.title("Grafica de Silhouette (k-means)")
plt.legend()
plt.show()

resumen_sil = pd.DataFrame({"n": datos_pre["cluster_km"].value_counts().sort_index(),
                            "Silhouette promedio": pd.Series(sil_dato).groupby(datos_pre["cluster_km"]).mean(),
                            "% con Silhouette negativo": pd.Series(sil_dato < 0).groupby(datos_pre["cluster_km"]).mean() * 100})
print(resumen_sil.round(3))

# %% [markdown]
# ### 4.2 Interpretación de los k grupos
# Para describir cada grupo se usa el promedio de las variables de EEG (en z-score por participante: 0 = el promedio
# de esa persona, positivo = más potencia de lo normal para ella) y se revisa el autorreporte, el tipo de tarea y el
# grupo de sueño de cada cluster.

# %%
def describir_grupos(columna):
    # promedio del EEG por grupo (z-score por participante)
    perfil_eeg = datos_pre.groupby(columna)[variables_bandas].mean()
    plt.figure(figsize=(14, 0.6 * len(perfil_eeg) + 2))
    sns.heatmap(perfil_eeg, annot=True, fmt=".2f", cmap="coolwarm", center=0, annot_kws={"size": 7})
    plt.title("Promedio del EEG por grupo (z-score por participante)")
    plt.show()

    # promedio por banda y por electrodo
    por_banda = pd.DataFrame({b: perfil_eeg[[b + "_" + e for e in electrodos]].mean(axis=1) for b in bandas})
    por_electrodo = pd.DataFrame({e: perfil_eeg[[b + "_" + e for b in bandas]].mean(axis=1) for e in electrodos})
    print("Promedio por banda:")
    print(por_banda.round(2))
    print()
    print("Promedio por electrodo:")
    print(por_electrodo.round(2))
    print()

    resumen = datos_pre.groupby(columna)[variables_autoreporte].mean()
    resumen["n"] = datos_pre[columna].value_counts()
    resumen["participantes"] = datos_pre.groupby(columna)["Subject_ID"].nunique()
    print("Autorreporte promedio (1 a 5) y tamaño:")
    print(resumen.round(2))
    print()
    print("Tipo de tarea (% dentro de cada grupo):")
    print((pd.crosstab(datos_pre[columna], datos_pre["Tipo_Tarea"], normalize="index") * 100).round(1))
    print()
    print("Grupo de sueño (% dentro de cada grupo):")
    print((pd.crosstab(datos_pre[columna], datos_pre["Grupo"], normalize="index") * 100).round(1))
    print()

    # descripcion automatica: las 3 variables mas altas y mas bajas de cada grupo
    for g in perfil_eeg.index:
        fila = perfil_eeg.loc[g].sort_values()
        print("Grupo", g, "(n =", resumen.loc[g, "n"], ")")
        print("   mas alto :", [v + " " + str(round(fila[v], 2)) for v in fila.index[-3:][::-1]])
        print("   mas bajo :", [v + " " + str(round(fila[v], 2)) for v in fila.index[:3]])
        print("   foco =", round(resumen.loc[g, "Selfreport_focus"], 2), " valencia =", round(resumen.loc[g, "Selfreport_valence"], 2))

describir_grupos("cluster_km")

# %% [markdown]
# **Cómo se leen los k grupos:**
# - Cada grupo se nombra por el **patrón de potencia** que lo distingue (qué bandas y qué electrodos están por
#   encima o por debajo del promedio de cada persona). Por ejemplo: "potencia alta en temporales TP9/TP10",
#   "frontal izquierdo AF7 bajo", "ondas rápidas Beta/Gamma altas" o "potencia general baja".
# - Si cada grupo tiene datos de casi todos los participantes y de los tres tipos de tarea, los grupos son
#   **estados dentro de cada persona** y no "tipos de persona" (porque el EEG está normalizado por participante).
# - Se revisa si algún grupo tiene más foco/valencia o más participantes que durmieron menos de 6 h, para
#   conectar con la hipótesis del sueño.
# - Un Silhouette promedio bajo (< 0.25) significa que los grupos existen pero se traslapan.

# %% [markdown]
# ## 5. Clustering jerárquico (modelado)
# Se usa la matriz de distancias de la métrica seleccionada, el enlace elegido y el t óptimo.

# %%
enlace_h = enlaces[modelo_h]
datos_pre["cluster_h"] = fcluster(enlace_h, t_optimo, criterion="maxclust")
D_h = matriz_dist[distancia_h]
sil_h = silhouette_score(D_h, datos_pre["cluster_h"], metric="precomputed")
print("Jerarquico:", modelo_h, "| t =", t_optimo, "| Silhouette promedio =", round(sil_h, 3))
print(datos_pre["cluster_h"].value_counts().sort_index())

# %%
# altura de las ultimas fusiones: el salto mas grande indica donde cortar
alturas = enlace_h[:, 2][::-1][:8]
print("Altura de las ultimas 8 fusiones:", alturas.round(2))
print("Saltos entre fusiones:", (-np.diff(alturas)).round(2))

# dendrograma con la linea de corte en t grupos
corte = (enlace_h[-t_optimo, 2] + enlace_h[-(t_optimo - 1), 2]) / 2
plt.figure(figsize=(14, 9))
plt.subplot(2, 1, 1)
dendrogram(enlace_h, color_threshold=corte, no_labels=True, above_threshold_color="gray")
plt.axhline(corte, color="black", linestyle="--", label="corte en t = " + str(t_optimo))
plt.ylabel("Distancia")
plt.title("Dendrograma · " + modelo_h)
plt.legend()
plt.subplot(2, 1, 2)
dendrogram(enlace_h, truncate_mode="lastp", p=20, color_threshold=corte, above_threshold_color="gray",
           show_leaf_counts=True, leaf_rotation=90)
plt.axhline(corte, color="black", linestyle="--")
plt.ylabel("Distancia")
plt.title("Dendrograma resumido (ultimas 20 uniones, entre parentesis cuantos datos hay en cada rama)")
plt.tight_layout()
plt.show()

# %%
# dendrogramas de las dos distancias (mismo enlace) para compararlas
metodo_h = modelo_h.split(" · ")[1]
if metodo_h == "ward":
    metodo_h = "average"   # ward no existe con Manhattan, se comparan con enlace promedio
plt.figure(figsize=(15, 4.5))
for i, nombre in enumerate(metricas):
    plt.subplot(1, 2, i + 1)
    dendrogram(enlaces[nombre + " · " + metodo_h], no_labels=True, color_threshold=0, above_threshold_color="dimgray")
    plt.ylabel("Distancia")
    plt.title("Dendrograma · " + nombre + " · " + metodo_h)
plt.tight_layout()
plt.show()

# %%
# grupos jerarquicos en el plano de componentes
colores_h = sns.color_palette("Set1", t_optimo)
plt.figure(figsize=(8, 6))
for c in range(1, t_optimo + 1):
    m = (datos_pre["cluster_h"] == c).values
    plt.scatter(scores[m, 0], scores[m, 1], s=30, alpha=0.7, color=colores_h[c - 1], label="Grupo " + str(c) + " (n=" + str(m.sum()) + ")")
plt.xlabel("PC1")
plt.ylabel("PC2")
plt.title("Clustering jerarquico en PC1 vs PC2")
plt.legend()
plt.show()

sil_dato_h = silhouette_samples(D_h, datos_pre["cluster_h"], metric="precomputed")
print(pd.DataFrame({"n": datos_pre["cluster_h"].value_counts().sort_index(),
                    "Silhouette promedio": pd.Series(sil_dato_h).groupby(datos_pre["cluster_h"]).mean(),
                    "% con Silhouette negativo": pd.Series(sil_dato_h < 0).groupby(datos_pre["cluster_h"]).mean() * 100}).round(3))

# %% [markdown]
# ### 5.1 Interpretación de los t grupos

# %%
describir_grupos("cluster_h")

# %%
# comparacion con k-means
print("Acuerdo k-means vs jerarquico (ARI):", round(adjusted_rand_score(datos_pre["cluster_km"], datos_pre["cluster_h"]), 3))
pd.crosstab(datos_pre["cluster_km"], datos_pre["cluster_h"], rownames=["k-means"], colnames=["jerarquico"])

# %% [markdown]
# **Cómo se leen los t grupos:** igual que en k-means, cada grupo se describe por su patrón de potencia EEG,
# su autorreporte, el tipo de tarea y el grupo de sueño. La tabla cruzada muestra qué clusters de k-means quedan
# dentro de cada grupo jerárquico: si un grupo jerárquico junta dos clusters de k-means, el jerárquico está viendo
# la misma estructura pero a un nivel más general.
#
# ## 6. Conclusiones
# 1. **Calidad:** se eliminó la fila duplicada, se imputaron los nulos de Empatica (interpolación por participante)
#    y la edad faltante (mediana), y se eliminaron las filas sin EEG, con la diadema mal puesta o sin SVM.
#    El conjunto final no tiene nulos ni duplicados. Además se eliminó el participante con un electrodo plano.
# 2. **PCA:** con el criterio de 70% de varianza se conservan `n_pc` componentes. Las bandas del mismo electrodo
#    están muy correlacionadas, por eso pocas componentes resumen las 20 variables.
# 3. **k-means:** el codo indica `k_optimo` grupos; el Silhouette dice qué tan separados están.
# 4. **Jerárquico:** se comparó euclidiana vs. Manhattan (ARI) y se eligió la combinación con mejor Silhouette sin
#    grupos de datos atípicos.
# 5. **Hipótesis del sueño:** se revisa si algún grupo concentra más participantes de menos de 6 h de sueño o
#    menor foco; esto se debe confirmar con una prueba estadística en la fase de evaluación.
