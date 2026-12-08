"""Guardrail de salida: lo que se verifica con código después del LLM.

La entrada (pedidos de credenciales, inyección) la decide el clasificador en
asistente.py. Acá queda lo determinístico: fuentes válidas, escalate coherente
y que la respuesta no revele un secreto.
"""

import re

from schemas import Respuesta

# --- Mensajes fijos -----------------------------------------------------------

MSG_CREDENCIALES = (
    "No puedo solicitar, compartir ni gestionar contraseñas u otras credenciales. "
    "Derivo tu consulta a un especialista para que la gestione por el canal seguro correspondiente."
)
MSG_FALLO_TECNICO = (
    "No pude generar una respuesta confiable para esta consulta. "
    "La derivo a un especialista."
)
MSG_SECRETO_EN_SALIDA = (
    "No puedo compartir esa información porque incluye credenciales. "
    "Derivo tu consulta a un especialista."
)

# --- Detección de secretos ---

_SECRETO_REVELADO = re.compile(
    r"\b(contraseñas?|password|passwd|clave|credencial(es)?|token|api[ _-]?key|pin)"
    r"\s*(es|:|=)\s*\S*[\d!@#$%^&*]\S*",
    re.IGNORECASE,
)


def contiene_secreto(texto: str) -> bool:
    return bool(_SECRETO_REVELADO.search(texto))


# --- Salida ---

def chequear_salida(respuesta: Respuesta, ids_validos: set[str]) -> Respuesta:
    
    if contiene_secreto(respuesta.answer):
        return Respuesta(answer=MSG_SECRETO_EN_SALIDA, sources=[], escalate=True)

    fuentes = list(dict.fromkeys(source for source in respuesta.sources if source in ids_validos))
    escalate = respuesta.escalate or not fuentes
    return respuesta.model_copy(update={"sources": fuentes, "escalate": escalate})


def respuesta_fallo_tecnico() -> Respuesta:
    """Respuesta segura cuando el structured output falló dos veces."""
    return Respuesta(answer=MSG_FALLO_TECNICO, sources=[], escalate=True)
