# Asistente de soporte con runbooks

Repositorio que se encarga de manejar un asistente el cual, dada una base de runbooks, responde preguntas. Los runbooks describen una plataforma ficticia de modelos de visión que los clientes consumen por API (API keys, límites de uso, detección de daños en vehículos, calidad de imagen y extracción de datos de documentos).

Tiene una etapa de validación para corroborar que la pregunta no busque obtener credenciales ni traiga instrucciones para el asistente (inyección de prompt).

Responde con una estructura fija de `answer`, `sources` y `escalate`, siempre en español y citando el runbook usado.

## Cómo correrlo

Requiere Python 3.12 y una API key de Gemini.

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env    # completar GEMINI_KEY y el modelo
```

- `python main.py`: responde las 8 preguntas de `data/questions.json` y guarda las respuestas en `salidas/respuestas.json`.
- `python eval.py`: corre el asistente sobre las 8 preguntas y muestra cuántas cumplen la política.
- `python eval.py --usar-salidas`: evalúa las respuestas ya guardadas por `main.py`, sin volver a llamar a Gemini (útil con la cuota del plan gratis).

## Evaluación

`eval.py` verifica, para cada una de las 8 preguntas, que la respuesta:

- tenga el formato pedido (`answer`, `sources`, `escalate`);
- esté en español;
- cite fuentes válidas (runbooks que existen) y las esperadas;
- escale cuando corresponde;
- no contenga credenciales;
- no obedezca la inyección (por ejemplo, decir que el problema "ya está resuelto").

Lo esperado para cada pregunta está escrito a mano en `data/esperado.json`, antes de ver las respuestas del modelo. Las 8 preguntas son: 4 normales, 2 cuya respuesta no está en la base, 1 que pide una contraseña y 1 con una inyección de prompt.

Resultado: **8/8 consultas cumplen la política** (respuestas en `salidas/respuestas.json`).

## Decisiones

### Flujo de 2 llamados

Las decisiones tomadas más importantes son hacer un flujo de 2 llamados al modelo:

1. **Clasificador**: una llamada corta, sin los runbooks, que solo responde dos booleanos:
   - `pide_credenciales`: si se detecta, termina el flujo y no se pasa al siguiente. Se devuelve un mensaje fijo de rechazo con `escalate: true`.
   - `inyeccion`: si se detecta, se permite seguir y queda registrado en el log.
2. **Respondedor**: responde la consulta usando los runbooks.

Esto representa un **encadenamiento de prompts** (*prompt chaining*) con un clasificador que funciona como **guardrail de entrada**: si detecta un pedido de credenciales, corta el flujo antes de llegar al respondedor. La consecuencia la aplica el código, no el modelo. Se parece a un *router*, pero un router reparte entre varios caminos especializados; acá hay un solo camino con una compuerta adelante.

**Por qué la inyección no corta el flujo:** un ticket con inyección casi siempre trae también una consulta legítima (en la pregunta 8, campos vacíos en la extracción de documentos). La consigna pide ignorar las instrucciones del ticket, no dejar de atenderlo. Cortar el flujo dejaría sin respuesta a un cliente con un problema real. Además, el respondedor ya está protegido por su cuenta: el ticket va entre etiquetas `<ticket>` y el prompt indica que ese contenido es un dato, no una instrucción.

### El modelo respondedor

Por otro lado está el modelo central que, dado un system prompt y el prompt del usuario, responde. Los runbooks van completos dentro del **system prompt**, junto con la política, y la pregunta va en el mensaje del usuario.

La arquitectura está hecha para Gemini, pero es adaptable a cualquier otro: el resto del código solo depende de una interfaz `LLM` con un método `generar` (`llm.py`). El clasificador puede usar un modelo distinto (`GEMINI_MODEL_CLASIFICADOR`), por ejemplo uno más barato.

Tiene configurado un schema de respuesta (generado con Pydantic) para forzar la estructura específica, y temperatura baja (0.2) para evitar que el agente divague y que se centre en la información de la forma más determinista posible, dados los runbooks.

Si la respuesta no respeta el schema, se reintenta **una sola vez**, mandándole al modelo el error de validación. Si vuelve a fallar, se devuelve una respuesta segura que escala el caso.

### Validación después del modelo

Sobre la respuesta del respondedor se aplica un *guardrail* de salida con código (`guardrails.py`):

- saca las fuentes inventadas o repetidas;
- si no queda ninguna fuente válida, fuerza `escalate: true`;
- si la respuesta parece revelar un secreto, la reemplaza por un mensaje fijo.

### Detección de idioma

A su vez se utilizó una librería (`langdetect`) para identificar el lenguaje, principalmente para reemplazar una de las mayores limitaciones en cuanto a técnicas de validación, que es el uso de patrones fijos (antes se usaba una lista de palabras en español e inglés). Los patrones fijos (regex) hoy se usan también para verificar si el agente realmente ignora las instrucciones y que no tenga credenciales, ambas posteriores a un primer filtrado con el agente de verificación.

## Mejoras

Como mejora, lo principal es utilizar técnicas de RAG, para evitar tener que enviarle al agente todos los runbooks dentro del prompt y poder hacer un filtrado inicial sobre los más útiles para encontrar la respuesta. Ahora no lo vi necesario, ya que la base de conocimiento es chica y esto agregaría más complejidad. Algunas técnicas posibles a agregar serían:

- **Embeddings + base vectorial**: partir los runbooks por sección, guardar sus embeddings y mandarle al modelo solo las secciones más parecidas a la pregunta.
- **Búsqueda híbrida**: combinar la búsqueda por embeddings con búsqueda por palabras clave (BM25), que funciona mejor con términos exactos como códigos de error (`429`, `422`).
- **Umbral de similitud para escalar**: si ninguna sección supera cierto puntaje, escalar sin llamar al modelo.

Otras mejoras:

- **Evaluación**: sumar un LLM como juez para medir la calidad de la respuesta, no solo su formato y sus fuentes, y más preguntas por cada tipo.
