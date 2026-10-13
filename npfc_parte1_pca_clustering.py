# %% [markdown]
# # Aprendizaje no supervisado: PCA y Clustering · NPFC-Test 23A (20 participantes)
# **Analítica de datos y herramientas de inteligencia artificial · UF4. Aprendizaje automático**
# **Actividad:** Caso de estudio CRISP-DM · PCA, k-means y clustering jerárquico
#
# **Equipo:**
# - Aldahir Zarazúa Núñez · A01571549
# - Javier Padilla · A01571744
# - Jaime Hernández González · A00840312
# - Félix Samuel Vargas Mar · A01410658
# - André Alberto Navarro de la Parra · A01278021
#
# ### Contenido del notebook
# | Sección | Qué contiene | Criterio de la rúbrica |
# |---|---|---|
# | 1. Descripción del problema | Contexto del caso de estudio y objetivos | Estructura del notebook |
# | 2. Hipótesis | H1 y H0 | Estructura del notebook |
# | 3. Metodología CRISP-DM | En qué fase estamos y qué hace este notebook | Estructura del notebook |
# | 4. Preparación de los datos | Revisión y limpieza de nulos y duplicados, conjunto preprocesado | Carga de datos |
# | 5. Carga de datos | Lectura del conjunto preprocesado | Carga de datos |
# | 6. PCA | Número óptimo de componentes, aplicación, gráficas e interpretación | PCA (15 pts) |
# | 7. Número óptimo de clusters | Elbow plot (k) y matriz de similitud (t), euclidiana vs. Manhattan | Número óptimo de clusters (15 pts) |
# | 8. k-means | Modelo, gráfica 2D/3D, Silhouette e interpretación de los k grupos | k-means (20 pts) |
# | 9. Clustering jerárquico | Modelo, dendrogramas e interpretación de los t grupos | Jerárquico (20 pts) |
# | 10. Resultados y análisis | Resumen automático de los resultados y conclusiones | Resultados y análisis |
# | 11. Análisis y reflexión | Respuestas a las preguntas de reflexión | Análisis y reflexión (10 pts) |
# | 12. Referencias | Formato APA 7.ª edición | Presentación / notebook |

# %% [markdown]
# ## 1. Descripción del problema
#
# **Contexto.** El NPFC-Test 23A registra la experiencia de estudiantes durante una prueba digital de
# aproximadamente 20 minutos, formada por 22 tareas (meditación, matemáticas, estimulación auditiva,
# concentración, video y preguntas emocionales). Durante la prueba se capturó información **multimodal**,
# un registro por segundo:
# - **EEG (diadema Muse 2):** actividad cerebral en 5 bandas (Delta, Theta, Alpha, Beta y Gamma) y 4 electrodos
#   (TP9 y TP10 temporales, AF7 y AF8 frontales).
# - **Empatica:** señales fisiológicas (temperatura, actividad electrodérmica EDA y pulso BVP).
# - **FlexQuiz:** tipo de tarea y autoevaluaciones de foco, valencia (agrado) y arousal (activación) en escala de 1 a 5.
# - **Py-Feat:** emociones detectadas en el rostro.
# - **Perfil del participante:** edad, género, horas de sueño, cansancio, estrés y consumo de sustancias.
#
# **Problema.** Nos interesa entender cómo la cantidad de sueño de la noche anterior se relaciona con la concentración
# de los estudiantes, tanto en lo que reportan (foco autoevaluado) como en su actividad cerebral (ondas theta).
# En la fase anterior (EDA y prueba de hipótesis) **no encontramos diferencias significativas** entre los grupos de sueño
# (Mann-Whitney, p = 0.67 para theta) y vimos que las 20 variables de EEG son muy redundantes entre sí.
#
# **Objetivo de esta actividad.** Usar aprendizaje **no supervisado** para:
# 1. Reducir las 20 variables de EEG a unos pocos componentes principales (PCA).
# 2. Buscar si existen **grupos naturales de actividad cerebral** (k-means y clustering jerárquico).
# 3. Revisar si esos grupos se relacionan con el foco autoevaluado, el tipo de tarea o el grupo de sueño.
#
# **Criterio de éxito.** Encontrar grupos bien definidos (Silhouette aceptable, grupos de tamaño razonable) y poder
# describirlos con un significado claro para el caso de estudio.
#
# **Recursos, supuestos, restricciones y riesgos.**
# - Recursos: base NPFC-Test 23A (20 participantes, 24,723 registros y 50 variables), diccionario de datos, Python y Google Colab.
# - Supuestos: las señales están sincronizadas y la autoevaluación es honesta.
# - Restricciones: solo contamos con un subconjunto de los registros y los datos se usan con fines académicos.
# - Riesgos: muestra pequeña, datos biométricos sensibles y mucha variación entre personas.

# %% [markdown]
# ## 2. Hipótesis planteada
#
# **H1:** Los participantes que durmieron **menos de 6 horas** la noche anterior se autoevalúan con **menor foco** y presentan
# **mayor actividad de ondas theta**, en comparación con quienes durmieron 6 horas o más.
#
# **H0:** No hay diferencia en el foco autoevaluado ni en la actividad theta entre quienes durmieron menos de 6 horas
# y quienes durmieron 6 horas o más.
#
# **¿Cómo se conecta con el clustering?** Si el sueño influyera en la actividad cerebral, esperaríamos que algún grupo
# encontrado por los algoritmos (sin decirles nada del sueño) tuviera una proporción claramente mayor de participantes
# de menos de 6 horas, o un foco autoevaluado distinto.

# %% [markdown]
# ## 3. Metodología CRISP-DM
#
# | Fase | Qué se hizo | Dónde |
# |---|---|---|
# | 1. Entendimiento del negocio | Problema, objetivos e hipótesis | Actividad UF4.M1.2 y secciones 1-2 |
# | 2. Entendimiento de los datos | EDA, calidad, correlaciones, prueba de hipótesis | `EDA_NPFC_20_Colab.ipynb` |
# | 3. Preparación de los datos | Limpieza de nulos y duplicados, reconstrucción de tareas, normalización por participante | Sección 4 |
# | 4. Modelado | PCA, k-means y clustering jerárquico | Secciones 6 a 9 |
# | 5. Evaluación | Silhouette, consistencia entre distancias (ARI), interpretación de grupos | Secciones 7 a 10 |
# | 6. Despliegue | Presentación de resultados y recomendaciones | Presentación del equipo |
#
# Se sigue la metodología **KISS** (*Keep It Simple*): el código usa las mismas listas de variables y el mismo estilo del EDA,
# con pasos cortos y comentados para que cualquier integrante pueda explicarlo.
#
# **Nota sobre los resultados:** las interpretaciones escritas en las celdas de texto ("corrida con los datos reales")
# vienen de ejecutar este mismo código en Colab con `NPFC_subset_20_subjects.csv`. Todos los modelos usan
# `random_state=123`, así que al volver a ejecutarlo se obtienen los mismos números.

# %% [markdown]
# ## 0. Preparar Google Colab
# **¿Qué hace este paso?** Importa las librerías que se usan en todo el notebook:
# - `pandas` y `numpy` para manejar tablas y números.
# - `matplotlib` y `seaborn` para las gráficas.
# - `scikit-learn` para estandarizar, PCA, k-means y las métricas Silhouette y ARI.
# - `scipy` para las matrices de distancia y el clustering jerárquico (enlaces y dendrogramas).

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler          # estandarizar (media 0, desviación 1)
from sklearn.decomposition import PCA                     # componentes principales
from sklearn.cluster import KMeans                        # algoritmo k-means
from sklearn.metrics import silhouette_score, silhouette_samples, adjusted_rand_score
from scipy.spatial.distance import pdist, squareform      # matrices de distancia
from scipy.cluster.hierarchy import linkage, dendrogram, fcluster, leaves_list
import warnings
warnings.filterwarnings("ignore")

# %% [markdown]
# **¿Qué hace este paso?** Conecta Google Drive con Colab para poder leer el CSV. La variable `carpeta` guarda la ruta
# donde está el archivo; ahí mismo se guardará el conjunto preprocesado.

# %%
from google.colab import drive
drive.mount('/content/drive')

# carpeta del proyecto en Google Drive (Mi unidad > TEC > CONCENTRACION > NPFC)
carpeta = '/content/drive/MyDrive/TEC/CONCENTRACION/NPFC/'

# %% [markdown]
# **¿Qué hace este paso?** Lee la base original y muestra cuántos registros, variables y participantes tiene.
# Cada registro es **un segundo** de la prueba de un participante.

# %%
datos = pd.read_csv(carpeta + 'NPFC_subset_20_subjects.csv')
print("Registros (filas):", datos.shape[0])
print("Variables (columnas):", datos.shape[1])
print("Participantes:", datos["Subject_ID"].nunique())

# %% [markdown]
# **¿Qué hace este paso?** Define las mismas listas de variables que usamos en el EDA, agrupadas por la fuente de donde
# vienen. `variables_bandas` son las **20 variables de EEG** (5 bandas x 4 electrodos) que se usan en el PCA y el clustering.

# %%
# mismas listas de variables que en el EDA
variables_autoreporte = ["Selfreport_valence", "Selfreport_arousal", "Selfreport_focus"]
variables_empatica = ["Temperature", "EDA", "BVP"]
emociones = ["svm_anger", "svm_disgust", "svm_fear", "svm_happiness", "svm_sadness", "svm_surprise", "svm_neutral"]
bandas = ["Delta", "Theta", "Alpha", "Beta", "Gamma"]
electrodos = ["TP9", "AF7", "AF8", "TP10"]
variables_bandas = [b + "_" + i for b in bandas for i in electrodos]   # Delta_TP9, Delta_AF7, ..., Gamma_TP10
variables_raw = ["RAW_" + i for i in electrodos]

# %% [markdown]
# ## 4. Preparación de los datos (CRISP-DM fase 3)
# ### 4.1 Revisión de nulos y duplicados
# **¿Qué hace este paso?** Cuenta los valores nulos de cada columna (`isnull().sum()`) y cuántas filas tienen al menos
# un nulo. Así sabemos qué columnas necesitan limpieza.

# %%
nulos = datos.isnull().sum()
print("Nulos por columna:")
print(nulos[nulos > 0])      # solo las columnas que tienen algún nulo
print()
print("Filas con al menos un nulo:", datos.isnull().any(axis=1).sum())

# %% [markdown]
# **¿Qué hace este paso?** Agrupa los nulos por fuente (Empatica, EEG, rostro y perfil) para ver si los nulos de varias
# columnas caen en las mismas filas, y busca qué participante no tiene edad.

# %%
# nulos agrupados por la fuente de donde vienen
fuentes = {"Empatica": variables_empatica,
           "EEG (Muse 2)": ["HeadBandOn"] + variables_bandas + variables_raw,
           "Rostro (SVM)": emociones,
           "Perfil (Age)": ["Age"]}
for fuente in fuentes:
    filas = datos[fuentes[fuente]].isnull().any(axis=1).sum()
    print(fuente, "->", filas, "filas con nulo")

# participantes a los que les falta la edad (la edad es la misma en todas sus filas)
sin_edad = datos.groupby("Subject_ID")["Age"].first()
print()
print("Participantes sin edad:", sin_edad[sin_edad.isnull()].index.tolist())

# %% [markdown]
# **¿Qué hace este paso?** Busca filas **duplicadas completas** (todas las columnas iguales) con `duplicated()`
# y las muestra junto con su copia (`keep=False`).

# %%
print("Filas duplicadas completas:", datos.duplicated().sum())
print()
print(datos[datos.duplicated(keep=False)][["Subject_ID", "Timestamp", "Task_Time"]])

# %% [markdown]
# **¿Qué hace este paso?** Revisa otros problemas de calidad que encontramos en el EDA: valores de `HeadBandOn`
# distintos de 1 (la diadema no estaba bien puesta) y el participante con otro formato de fecha.

# %%
print(datos["HeadBandOn"].value_counts(dropna=False).head())
print("HeadBandOn distinto de 1 (diadema mal puesta):", ((datos["HeadBandOn"] != 1) & datos["HeadBandOn"].notnull()).sum())
print("Participantes con fecha en otro formato:", datos[datos["Timestamp"].str.contains("/")]["Subject_ID"].unique().tolist())

# %% [markdown]
# ### 4.2 Decisiones de limpieza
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
# ### 4.3 Limpieza
# **¿Qué hace este paso?** Trabaja sobre una copia (`limpio`) para no modificar los datos originales.
# 1. Elimina la fila duplicada con `drop_duplicates()`.
# 2. Convierte `Timestamp` a fecha aceptando los dos formatos que hay en la base.

# %%
limpio = datos.copy()

# 1) duplicados: se queda la primera aparición de cada fila
antes = len(limpio)
limpio = limpio.drop_duplicates().reset_index(drop=True)
print("1) Duplicados eliminados:", antes - len(limpio))

# 2) fecha con formato mixto (T003-26 viene como "16/06/2023 11:30")
limpio["Timestamp"] = pd.to_datetime(limpio["Timestamp"], format="mixed", dayfirst=True)

# %% [markdown]
# **¿Qué hace este paso?** Reconstruye el número de tarea (`Task_Num`) con el mismo código del EDA: `Task_Time`
# vuelve a empezar cada vez que inicia una tarea, así que contamos esos reinicios. Se hace **antes** de quitar filas
# para no perder ningún reinicio.

# %%
# 3) reconstrucción de las tareas (mismo código del EDA)
lista_tareas = [1.1, 2.1, 2.2, 3.1, 3.2, 4.1, 4.2, 5.1, 5.2, 5.3, 5.4, 5.5,
                6.1, 6.2, 7.1, 7.2, 7.3, 7.4, 7.5, 8.1, 8.2, 9.1]
limpio["Task_Time_seg"] = pd.to_timedelta(limpio["Task_Time"]).dt.total_seconds()   # "00:01:05" -> 65 segundos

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
        contador = contador + 1   # el tiempo se reinició, empieza otra tarea
    numero_tarea.append(contador)
    participante_anterior = participante
    tiempo_anterior = tiempo

limpio["Task_Num"] = [lista_tareas[n] for n in numero_tarea]   # índice 0..21 -> número de tarea 1.1..9.1
limpio["Tipo_Tarea"] = limpio["Task_Type"].replace({0: "Autoevaluacion", 1: "Foco", 2: "Emociones"})
print("3) Tareas encontradas por participante:", (pd.Series(numero_tarea).groupby(limpio["Subject_ID"]).max() + 1).unique())

# %% [markdown]
# **¿Qué hace este paso?** Aplica las decisiones de la tabla 4.2:
# - **Imputa** Empatica con `interpolate()` dentro de cada participante (`groupby` + `transform`), para no mezclar
#   la señal de una persona con la de otra. `limit_direction="both"` también rellena un nulo al inicio o al final.
# - **Imputa** la edad con la mediana de las edades de los participantes.
# - **Elimina** las filas sin EEG o con `HeadBandOn` distinto de 1 (la comparación `== 1` también quita los nulos).
# - **Elimina** las filas sin emociones (SVM).
# - **Elimina** al participante que tiene algún electrodo plano (desviación estándar igual a 0 en alguna banda).

# %%
# 4) imputar Empatica: interpolación lineal dentro de cada participante
print("4) Nulos en Empatica antes:", limpio[variables_empatica].isnull().any(axis=1).sum())
for columna in variables_empatica:
    limpio[columna] = limpio.groupby("Subject_ID")[columna].transform(lambda x: x.interpolate(limit_direction="both"))
print("   Nulos en Empatica después:", limpio[variables_empatica].isnull().sum().sum())

# 5) imputar Age con la mediana de las edades (una edad por participante)
mediana_edad = limpio.groupby("Subject_ID")["Age"].first().median()
limpio["Age"] = limpio["Age"].fillna(mediana_edad)
print("5) Edad imputada con la mediana:", mediana_edad)

# 6) eliminar filas sin EEG o con la diadema mal puesta (HeadBandOn = 1 también quita los nulos)
antes = len(limpio)
limpio = limpio[limpio["HeadBandOn"] == 1]
print("6) Filas eliminadas sin EEG o con HeadBandOn distinto de 1:", antes - len(limpio))

# 7) eliminar filas sin emociones (SVM)
antes = len(limpio)
limpio = limpio.dropna(subset=emociones)
print("7) Filas eliminadas sin SVM:", antes - len(limpio))

# 8) participantes con un electrodo plano (desviación = 0 en alguna banda = sensor sin señal)
desviacion = limpio.groupby("Subject_ID")[variables_bandas].std()
planos = desviacion[(desviacion < 1e-9).any(axis=1)].index.tolist()
antes = len(limpio)
limpio = limpio[~limpio["Subject_ID"].isin(planos)].reset_index(drop=True)
print("8) Participantes con canal EEG plano:", planos, "->", antes - len(limpio), "filas eliminadas")

# %% [markdown]
# **¿Qué hace este paso?** Comprueba que la limpieza funcionó: no deben quedar nulos ni duplicados.

# %%
print("Nulos restantes:", limpio.isnull().sum().sum())
print("Duplicados restantes:", limpio.duplicated().sum())
print("Registros finales:", len(limpio), " Participantes:", limpio["Subject_ID"].nunique())

# %% [markdown]
# ### 4.4 Construcción del conjunto preprocesado
# **¿Qué hace este paso?** Deja la base lista para modelar, igual que en el plan de la fase 3:
# - Crea el **grupo de sueño**: menos de 6 h y 6 h o más.
# - **Normaliza el EEG por participante** (z-score: se resta la media de la persona y se divide entre su desviación).
#   Así cada persona se compara contra sí misma y los grupos no se forman solo porque alguien tiene "más señal".
# - Promedia los segundos de cada tarea: **una fila = un participante en una tarea** (como `eeg_tarea` del EDA).
# - El autorreporte en 0 significa "no aplica" (no se preguntó en esa tarea), por eso se promedia solo cuando es distinto de 0.
# - Guarda el resultado como `NPFC_preprocesado.csv` en Drive.

# %%
poco_sueno = ["Between 4 and 5 hours", "Between 5 and 6 hours"]
limpio["Grupo"] = "6 h o mas"
limpio.loc[limpio["Sleep_Last_Night"].isin(poco_sueno), "Grupo"] = "menos de 6 h"

# z-score del EEG dentro de cada participante
for columna in variables_bandas:
    media = limpio.groupby("Subject_ID")[columna].transform("mean")   # media de esa persona en cada fila
    desv = limpio.groupby("Subject_ID")[columna].transform("std")     # desviación de esa persona
    limpio[columna] = (limpio[columna] - media) / desv

# una fila por participante y tarea (promedio de los segundos de la tarea)
preprocesado = limpio.groupby(["Subject_ID", "Task_Num"])[variables_bandas].mean().reset_index()
info = limpio.groupby(["Subject_ID", "Task_Num"])[["Tipo_Tarea", "Grupo"]].first().reset_index()
autoreporte = limpio[limpio["Selfreport_focus"] != 0].groupby(["Subject_ID", "Task_Num"])[variables_autoreporte].mean().reset_index()
preprocesado = preprocesado.merge(info, on=["Subject_ID", "Task_Num"])
preprocesado = preprocesado.merge(autoreporte, on=["Subject_ID", "Task_Num"], how="left")   # left: se conservan tareas sin autorreporte

preprocesado.to_csv(carpeta + "NPFC_preprocesado.csv", index=False)
print("Conjunto preprocesado guardado:", preprocesado.shape)

# %% [markdown]
# ## 5. Carga de datos
# **¿Qué hace este paso?** Carga el conjunto preprocesado (limpio, normalizado y con una fila por participante y tarea).
# Este es el punto de partida del modelado.

# %%
datos_pre = pd.read_csv(carpeta + "NPFC_preprocesado.csv")
print("Filas (participante x tarea):", datos_pre.shape[0])
print("Participantes:", datos_pre["Subject_ID"].nunique())
print("Nulos en las 20 variables de EEG:", datos_pre[variables_bandas].isnull().sum().sum())
datos_pre.head()

# %% [markdown]
# ## 6. Reducción de dimensionalidad con PCA
# El **Análisis de Componentes Principales (PCA)** crea nuevas variables (componentes) que son combinaciones de las
# originales. El primer componente es la dirección donde los datos varían más, el segundo la siguiente (sin repetir
# información del primero), y así sucesivamente. Si las variables están muy correlacionadas, pocos componentes
# conservan casi toda la información.
#
# **¿Qué hace este paso?** Estandariza las 20 variables de EEG (`StandardScaler`, media 0 y desviación 1) para que todas
# pesen igual, y ajusta un PCA con **todos** los componentes para ver cuánta varianza explica cada uno.

# %%
X = StandardScaler().fit_transform(datos_pre[variables_bandas])

pca_completo = PCA()          # sin n_components: calcula los 20 componentes
pca_completo.fit(X)

var_exp = pca_completo.explained_variance_ratio_   # proporción de varianza de cada componente
acumulada = var_exp.cumsum()                        # varianza acumulada
print("Varianza explicada:", var_exp.round(3))
print("Varianza acumulada:", acumulada.round(3))

# %% [markdown]
# ### 6.1 Valor óptimo del número de componentes
# **¿Qué hace este paso?** Aplica el mismo criterio del EDA: **el mínimo número de componentes que explique al menos 70%
# de la varianza**. Como apoyo se calcula el criterio de Kaiser (componentes con eigenvalor mayor a 1, es decir, que
# explican más que una variable original) y se grafica el scree plot para ver dónde se aplana la curva.

# %%
n_pc = int((acumulada < 0.70).sum() + 1)                      # cuántos componentes faltan para llegar a 70%, más uno
kaiser = int((pca_completo.explained_variance_ > 1).sum())     # eigenvalor > 1
print("Componentes para explicar al menos 70%:", n_pc, "(", round(acumulada[n_pc - 1] * 100, 1), "% )")
print("Componentes con eigenvalor > 1 (Kaiser):", kaiser)

# %% [markdown]
# **¿Qué hace este paso?** Grafica el **scree plot**: las barras son la varianza de cada componente y la línea naranja
# la varianza acumulada. La línea gris marca el 70% y la roja el número de componentes elegido.

# %%
plt.figure(figsize=(10, 5))
componentes = range(1, len(var_exp) + 1)
barras = plt.bar(componentes, var_exp * 100, color="steelblue", label="Individual")
for barra in barras:                       # etiqueta con el % arriba de cada barra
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
# **Resultado y justificación (corrida con los datos reales):**
# - Se necesitan **5 componentes** para pasar el 70%: explican **73.3%** de la varianza
#   (PC1 = 27.6%, PC2 = 15.9%, PC3 = 11.8%, PC4 = 10.4% y PC5 = 7.7%).
# - Del componente 6 en adelante cada uno aporta menos de 6% y las barras se aplanan, así que agregarlos complica el
#   modelo sin ganar mucha información.
# - El criterio de Kaiser sugiere 6 componentes, muy cerca de los 5 elegidos, lo que apoya la elección.
# - Pasamos de **20 variables a 5 componentes**, conservando casi tres cuartas partes de la información.

# %% [markdown]
# ### 6.2 Aplicar PCA para reducir la dimensionalidad
# **¿Qué hace este paso?** Vuelve a ajustar el PCA, ahora solo con `n_pc` componentes. `scores` es la nueva tabla:
# cada fila (participante x tarea) queda descrita con `n_pc` números en lugar de 20. Sobre `scores` se entrenan
# los modelos de clustering.

# %%
pca = PCA(n_components=n_pc)
scores = pca.fit_transform(X)
nombres_pc = ["PC" + str(i + 1) for i in range(n_pc)]
print("Forma original:", X.shape, " -> forma reducida:", scores.shape)
print("Varianza explicada con", n_pc, "componentes:", round(pca.explained_variance_ratio_.sum() * 100, 1), "%")

# %% [markdown]
# ### 6.3 Visualizar los componentes seleccionados
# **¿Qué hace este paso?** Muestra las **cargas (loadings)**: cuánto pesa cada variable original en cada componente.
# Una carga cercana a ±1 indica que la variable define al componente; cercana a 0, que casi no participa. Después
# imprime las 5 variables que más pesan en cada componente para ponerle nombre.

# %%
cargas = pd.DataFrame(pca.components_.T, index=variables_bandas, columns=nombres_pc)
plt.figure(figsize=(1.4 * n_pc + 4, 9))
sns.heatmap(cargas, annot=True, cmap="coolwarm", fmt=".2f", center=0)
plt.title("Cargas (loadings) de los componentes principales")
plt.show()

# las 5 variables que más pesan en cada componente (por valor absoluto)
for pc in nombres_pc:
    top = cargas[pc].abs().sort_values(ascending=False).head(5).index
    print(pc, "(", round(pca.explained_variance_ratio_[nombres_pc.index(pc)] * 100, 1), "% ) ->", [v + " " + str(round(cargas.loc[v, pc], 2)) for v in top])

# %% [markdown]
# **¿Qué hace este paso?** Dibuja el **biplot** PC1 vs. PC2 con el mismo código del EDA. Cada punto es un participante
# en una tarea, coloreado por tipo de tarea. Cada flecha es una variable: apunta hacia donde esa variable crece.

# %%
plt.figure(figsize=(10, 8))
sns.scatterplot(x=scores[:, 0], y=scores[:, 1], hue=datos_pre["Tipo_Tarea"], palette="Set1", s=80, alpha=0.7)

# flechas: la carga de cada variable multiplicada por el score máximo para que se vean en la escala de los puntos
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

# %% [markdown]
# **¿Qué hace este paso?** Si se conservaron 3 o más componentes, muestra los datos en 3D (PC1, PC2 y PC3) por tipo de tarea.

# %%
if n_pc >= 3:
    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(projection="3d")
    colores_tarea = {"Autoevaluacion": "steelblue", "Foco": "darkorange", "Emociones": "seagreen"}
    for tipo in colores_tarea:
        m = (datos_pre["Tipo_Tarea"] == tipo).values      # filas de ese tipo de tarea
        ax.scatter(scores[m, 0], scores[m, 1], scores[m, 2], s=20, alpha=0.7, color=colores_tarea[tipo], label=tipo)
    ax.set_xlabel("PC1")
    ax.set_ylabel("PC2")
    ax.set_zlabel("PC3")
    ax.set_title("Primeros 3 componentes principales")
    ax.legend()
    plt.show()

# %% [markdown]
# ### 6.4 Interpretación: ¿qué pares de variables están más correlacionados y cuáles son los más diferentes?
# **¿Qué hace este paso?**
# 1. Calcula la correlación de Pearson entre cada par de las 20 variables.
# 2. Calcula la correlación que **conserva el PCA** con los componentes elegidos (producto de las cargas multiplicadas
#    por la raíz del eigenvalor).
# 3. Ordena los 190 pares y muestra los 8 más correlacionados y los 8 más diferentes (correlación más negativa).
#
# En el biplot: flechas que apuntan al mismo lado = variables correlacionadas; flechas en sentido contrario = variables
# opuestas; flechas en ángulo recto = variables sin relación.

# %%
correlacion = datos_pre[variables_bandas].corr()

# correlación según los componentes elegidos: cargas x raíz del eigenvalor
cargas_r = pca.components_.T * np.sqrt(pca.explained_variance_)
r_pca = cargas_r @ cargas_r.T

# recorre la mitad de arriba de la matriz para no repetir pares
pares = []
for i in range(len(variables_bandas)):
    for j in range(i + 1, len(variables_bandas)):
        pares.append([variables_bandas[i], variables_bandas[j], correlacion.iloc[i, j], r_pca[i, j]])
pares = pd.DataFrame(pares, columns=["Variable 1", "Variable 2", "r", "r segun PCA"])

print("=== Pares MÁS correlacionados ===")
print(pares.sort_values("r", ascending=False).head(8).round(3).to_string(index=False))
print()
print("=== Pares MÁS diferentes (correlación más negativa) ===")
print(pares.sort_values("r").head(8).round(3).to_string(index=False))

# %%
plt.figure(figsize=(14, 11))
sns.heatmap(correlacion, annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1, annot_kws={"size": 7})
plt.title("Matriz de correlación de las 20 variables de EEG (normalizadas por participante)")
plt.show()

# %% [markdown]
# **Interpretación (corrida con los datos reales):**
#
# **¿Qué representa cada componente?** (según las variables que más pesan)
#
# | Componente | Varianza | Variables que más pesan | Qué representa |
# |---|---|---|---|
# | PC1 | 27.6% | Delta y Theta TP9, Theta TP10, Beta TP10, Delta TP10 (cargas ≈ +0.30) | Potencia general de los electrodos **temporales** (TP9/TP10) |
# | PC2 | 15.9% | Theta, Alpha, Delta y Beta AF7 (+0.35 a +0.44) | Potencia del electrodo **frontal izquierdo AF7** |
# | PC3 | 11.8% | Gamma en los 4 electrodos (+0.27 a +0.39) contra Delta AF8 (−0.25) | **Ondas rápidas (Gamma)** contra ondas lentas |
# | PC4 | 10.4% | Theta, Alpha y Beta AF8 (+0.38 a +0.46) | Potencia del electrodo **frontal derecho AF8** |
# | PC5 | 7.7% | Gamma TP9 y Delta AF8 (+) contra Alpha TP10 y Gamma AF8 (−) | Contraste mixto entre electrodos (poco interpretable) |
#
# **¿Cuáles pares de variables están más correlacionados?** Los pares más fuertes son siempre **bandas vecinas del
# mismo electrodo**: Delta–Theta AF7 (r = 0.89), Theta–Alpha AF7 (0.84), Beta–Gamma AF7 (0.80), Beta–Gamma AF8 (0.79),
# Theta–Alpha AF8 (0.79), Delta–Theta TP9 (0.78), Delta–Theta TP10 (0.77) y Beta–Gamma TP10 (0.77). Las ondas lentas
# (Delta, Theta y Alpha) se mueven juntas y las rápidas (Beta y Gamma) también. Con 5 componentes el PCA conserva
# bien estas relaciones (r según PCA entre 0.65 y 0.84) y en el biplot sus flechas apuntan casi al mismo lado.
# Esta redundancia es justamente lo que permite reducir 20 variables a 5 componentes.
#
# **¿Cuáles son los más diferentes?** No hay relaciones inversas fuertes. El par más opuesto es **Delta AF8 – Gamma AF8
# (r = −0.11)**: ondas lentas contra ondas rápidas en el mismo electrodo, que es el mismo contraste que resume PC3. Los
# siguientes pares tienen correlaciones prácticamente nulas (−0.03 a −0.05), como Alpha TP10 – Gamma AF7,
# Theta AF8 – Gamma AF7 o Alpha AF7 – Gamma TP10: son variables de **electrodos distintos y bandas distintas**, que
# aportan información independiente. En el biplot sus flechas forman ángulos cercanos a 90°.
#
# **Por tipo de tarea:** en el biplot y en la vista 3D los puntos de autoevaluación, foco y emociones están mezclados;
# los componentes no separan las tareas.

# %% [markdown]
# ## 7. Número óptimo de clusters
# Los dos modelos se entrenan sobre los **componentes principales** (`scores`), no sobre las 20 variables originales.
#
# ### 7.1 k-means: Elbow plot
# **¿Qué hace este paso?** Entrena k-means con k = 1 a 10 y guarda la **inercia (WCSS)**: la suma de las distancias al
# cuadrado de cada punto a su centroide. Mientras más clusters, menor WCSS; el **codo** es el k a partir del cual
# agregar otro cluster ya casi no reduce la WCSS. Para no elegirlo "a ojo", se toma el punto de la curva más alejado
# de la recta que une el primer y el último punto. También se calcula el Silhouette para cada k como apoyo.

# %%
WCSS = []
silueta = []
for k in range(1, 11):
    kmeans = KMeans(n_clusters=k, init="random", n_init=20, random_state=123)   # mismos parámetros que el EDA
    etiquetas = kmeans.fit_predict(scores)
    WCSS.append(kmeans.inertia_)
    if k >= 2:
        silueta.append(silhouette_score(scores, etiquetas))   # el Silhouette necesita al menos 2 grupos
    else:
        silueta.append(np.nan)

# el codo es el punto de la curva más alejado de la recta que une el primer y el último punto
x = (np.arange(1, 11) - 1) / 9                                   # k escalado de 0 a 1
y = (np.array(WCSS) - min(WCSS)) / (max(WCSS) - min(WCSS))       # WCSS escalada de 0 a 1
distancia_recta = np.abs(x + y - 1) / np.sqrt(2)                 # distancia a la recta x + y = 1
k_optimo = int(np.argmax(distancia_recta) + 1)

tabla_k = pd.DataFrame({"k": range(1, 11), "WCSS": WCSS, "Silhouette": silueta})
tabla_k["Reduccion WCSS (%)"] = (-tabla_k["WCSS"].pct_change() * 100)   # cuánto baja la WCSS al agregar un cluster
print(tabla_k.round(3).to_string(index=False))
print()
print("k óptimo según el codo:", k_optimo)

# %%
plt.figure(figsize=(13, 4.5))
plt.subplot(1, 2, 1)
plt.plot(range(1, 11), WCSS, marker="o")
plt.axvline(k_optimo, linestyle="--", color="red", label="codo: k = " + str(k_optimo))
plt.xlabel("Número de clusters (k)")
plt.ylabel("WCSS (inercia)")
plt.title("Elbow plot (k-means)")
plt.legend()
plt.subplot(1, 2, 2)
plt.plot(range(2, 11), silueta[1:], marker="o", color="seagreen")
plt.xlabel("Número de clusters (k)")
plt.ylabel("Silhouette")
plt.title("Silhouette por número de clusters")
plt.tight_layout()
plt.show()

# %% [markdown]
# **Justificación de k = 3 (corrida con los datos reales):**
# - La WCSS baja **25.1%** al pasar de 1 a 2 clusters, **11.8%** de 2 a 3 y a partir de ahí menos de 10% por cada
#   cluster extra (9.7%, 8.6%, 7.8%...). La curva se dobla en **k = 3**, que es también el punto más alejado de la recta.
# - El Silhouette es bajo para todos los k (entre 0.16 y 0.23): los datos no tienen grupos muy separados.
#   k = 2 tiene el Silhouette más alto (0.227) pero solo separaría "potencia alta" de "potencia baja" (es lo que encuentra
#   el jerárquico); k = 3 (0.187) mantiene un Silhouette parecido y además distingue **dónde** está la potencia
#   (temporales vs. frontales), lo que da grupos más útiles para interpretar. Con k ≥ 4 el Silhouette sigue bajando.

# %% [markdown]
# ### 7.2 Clustering jerárquico: matriz de similitud y número de grupos (t)
# El clustering jerárquico **aglomerativo** empieza con cada dato como su propio grupo y en cada paso une los dos grupos
# más parecidos, hasta que todo queda en un solo grupo. Para eso necesita una **matriz de distancias** entre todos los datos.
#
# **¿Qué hace este paso?**
# 1. Calcula la matriz de distancias con **euclidiana** (distancia en línea recta) y **Manhattan** (`cityblock`, suma de las
#    diferencias absolutas en cada componente) sobre `scores`.
# 2. Convierte la distancia en **similitud**: `1 - distancia / distancia máxima` (1 = idénticos, 0 = los más lejanos).
# 3. Ordena filas y columnas según el dendrograma (`leaves_list`) para que los datos parecidos queden juntos. Los
#    **bloques claros sobre la diagonal** son los grupos; contar los bloques ayuda a elegir t.

# %%
metricas = {"Euclidiana": "euclidean", "Manhattan": "cityblock"}
matriz_dist = {}
for nombre in metricas:
    matriz_dist[nombre] = squareform(pdist(scores, metric=metricas[nombre]))   # matriz cuadrada n x n
    print(nombre, "-> matriz de distancias", matriz_dist[nombre].shape)

plt.figure(figsize=(14, 6))
for i, nombre in enumerate(metricas):
    D = matriz_dist[nombre]
    orden = leaves_list(linkage(squareform(D), method="average"))   # orden de las hojas del dendrograma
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
# **¿Qué hace este paso?** Prueba de 2 a 8 grupos (t) con cada distancia y con dos tipos de **enlace** (cómo se mide la
# distancia entre dos grupos):
# - `average`: promedio de las distancias entre todos los pares de puntos de los dos grupos.
# - `complete`: la distancia entre los dos puntos más lejanos.
# - `ward` (solo euclidiana, como referencia): une los grupos que menos aumentan la varianza interna; es el que usó el EDA.
#
# Para cada caso mide el **Silhouette** (con la misma distancia) y el **tamaño del grupo más chico**: si es muy pequeño,
# el "grupo" son solo unos cuantos datos atípicos.

# %%
modelos = [["Euclidiana", "average"], ["Manhattan", "average"],
           ["Euclidiana", "complete"], ["Manhattan", "complete"],
           ["Euclidiana", "ward"]]
enlaces = {}
resultados = []
for nombre, metodo in modelos:
    D = matriz_dist[nombre]
    enlace = linkage(squareform(D), method=metodo)        # el clustering se calcula desde la matriz de distancias
    enlaces[nombre + " · " + metodo] = enlace
    for t in range(2, 9):
        grupos = fcluster(enlace, t, criterion="maxclust")  # corta el árbol para obtener t grupos
        resultados.append([nombre + " · " + metodo, nombre, t,
                           silhouette_score(D, grupos, metric="precomputed"),
                           np.bincount(grupos)[1:].min()])
resultados = pd.DataFrame(resultados, columns=["Modelo", "Distancia", "t", "Silhouette", "Grupo mas chico"])

print("Silhouette:")
print(resultados.pivot(index="t", columns="Modelo", values="Silhouette").round(3))
print()
print("Tamaño del grupo más chico:")
print(resultados.pivot(index="t", columns="Modelo", values="Grupo mas chico"))

# %%
plt.figure(figsize=(8, 4.5))
for modelo in enlaces:
    r = resultados[resultados["Modelo"] == modelo]
    plt.plot(r["t"], r["Silhouette"], marker="o", label=modelo)
plt.xlabel("t (número de grupos)")
plt.ylabel("Silhouette")
plt.title("Silhouette por número de grupos (jerárquico)")
plt.legend(fontsize=8)
plt.show()

# %% [markdown]
# ### ¿Los resultados son consistentes entre euclidiana y Manhattan?
# **¿Qué hace este paso?** Compara los grupos que da cada distancia (con el mismo enlace y el mismo t) usando el
# **Adjusted Rand Index (ARI)**: 1 = los grupos son idénticos, 0 = coinciden como si fuera al azar.

# %%
consistencia = []
for metodo in ["average", "complete"]:
    for t in range(2, 9):
        g_euc = fcluster(enlaces["Euclidiana · " + metodo], t, criterion="maxclust")
        g_man = fcluster(enlaces["Manhattan · " + metodo], t, criterion="maxclust")
        consistencia.append([metodo, t, adjusted_rand_score(g_euc, g_man)])
consistencia = pd.DataFrame(consistencia, columns=["Enlace", "t", "ARI euclidiana vs Manhattan"])
print(consistencia.pivot(index="t", columns="Enlace", values="ARI euclidiana vs Manhattan").round(3))

# %% [markdown]
# **¿Qué hace este paso?** Selecciona la distancia, el enlace y t: el **mayor Silhouette** entre las combinaciones cuyo
# grupo más chico tiene **al menos el 5% de los datos**. Si ninguna cumple, se usa el mayor Silhouette sin filtro.

# %%
minimo = int(0.05 * len(scores))
validos = resultados[resultados["Grupo mas chico"] >= minimo]
if len(validos) == 0:
    validos = resultados
mejor = validos.sort_values("Silhouette", ascending=False).iloc[0]
modelo_h = mejor["Modelo"]
distancia_h = mejor["Distancia"]
t_optimo = int(mejor["t"])
print("Grupos de al menos", minimo, "datos (5%). Mejor resultado de cada modelo:")
print(validos.sort_values("Silhouette", ascending=False).groupby("Modelo").head(1).round(3).to_string(index=False))
print()
print("Selección ->", modelo_h, "| t óptimo =", t_optimo, "| Silhouette =", round(mejor["Silhouette"], 3))

# %% [markdown]
# **Resultados (corrida con los datos reales):**
#
# **Matriz de similitud.** Con distancia euclidiana se ven **dos bloques grandes** sobre la diagonal (uno arriba a la
# izquierda y otro abajo a la derecha), con sub-bloques más pequeños dentro. Con Manhattan los bloques son más pequeños
# y fragmentados, sin una división principal tan clara.
#
# **¿Los resultados son consistentes entre euclidiana y Manhattan? No.**
# - Con t = 2 los grupos prácticamente no coinciden: ARI = −0.01 con enlace promedio y 0.08 con enlace completo.
# - Al aumentar t el acuerdo sube, pero solo a un nivel moderado (ARI entre 0.28 y 0.50 para t de 4 a 8).
# - Con enlace promedio ambas distancias aíslan unos cuantos datos atípicos: el Silhouette sale alto (0.33 Manhattan,
#   0.23 euclidiana con t = 2) porque el "grupo" chico tiene solo 2 a 4 datos, no porque haya dos grupos reales.
#
# **Distancia seleccionada: euclidiana con enlace completo.** Entre las particiones donde todos los grupos tienen al
# menos 5% de los datos (20 o más), es la de mayor Silhouette (**0.197 con t = 2**, grupos de 221 y 197). Ward-euclidiana
# da un resultado casi igual (0.189), lo que refuerza la elección. La mejor opción con Manhattan solo llega a 0.119 (t = 6).
# Además, la euclidiana es la misma distancia que usa k-means, así que los dos modelos son comparables.
#
# **Justificación de t = 2:**
# - Es el mayor Silhouette entre las particiones válidas y coincide con los **dos bloques grandes** de la matriz de similitud.
# - En el dendrograma la última unión (altura 13.75) junta dos ramas grandes y balanceadas (221 y 197 datos).
# - El salto más grande de altura (de 12.59 a 10.69) sugeriría t = 4, pero con t = 4 aparece un grupo de solo 12 datos y
#   el Silhouette baja a 0.129, así que no se eligió.

# %% [markdown]
# ## 8. Clustering con k-means (modelado)
# k-means coloca k centroides, asigna cada dato al centroide más cercano, mueve cada centroide al promedio de sus datos
# y repite hasta que ya no cambia. `n_init=20` lo repite con 20 inicios distintos y se queda con el mejor.
#
# **¿Qué hace este paso?** Entrena k-means sobre los componentes principales con el k óptimo y guarda el cluster de
# cada fila en `cluster_km` (se suma 1 para que los grupos empiecen en 1).

# %%
kmeans = KMeans(n_clusters=k_optimo, init="random", n_init=20, random_state=123)
datos_pre["cluster_km"] = kmeans.fit_predict(scores) + 1
centroides = kmeans.cluster_centers_

sil_km = silhouette_score(scores, datos_pre["cluster_km"])
print("k-means con k =", k_optimo, "sobre", n_pc, "componentes principales")
print("Coeficiente Silhouette promedio:", round(sil_km, 3))
print(datos_pre["cluster_km"].value_counts().sort_index())

# %% [markdown]
# **¿Qué hace este paso?** Grafica los clusters en 2D (PC1 vs. PC2) y en 3D (PC1, PC2 y PC3). Las X negras son los centroides.

# %%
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
# ### 8.1 Coeficiente Silhouette
# Para cada dato, el Silhouette compara la distancia promedio a los datos de su propio cluster (a) con la distancia
# promedio al cluster vecino más cercano (b): `s = (b - a) / max(a, b)`. Va de -1 a 1: cerca de 1 está bien dentro de
# su cluster, cerca de 0 está en la frontera entre dos clusters y negativo probablemente está en el cluster equivocado.
#
# **¿Qué hace este paso?** Calcula el Silhouette de cada dato, dibuja la gráfica de Silhouette (una "silueta" por cluster,
# ordenada de mayor a menor) y resume el promedio y el porcentaje de datos mal asignados de cada cluster.

# %%
sil_dato = silhouette_samples(scores, datos_pre["cluster_km"])
plt.figure(figsize=(8, 5))
y_inicio = 10
for c in range(1, k_optimo + 1):
    valores = np.sort(sil_dato[datos_pre["cluster_km"] == c])
    plt.fill_betweenx(np.arange(y_inicio, y_inicio + len(valores)), 0, valores, color=colores[c - 1], alpha=0.8)
    plt.text(-0.08, y_inicio + len(valores) / 2, str(c))
    y_inicio = y_inicio + len(valores) + 10     # espacio entre clusters
plt.axvline(sil_km, color="red", linestyle="--", label="Promedio = " + str(round(sil_km, 3)))
plt.xlabel("Coeficiente Silhouette")
plt.ylabel("Cluster")
plt.yticks([])
plt.title("Gráfica de Silhouette (k-means)")
plt.legend()
plt.show()

resumen_sil = pd.DataFrame({"n": datos_pre["cluster_km"].value_counts().sort_index(),
                            "Silhouette promedio": pd.Series(sil_dato).groupby(datos_pre["cluster_km"]).mean(),
                            "% con Silhouette negativo": pd.Series(sil_dato < 0).groupby(datos_pre["cluster_km"]).mean() * 100})
print(resumen_sil.round(3))

# %% [markdown]
# **Cómo se lee:** como regla general, un Silhouette promedio mayor a 0.5 indica grupos bien separados, entre 0.25 y 0.5
# una estructura razonable y menor a 0.25 una estructura débil (los grupos se traslapan). Un cluster con muchos datos
# negativos es un grupo mal definido.
#
# **Análisis del Silhouette (corrida con los datos reales):** el promedio es **0.187**, una estructura **débil**: los
# grupos existen pero se tocan en las fronteras, como se ve en la gráfica PC1 vs. PC2.
# - Cluster 2 (n = 162): Silhouette 0.239 y 0% de datos negativos, es el grupo **mejor definido**.
# - Cluster 3 (n = 137): 0.192 y 0.7% negativos, bien definido.
# - Cluster 1 (n = 119): 0.110 y 10.9% negativos, el **más débil**; parte de sus datos están en la frontera con los otros dos.

# %% [markdown]
# ### 8.2 Interpretación de los k grupos
# **¿Qué hace este paso?** La función `describir_grupos` se usa para k-means y para el jerárquico. Para cada grupo muestra:
# - Un mapa de calor con el promedio de las 20 variables de EEG (en z-score por participante: 0 = el promedio de esa
#   persona, positivo = más potencia de lo normal para ella, negativo = menos).
# - El promedio por banda y por electrodo, para ponerle nombre al grupo.
# - El autorreporte promedio (foco, valencia y arousal), el tamaño y cuántos participantes aparecen.
# - El porcentaje de cada tipo de tarea y de cada grupo de sueño.
# - Las 3 variables más altas y las 3 más bajas de cada grupo.

# %%
def describir_grupos(columna):
    # promedio del EEG por grupo (z-score por participante)
    perfil_eeg = datos_pre.groupby(columna)[variables_bandas].mean()
    plt.figure(figsize=(14, 0.6 * len(perfil_eeg) + 2))
    sns.heatmap(perfil_eeg, annot=True, fmt=".2f", cmap="coolwarm", center=0, annot_kws={"size": 7})
    plt.title("Promedio del EEG por grupo (z-score por participante)")
    plt.show()

    # promedio por banda (los 4 electrodos) y por electrodo (las 5 bandas)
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

    # descripción automática: las 3 variables más altas y más bajas de cada grupo
    for g in perfil_eeg.index:
        fila = perfil_eeg.loc[g].sort_values()
        print("Grupo", g, "(n =", resumen.loc[g, "n"], ")")
        print("   más alto :", [v + " " + str(round(fila[v], 2)) for v in fila.index[-3:][::-1]])
        print("   más bajo :", [v + " " + str(round(fila[v], 2)) for v in fila.index[:3]])
        print("   foco =", round(resumen.loc[g, "Selfreport_focus"], 2), " valencia =", round(resumen.loc[g, "Selfreport_valence"], 2))

describir_grupos("cluster_km")

# %% [markdown]
# **Interpretación de los 3 grupos k-means (corrida con los datos reales):**
#
# | Cluster | n | Patrón de EEG (z-score por participante) | Autorreporte | Sueño < 6 h | Nombre |
# |---|---|---|---|---|---|
# | **1** | 119 | Ondas rápidas **Beta/Gamma altas en temporales** (TP10 y TP9 ≈ +0.45) y ondas lentas **bajas en AF7** (≈ −0.25) | Foco 3.78 · valencia 3.72 | 32.8% | Activación temporal rápida |
# | **2** | 162 | **Todo por debajo** del promedio personal (bandas −0.17 a −0.26), sobre todo Alpha y Theta temporales (≈ −0.32) | Foco **3.58** · valencia **3.54** (los más bajos) | 27.2% | Baja activación |
# | **3** | 137 | **Frontales altos**: AF7 (+0.51) y AF8 (+0.43), sobre todo Theta, Delta y Beta AF7 (+0.53 a +0.59) | Foco **3.88** · valencia **3.91** (los más altos) | 35.8% | Activación frontal |
#
# - Los tres clusters incluyen a los **19 participantes** y a los tres tipos de tarea en proporciones casi iguales
#   (autoevaluación 44-47%, foco 30-34% y emociones 21-24%). Por eso los grupos son **estados de actividad cerebral dentro
#   de cada persona**, no tipos de personas ni tipos de tarea.
# - El momento de **mayor activación frontal** (cluster 3) coincide con el **mayor foco y agrado** autorreportados, y el de
#   **baja activación** (cluster 2) con el menor foco y agrado. Las diferencias son pequeñas (0.3 puntos en una escala de 1 a 5).
# - **Sueño:** el porcentaje de casos de menos de 6 h va de 27.2% a 35.8%, alrededor del 31.6% de toda la base. Ningún
#   cluster concentra a quienes durmieron poco; incluso el de más foco tiene ligeramente más casos de menos de 6 h,
#   lo contrario de lo que esperaba H1.

# %% [markdown]
# ## 9. Clustering jerárquico (modelado)
# **¿Qué hace este paso?** Usa la matriz de distancias de la métrica seleccionada, el enlace elegido y el t óptimo.
# `fcluster` corta el árbol en t grupos y se calcula el Silhouette con la misma matriz de distancias (`precomputed`).

# %%
enlace_h = enlaces[modelo_h]
datos_pre["cluster_h"] = fcluster(enlace_h, t_optimo, criterion="maxclust")
D_h = matriz_dist[distancia_h]
sil_h = silhouette_score(D_h, datos_pre["cluster_h"], metric="precomputed")
print("Jerárquico:", modelo_h, "| t =", t_optimo, "| Silhouette promedio =", round(sil_h, 3))
print(datos_pre["cluster_h"].value_counts().sort_index())

# %% [markdown]
# ### 9.1 Dendrogramas
# El **dendrograma** muestra el orden en que se unen los grupos: la altura de cada unión es la distancia entre los dos
# grupos que se juntan. Un salto grande en la altura significa que se están uniendo grupos muy distintos, así que
# conviene cortar justo antes.
#
# **¿Qué hace este paso?** Imprime la altura de las últimas 8 uniones y el salto entre ellas, y dibuja el dendrograma
# completo con la línea de corte en t grupos, más una versión resumida con las últimas 20 uniones (entre paréntesis,
# cuántos datos tiene cada rama).

# %%
alturas = enlace_h[:, 2][::-1][:8]          # altura de las últimas 8 uniones, de la más alta a la más baja
print("Altura de las últimas 8 uniones:", alturas.round(2))
print("Saltos entre uniones:", (-np.diff(alturas)).round(2))

# línea de corte entre la unión t y la t-1 (deja exactamente t grupos)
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
plt.title("Dendrograma resumido (últimas 20 uniones, entre paréntesis cuántos datos hay en cada rama)")
plt.tight_layout()
plt.show()

# %% [markdown]
# **¿Qué hace este paso?** Dibuja los dendrogramas de las dos distancias con el mismo enlace para compararlas.
# Si el modelo elegido es Ward, se comparan con enlace promedio porque Ward no se puede usar con Manhattan.

# %%
metodo_h = modelo_h.split(" · ")[1]
if metodo_h == "ward":
    metodo_h = "average"
plt.figure(figsize=(15, 4.5))
for i, nombre in enumerate(metricas):
    plt.subplot(1, 2, i + 1)
    dendrogram(enlaces[nombre + " · " + metodo_h], no_labels=True, color_threshold=0, above_threshold_color="dimgray")
    plt.ylabel("Distancia")
    plt.title("Dendrograma · " + nombre + " · " + metodo_h)
plt.tight_layout()
plt.show()

# %% [markdown]
# **¿Qué hace este paso?** Muestra los t grupos en el plano PC1 vs. PC2 y el Silhouette de cada grupo.

# %%
colores_h = sns.color_palette("Set1", t_optimo)
plt.figure(figsize=(8, 6))
for c in range(1, t_optimo + 1):
    m = (datos_pre["cluster_h"] == c).values
    plt.scatter(scores[m, 0], scores[m, 1], s=30, alpha=0.7, color=colores_h[c - 1], label="Grupo " + str(c) + " (n=" + str(m.sum()) + ")")
plt.xlabel("PC1")
plt.ylabel("PC2")
plt.title("Clustering jerárquico en PC1 vs PC2")
plt.legend()
plt.show()

sil_dato_h = silhouette_samples(D_h, datos_pre["cluster_h"], metric="precomputed")
print(pd.DataFrame({"n": datos_pre["cluster_h"].value_counts().sort_index(),
                    "Silhouette promedio": pd.Series(sil_dato_h).groupby(datos_pre["cluster_h"]).mean(),
                    "% con Silhouette negativo": pd.Series(sil_dato_h < 0).groupby(datos_pre["cluster_h"]).mean() * 100}).round(3))

# %% [markdown]
# ### 9.2 Interpretación de los t grupos
# **¿Qué hace este paso?** Usa la misma función `describir_grupos` para describir los grupos del jerárquico.

# %%
describir_grupos("cluster_h")

# %% [markdown]
# **¿Qué hace este paso?** Compara k-means con el jerárquico: el ARI mide qué tanto coinciden y la tabla cruzada muestra
# cuántos datos de cada cluster de k-means caen en cada grupo jerárquico.

# %%
print("Acuerdo k-means vs jerárquico (ARI):", round(adjusted_rand_score(datos_pre["cluster_km"], datos_pre["cluster_h"]), 3))
pd.crosstab(datos_pre["cluster_km"], datos_pre["cluster_h"], rownames=["k-means"], colnames=["jerárquico"])

# %% [markdown]
# **Interpretación de los 2 grupos jerárquicos (corrida con los datos reales, euclidiana · enlace completo):**
#
# | Grupo | n | Silhouette | Patrón de EEG (z-score por participante) | Autorreporte | Sueño < 6 h | Nombre |
# |---|---|---|---|---|---|---|
# | **1** | 221 | 0.219 (9.0% negativos) | **Todo por debajo** del promedio personal (bandas −0.10 a −0.19), sobre todo Alpha (−0.22 a −0.25) | Foco 3.70 · valencia 3.64 | 28.1% | Baja activación |
# | **2** | 197 | 0.172 (14.2% negativos) | **Todo por encima** del promedio personal (bandas +0.18 a +0.33), sobre todo TP9 (Beta, Gamma y Delta ≈ +0.37) | Foco 3.78 · valencia 3.79 | 35.5% | Alta activación |
#
# - El Silhouette promedio es **0.197**: estructura débil, igual que en k-means.
# - El jerárquico divide los datos por el **nivel general de potencia EEG** (momentos de mucha o poca actividad para cada
#   persona). Los dos grupos incluyen a los 19 participantes y los tres tipos de tarea en proporciones parecidas.
# - **Comparación con k-means (ARI = 0.32, acuerdo moderado):** el cluster 2 de k-means (baja activación) cae casi completo
#   en el grupo 1 (153 de 162) y el cluster 3 (activación frontal) cae sobre todo en el grupo 2 (105 de 137). El cluster 1
#   (temporal rápido) se reparte, aunque la mayoría va al grupo 2 (83 de 119). Es decir, k-means separa en dos el estado de
#   "alta activación" (temporal vs. frontal) y el jerárquico lo deja junto: ven la misma estructura a distinto nivel de detalle.
# - **Sueño:** el grupo de alta activación tiene 35.5% de casos de menos de 6 h y el de baja 28.1%. La diferencia es pequeña
#   y va en la misma dirección que en k-means, no en la que plantea H1.

# %% [markdown]
# ## 10. Resultados y análisis
# **¿Qué hace este paso?** Junta en un solo lugar los números clave de todo el notebook, para usarlos en las
# conclusiones y en la presentación.

# %%
print("=== PREPARACIÓN ===")
print("Registros originales:", len(datos), "-> registros limpios:", len(limpio))
print("Participantes en el modelado:", datos_pre["Subject_ID"].nunique(), "| participante(s) eliminados por canal plano:", planos)
print("Filas para modelar (participante x tarea):", len(datos_pre))
print()
print("=== PCA ===")
print("Componentes elegidos:", n_pc, "| varianza explicada:", round(pca.explained_variance_ratio_.sum() * 100, 1), "% | Kaiser:", kaiser)
mas_corr = pares.sort_values("r", ascending=False).iloc[0]
mas_dif = pares.sort_values("r").iloc[0]
print("Par más correlacionado:", mas_corr["Variable 1"], "-", mas_corr["Variable 2"], "r =", round(mas_corr["r"], 3))
print("Par más diferente:", mas_dif["Variable 1"], "-", mas_dif["Variable 2"], "r =", round(mas_dif["r"], 3))
print()
print("=== K-MEANS ===")
print("k óptimo (codo):", k_optimo, "| Silhouette promedio:", round(sil_km, 3))
print()
print("=== JERÁRQUICO ===")
print("Modelo:", modelo_h, "| t óptimo:", t_optimo, "| Silhouette promedio:", round(sil_h, 3))
print("ARI promedio euclidiana vs Manhattan:", round(consistencia["ARI euclidiana vs Manhattan"].mean(), 3))
print("ARI k-means vs jerárquico:", round(adjusted_rand_score(datos_pre["cluster_km"], datos_pre["cluster_h"]), 3))
print()
print("=== SUEÑO ===")
print("% de casos de menos de 6 h en toda la base:", round((datos_pre["Grupo"] == "menos de 6 h").mean() * 100, 1))
print("% de casos de menos de 6 h por cluster k-means:")
print((pd.crosstab(datos_pre["cluster_km"], datos_pre["Grupo"], normalize="index")["menos de 6 h"] * 100).round(1).to_string())

# %% [markdown]
# ### Conclusiones (corrida con los datos reales)
# 1. **Calidad de los datos:** de 24,723 registros se eliminó 1 fila duplicada, se imputaron 427 nulos de Empatica
#    (interpolación por participante) y la edad faltante de T003-36 (mediana = 24 años), y se eliminaron 90 filas sin EEG
#    o con la diadema mal puesta y 6 sin emociones. También se eliminó a **T003-25**, cuyo electrodo AF7 vale 0 en todo el
#    registro (1,262 filas); es el grupo atípico que en el EDA aparecía separado del resto en el PCA. Quedan **23,364
#    registros de 19 participantes, sin nulos ni duplicados**, que se resumen en 418 filas (participante x tarea).
# 2. **PCA:** **5 componentes explican 73.3%** de la varianza de las 20 variables de EEG. PC1 resume los electrodos
#    temporales, PC2 el frontal izquierdo AF7, PC3 las ondas rápidas Gamma, PC4 el frontal derecho AF8 y PC5 un contraste
#    mixto. Los pares más correlacionados son bandas vecinas del mismo electrodo (Delta–Theta AF7, r = 0.89) y los más
#    diferentes son ondas lentas contra rápidas o electrodos distintos (Delta AF8 – Gamma AF8, r = −0.11).
# 3. **k-means:** el codo indica **k = 3** (Silhouette 0.187): baja activación (foco 3.58), activación temporal rápida
#    (foco 3.78) y activación frontal (foco 3.88). Son **estados dentro de cada persona**, porque cada cluster incluye a los 19
#    participantes y a los tres tipos de tarea.
# 4. **Jerárquico:** euclidiana y Manhattan **no dan resultados consistentes** (ARI de −0.01 a 0.50). Se eligió la
#    **euclidiana con enlace completo y t = 2** (Silhouette 0.197): baja activación (221) contra alta activación (197).
#    Coincide de forma moderada con k-means (ARI = 0.32): el jerárquico junta en un solo grupo los dos estados de alta
#    activación que k-means separa.
# 5. **Estructura de los datos:** todos los Silhouette están por debajo de 0.25, así que los grupos son **débiles**: la
#    actividad cerebral cambia de forma continua más que en grupos bien separados.
# 6. **Hipótesis:** la proporción de participantes de menos de 6 h es parecida en todos los grupos (27% a 36%, frente a
#    31.6% en toda la base) y el grupo con más foco no es el de los que durmieron más. El clustering **no apoya H1**, lo que
#    coincide con la prueba de Mann-Whitney de la fase anterior. Lo que sí aparece es una relación pequeña entre la
#    **activación frontal y un mayor foco y agrado**, que vale la pena probar con más participantes.

# %% [markdown]
# ## 11. Análisis y reflexión
#
# **1. ¿Por qué aplicar PCA antes de hacer clustering?**
# Las 20 variables de EEG están muy correlacionadas (bandas vecinas de un mismo electrodo). Si se usaran todas, la misma
# información contaría varias veces en las distancias y el clustering daría más peso a los electrodos con más bandas
# parecidas. El PCA junta esa información repetida en pocos componentes que no están correlacionados entre sí, reduce el
# ruido de los componentes pequeños y permite graficar los grupos en 2D o 3D.
#
# **2. ¿Qué diferencias hay entre k-means y el clustering jerárquico, y qué aportó cada uno?**
# k-means necesita definir k antes de entrenar, es rápido y forma grupos de forma redonda alrededor de un centroide.
# El jerárquico no necesita k al inicio: construye un árbol completo de uniones (dendrograma) y después se decide dónde
# cortarlo, lo que permite ver la estructura a distintos niveles. A cambio, depende de la distancia y del tipo de enlace,
# y es más lento con muchos datos. Comparar ambos (ARI y tabla cruzada) muestra qué grupos son estables sin importar el método.
#
# **3. ¿Por qué importa la métrica de distancia y cómo se eligieron k y t?**
# La euclidiana es sensible a diferencias grandes en un solo componente; la Manhattan suma las diferencias de todos los
# componentes y es menos sensible a valores extremos. Si con las dos se forman grupos distintos (ARI bajo), la estructura
# no es muy fuerte. k se eligió con el codo de la WCSS y t con el Silhouette, el salto del dendrograma y los bloques de la
# matriz de similitud, evitando particiones donde un grupo son solo datos atípicos.
#
# **4. ¿Los grupos encontrados ayudan a responder la hipótesis y cuáles son las limitaciones?**
# Los algoritmos no saben cuánto durmió cada persona; si el sueño cambiara la actividad cerebral, algún grupo tendría
# muchos más casos de menos de 6 h. Revisar la proporción de sueño y el foco por grupo es una forma independiente de probar
# la hipótesis. En nuestros resultados todos los grupos tienen entre 27% y 36% de casos de menos de 6 h (31.6% en toda la
# base), así que el clustering **no apoya H1**, igual que la prueba de Mann-Whitney. Lo que sí encontramos es que los momentos
# de mayor activación frontal coinciden con un foco y un agrado un poco mayores.
# Las limitaciones son la muestra pequeña (19 personas en el modelado), que el clustering siempre forma grupos aunque no
# existan (por eso revisamos el Silhouette, que fue bajo: menos de 0.25), que el EEG de una diadema de consumo tiene ruido y
# que el autorreporte es subjetivo. Como siguiente paso conviene agregar más participantes y probar estadísticamente la
# relación entre activación frontal y foco.

# %% [markdown]
# ## 12. Referencias
#
# Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS Inc.
#
# Hubert, L., & Arabie, P. (1985). Comparing partitions. *Journal of Classification, 2*(1), 193–218. https://doi.org/10.1007/BF01908075
#
# Jolliffe, I. T., & Cadima, J. (2016). Principal component analysis: A review and recent developments. *Philosophical Transactions of the Royal Society A, 374*(2065), 20150202. https://doi.org/10.1098/rsta.2015.0202
#
# McKinney, W. (2010). Data structures for statistical computing in Python. En S. van der Walt & J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56–61). https://doi.org/10.25080/Majora-92bf1922-00a
#
# Morán-Mirabal, L. F., Güemes-Frese, L. E., Favarony-Avila, M., Torres-Rodríguez, S. N., & Ruiz-Ramirez, J. A. (2025). NPFC-Test: A multimodal dataset from an interactive digital assessment using wearables and self-reports. *Data, 10*(7), 103. https://doi.org/10.3390/data10070103
#
# Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
#
# Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7
#
# Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., … SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2
#
# Ward, J. H., Jr. (1963). Hierarchical grouping to optimize an objective function. *Journal of the American Statistical Association, 58*(301), 236–244. https://doi.org/10.1080/01621459.1963.10500845
