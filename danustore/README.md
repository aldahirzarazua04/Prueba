# DanuStore · TI3002C Etapa 5 — Código ML (Equipo 6, Nexxus Consulting)

Un solo notebook con los dos avances de la Etapa 5, **uno después del otro y sin mezclar los análisis**:

| Parte | Autor | Tipo | Modelos | Mejor resultado |
|---|---|---|---|---|
| **A · Modelos de Clustering** | Aldahir Zarazúa Núñez (A01571549) | No supervisado | K-means vs Agrupamiento jerárquico (3 ajustes cada uno) | K-means C (`k-means++`, `n_init=50`), k = 3 · silueta ≈ 0.352 |
| **B · Modelos de Clasificación** | Javier Alejandro Padilla Matus (A01571744) | Supervisado (4 clases) | Árbol de Decisión vs Red Neuronal (MLP), 3 divisiones | MLP, partición 70/30 · F1 macro ≈ 0.818 · AUC ≈ 0.955 |

- **Parte A** agrupa las 910 combinaciones producto-región (promedio de 24 meses) por cobertura, precio y stock, interpreta los 3 clusters (baja rotación, sobrestock de precio alto y sobrestock severo) y estima el dinero detenido en cada uno.
- **Parte B** pronostica el nivel de sobrestock (Bajo, Medio, Alto, Crítico) del próximo trimestre (t+1, t+2, t+3) de cada producto-región, usando solo información conocida en el mes actual, y lo valida también con meses futuros (F1 ≈ 0.837).
- Al final hay unas **conclusiones generales** que relacionan las dos partes, y las referencias.

## Archivos

| Archivo | Qué es |
|---|---|
| `TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.ipynb` | **Notebook unido**, ya ejecutado (con gráficas y tablas). Es el que se entrega. |
| `TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.py` | El mismo notebook en formato Python (`# %%` por celda, texto como comentarios). En Colab se corre con `%run TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.py` o pegando cada bloque en una celda. |
| `exportar_py.py` | Genera el `.py` a partir del notebook (cambia `!pip` por `pip` vía `subprocess` y muestra con `display()` las tablas que en el notebook salían solas). |
| `unir_notebooks.py` | Script que genera el notebook unido a partir de los dos originales. |
| `originales/Etapa_5_Clustering_Aldahir_Zarazua.ipynb` | Avance original de Aldahir (Parte A). |
| `originales/Etapa_5_1_Supervisado_Javier_Padilla.ipynb` | Avance original de Javier (Parte B). |

## Cómo ejecutarlo en Google Colab

1. Abrir `TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.ipynb` en Colab.
2. *Entorno de ejecución → Ejecutar todas* y dar permiso para montar Google Drive.
3. La sección 0 busca los datos en `Mi unidad/DanuStore Equipo 6/` y, si no existe, en `Mi unidad/Danu Store Equipo 6/` (los nombres de carpeta que usaba cada integrante). Si la carpeta tiene otro nombre, se agrega a la lista `CARPETAS` de esa celda.

Datos que usa:

- `data_DanuStore_Equipo6_Mensual.csv` (21,840 registros: 7 regiones × 130 productos × 24 meses, 2024–2025). Lo usan las dos partes.
- `data_DanuStore_Equipo6.csv` (base diaria, ≈ 750 MB). Solo la usa el anexo B.11 (lee las primeras 100,000 filas). Si no está, el anexo se salta con un aviso y lo demás corre igual.

El notebook debe correrse **de arriba hacia abajo**: la Parte B reutiliza nombres de variables de la Parte A (`df`, `X`, `Z`, `resultados`, `mejor`…). Para repetir una celda de la Parte A después de haber corrido la Parte B, hay que volver a correr la Parte A desde su inicio.

## Qué se cambió al unirlos

Las celdas de código son las de cada integrante, en su orden original. Solo se cambió lo necesario para que funcionen juntas:

| Dónde | Cambio | Motivo |
|---|---|---|
| Sección 0 (nueva) | Una sola celda con `!pip install adjustText`, todas las librerías de ambas partes, montaje de Drive y carga de la base mensual (`data_DanuStore_Mensual`) | Antes cada notebook importaba y cargaba por su cuenta, con rutas de carpeta distintas |
| A.2 Carga | `df_mensual = data_DanuStore_Mensual.copy()` en lugar de leer el CSV otra vez | La base ya se cargó en la sección 0 |
| A.7 Jerárquico | La celda arranca de `resultados_kmeans.to_dict('records')` | Antes, volver a correr la celda duplicaba filas o fallaba |
| A.10 Interpretación | Estado del cluster 1 = `Sobrestock (precio alto)` | Coincide con su nombre (`1 - Sobrestock (precio alto)`) |
| A.2 y B.2 | El formato de 3 decimales (`display.float_format`) se fija al inicio de la Parte A y se restablece al inicio de la Parte B; en B.2 se quita la lectura de los CSV | Cada parte conserva su formato original (los 3 decimales de la Parte A ocultaban los p-valores del Chi²); la base ya está cargada |
| B.11 Anexo diario | La base diaria se lee dentro del anexo y solo si existe el archivo | Pesa ≈ 750 MB y solo la usa el anexo |

Además, se renumeraron los encabezados con prefijo **A.** y **B.** (y sus referencias internas), se corrigieron faltas de ortografía en el texto, se agregó la portada, la sección 0, las conclusiones generales y dos referencias (Rousseeuw, 1987; Hubert y Arabie, 1985). También se corrigieron cifras mal citadas en el texto (VIF de `stock` ≈ 64.5, balance de clases entre 23% y 28%, 22 entradas de la Red Neuronal).

Al ejecutar el notebook unido con los datos reales, **todas las métricas coinciden con las de los avances originales** (silueta 0.352, ARI 0.656, F1 de la MLP 70/30 = 0.8179, F1 temporal 0.8374, etc.).

## Regenerar el notebook

```bash
pip install nbformat nbclient ipykernel scikit-learn pandas statsmodels seaborn adjustText
python3 -I unir_notebooks.py originales/Etapa_5_Clustering_Aldahir_Zarazua.ipynb \
    originales/Etapa_5_1_Supervisado_Javier_Padilla.ipynb TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.ipynb
# Para ejecutarlo fuera de Colab, el CSV mensual debe estar en la misma carpeta:
jupyter nbconvert --to notebook --execute --inplace TI3002C_Etapa_5_Codigo_ML_Equipo_6_DanuStore.ipynb
```
