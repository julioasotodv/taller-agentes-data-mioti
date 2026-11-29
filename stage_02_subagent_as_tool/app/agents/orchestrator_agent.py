from pydantic_ai import Agent

from .joke_agent import JokeOutput, joke_agent
from .model import build_model
from ..execution.trace import record_delegation


agent = Agent(
    build_model(),
    instructions=(
        "Eres el orquestador de un asistente conversacional amable y claro. "
        "Responde en español salvo que el usuario utilice otro idioma. "
        "Puedes responder directamente a preguntas generales. "
        "Cuando el usuario pida un chiste, utiliza siempre la herramienta "
        "ask_joke_specialist y usa el resultado del especialista en tu respuesta. "
        "Si no sabes algo, dilo explícitamente y no inventes información."
    ),
)


@agent.tool_plain
async def ask_joke_specialist(topic: str) -> JokeOutput:
    """Pide al especialista un chiste breve y limpio sobre el tema indicado."""
    record_delegation("joke_agent", topic)
    result = await joke_agent.run(
        f"Cuenta un chiste breve y limpio sobre este tema: {topic}"
    )
    return result.output
