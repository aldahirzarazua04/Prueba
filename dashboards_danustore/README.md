# Tableros DanuStore · Evidencia 2 · Equipo 6

Dos tableros HTML interactivos, pensados para una sola pantalla (1920×1080; abajo de 1200 px se apilan).
Usan los datos reales de `data_DanuStore_Equipo6_Mensual.csv` (21,840 registros) y los modelos del notebook
`Evidencia_2_Equipo_6`.

| Archivo | Qué muestra |
|---|---|
| `tablero_descriptivo.html` | **Tablero 1 · Situación actual.** Ventas, cumplimiento, meses de inventario y nivel de sobrestock por región, categoría, subcategoría, año y mes. |
| `tablero_machine_learning.html` | **Tablero 2 · Centro de decisiones.** Clusters K-means, dinero detenido, matriz de acción, pronóstico de la Red Neuronal a 3 meses, tabla de casos y simulador de escenarios. |
| `data/danustore_data.js` | Datos agregados + predicciones + pesos de la Red Neuronal (lo generó `scripts/generar_datos.py`). |
| `scripts/generar_datos.py` | Reproduce la Parte A y la Parte B del notebook y exporta el `.js`. |

**Para abrirlos usa la carpeta `dist/`:** `DanuStore_Tablero1_Descriptivo.html` y `DanuStore_Tablero2_MachineLearning.html`
traen todo adentro (estilos, datos y la librería de gráficas). Se descargan y se abren con doble clic, sin internet.
GitHub muestra el código de un `.html` en vez de abrirlo, así que hay que descargarlo (botón *Download raw file*).

Los archivos de la raíz son el código fuente; para regenerar `dist/` después de un cambio:
`python scripts/empaquetar.py`.

## Interactividad

- **Botones de variables cualitativas:** región, categoría, año (tablero 1); mes t, región, cluster, categoría y nivel pronosticado (tablero 2).
- **Interacción entre gráficas:** clic en un mes (D1), una región (D2, D3) o una subcategoría (D4) filtra todo el tablero 1.
  En el tablero 2, clic en un cluster (M2), una celda de la matriz (M3), una celda región × subcategoría (M4), un punto del biplot (M1) o una fila (M5) actualiza el resto y abre el caso en M6.
- **Simulador (M6):** cambia las unidades esperadas, el % planeado o el precio y la Red Neuronal (sus pesos reales, ejecutados en el navegador) recalcula la probabilidad de cada nivel.

## Variables usadas (de la selección del notebook)

- Clustering: `cobertura_prom` (log), `precio`, `stock_prom` (log).
- Clasificación: `units_expected`, `percentage`, `static_price`, `mes`, `region`, `subcategory` (se quitó `stock` por VIF ≈ 64.5).
- Objetivo: nivel de sobrestock del trimestre t+1…t+3 con cortes por cuartiles (≤5.4, 5.4–8.8, 8.8–12.6, >12.6 meses).

## Resultados reproducidos con `generar_datos.py` (scikit-learn 1.9.1)

| Resultado | Script | Notebook |
|---|---|---|
| Tamaño de los clusters | 322 / 169 / 419 | 322 / 169 / 419 |
| Silueta K-means C (k = 3) | 0.352 | 0.352 |
| Dinero detenido por cluster | 31.05 M / 33.15 M / 25.37 M | igual |
| Red Neuronal 70/30 · F1 macro / AUC | 0.818 / 0.955 | 0.818 / 0.955 |
| Árbol 70/30 · F1 macro | 0.804 | 0.804 |

## Reparto de gráficas en el equipo

Cada gráfica tiene un código (D1–D6, M1–M6) en su esquina. Llenen la columna de responsable:

| Código | Gráfica | Responsable |
|---|---|---|
| D1 | Unidades esperadas, en stock y vendidas por mes | |
| D2 | Meses de inventario por región | |
| D3 | Nivel de sobrestock actual por región | |
| D4 | Ventas / meses de inventario por subcategoría | |
| D5 | El % planeado no detecta el sobrestock | |
| D6 | Producto-región con más meses de inventario | |
| M1 | Biplot PCA de clusters | |
| M2 | Dinero detenido por cluster | |
| M3 | Matriz de acción demanda × nivel pronosticado | |
| M4 | Riesgo pronosticado región × subcategoría | |
| M5 | Casos a atender | |
| M6 | Caso seleccionado, recomendación y simulador | |

## Regenerar los datos

```bash
pip install pandas numpy scipy scikit-learn
python scripts/generar_datos.py ruta/a/data_DanuStore_Equipo6_Mensual.csv
```
