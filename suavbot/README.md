# SuavBot · Chatbot de inventarios para DanuStore

Chatbot interno basado en reglas (sin IA generativa), según la presentación "SuavBot · Chatbot de Inventarios DanuStore".

| Archivo | Qué es |
|---|---|
| `index.html` | El chatbot. Ábrelo en cualquier navegador (no necesita servidor). |
| `src/suavbot.html` | Código fuente. Después de editarlo, corre `./build.sh` para regenerar `index.html`. |
| `contexto_y_reglas_SuavBot.txt` | Contexto e instrucciones del sistema de la app de Google AI Studio (umbrales 300/150/30 días, 7 regiones, 13 productos). |
| `ejemplo_inventario.csv` | Datos de ejemplo (6 productos × 5 regiones, corte 28 oct 2026). Se pueden adjuntar en el chat. |
| `capturas/` | Capturas del prototipo y de la app publicada en AI Studio (`aistudio_*`). |
| `entrega/Entrega_SuavBot_DanuStore.docx` | Documento de entrega. Se regenera con `python3 entrega/generar_entrega.py`. |

Funciones: menú principal y pregunta libre, semáforo (sobrestock / revisar / sano) con umbrales por región,
alertas del día, consulta de producto, pedido sugerido (pronóstico − inventario + inventario de seguridad),
redistribución con aprobación, reporte mensual con error del pronóstico, temporada Buen Fin, estimación de promoción,
explicación al gerente, glosario de indicadores, escalamiento a encargado, carga de CSV y notificación mensual.
Cada respuesta indica la fuente del dato y la consulta que se ejecutó.

Los datos, contactos y correos (`@danustore.example`) son de ejemplo.

App publicada en Google AI Studio: https://suavbot-asistente-de-inventarios-danustore.ai.studio

El prototipo (`index.html`) conserva sus propios datos de ejemplo (`ejemplo_inventario.csv`, umbral de 90 días); el `.txt` describe la app de AI Studio.
