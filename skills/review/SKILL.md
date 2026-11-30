---
name: review
description: Repaso dirigido. Toma los conceptos fallados (de la cola de repaso espaciado o del último examen), los agrupa por tema y subtema, re-explica cada error con el tutor y lo vuelve a evaluar, actualizando el repaso espaciado. Usar con /study:review [tema|subtema], después de un examen o cuando el alumno quiere reforzar lo que le cuesta.
---

# Repaso dirigido

Antes de empezar, leé estos archivos de `../../references/` (relativo al directorio base de esta skill):
- `state-files.md`
- `quiz-protocol.md`
- `tutor.md`

Después leé `study/plan.md`, `study/reviews.md` y las últimas filas de `study/log.md`.

Alcance: $ARGUMENTS. Puede ser un tema, un subtema o nada.

## 1. Elegir qué repasar
- **Con argumento:** los conceptos de la cola que pertenecen a ese tema o subtema, estén vencidos o no.
- **Sin argumento:**
  - Si el último registro de `log.md` es un examen, empezá por los conceptos fallados en ese examen.
  - Si no, usá los conceptos vencidos y, después, los de mayor prioridad.
- Si la cola está vacía, decilo y sugerí `/study:exam` como diagnóstico o `/study:quiz` sobre un tema.

**Agrupá por subtema** y mostrá el plan del repaso. Por ejemplo: "3 subtemas, 8 conceptos, ~15 min".

## 2. Para cada subtema del grupo
1. **Diagnóstico del error:** a partir de la fila en `reviews.md` (y del examen, si lo hubo), decí en una línea qué estaba confundiendo.
2. **Re-explicación enfocada,** de 3 a 6 líneas sobre exactamente ese error, no sobre todo el subtema. Seguí `tutor.md`: con falsa seguridad, empezá por "¿por qué pensabas que era X?". Indicá dónde releer: la sección de `study/lecturas/<id> - <título>.md` y la fuente original (archivo y página).
3. **Re-test:** 2 preguntas por concepto, desde ángulos distintos al original, con el formato de `quiz-protocol.md` y la confianza.
4. **Actualizar la cola** según las reglas de reaprendizaje sucesivo. Solo cuenta para la racha la **primera** de las 2 preguntas; la segunda es práctica. Así un concepto no avanza dos veces en el mismo día.

## 3. Cierre
- Resumen: conceptos repasados, cuántos salieron bien y cuándo vuelve cada grupo.
- Registrá en `log.md`.
- Si `config.md` dice `obsidian: sí`, reescribí `study/Inicio.md` y usá links a las secciones de las lecturas (ver `../../references/obsidian.md`).
- Si un subtema tiene 3 o más conceptos en la cola, sugerí releerlo entero: "el problema parece ser el subtema completo, no un detalle".
