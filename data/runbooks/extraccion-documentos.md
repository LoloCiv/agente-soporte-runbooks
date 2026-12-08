# Runbook: Modelo de extracción de datos de documentos

## Qué hace
Recibe la foto de un documento de identidad o de una licencia de conducir y devuelve sus datos como texto estructurado: nombre, apellido, número de documento, fecha de nacimiento y fecha de vencimiento.

## Cómo se usa
- Endpoint: `POST /analisis-IA/documentos/extraer`.
- Una foto por pedido (frente o dorso), en JPG o PNG, de 5 MB como máximo.
- Cada campo devuelto incluye un nivel de confianza de 0 a 1.

## Síntomas habituales
- La respuesta vuelve con campos vacíos.
- Los campos vuelven con confianza menor a 0,5.

## Solución
### Campos vacíos
1. Verificar que la foto muestre el documento completo, con los cuatro bordes visibles.
2. Evitar reflejos: no sacar la foto con flash ni bajo una luz directa sobre el plástico.
3. Revisar que se haya mandado el lado correcto: algunos datos solo están en el frente.
4. Pasar la foto por el modelo de desenfoque (ver runbook "calidad-imagen"): una foto borrosa devuelve campos vacíos.

### Confianza baja
Tratar los campos con confianza menor a 0,5 como "a revisar": la integración debe pedirle al usuario que los confirme a mano en lugar de aceptarlos automáticamente.

## Privacidad
Las imágenes y los datos extraídos se eliminan de la plataforma a las 24 horas. Soporte no puede ver ni recuperar documentos procesados.

## Escalamiento
Si con fotos correctas los campos siguen vacíos para un tipo de documento puntual, derivar al equipo de Modelos (cola "ML-DOCS") indicando el tipo de documento y el ID de pedido, sin adjuntar la foto del documento.
