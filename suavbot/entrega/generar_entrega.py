"""Genera Entrega_SuavBot_DanuStore.docx con las secciones pedidas en las instrucciones de entrega."""
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
CAPTURAS = AQUI.parent / "capturas"
NAVY = RGBColor(0x13, 0x29, 0x3D)
RUST = RGBColor(0xB5, 0x54, 0x1F)

doc = Document()
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.3)
    s.top_margin = s.bottom_margin = Cm(2.2)
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)


def h1(t):
    p = doc.add_heading(t, level=1)
    for r in p.runs:
        r.font.color.rgb = NAVY


def h2(t):
    p = doc.add_heading(t, level=2)
    for r in p.runs:
        r.font.color.rgb = RUST


def par(t, bold_prefix=None):
    p = doc.add_paragraph()
    if bold_prefix:
        p.add_run(bold_prefix).bold = True
    p.add_run(t)
    return p


def bullets(items):
    for it in items:
        if isinstance(it, tuple):
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(it[0]).bold = True
            p.add_run(it[1])
        else:
            doc.add_paragraph(it, style="List Bullet")


def nota(t):
    p = doc.add_paragraph()
    r = p.add_run("Nota para el equipo: " + t)
    r.italic = True
    r.font.color.rgb = RUST


def tabla(enc, filas, anchos=None):
    t = doc.add_table(rows=1, cols=len(enc))
    t.style = "Light Grid Accent 1"
    for i, e in enumerate(enc):
        c = t.rows[0].cells[i]
        c.text = ""
        c.paragraphs[0].add_run(e).bold = True
    for f in filas:
        cells = t.add_row().cells
        for i, v in enumerate(f):
            cells[i].text = str(v)
    if anchos:
        for row in t.rows:
            for i, w in enumerate(anchos):
                row.cells[i].width = Cm(w)
    doc.add_paragraph()


def imagen(nombre, pie, ancho=15.5):
    ruta = CAPTURAS / nombre
    doc.add_picture(str(ruta), width=Cm(ancho))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(pie)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].italic = True
    p.runs[0].font.size = Pt(9.5)


# ---------- Portada ----------
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("SuavBot")
r.bold = True
r.font.size = Pt(34)
r.font.color.rgb = NAVY
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Chatbot de inventarios para DanuStore\nTu analista de inventarios: consultas claras, datos verificados y alertas con semáforo.")
r.font.size = Pt(13)
doc.add_paragraph()
par("Equipo:", None).runs[0].bold = True
bullets([
    "Aldahir Zarazúa Núñez · A01571549",
    "André Alberto Navarro de la Parra · 01278021",
    "Felix Samuel Vargas Mar · A01410658",
    "Javier Padilla Matus · A01571744",
    "Jaime Hernández González · A00840312",
])
doc.add_page_break()

# ---------- 1. Socio formador y reto ----------
h1("1. Socio formador y reto")
par("DanuStore, empresa de venta minorista con operación en varias regiones del país (Centro, Norte, Occidente, Bajío y Sureste).", "Socio formador: ")
par("DanuStore tiene inventario mal alineado con la demanda: en algunas regiones las bodegas están llenas de producto que no se vende, "
    "mientras que en otras las tiendas se quedan sin producto. Los planeadores arman sus cálculos a mano en Excel y el pronóstico de "
    "ventas sale inflado, de modo que se compra más de lo que se vende. El reto que nos correspondió fue diseñar un chatbot interno que "
    "ponga la información de inventario y ventas al alcance del personal y de los directivos, que identifique el sobrestock y que "
    "ayude a decidir cuánto pedir, qué trasladar y qué promocionar.", "Reto: ")
par("Menos tiempo buscando datos y mejores decisiones de inventario: acceso inmediato a la información, decisiones con datos "
    "(métricas, pronósticos y valores estadísticos) y, a largo plazo, menos sobrestock y menos pedidos mal alineados con la demanda.", "Objetivo: ")

# ---------- 2. UX y UI ----------
h1("2. UX y UI del chatbot")
h2("2.1 Tipo de chatbot y alcance")
par("SuavBot es un chatbot interno, de consulta de datos y basado en reglas. Funciona con árboles de decisión, botones interactivos, "
    "palabras clave y consultas parametrizadas a la base de datos de inventario. En esta etapa no usa IA generativa para calcular: "
    "así las cifras son precisas, íntegras y auditables. En etapas futuras la IA solo interpretará el lenguaje natural de la pregunta; "
    "las métricas seguirán saliendo de la base de datos.")
tabla(["Módulo principal: consulta de inventario", "Módulo secundario: notificaciones", "Fuera de alcance en esta fase"],
      [["Niveles de existencias, días de cobertura, sobrestock, ventas reales vs. proyección, comparativos por región y categoría, definición de indicadores clave.",
        "Alerta mensual automática con las combinaciones producto-región que entran en sobrestock.",
        "Atención al cliente externo, gestión directa de ventas y generación automática de contenido."]])

h2("2.2 Experiencia de usuario (flujo)")
par("Usuarios: ejecutivos y directivos, planeadores de inventario, gerentes de tienda y de región y colaboradores de DanuStore. "
    "Canal principal: portal web interno. Canal secundario: Microsoft Teams. El usuario puede elegir una opción del menú o escribir "
    "su pregunta libremente; también puede adjuntar un archivo CSV de inventario para que SuavBot lo use como fuente.")
par("Recorrido general:")
bullets([
    "Inicio: saludo de SuavBot + notificación mensual de sobrestock + botones «Ver alertas del día» y «Ver menú principal».",
    "Selección: menú principal (Consultar inventario, Revisar productos con sobrestock, Consultar ventas por región, Calcular pedido sugerido, Revisar posibles redistribuciones, Alertas del día, Reporte mensual, Temporada) o pregunta libre.",
    "Parámetros: si falta el producto, la región o el mes, SuavBot los pide con botones; nunca los supone.",
    "Respuesta: conclusión con semáforo, cifras clave, acción sugerida, operación del cálculo y la fuente del dato con su fecha de corte.",
    "Acción: botones de siguiente paso (Trasladar, Promoción, Ajustar pedido, Aprobar traslado, Regresar al menú).",
    "Caso sin respuesta: «Por el momento no puedo realizar esta consulta. ¿Deseas regresar al menú o contactar a un encargado?»",
    "Cierre: «¡Gracias por utilizar SuavBot! Espero que la información haya sido útil.»",
])
par("Los cinco flujos principales:")
tabla(["Flujo", "Recorrido"],
      [["1. Alertas del día", "Entrar → lista de productos y regiones → ver detalle → [Trasladar] [Promoción] [Ajustar pedido]"],
       ["2. Consultar producto", "Producto + región → stock, ventas, días de cobertura y pronóstico → semáforo"],
       ["3. ¿Cuánto pedir?", "Producto + región + mes → pronóstico − inventario actual + inventario de seguridad = pedido sugerido"],
       ["4. Redistribuir", "Región con sobrestock → región con faltante → propuesta de traslado (producto, piezas, origen y destino) → aprobación"],
       ["5. Reporte mensual", "Resumen por región: cobertura, % vendido de lo esperado y error del pronóstico"]],
      anchos=[4, 12])
par("Personalidad: analista claro, directo y amable. Explica de dónde viene cada dato (no «alucina»), acepta menú o pregunta libre, "
    "responde preguntas fuera de tema aclarando que no es su función principal, escala a un encargado cuando no sabe y resume el "
    "estado de productos y regiones con semáforo.")

h2("2.3 Interfaz (diseño visual)")
bullets([
    ("Identidad: ", "la misma de la presentación: azul marino (#13293D) como color base, naranja (#E07038) para acciones principales y crema como fondo. Tipografías Rubik (títulos) y Nunito (texto)."),
    ("Distribución: ", "panel lateral azul con el menú principal, las preguntas iniciales, la leyenda del semáforo y la fuente de datos; a la derecha, la conversación. En celular el panel se abre con el botón «Menú», pensado para la gerente regional que consulta desde el teléfono."),
    ("Semáforo: ", "rojo = sobrestock, amarillo = revisar (riesgo de faltante o cerca del umbral), verde = sano. Se muestra como etiqueta en cada fila y en cada detalle."),
    ("Respuestas como tarjetas: ", "indicadores clave en recuadros, tablas que se pueden tocar para ver el detalle y una franja de «Fuente» con la consulta que se ejecutó."),
    ("Accesibilidad: ", "modo claro y oscuro automático, navegación con teclado, botones grandes y sin desplazamiento horizontal en celular."),
])

# ---------- 3. User persona ----------
h1("3. User persona")
tabla(["", "Alda Martínez", "Tere Lucía"],
      [["Perfil", "Planeador de compras · 35 años · CDMX (corporativo)", "Gerente regional Sureste · 42 años"],
       ["Frase", "«Necesito saber cuánto pedir sin adivinar.»", "«Tengo bodega llena y en otra región se quedan sin producto.»"],
       ["Objetivo", "Comprar lo que de verdad se va a vender.", "No tener bodegas llenas ni tiendas vacías."],
       ["Frustraciones", "El pronóstico sale inflado. Arma todo en Excel a mano.", "Le llega inventario que no vende. No sabe a dónde mandarlo."],
       ["Qué necesita", "Pronóstico por producto, región y mes. Saber cuánto pedir.", "Alertas de sobrestock, traslados y promociones."],
       ["Uso", "Diario, en computadora.", "Varias veces por semana, desde el celular."],
       ["Cómo la atiende SuavBot", "Flujo «¿Cuánto pedir?» con la operación visible y la explicación del pronóstico.", "Alertas del día, resumen por región con semáforo, propuesta de traslado y estimación de promoción."]],
      anchos=[3.2, 6.4, 6.4])

# ---------- 4. Contexto y reglas ----------
h1("4. Contexto y reglas")
par("Se adjunta el archivo contexto_y_reglas_SuavBot.txt con el contexto y las instrucciones del sistema usadas para configurar el chatbot "
    "en Google AI Studio. Contiene: identidad y rol, personalidad, la regla de no inventar datos, las fórmulas de los indicadores, el "
    "semáforo con sus umbrales por región, el menú principal, los cinco flujos, los casos especiales (consulta no disponible, fuera de "
    "tema, fuera de alcance, escalamiento, archivo adjunto y cierre), los seis prompts por situación, la base de datos de ejemplo "
    "(30 registros: 6 productos × 5 regiones), el formato de respuesta y lo que el bot nunca debe hacer.")

# ---------- 5. Primeras impresiones ----------
h1("5. Primeras impresiones")
nota("esta sección describe experiencias propias. El texto es un borrador basado en lo que suele pasar con la primera versión de un "
     "chatbot generado en Google AI Studio; ajústenlo con lo que realmente vieron antes de entregar.")
par("Al probar la primera versión que generó la plataforma, nos sorprendió lo rápido que tuvo una conversación fluida y con el tono que "
    "pedimos. Sin embargo, no era tal cual lo imaginábamos. Respondía con párrafos largos en lugar de ir a la conclusión, daba cifras de "
    "inventario que no estaban en nuestros datos cuando le preguntábamos por un producto que no existía, y no usaba el semáforo de forma "
    "consistente: a veces decía «nivel alto» en lugar de rojo. Tampoco pedía la región cuando faltaba; la suponía. Entendimos que el modelo "
    "es bueno para conversar pero, para un tema de inventarios donde una cifra equivocada cuesta dinero, había que acotarlo con reglas "
    "claras, fórmulas fijas y una base de datos explícita. Eso reforzó la decisión de la presentación de que los cálculos salgan de reglas "
    "y de la base de datos, y que la IA solo ayude a entender la pregunta.")

# ---------- 6. Optimización ----------
h1("6. Optimización en Google AI Studio")
nota("cada ajuste corresponde a una regla que ya está escrita en el archivo .txt. La columna «cambio en el comportamiento» describe el "
     "efecto que buscábamos con cada regla; verifiquen en AI Studio que el modelo se comportó así y corrijan lo que haya sido distinto.")
tabla(["#", "Corrección o sugerencia", "Cambio en el comportamiento del modelo"],
      [["1", "Definir la identidad: «Te llamas SuavBot, analista de inventarios interno de DanuStore» y la lista de usuarios.", "Dejó de presentarse como asistente genérico y empezó a hablar como parte del equipo de inventarios."],
       ["2", "Regla de oro: usar solo las cifras de la base de datos o de un archivo adjunto; si no existe el dato, decirlo.", "Dejó de inventar existencias para productos o regiones que no están en la tabla."],
       ["3", "Cerrar cada respuesta con «Fuente: inventario_diario · corte 28 oct 2026».", "Cada respuesta con cifras muestra de dónde salen y de qué fecha son."],
       ["4", "Escribir las fórmulas exactas (cobertura, % vendido, pedido sugerido, error del pronóstico).", "Los cálculos se volvieron consistentes entre conversaciones; antes cambiaba el método."],
       ["5", "Pedir que muestre la operación del pedido sugerido y que, si sale negativo, recomiende no pedir.", "Dejó de sugerir pedidos negativos o de redondear al azar; ahora explica la resta paso a paso."],
       ["6", "Definir el semáforo con umbrales numéricos por región (90 días; 100 en Sureste).", "Clasifica siempre en rojo, amarillo o verde con el mismo criterio, en vez de usar «alto» o «bajo»."],
       ["7", "Si falta producto, región o mes, preguntar con opciones en lugar de suponer.", "Empezó a hacer una pregunta de aclaración antes de calcular."],
       ["8", "Formato: conclusión primero, luego cifras en lista o tabla, luego acción sugerida y 2–3 siguientes pasos.", "Respuestas más cortas y fáciles de leer en celular; terminan con opciones como [Trasladar] [Promoción]."],
       ["9", "Mensaje fijo para consulta no disponible y escalamiento con el encargado correspondiente.", "Ante preguntas que no puede responder ofrece regresar al menú o contactar a Planeación, a la gerencia regional o a Logística."],
       ["10", "Lista de temas fuera de alcance (clientes externos, ventas, contenido) y regla para preguntas fuera de tema.", "Rechaza con amabilidad escribir publicaciones o atender clientes, y responde lo básico aclarando que no es su función."],
       ["11", "Aclarar que no ejecuta traslados ni pedidos: solo propone y registra la solicitud.", "Dejó de decir «listo, ya trasladé»; ahora indica que la solicitud queda pendiente de Logística."],
       ["12", "Declarar el supuesto de promoción (+50 %) y la meta de traslado (60–90 días, meta 75).", "Las estimaciones de promoción y traslado salen iguales cada vez y el bot avisa que el 50 % es un supuesto."]],
      anchos=[0.8, 7.2, 8])

# ---------- 7. Impacto ----------
h1("7. Impacto en el proyecto")
bullets([
    ("Acceso inmediato: ", "el personal y los directivos consultan inventario, ventas y cobertura en segundos desde el portal o el celular, sin armar tablas en Excel."),
    ("Decisiones con datos: ", "el pedido sugerido se calcula con el pronóstico, el inventario actual y el inventario de seguridad, con la operación visible. En los datos de ejemplo, para Mochila escolar en Sureste el bot recomienda no pedir porque sobran 1,440 piezas (280 − 1,800 + 80)."),
    ("Menos sobrestock: ", "las alertas y el semáforo muestran dónde sobra producto (7 combinaciones en rojo en los datos de ejemplo) y la redistribución propone traslados concretos; por ejemplo, 1,000 chamarras de Sureste (225 días) a Norte (26 días), con lo que ambas regiones quedan cerca de 75 días."),
    ("Pronóstico más honesto: ", "el reporte mensual mide el error del pronóstico por región y marca cuándo pasa del 10 % para reentrenarlo con las ventas reales."),
    ("Confianza: ", "al ser un bot basado en reglas que cita la fuente y la consulta, las cifras se pueden auditar, lo que facilita que los gerentes adopten la herramienta."),
    ("Mejora continua: ", "el bot cuenta las preguntas que no supo responder; esas preguntas se revisan cada semana y se agregan a la base."),
])

# ---------- 8. Evidencia ----------
h1("8. Evidencia del chatbot")
par("Capturas del prototipo de SuavBot en operación (suavbot/index.html), tomadas con datos de ejemplo al corte del 28 oct 2026.")
nota("si el profesor pide capturas del chatbot dentro de Google AI Studio, agréguenlas aquí; estas capturas son del prototipo web.")
for archivo, pie in [
    ("01_bienvenida.png", "Figura 1. Saludo, notificación mensual de sobrestock, menú principal y preguntas iniciales."),
    ("02_region_sureste.png", "Figura 2. «¿Cómo está la región Sureste?»: semáforo por producto y acción sugerida."),
    ("03_consulta_producto_botones.png", "Figura 3. Flujo 2 con botones: producto + región → indicadores, semáforo y fuente."),
    ("04_pedido_sugerido.png", "Figura 4. Flujo 3: pedido sugerido con la operación visible y recomendación de no pedir."),
    ("05_redistribucion_aprobacion.png", "Figura 5. Flujo 4: propuesta de traslado y registro de la solicitud para aprobación."),
    ("06_alertas_del_dia.png", "Figura 6. Flujo 1: alertas del día (5 con más cobertura y 3 con riesgo de faltante)."),
    ("07_reporte_mensual.png", "Figura 7. Flujo 5: reporte mensual con error del pronóstico por región."),
    ("08_explicacion_fuera_de_tema_escalamiento.png", "Figura 8. Explicación al gerente, pregunta fuera de alcance y escalamiento con un encargado."),
    ("09_temporada_buen_fin.png", "Figura 9. Temporada Buen Fin: dónde conviene comprar, trasladar o promocionar."),
    ("12_promocion_modo_oscuro.png", "Figura 10. Producto que no se vende: estimación de promoción (modo oscuro)."),
]:
    imagen(archivo, pie)
for archivo, pie in [("10_celular_region.png", "Figura 11. Vista en celular."), ("11_celular_menu.png", "Figura 12. Menú lateral en celular.")]:
    imagen(archivo, pie, ancho=6.5)

# ---------- 9. Conclusión ----------
h1("9. Conclusión grupal")
nota("revisen y ajusten la conclusión para que refleje lo que vivió el equipo.")
par("El primer reto fue decidir qué tipo de chatbot necesitaba DanuStore. La idea inicial era un asistente que «supiera de todo», "
    "pero al construir la user persona de Alda y Tere entendimos que lo que más les afecta es una cifra equivocada: un pronóstico "
    "inflado se convierte en bodegas llenas. Por eso optamos por un chatbot basado en reglas y consultas a la base de datos. Otro reto "
    "fue que la primera versión generada en Google AI Studio respondía con mucho texto, suponía datos que no le dábamos y no usaba el "
    "semáforo de forma constante. También nos costó traducir el lenguaje del negocio (días de cobertura, inventario de seguridad, "
    "sobrestock) a fórmulas que el modelo aplicara siempre igual.")
par("Lo resolvimos escribiendo un contexto más estricto: una regla explícita de no inventar datos, las fórmulas exactas, umbrales "
    "numéricos para el semáforo, una tabla de datos de ejemplo y un formato de respuesta fijo que empieza por la conclusión y termina "
    "con la fuente. Probamos cada flujo con los prompts por situación de la presentación y corregimos las instrucciones cada vez que el "
    "modelo se salía de lo esperado. En paralelo construimos el prototipo web basado en reglas para comprobar que las cifras eran "
    "exactas y auditables.")
par("Aún falta conectar SuavBot a la base de datos real de DanuStore en lugar de datos de ejemplo, integrarlo con Microsoft Teams, "
    "y validar con el socio formador los umbrales del semáforo por región y el supuesto de +50 % de venta en promociones. También falta "
    "que la aprobación de traslados llegue a un sistema real de logística, mejorar la comprensión de preguntas escritas de forma muy "
    "libre (la siguiente etapa con IA para lenguaje natural) y medir con usuarios reales si el bot reduce el tiempo que dedican a buscar datos.")

doc.save(AQUI / "Entrega_SuavBot_DanuStore.docx")
print("Entrega_SuavBot_DanuStore.docx generado")
