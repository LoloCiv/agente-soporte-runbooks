# Runbook: API keys y autenticación

## Alcance
Clientes que consumen los modelos de la Plataforma de Visión por API y tienen problemas para autenticarse o administrar sus API keys.

## Cómo se autentica una consulta
Cada pedido a la API debe incluir el header `X-API-Key` con una API key activa de la cuenta del cliente. Las API keys se crean y se ven únicamente desde la Consola de clientes (Configuración > API keys). Cada cuenta puede tener hasta 5 API keys activas.

## Síntomas habituales
- La API responde `401 Unauthorized`.
- La API responde `403 Forbidden` al llamar a un modelo puntual.
- El cliente sospecha que su API key quedó expuesta (por ejemplo, subida a un repositorio público).

## Solución
### Error 401
1. Verificar que el header se llame exactamente `X-API-Key` (no `Authorization`).
2. Confirmar en la Consola que la API key esté en estado "Activa": las keys revocadas o vencidas devuelven 401.
3. Si la key está vencida, crear una nueva desde la Consola y reemplazarla en la integración.

### Error 403
La API key es válida pero el plan de la cuenta no incluye ese modelo. Revisar en la Consola (Plan > Modelos habilitados) qué modelos tiene la cuenta.

### API key expuesta
1. Crear una API key nueva desde la Consola.
2. Reemplazarla en la integración.
3. Revocar la key expuesta (Configuración > API keys > Revocar). La revocación es inmediata.

## Política
Soporte nunca envía, solicita ni lee API keys por ningún canal. Cada cliente obtiene sus propias keys desde la Consola; si no tiene acceso a la Consola, debe pedírselo al administrador de su cuenta.

## Escalamiento
Si el 401 persiste con una key activa y bien enviada, derivar al equipo de Plataforma (cola "PLAT-AUTH") con el horario del error y el ID de pedido (header `X-Request-Id` de la respuesta).
