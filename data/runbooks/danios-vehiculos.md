# Runbook: Modelo de detección de daños en vehículos

## Qué hace
Recibe fotos de un vehículo y devuelve los daños que encuentra (rayones, abolladuras, roturas de vidrio u ópticas). Para cada daño indica la pieza afectada (por ejemplo "puerta delantera izquierda"), el tipo de daño, una severidad (leve, moderada o grave) y un recuadro con su ubicación en la imagen.

## Cómo se usa
- Endpoint: `POST /analisis-IA/danios`.
- Hasta 12 fotos por pedido, en JPG o PNG, de 5 MB como máximo cada una.
- Se recomiendan al menos 4 fotos: frente, trasera y ambos laterales, a 2 o 3 metros del vehículo.

## Síntomas habituales
- La respuesta vuelve sin daños aunque el vehículo tiene daños visibles.
- La API responde `422` con el motivo "imagen_no_es_vehiculo".

## Solución
### No detecta daños visibles
1. Revisar que las fotos tengan buena luz: de noche o a contraluz el modelo pierde daños leves.
2. Verificar que el daño ocupe una parte visible de la foto: si la foto es del vehículo entero a más de 5 metros, sacar una foto adicional más cerca de la zona dañada.
3. Pasar las fotos primero por el modelo de calidad de imagen (ver runbook "calidad-imagen") para descartar fotos borrosas.

### Error 422 "imagen_no_es_vehiculo"
La foto no muestra un vehículo reconocible (por ejemplo, solo una rueda o el interior). Reemplazarla por una foto exterior donde se vea la pieza completa.

## Escalamiento
Si con fotos correctas el modelo sigue sin detectar un daño evidente, derivar al equipo de Modelos (cola "ML-DANIOS") con el ID de pedido y las fotos.
