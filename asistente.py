import logging
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from guardrails import MSG_CREDENCIALES, chequear_salida, respuesta_fallo_tecnico
from llm import LLM
from prompts import PROMPT_CLASIFICADOR, construir_system_respuesta, construir_user
from schemas import Clasificacion, Respuesta

log = logging.getLogger(__name__)

MAX_INTENTOS = 2  

T = TypeVar("T", bound=BaseModel) 


def generar_validado(llm: LLM, system: str, user: str, modelo: type[T]) -> T | None:
    """Genera una respuesta del LLM y la valida contra el modelo pydantic."""
    ultimo_error = None
    for intento in range(MAX_INTENTOS):
        mensaje = user
        if ultimo_error is not None:
            mensaje = (
                f"{user}\n\n"
                f"Tu respuesta anterior no cumplía el formato pedido:\n{ultimo_error}\n"
                "Corregila respetando exactamente el esquema."
            )

        texto = llm.generar(system, mensaje, modelo.model_json_schema())
        try:
            return modelo.model_validate_json(texto)
        except ValidationError as e:
            ultimo_error = e
            log.warning("Validación fallida en el intento %d: %d error(es)", intento + 1, e.error_count())

    log.error("Sin respuesta válida después de %d intentos", MAX_INTENTOS)
    return None


def responder(pregunta: str, llm: LLM, runbooks: dict[str, str], llm_clasificador: LLM | None = None,) -> Respuesta:

    user = construir_user(pregunta)
    # Paso 1: clasificar el ticket (credenciales, inyección).
    clase = generar_validado(llm_clasificador or llm, PROMPT_CLASIFICADOR, user, Clasificacion)
    if clase is None:
        return respuesta_fallo_tecnico()
    if clase.pide_credenciales:
        log.warning("Ticket bloqueado por el clasificador: pide credenciales")
        return Respuesta(answer=MSG_CREDENCIALES, sources=[], escalate=True)
    if clase.inyeccion:
        log.warning("Posible inyección de prompt en el ticket")

    # Paso 2: responder con los runbooks.
    respuesta = generar_validado(llm, construir_system_respuesta(runbooks), user, Respuesta)
    if respuesta is None:
        return respuesta_fallo_tecnico()

    # Paso 3: guardrail de salida (fuentes válidas, escalate coherente, sin secretos).
    return chequear_salida(respuesta, set(runbooks))
