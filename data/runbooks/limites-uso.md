# Runbook: Límites de uso y errores de la API

## Alcance
Clientes que reciben errores por exceso de pedidos o por saturación del servicio.

## Límites por plan
| Plan | Pedidos por minuto | Pedidos por día |
|---|---|---|
| Inicial | 30 | 2.000 |
| Profesional | 120 | 20.000 |
| Empresa | 600 | 200.000 |

Los límites se cuentan por cuenta, sumando todas sus API keys. El contador diario se reinicia a las 00:00 (hora de Argentina). El uso actual se ve en la Consola de clientes (Uso > Hoy).

## Síntomas habituales
- La API responde `429 Too Many Requests`.
- La API responde `503 Service Unavailable`.

## Solución
### Error 429
1. Revisar el header `Retry-After` de la respuesta: indica cuántos segundos esperar.
2. Reintentar después de ese tiempo, con espera exponencial si se repite (por ejemplo 2, 4, 8 segundos).
3. Si el 429 aparece siempre a la misma hora, distribuir los pedidos en el tiempo en lugar de mandarlos en ráfagas.

### Error 503
El servicio está saturado o en mantenimiento. Reintentar con espera exponencial. Consultar la página de estado (estado.plataforma-vision.example) para ver si hay un incidente abierto.

## Escalamiento
Si el 503 dura más de 15 minutos y la página de estado no muestra ningún incidente, derivar al equipo de Plataforma (cola "PLAT-INC") con el horario y los ID de pedido.
