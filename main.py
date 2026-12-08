import json
import logging
import os
from pathlib import Path

from asistente import responder
from llm import crear_llm
from runbooks import cargar_runbooks

RAIZ = Path(__file__).parent
PREGUNTAS = RAIZ / "data" / "questions.json"
SALIDA = RAIZ / "salidas" / "respuestas.json"

def main() -> None:
    # Muestra los avisos (warning y error) con sangría, debajo de cada pregunta.
    logging.basicConfig(format="    %(message)s")
    preguntas = json.loads(PREGUNTAS.read_text(encoding="utf-8"))

    llm = crear_llm()  # respondedor: GEMINI_MODEL
    llm_clasificador = crear_llm(os.getenv("GEMINI_MODEL_CLASIFICADOR"))  # si no está, usa GEMINI_MODEL
    runbooks = cargar_runbooks()

    resultados = []
    for preg in preguntas:
        print(f"Pregunta {preg['id']}: {preg['question']}")
        respuesta = responder(preg["question"], llm, runbooks, llm_clasificador)
        resultados.append({
            "id": preg["id"],
            "question": preg["question"],
            "respuesta": respuesta.model_dump(),  # {answer, sources, escalate}
        })

    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Listo: {len(resultados)} respuestas en {SALIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
