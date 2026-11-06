# 💸 Control de Gastos (iPhone + Google Sheets)

Una app para registrar gastos desde el iPhone que guarda todo en un archivo de **Google Sheets** en tu Drive:

- **Una pestaña por mes** (`Octubre 2026`, `Noviembre 2026`, …). Se crea sola con el primer gasto del mes.
- **Pestaña `Resumen`**: gastos e inversiones de cada mes por categoría, presupuesto contra gasto real, KPIs y una gráfica.
- **Pestaña `Config`**: categorías (con emoji, presupuesto y tipo *Gasto* o *Inversión*), métodos de pago y tarjetas de crédito.
- **Tarjetas de crédito** con día de corte, día límite de pago y límite: cada compra calcula cuándo se paga, y la app
  muestra cuánto pagar, antes de qué fecha, el próximo corte y tu crédito disponible.
- **Meses sin intereses**: registras el precio total y eliges 3, 6, 9, 12, 18 o 24 meses. Cada pago mensual queda en su
  mes (el primero en el mes de la compra) y ves cuánto te falta por pagar de cada compra.
- **Gastos fijos** (iCloud, Claude, Netflix, gimnasio…): registras el monto y el día del mes y se agregan solos cada
  mes cuando abres la app o usas el Atajo (incluye los meses que se hayan quedado pendientes, sin duplicar).
- **Inversiones y ahorro**: las categorías de tipo *Inversión* no cuentan como gasto ni consumen tu presupuesto; se
  suman aparte.
- **App web** con estilo iOS (modo claro y oscuro) que se instala en la pantalla de inicio.
- **Atajo de Siri** (“Oye Siri, registrar gasto”) y registro **automático al pagar con Apple Pay**.

No hace falta Mac, Xcode ni pagar la cuenta de desarrollador de Apple. Todo corre gratis en tu cuenta de Google.

| Agregar | Mes (modo oscuro) | Resumen |
|---|---|---|
| ![Agregar](docs/add-light.png) | ![Mes](docs/month-dark.png) | ![Resumen](docs/sum-light.png) |

## Cómo funciona

```
iPhone ──(app web / Atajo)──▶ Google Apps Script (tu cuenta) ──▶ Google Sheets en tu Drive
```

El script se ejecuta con **tu** cuenta y solo acepta peticiones que traen tu **token secreto**. Quien no tenga el
enlace con el token no puede leer ni escribir nada.

---

## 1. Instalar el backend (10 minutos, desde una computadora)

1. Entra a <https://script.google.com> y crea un **Proyecto nuevo**. Llámalo `Control de Gastos`.
2. En `Código.gs` borra lo que haya y pega el contenido de [`apps-script/Code.gs`](apps-script/Code.gs).
3. Botón **+** → **HTML** → nómbralo exactamente `Index` y pega [`apps-script/Index.html`](apps-script/Index.html).
4. ⚙️ **Configuración del proyecto** → activa **“Mostrar el archivo de manifiesto appsscript.json”**. Abre
   `appsscript.json` y reemplázalo con [`apps-script/appsscript.json`](apps-script/appsscript.json).
   (Si no vives en la zona horaria de CDMX, cambia `timeZone`.)
5. Selecciona la función **`setup`** y pulsa **Ejecutar**. Acepta los permisos (Google te avisará que la app no
   está verificada: es tu propio script, entra a *Configuración avanzada → Ir a Control de Gastos*).
   Esto crea el archivo **“Control de Gastos”** en tu Drive.
6. **Implementar → Nueva implementación → Tipo: App web**
   - *Ejecutar como*: **Yo**
   - *Quién tiene acceso*: **Cualquier usuario**. El token es lo que protege tus datos.
   - Pulsa **Implementar** y copia la URL.
7. Ejecuta la función **`showLinks`**. En el *Registro de ejecución* verás:
   - 📱 el enlace de la app (`…/exec?k=TU_TOKEN`)
   - ⚡ la URL para el Atajo
   - 🔑 tu token

> Si después cambias el código: **Implementar → Gestionar implementaciones → ✏️ → Versión: Nueva**, así la URL
> se queda igual.

## 2. Instalar la app en el iPhone

1. Mándate el enlace 📱 (por WhatsApp, Notas o correo) y ábrelo en **Safari**.
2. Toca **Compartir** → **Agregar a inicio** → nómbrala “Gastos”.
3. Listo: se abre como app. Tiene tres pestañas:
   - **Agregar**: monto grande, categorías con emoji, concepto, fecha y método de pago.
   - **Mes**: total, barra de presupuesto, gasto por categoría (se pone naranja al 80 % y roja si te pasas) y la lista
     de movimientos con opción de borrar. Con ‹ › cambias de mes.
   - **Resumen**: acumulado, promedio mensual y una barra por mes. Tiene un enlace directo al Sheets.

## 3. Atajo de Siri: “Registrar gasto”

En la app **Atajos** → **+** → agrega estas acciones en orden:

1. **Solicitar entrada**: tipo *Número*, pregunta “¿Cuánto gastaste?”
2. **Lista**: escribe tus categorías (Comida, Súper, Transporte, Vivienda, Servicios, Suscripciones, Salud, Ocio,
   Compras, Otros). Deben coincidir con la pestaña `Config`.
3. **Seleccionar de la lista**: pregunta “¿Categoría?”
4. **Solicitar entrada**: tipo *Texto*, pregunta “¿En qué?”
5. **Obtener contenido de URL**
   - URL: la URL ⚡ del paso 1.7
   - Método: **POST**
   - Cuerpo de la solicitud: **JSON**, con estos campos:

     | Clave | Tipo | Valor |
     |---|---|---|
     | `token` | Texto | tu token 🔑 |
     | `monto` | Número | *Entrada proporcionada* (paso 1) |
     | `categoria` | Texto | *Elemento seleccionado* (paso 3) |
     | `descripcion` | Texto | *Entrada proporcionada* (paso 4) |
     | `metodo` | Texto | nombre de tu tarjeta, p. ej. `BBVA Azul`, o `Efectivo` (opcional) |
     | `msi` | Número | meses sin intereses, p. ej. `6` (opcional; vacío = de contado) |

6. **Obtener valor del diccionario**: clave `mensaje`
7. **Mostrar notificación**: *Valor del diccionario*

Nombra el atajo **“Registrar gasto”**. Ya puedes decir *“Oye Siri, registrar gasto”*, ponerlo en el **botón de
Acción**, en **Tocar atrás** (Accesibilidad → Tocar → Tocar atrás) o como widget. La notificación responde algo como:

```
✅ $185.50 en Comida
Total de Octubre 2026: $12,875.00
```

### Bonus: registro automático al pagar con Apple Pay

**Atajos → Automatización → Nueva → Cartera (Wallet)** → elige tus tarjetas → *Ejecutar inmediatamente*. Agrega:

1. **Obtener contenido de URL** (igual que arriba) con:
   - `monto` = *Entrada del atajo → Importe*
   - `descripcion` = *Entrada del atajo → Comercio*
   - `categoria` = `Otros` (o agrega un **Seleccionar de la lista** si quieres elegirla en cada pago)
   - `metodo` = `Tarjeta`
2. **Obtener valor del diccionario** `mensaje` → **Mostrar notificación**.

El servidor entiende importes con símbolo y separadores (`$1,234.56`, `MX$ 99,90`).

## 4. Personalizar

- **Categorías y presupuestos**: edítalos en la pestaña `Config` del Sheets. La app los toma al abrirse. Si agregas
  o renombras una categoría, ejecuta `rebuildSummary` en Apps Script: actualiza el `Resumen` y el panel de cada mes.
- **Métodos de pago**: columna E de `Config`.
- **Moneda**: cambia `CURRENCY` y `CURRENCY_FORMAT` al inicio de `Code.gs`.
- **Puedes editar directo en Sheets**: agregar filas a mano en la pestaña del mes (columnas A–F) funciona; deja la
  columna G (ID, oculta) con cualquier valor para que la app las vea.

## Seguridad

- Tu token va en el enlace de la app y en el Atajo. **No lo compartas.** Si se filtra, ejecuta `rotateToken` y
  actualiza el enlace y el Atajo.
- El script solo pide permiso para Google Sheets (`spreadsheets`). No toca el resto de tu Drive.
- Los textos que empiezan con `=`, `+`, `-` o `@` se guardan como texto, no como fórmula.

## Limitaciones conocidas

- Google muestra a veces una barra gris arriba (“Esta aplicación fue creada por un usuario de Google Apps Script”).
  Es normal en apps web de Apps Script y no se puede quitar.
- El ícono de inicio será una captura de la página; Apps Script no permite un ícono personalizado.
- Necesita internet para guardar (no hay modo sin conexión).
- Si algún día quieres una app nativa (SwiftUI, widgets, sin conexión), este mismo backend sirve: la app solo
  tendría que llamar a la URL ⚡ con el mismo JSON.

## Archivos

| Archivo | Qué es |
|---|---|
| `apps-script/Code.gs` | Backend: crea el Sheets, las pestañas por mes y el resumen; expone la API |
| `apps-script/Index.html` | Interfaz móvil (HTML/CSS/JS, sin dependencias) |
| `apps-script/appsscript.json` | Manifiesto: zona horaria, permisos y configuración de la app web |
| `docs/*.png` | Capturas de la interfaz |
