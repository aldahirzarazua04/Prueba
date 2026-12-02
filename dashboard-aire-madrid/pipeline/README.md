# Pipeline de datos: pronóstico de calidad del aire por calles de Madrid

`actualizar_datos.py` genera `../data/pronostico.json`, que consume el panel HTML.
Solo usa la biblioteca estándar de Python 3 (sin instalar paquetes).

## Qué hace
Calcula series horarias de NO₂, PM2.5, PM10 y O₃ para 16 calles (7 días desde hoy, ampliados hasta el lunes siguiente si hiciera falta), junto con la meteorología diaria, las mediciones de hoy en las estaciones y métricas de validación.

## Fuentes
- Ayuntamiento de Madrid: estaciones de control, calidad del aire en tiempo real (solo hoy) y datos horarios históricos (dataset 201200, CSV anual; se publica con retraso de aproximadamente un mes).
- Open-Meteo: calidad del aire (modelo Copernicus CAMS) y previsión meteorológica.

## Método
1. CAMS se muestrea en el punto medio de cada calle.
2. Calibración: por contaminante, se eligen las 2 estaciones más cercanas (de tráfico para calles de tráfico, salvo O₃) y el factor = media observada / media CAMS (últimos 30 días del histórico más las horas de hoy), acotado a [0,5; 3,0], ponderado por la inversa de la distancia.
3. Horas sin CAMS (más allá de unos 4 días): regresión log-lineal por MCO con franja horaria de 4 h, fin de semana o festivo, viento, precipitación y log de la altura de capa límite, entrenada con 42 días de CAMS calibrado; transición suave de 6 h.
4. Validación: la regresión se ajusta sin los últimos 7 días y se compara con el CAMS calibrado de esos días (no con mediciones). CAMS calibrado frente a observaciones se evalúa en los últimos 7 días del histórico, con el factor ajustado en días anteriores.
5. Convención horaria: Hnn se asigna a la hora de inicio nn-1 (hora local).

## Ejecución
```
python3 actualizar_datos.py
```
Puede lanzarse desde cualquier carpeta; escribe `../data/pronostico.json` (unos 90 KB) y muestra un resumen. Tarda unos 30 s. Si falla una fuente crítica, termina con código distinto de cero y un mensaje en español. Si el histórico no está disponible, calibra solo con las horas de hoy.

## Limitaciones
Las polilíneas de las calles son aproximadas (trazado manual). El histórico llega con retraso, por lo que la calibración puede no reflejar la estacionalidad actual.
