# Taller de agentes con Pydantic AI

La guía para impartir el taller está en
[`INSTRUCTOR_GUIDE.md`](INSTRUCTOR_GUIDE.md). Describe el recorrido por las
cinco fases y la relación entre este repositorio de referencia y la versión
incompleta para alumnos.

Proyecto incremental para construir un chatbot con persistencia y, posteriormente,
subagentes, herramientas de datos y guardarraíles.

## Idea fundamental de la fase 1

El modelo de lenguaje no conserva automáticamente la conversación entre
peticiones. En cada turno, la aplicación reconstruye el contexto a partir de
SQLite y se lo envía al agente:

```text
1. El usuario escribe un mensaje
2. FastAPI identifica al usuario y la conversación
3. SQLite devuelve el historial persistido
4. Pydantic AI recibe el mensaje nuevo y ese historial
5. El proveedor configurado genera una respuesta
6. La aplicación guarda el nuevo turno y el historial actualizado en SQLite
7. El frontend muestra la respuesta
```

Por tanto, en esta aplicación:

```text
SQLite = memoria persistente de la conversación
Pydantic AI = ejecución del agente en el turno actual
Proveedor LLM = modelo que recibe el contexto y genera la respuesta
```

La conversación no “vive dentro” del modelo. El modelo solo ve los mensajes que
la aplicación incluye en cada petición.

## Fase 1 — Chatbot básico con memoria

La primera aplicación es un chatbot web mínimo que:

- trabaja con usuarios de demostración aislados por URL;
- permite probar usuarios distintos mediante `/u/{user_id}`;
- permite crear y seleccionar conversaciones;
- permite borrar conversaciones;
- conserva el historial en SQLite;
- utiliza el historial persistido como `message_history` de Pydantic AI;
- tiene un frontend HTML, CSS y JavaScript sin framework.

La implementación completa y comentada de esta fase está en
[`stage_01_basic/README.md`](stage_01_basic/README.md).

## Ejecutar

Se recomienda utilizar [uv](https://docs.astral.sh/uv/):

```bash
uv sync
uv run uvicorn stage_01_basic.app.main:app --reload
```

Abrir <http://127.0.0.1:8000>.

Por ejemplo, se pueden abrir dos espacios de usuario independientes:

- <http://127.0.0.1:8000/u/julio>
- <http://127.0.0.1:8000/u/pepe>

El modelo se configura con `PYDANTIC_AI_MODEL`. La aplicación admite Gemini y
OpenAI mediante los identificadores de proveedor de Pydantic AI:

```env
# Gemini
GEMINI_API_KEY=...
PYDANTIC_AI_MODEL=google:gemini-3.1-flash-lite

# OpenAI
OPENAI_API_KEY=...
PYDANTIC_AI_MODEL=openai:gpt-4o-mini
```

Solo es necesario configurar las credenciales del proveedor elegido. No se
deben incluir claves reales en el repositorio.

```powershell
$env:GEMINI_API_KEY = "..."
$env:PYDANTIC_AI_MODEL = "google:gemini-3.1-flash-lite"
```

En la red corporativa puede ser necesario permitir temporalmente el certificado
interceptado por el proxy local:

```env
PYDANTIC_AI_INSECURE_SSL=true
```

Esta opción es solo para desarrollo y desactiva la verificación TLS del cliente
HTTP de Gemini. En un entorno normal debe permanecer en `false`.

La base de datos se crea automáticamente en `stage_01_basic/data/chatbot.db`.

## Fases del taller

Cada fase es una aplicación independiente y mantiene su propia estructura
didáctica. El alcance actual de cada una es:

- [`stage_01_basic/`](stage_01_basic/): un único agente conversacional, usuarios
  demo, conversaciones y memoria persistida en SQLite. No hay subagentes ni
  herramientas.
- [`stage_02_subagent_as_tool/`](stage_02_subagent_as_tool/): el orquestador
  delega chistes a un especialista como herramienta, recupera el control y
  redacta la respuesta final.
- [`stage_03_handoff/`](stage_03_handoff/): delegación, handoff bidireccional,
  `active_agent`, proyección de contexto y eventos técnicos. El agente de datos
  todavía es conceptual y no consulta ficheros.
- [`stage_04_subagents_with_tools/`](stage_04_subagents_with_tools/): mantiene
  los handoffs y añade JokeAPI, Text-to-SQL sobre dos Parquet locales, DuckDB,
  JOINs, límites de uso y eventos técnicos temporales durante el turno actual.
- [`stage_05_guardrails_observability_eval/`](stage_05_guardrails_observability_eval/):
  guardarraíl final con LLM, trazabilidad local e histórica consultable,
  visualizador de ejecuciones, dataset de evaluación y tests de regresión.

La stage 04 termina en las capacidades descritas en su README. No incluye un
router independiente, un agente de documentación/RAG, un agente de perfilado
de ficheros ni el sistema completo de guardarraíles y evaluación de la stage 05.

En todas las fases, el código de los agentes está dentro de
`app/agents/`. Las fases que tienen trazas o contexto multiagente utilizan
además `app/execution/`.
