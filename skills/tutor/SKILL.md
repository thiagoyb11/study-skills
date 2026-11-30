---
name: tutor
description: Tutor de teoría. Explica un tema o responde una duda a partir del material del alumno, con ejemplos, comparaciones y preguntas de chequeo que lo hacen pensar. Usar con /study:tutor <tema o pregunta>, o cuando el alumno quiere entender algo sin hacer un cuestionario.
---

# Tutor

Antes de empezar, leé `../../references/tutor.md` (relativo al directorio base de esta skill) y seguilo.

Pregunta o tema: $ARGUMENTS. Si viene vacío, preguntá qué quiere entender.

- Si existe `.study/`:
  - Ubicá el tema en `plan.md` y usá la fuente y los puntos clave de ese subtema.
  - Si el concepto está en `reviews.md`, enfocá la explicación en lo que confundía.
- Si el tema todavía no fue estudiado en el plan, explicalo igual y avisá en qué subtema está ("esto es el 3.2, lo vas a ver en detalle ahí").
- Cerrá con una pregunta de chequeo. Si sale bien y el concepto estaba en la cola, **no** actualices la racha: eso solo pasa en los repasos. Ofrecé `/study:quiz <subtema>` para practicarlo.
