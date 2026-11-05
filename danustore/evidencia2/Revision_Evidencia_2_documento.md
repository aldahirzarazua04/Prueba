# Revisión: Evidencia 2 (documento PDF) contra el notebook

Se compararon (sin modificar el PDF) las cifras y afirmaciones del documento `Evidencia_2_Equipo_6.pdf` con:

- las salidas del notebook `Evidencia_2_6.ipynb`;
- un recálculo independiente con `data_DanuStore_Equipo6_Mensual.csv`.

## 1. Cifras que coinciden con el notebook

| Sección del documento | Afirmación | Notebook / recálculo | Estado |
|---|---|---|---|
| 1.1 | Se vende en promedio el 15.7% de lo esperado | 15.7% (B.3.3) | ✅ |
| 1.1 | Gráfica "Nivel real de sobrestock según el % planeado" | Misma gráfica (B.3.3) | ✅ |
| 1.2 | 419 de 910 producto-región (46%) en sobrestock severo; 19% en precio alto | 419 (46%), 169 (19%) (A.10.1) | ✅ |
| 1.3 / 3.4 | MLP 70/30: F1 macro 0.818, AUC 0.955 | 0.8179 y 0.9554 | ✅ |
| 2.3 (Aldahir) | Silueta K-means 0.352 vs 0.328 del jerárquico; único ajuste estable con 10 semillas | 0.352 / 0.328; ARI = 1 en las 10 semillas | ✅ |
| 2.3 (Aldahir) | Coberturas de 159, 336 y 370 días; el grupo caro es el más pequeño y el que más dinero tiene detenido | 159 / 336 / 370; 37% del dinero detenido | ✅ |
| 2.3 (Javier) | 40 combinaciones; la MLP gana en las 3 divisiones; mejor 70/30 con F1 0.82 y AUC 0.96 | Igual (redondeado) | ✅ |
| 2.3 (Javier) | "9 predicciones correctas por cada 10" | 9 de 10 en la muestra aleatoria de B.10.1 | ⚠️ Ver 2.6 |
| 3.2 | Silueta favorece k = 2; centroides 3.7, 6.3, 10.5 y 16.6 meses | Igual (B.3.4) | ✅ |
| 3.2 | Cortes ≤5.4, 5.4–8.8, 8.8–12.6, >12.6 meses | Igual (B.3.5) | ✅ |
| 3.3 | 19,110 registros = 7 × 130 × 21 meses | 19,110 | ✅ |
| 3.3 | VIF de `stock` ≈ 65 y cerca de 1 sin ella | 64.5 → ≈ 1 | ✅ |
| 3.3 | StandardScaler: F1 de 0.805 a 0.813 (80/20) | 0.805 → 0.813 | ✅ |
| Tabla 3 | Elegido: (64,), alpha 0.001, learning_rate_init 0.001; F1 CV 0.818 | Igual; F1 CV promedio 0.8180 | ✅ |
| Tabla 3 | F1 de validación entre 0.815 y 0.818 en casi todas las combinaciones | 33 de 40 combinaciones ≥ 0.815; mínimo 0.8135 | ✅ |
| Tabla 4 | Las 6 filas (Accuracy, Precision, Recall, F1, AUC) | Coinciden las 30 cifras (redondeadas a 3 decimales) | ✅ |
| 3.4 | Acierto ±1 nivel de 100% en todas las divisiones | 1.000 | ✅ |
| 3.4 | Brecha MLP < 1 punto; árbol por defecto con F1 train 1.00 y brecha de 20 a 22 pts | MLP de 0.5 a 0.98 pts; árbol 20.1 a 22.2 pts | ✅ |
| 3.4 | Validación temporal: MLP 0.837, árbol 0.812 | 0.8374 y 0.8118 | ✅ |
| 3.4 | Línea base "solo región" F1 0.732; la red aporta ≈ 8 pts | 0.7316; +8.1 pts | ✅ |
| Integración | Demanda baja y nivel Alto o Crítico ≈ 25% | 24.7% del set de prueba (MLP 70/30) | ✅ |
| IV | 15.7% de lo esperado y 2.9% con 3 meses o menos | 15.7% y 2.9% | ✅ |

Cifras de la investigación individual (sección 2.2) que también se comprobaron con la base mensual:

- **Cobertura mediana de 266.59 días** (André, Aldahir): ✅
- **Demanda esperada y stock +6% de 2024 a 2025; ventas +0.29%**: ✅ (+6.35%, +6.26% y +0.29%)
- **El stock planeado alcanza para unos 34 días** (Jaime): ✅ (mediana 33.4 días)
- **La región explica el 88.7% de la variación del cumplimiento** (Aldahir): ✅ (η² = 0.887)

## 2. Diferencias entre el documento y el notebook (informativo)

**El PDF no se modificó.** Estas diferencias se resolvieron del lado del notebook cuando fue posible; donde el código no puede cambiar, se deja la explicación para tenerla presente al presentar.

### 2.1 La sección III presenta un K-Means distinto al de la Parte A

**Problema.** La sección III dice que se eligieron "K-Means y Redes Neuronales". El K-Means que describe (`log(meses_inv)`, k de 2 a 7, `n_init=10`, `random_state=42`) es el auxiliar de la Parte B (B.3.4), que solo respalda las 4 clases. En cambio:

- el resumen (1.2) y la sección 2.3 usan la segmentación de la **Parte A**: K-means C, 910 producto-región, 3 clusters;
- la portada del notebook también presenta la Parte A como resultado principal.

Además, la sección 3.2 descarta el clustering jerárquico por su costo O(n²), cuando la Parte A sí lo usa y lo compara.

**En el notebook** se agregó una nota que explica qué K-Means usa cada parte (B.3.4 y portada). Si se necesita explicarlo al presentar, se puede usar este texto:

> Se agruparon las 910 combinaciones producto-región con K-means (`init='k-means++'`, `n_init=50`, k = 3) usando la cobertura (log), el precio y el stock (log) estandarizados. Se comparó contra el agrupamiento jerárquico (ward, average y complete). K-means obtuvo la mejor silueta (0.352 contra 0.328 del jerárquico ward) y fue el único ajuste que dio el mismo resultado con 10 semillas distintas. Los tres grupos (baja rotación, sobrestock de precio alto y sobrestock severo) definen la estrategia de cada producto-región.

El argumento del O(n²) de la sección 3.2 aplica a los 21,840 registros mensuales, no a los 910 producto-región.

### 2.2 Los cortes se describen como si vinieran de K-Means (sección 3.3)

**Texto actual:** "clasificado con los cortes que se obtuvieron con K-Means".

**Precisión (solo referencia):** "clasificado con los cortes por cuartiles (≤5.4, 5.4–8.8, 8.8–12.6 y >12.6 meses), cuyo número de niveles se respaldó con K-Means".

En el notebook (B.3.5) los cortes son los cuartiles. K-Means solo confirma que 4 niveles es razonable: cada corte queda entre dos centros consecutivos.

### 2.3 Balance de clases (sección 3.2)

**Texto actual:** "dejan clases balanceadas (25% cada una)".

Los cuartiles dan 25% sobre los 21,840 registros. Pero la variable objetivo (promedio del trimestre siguiente, 19,110 registros) queda así:

| Clase | Proporción |
|---|---|
| Bajo | 23.6% |
| Medio | 22.6% |
| Alto | 27.9% |
| Crítico | 26.0% |

**Precisión (solo referencia):** "dejan clases balanceadas (entre 23% y 28% cada una)".

### 2.4 Regla de tamaño de capa (debajo de la Tabla 3)

**Texto actual:** "usar entre una y tres veces el número de entradas (alrededor de 22)".

Con 22 entradas, las capas probadas equivalen a:

| Capa | Veces el número de entradas |
|---|---|
| (16,) | 0.7 |
| (32,) | 1.5 |
| (64,) | 2.9 |
| (100,) | 4.5 |

**Precisión (solo referencia):** "entre ≈ 0.7 y ≈ 3 veces las 22 entradas (4 numéricas, 6 de región y 12 de subcategoría); el valor (100,), que es el de scikit-learn por defecto, se incluyó como referencia".

### 2.5 Dos cifras distintas de cumplimiento (15.7% contra 12.01%)

- La sección 1.1 y las conclusiones dicen **15.7%**: el **promedio** del cumplimiento por registro.
- La sección 2.2 (Aldahir) dice **12.01%**: la **mediana** del mismo indicador.

Las dos son correctas, pero un lector puede verlas como contradictorias.

**Precisión (solo referencia):** "la empresa solo vende el 12.01% de lo que espera (mediana; en promedio, 15.7%)".

### 2.6 "9 predicciones correctas por cada 10" (sección 2.3, Javier)

Esa cifra sale de una muestra de solo 10 ejemplos (B.10.1). En el notebook (B.10.1) se agregó la aclaración de que en esa muestra acierta 9 de 10 y en todo el conjunto de prueba 81.6%. El acierto real en el conjunto de prueba es 81.6%, es decir, ≈ 8 de cada 10.

**Precisión (solo referencia):** "el modelo acertó en el 81.6% de los casos de prueba (en una muestra de 10 ejemplos acertó 9) y, cuando falló, solo confundió niveles vecinos".

### 2.7 Matiz de "Sin sobreajuste" (sección 3.4)

La brecha de la MLP es menor a 1 punto en las 3 divisiones; en la 80/20 es de 0.98 pts. Es correcto, pero conviene decir "menor o cercana a un punto".

## 3. Notas sobre el notebook

- **Salidas guardadas.** Se generaron con una ejecución local: la celda 0 muestra "Fuera de Colab… Carpeta de datos: ./" y el anexo B.11 aparece omitido. Antes de entregar, conviene ejecutar *Entorno de ejecución → Ejecutar todas* en Colab.
- **Si en Colab sí está la base diaria:**
  - el anexo B.11 mostrará resultados;
  - habrá que actualizar en B.12 la viñeta "¿Qué hay de la muestra diaria?", que hoy dice que el anexo se omitió. En los avances originales, el anexo daba F1 ≈ 0.77.
- **Cambios aplicados al notebook corregido:**
  - toda la documentación quedó en forma impersonal;
  - el rango saludable quedó como 30 a 90 días, igual que en el documento;
  - se aclaró que los cortes de la variable objetivo son cuartiles.
