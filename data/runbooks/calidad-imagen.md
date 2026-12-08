# Runbook: Modelos de calidad de imagen (desenfoque y 360°)

## Qué hacen
- **Detección de desenfoque** (`POST /analisis-IA/calidad/blur`): indica si una foto está borrosa y devuelve un puntaje de nitidez de 0 a 100. Por debajo de 40 la foto se marca como "rechazada_por_blur".
- **Validación de 360°** (`POST /analisis-IA/calidad/360`): recibe la secuencia de fotos de un recorrido alrededor de un objeto e indica si el recorrido está completo o qué ángulos faltan.

## Síntomas habituales
- Muchas fotos vuelven como "rechazada_por_blur".
- La validación de 360° responde "recorrido_incompleto".

## Solución
### Fotos rechazadas por desenfoque
1. Pedir al usuario que sostenga el celular quieto y espere a que la cámara enfoque antes de sacar la foto.
2. Limpiar la lente de la cámara.
3. Evitar el zoom digital: acercarse físicamente al objeto.
4. Si la app captura frames de un video, tomar frames con poco movimiento.

### Recorrido de 360° incompleto
1. Revisar el campo "angulos_faltantes" de la respuesta: indica en qué sectores faltan fotos.
2. Se necesitan al menos 8 fotos repartidas de forma pareja alrededor del objeto, una cada 45° aproximadamente.
3. Mantener una distancia similar al objeto en todas las fotos.

## Escalamiento
Si fotos nítidas a simple vista reciben puntajes menores a 40 de forma sistemática, derivar al equipo de Modelos (cola "ML-CALIDAD") con el ID de pedido y las fotos.
