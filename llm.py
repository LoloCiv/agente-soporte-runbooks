import logging
import os
import time
from typing import Protocol

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

log = logging.getLogger(__name__)

# Errores pasajeros de la API: esperamos y volvemos a intentar.
#   429: se pasó el límite de pedidos por minuto del plan gratis (ej.: 10 en flash-lite).
#   503: el modelo está saturado del lado de Google.
# Esto NO es el reintento por formato (ese está en asistente.py): acá la API ni respondió.
ERRORES_PASAJEROS = {429, 503}
ESPERA_API = 60       # segundos
INTENTOS_API = 3


class LLM(Protocol):
    def generar(self, system: str, user: str, schema: dict) -> str: ...


class GeminiLLM:
    def __init__(self, modelo: str | None = None):
        # Si no se pasa un modelo, se usa el del .env (GEMINI_MODEL).
        api_key = os.getenv("GEMINI_KEY")
        modelo = modelo or os.getenv("GEMINI_MODEL")
        if not api_key:
            raise RuntimeError("Falta definir GEMINI_KEY en el archivo .env.")
        if not modelo:
            raise RuntimeError("Falta definir GEMINI_MODEL en el archivo .env.")

        self.modelo = modelo                     
        self.client = genai.Client(               
            api_key=api_key,
            http_options={"api_version": "v1beta"},  
        )

    def generar(self, system: str, user: str, schema: dict) -> str:
        for intento in range(1, INTENTOS_API + 1):
            try:
                response = self.client.models.generate_content(
                    model=self.modelo,
                    contents=user,                          
                    config={
                        "system_instruction": system,      
                        "response_mime_type": "application/json",
                        "response_json_schema": schema,    
                        "temperature": 0.2
                    },
                )
                break
            except errors.APIError as error:  # ClientError (4xx) y ServerError (5xx) heredan de acá
                if error.code not in ERRORES_PASAJEROS or intento == INTENTOS_API:
                    raise  # otro error, o ya esperamos suficiente: que se vea
                log.warning("Gemini respondió %d: espero %ds y reintento", error.code, ESPERA_API)
                time.sleep(ESPERA_API)
        if response.text is None:
            raise RuntimeError("Gemini no devolvió texto.")
        return response.text


def crear_llm(modelo: str | None = None) -> LLM:
    proveedor = os.getenv("LLM_PROVIDER")
    if proveedor == "gemini":
        return GeminiLLM(modelo)
    raise RuntimeError(f"LLM_PROVIDER inválido: {proveedor!r}")
