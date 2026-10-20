# Secciones completadas del notebook UF4.M3.1

---

<!-- celda 49 -->

**Justificación de los hiperparámetros:**

- **Búsqueda:** se probaron 960 combinaciones × 4 *folds* por participante (106.8 s). La mejor combinación fue `criterion = entropy`, `max_depth = None`, `max_features = log2`, `min_samples_leaf = 2`, `min_samples_split = 2`, con **F1 macro de validación = 0.599** (± 0.200).
- **Profundidad elegida:** se aplicó una regla de simplicidad: entre las combinaciones con F1 a menos de 0.05 del mejor, se tomó el árbol menos profundo → **`max_depth = 4`**, `criterion = entropy`, `min_samples_leaf = 1`, `min_samples_split = 2`, `max_features = None` (F1 macro CV = 0.554). El árbol final tiene **4 niveles y 7 hojas**.
- **Criterio:** las 10 mejores combinaciones usan **entropía** (ganancia de información); con estos datos funcionó mejor que Gini.
- **Mínimo de observaciones por hoja:** la búsqueda no favoreció hojas grandes (los mejores valores fueron 1 y 2). Hojas de 5 o 10 observaciones no mejoraron la validación.
- **Separación de las curvas:** el F1 de entrenamiento está entre **0.97 y 1.00** para todas las profundidades, mientras que el de validación va de **0.49 (profundidad 2) a 0.55 (profundidades 4–8)** y 0.60 sin límite. La brecha de **≈ 0.40–0.45** indica un **sobreajuste fuerte** que el *pre-pruning* no logra cerrar: el árbol aprende muy bien a los participantes de entrenamiento, pero esa regla no se generaliza a personas nuevas.
- **Observación importante:** el árbol sin poda también llegó a profundidad 4 y 7 hojas (sus hojas ya eran puras), por lo que el árbol con *pre-pruning* resultó **idéntico** al árbol sin poda y tiene las mismas métricas de prueba. La diferencia entre `max_depth = 4` y `None` en la búsqueda se debe a `max_features = log2` (aleatoriedad en las variables candidatas), no a la profundidad.

---

<!-- celda 74 -->

**Comparación de kernels:**

| Kernel | Mejores hiperparámetros | F1 macro CV | F1 macro prueba | AUC prueba | Vectores de soporte | Tiempo medio por ajuste |
|---|---|---|---|---|---|---|
| Lineal | C = 0.001 | **0.601** | 0.389 | 0.354 | **269 (94.1%)** | 42.3 ms |
| Polinomial | C = 0.1, grado 2, γ = 0.01, coef0 = 1 | 0.599 | **0.410** | **0.487** | 223 (78.0%) | **18.2 ms** |
| RBF | C = 1, γ = 0.001 | 0.588 | 0.398 | 0.452 | 230 (80.4%) | 31.0 ms |

- **Mejor F1 macro y AUC:** en validación cruzada los tres kernels quedan prácticamente empatados (0.588–0.601, diferencias mucho menores que la desviación entre *folds*). En el conjunto de prueba el **polinomial** fue el menos malo (F1 macro 0.410, AUC 0.487), pero **los tres predicen siempre "6 h o más"** (recall = 0 en la clase minoritaria) y quedan por debajo del modelo base (F1 macro 0.417) y del azar (AUC 0.5).
- **Velocidad:** el polinomial tuvo el menor tiempo medio por ajuste (18.2 ms) y el lineal el mayor (42.3 ms); en el modelo final el lineal y el RBF tardan ≈ 11 ms. Con solo 286 observaciones todas las diferencias son de milisegundos, así que el tiempo no es un criterio decisivo aquí.
- **Complejidad:** el lineal usa más vectores de soporte (**94.1%** del entrenamiento) y el polinomial menos (78.0%). Que casi todos los puntos sean vectores de soporte indica que **las clases están muy mezcladas**: no hay un margen claro que separe a los grupos de sueño.
- **Hiperparámetros extremos:** el lineal eligió **C = 0.001**, el valor más bajo de la rejilla, y el RBF un **γ muy bajo (0.001)**. Ambos son los modelos más "suaves" posibles: la validación premia al modelo que menos se ajusta a los datos, otra señal de que las variables casi no contienen información sobre el sueño.
- **¿Aportan las fronteras no lineales?** No. El polinomial y el RBF no superan al lineal de forma consistente, y en la visualización 2D las tres fronteras dejan a ambas clases mezcladas. Con estos datos, la complejidad adicional no ayuda.

---

<!-- celda 84 -->

### 5.5 Evaluación de los resultados respecto a los objetivos del negocio

| Pregunta de la fase de Evaluación (CRISP-DM) | Respuesta |
|---|---|
| ¿Se cumplió el criterio de éxito (superar al modelo base y al azar con participantes no vistos)? | **No de forma clara.** En el conjunto de prueba (7 participantes) solo el árbol supera al modelo base en F1 macro (0.560 vs 0.417), pero su AUC (0.561) está apenas arriba del azar; los tres SVM quedan por debajo del modelo base y del azar (AUC 0.35–0.49). En la validación cruzada con los 20 participantes todos los modelos superan en promedio al base (F1 macro 0.410) y al azar, pero la variación entre *folds* es tan grande que el resultado no es confiable. |
| ¿Qué modelo fue el mejor y con qué métricas? | El **árbol con pre-pruning** (entropy, max_depth = 4): en validación cruzada por participante obtuvo **F1 macro = 0.633 ± 0.221**, accuracy = 0.741, recall = 0.464 y **AUC = 0.698 ± 0.260**. El SVM polinomial tuvo el AUC más alto (0.759 ± 0.240). Por participante (voto mayoritario) el árbol clasificó bien a **15 de 20**, pero solo detectó a **3 de los 6** que durmieron menos de 6 h. |
| ¿Los resultados son estables entre *folds*? | **No.** El F1 macro del árbol va de ≈ 0.33 a ≈ 0.93 según el *fold* (desviación 0.22) y el AUC varía ± 0.26. Los SVM son algo más estables (desviación del F1 de 0.12–0.14), pero con un desempeño promedio menor. Con ≈ 4 personas por *fold*, el resultado depende mucho de quiénes quedan fuera. |
| ¿Qué variables usaron los modelos? ¿Aparecen las ondas theta (hipótesis)? | El árbol usa 6 de 30 variables: **Age (0.46)**, Beta_AF7 (0.22), Gender (0.19), Beta_AF8, Perceived_Tiredness y Beta_TP10. **Theta no aparece en el árbol.** En el SVM lineal pesan más Perceived_Tiredness, Beta_AF8 y Age; Theta_AF8 aparece entre las 12 primeras, pero con un coeficiente pequeño (≈ 0.09). Que dominen variables del **perfil** (edad, género) indica que el modelo aprende a **reconocer personas**, no un efecto del sueño en el EEG; lo confirma la prueba de fuga (F1 macro 0.854 separando filas al azar vs 0.633 por participante). |

**Revisión del proceso**
- **Lo que se hizo bien:** división por participante (evita la fuga de información), imputación y escalado dentro del Pipeline, métrica adecuada al desbalance y comparación contra un modelo base.
- **Limitaciones:** solo 20 participantes (6 con menos de 6 h); la etiqueta es **autorreportada** y es la misma para las 22 tareas de cada persona; un participante (T003-15) con señal irregular en AF7.
- **Posibles mejoras:** más participantes, variables relativas de EEG (theta / suma de bandas), normalizar el EEG respecto a la meditación inicial de cada persona (línea base) y probar *post-pruning* (`ccp_alpha`).

**Siguientes pasos:** el modelo **no debe desplegarse como herramienta para tomar decisiones** sobre estudiantes: no supera con claridad al azar con personas nuevas y falla con la mitad de quienes durmieron poco. Se recomienda presentarlo solo como **demostración técnica** (sección 6) y, antes de cualquier uso real, **recolectar más datos** (la base completa del NPFC-Test y más participantes con < 6 h), agregar variables de EEG relativas a la línea base de cada persona y repetir la evaluación con validación *leave-one-participant-out*.

---

<!-- celda 92 -->

# 7. Conclusiones respecto a la hipótesis
**H1:** Las personas que durmieron menos de 6 horas se evalúan con menos foco y muestran más ondas theta.

| Etapa | Evidencia |
|---|---|
| EDA y prueba de hipótesis | Sin diferencias significativas en foco (p = 0.676) ni en theta absoluta (p = 0.671) o relativa (p = 0.484); el modelo mixto tampoco encontró efecto (p = 0.852). |
| Aprendizaje no supervisado | Los grupos de K-means y del clustering jerárquico no se relacionan con el sueño; separan sobre todo a las **personas** (nivel de su señal). |
| Aprendizaje supervisado | El mejor modelo fue el **árbol con pre-pruning**: F1 macro = **0.633 ± 0.221** y AUC = **0.698 ± 0.260** en validación por participante, frente a 0.410 y 0.500 del modelo base. En el conjunto de prueba sus métricas bajan a F1 macro 0.560 y AUC 0.561 (casi azar), y los SVM no superan al modelo base. Por participante clasificó bien a 15 de 20, pero solo a 3 de los 6 que durmieron < 6 h. Theta no aparece entre las variables del árbol; dominan edad, género y bandas Beta. |

**Conclusión:** los modelos **no superan de forma clara y estable** al modelo base ni al azar cuando se evalúan con participantes no vistos: la mejora promedio en validación cruzada desaparece en el conjunto de prueba y varía mucho entre *folds*. Además, las variables que más usan son del perfil (edad, género), no las ondas theta, y el desempeño sube artificialmente a F1 = 0.854 cuando se permite que el modelo vea a la misma persona en entrenamiento y prueba. Por lo tanto, **no hay evidencia suficiente para rechazar H0**: con estos 20 participantes, la actividad cerebral, los biomarcadores y el perfil no permiten distinguir de forma confiable a quienes durmieron menos de 6 horas. Esto es **consistente con las etapas anteriores** del caso de estudio (EDA, prueba de hipótesis y aprendizaje no supervisado). La principal limitación es el tamaño de la muestra (solo 6 personas en el grupo de < 6 h), por lo que el resultado no descarta un efecto pequeño que podría detectarse con más datos.
