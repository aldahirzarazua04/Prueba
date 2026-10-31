# ARQUITECTURA TÉCNICA E INTEGRACIÓN CON GEMINI
## Proyecto: Danu Inventarios v2.0 — DanuStore

---

## 1. Diagrama de Arquitectura de la Solución

```
   ┌─────────────────────────────────────────────────────────────┐
   │                  NAVEGADOR CLIENTE (REACT SPA)               │
   │  ┌─────────────────┐  ┌──────────────────┐  ┌────────────┐  │
   │  │ Chat Asistente  │  │ Dash Regional    │  │ Calculadora│  │
   │  └────────┬────────┘  └────────┬─────────┘  └────────────┘  │
   │           │ (HTTP POST /api/chat)                           │
   │           │ { messages: [{role, content}] }                 │
   │           ▼                                                 │
   │   Validación Defensiva (Content-Type & response.text())     │
   │   Parser Inteligente de Tarjetas KPI (json:indicators)      │
   └───────────┼─────────────────────────────────────────────────┘
               │ Red interna / localhost:3000
               ▼
   ┌─────────────────────────────────────────────────────────────┐
   │               SERVIDOR BACKEND (NODE.JS + EXPRESS)          │
   │                                                             │
   │  • server.ts (Puerto 3000)                                  │
   │  • Middleware de Seguridad y Aislamiento de Rutas /api/*    │
   │  • Ventana Deslizante de Memoria (Últimos 12 turnos)        │
   │  • Inyección de Contexto: DANU_SYSTEM_INSTRUCTION           │
   │                                                             │
   │  ┌───────────────────────────────────────────────────────┐  │
   │  │        MÓDULO DE RESILIENCIA Y CONMUTACIÓN            │  │
   │  │  - isTransientError(err): Filtra 503, 429, timeouts   │  │
   │  │  - generateContentWithRetry(): 3 reintentos + jitter  │  │
   │  │  - Conmutación automática: Primary -> Fallback        │  │
   │  └──────────────────────────┬────────────────────────────┘  │
   │                             │ Telemetría 'aistudio-build'   │
   └─────────────────────────────┼───────────────────────────────┘
                                 │ TLS / HTTPS Seguro
                                 ▼
   ┌─────────────────────────────────────────────────────────────┐
   │                  GOOGLE GEMINI CLOUD API                     │
   │  • Modelo Principal: gemini-3.1-flash-lite                   │
   │  • Modelo Fallback: gemini-3.1-flash-lite                    │
   │  • Inferencia de texto y extracción estructurada            │
   └─────────────────────────────────────────────────────────────┘
```

---

## 2. Tecnologías y Dependencias Principales

| Capa | Tecnología | Versión | Propósito |
|---|---|---|---|
| **Frontend** | React | `^19.0.1` | Biblioteca de interfaz de usuario basada en componentes funcionales y hooks. |
| **Estilos** | Tailwind CSS | `^4.3.3` | Sistema de diseño de clases utilitarias para interfaz responsiva y accesible. |
| **Markdown** | `react-markdown` + `remark-gfm` | `^10.1.0` / `^4.0.1` | Renderizado seguro de tablas, listas y formato enriquecido en respuestas. |
| **Iconografía** | `lucide-react` | `^0.546.0` | Conjunto de iconos vectoriales ligeros para estados y navegación. |
| **Backend** | Express | `^4.21.2` | Servidor HTTP minimalista para endpoints API y middleware SPA. |
| **SDK de IA** | `@google/genai` | `^2.32.0` | SDK oficial moderno para llamadas de servidor a modelos Gemini. |
| **Ejecución TS** | `tsx` | `^4.21.0` | Ejecutor de TypeScript en tiempo real para desarrollo y servidor Node.js. |
| **Bundler** | Vite | `^8.3.0` | Entorno de desarrollo ultrarrápido y compilador para producción. |

---

## 3. Estrategia de Seguridad e Integración con Gemini

### A. Aislamiento Absoluto de Claves API
- La variable `process.env.GEMINI_API_KEY` se lee **únicamente en el servidor Express** (`server.ts`).
- Ningún archivo de frontend (`src/*`) importa `@google/genai` ni tiene acceso a variables con prefijo `VITE_` que contengan secretos.
- No existen inputs, ventanas modales ni configuraciones en la interfaz que soliciten al usuario ingresar claves API.

### B. Inicialización con Telemetría Oficial
```typescript
const ai = new GoogleGenAI({
  apiKey: process.env.GEMINI_API_KEY || '',
  httpOptions: {
    headers: {
      'User-Agent': 'aistudio-build',
    }
  }
});
```

---

## 4. Algoritmo de Resiliencia: Reintentos con Jitter y Conmutación

Para mitigar los errores `HTTP 503 UNAVAILABLE` y picos de saturación, se implementó el siguiente mecanismo:

```typescript
function isTransientError(error: any): boolean {
  const status = error?.status || error?.statusCode || error?.response?.status;
  const message = (error?.message || '').toLowerCase();

  // Errores permanentes: NO reintentar (Auth, Permisos, 404, Bad Request)
  if (status === 400 || status === 401 || status === 403 || status === 404) return false;
  if (message.includes('api key') || message.includes('permission_denied')) return false;

  // Errores transitorios: REINTENTAR
  if (status === 503 || status === 429 || status === 500 || status === 502 || status === 504) return true;
  if (message.includes('high demand') || message.includes('unavailable') || message.includes('resource_exhausted')) return true;

  return false;
}

async function generateContentWithRetry(params: any, maxRetries = 3) {
  let attempt = 0;
  let currentModel = params.model;

  while (true) {
    try {
      return await ai.models.generateContent({ ...params, model: currentModel });
    } catch (err: any) {
      attempt++;
      const isTransient = isTransientError(err);

      // Conmutación inmediata ante alta demanda si no estamos en fallback
      if (isTransient && currentModel !== FALLBACK_MODEL) {
        currentModel = FALLBACK_MODEL;
        continue;
      }

      if (attempt > maxRetries || !isTransient) throw err;

      // Espera exponencial: 1000ms * 2^(intento - 1) + jitter aleatorio (0 - 400ms)
      const baseDelay = 1000 * Math.pow(2, attempt - 1);
      const jitter = Math.floor(Math.random() * 400);
      await sleep(baseDelay + jitter);
    }
  }
}
```

---

## 5. Consumo Defensivo en el Cliente (Prevención de Error HTML/JSON)

El fallo común `SyntaxError: Unexpected token '<'` ocurre cuando `response.json()` se invoca sobre una respuesta HTML de pasarelas (Nginx/Cloud Run). La solución implementada en `src/App.tsx` asegura:

1. **Lectura segura de texto:** Se utiliza `await response.text()` para obtener el cuerpo sin asumir formato.
2. **Inspección de Content-Type:** Solo si `contentType.includes('application/json')` se procesa con `JSON.parse()`.
3. **Manejo elegante de caídas:** Si la respuesta es HTML o status $\ge 400$, se registra el detalle técnico en consola de servidor y se entrega al usuario el mensaje amigable estipulado.
