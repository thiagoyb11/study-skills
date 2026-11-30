---
name: quiz
description: Quiz interactivo sobre un tema de la materia, una pregunta por vez, con corrección y explicación de cada opción. Registra los errores en estudio-progreso.md. Usar con /estudio:quiz <tema> [cantidad].
---

# Quiz interactivo

Argumentos: $ARGUMENTS. Primero el tema y opcionalmente una cantidad (por defecto 8). Sin tema, mezclá los temas de `estudio.md` según su peso.

## Preparación
- Leé `estudio.md`. Si no existe, sugerí `/estudio:init`, pero si el alumno quiere seguir igual, trabajá con el material de la carpeta.
- Leé el material del tema, empezando por la fuente principal.
- Si hay exámenes anteriores, imitá su estilo: largo del enunciado, tipo de distractores, uso de código o fórmulas.
- Leé `estudio-progreso.md` y cargá más preguntas sobre los subtemas flojos.
- Nada de lo que esté en "Fuera de alcance".

## Dinámica
- **Una pregunta por vez.**
- Opción múltiple con AskUserQuestion (2 a 4 opciones). Mezclá la posición de la correcta y no la marques.
- Si el examen real es de desarrollo, alterná con preguntas abiertas de respuesta corta, en texto libre.
- Variá el tipo de pregunta: conceptual, aplicación, "¿qué está mal?", "¿qué resultado da?" y verdadero/falso.
- Después de cada respuesta: ✅/❌, la respuesta correcta y **por qué cada distractor está mal**, en una línea cada uno.
- Si falla, la próxima pregunta ataca el mismo concepto desde otro ángulo.
- Cada pregunta tiene que tener una única respuesta correcta según el material. Si dudás de una, descartala.

## Al terminar
- Puntaje (x/n) y conceptos fallados.
- Actualizá `estudio-progreso.md` (crealo si no existe):
  - Temas flojos: sumá o incrementá el contador de fallos con la fecha de hoy.
  - Si un tema flojo salió bien 2 veces seguidas, marcalo `(superado)`.
  - Agregá una línea al historial.
- Sugerí el próximo paso: `/estudio:explicar` del concepto más fallado o `/estudio:repaso`.
