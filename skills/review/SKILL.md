---
name: review
description: Repaso dirigido. Toma los conceptos fallados (de la cola de repaso espaciado o del último examen), los agrupa por tema y subtema, re-explica cada error con el tutor y lo vuelve a evaluar, actualizando el repaso espaciado. Usar con /study:review [tema|subtema], después de un examen o cuando el alumno quiere reforzar lo que le cuesta.
---

# Repaso dirigido

Antes de empezar, leé estos archivos de `../../references/` (relativo al directorio base de esta skill):
- `state-files.md`
- `quiz-protocol.md`
- `tutor.md`

Después leé `study/plan.md`, `study/reviews.md` y las últimas filas de `study/log.md`. Las cuentas las hace `study.py` (ver "El motor" en `state-files.md`).

Alcance: $ARGUMENTS. Puede ser un tema, un subtema o nada.

## 1. Elegir qué repasar
- **Con argumento:** `study.py due --todos --alcance <tema o subtema>` (`T2` o `2.3`): los conceptos de ese alcance, estén vencidos o no.
- **Sin argumento:**
  - Si el último registro de `log.md` es un examen, empezá por los conceptos fallados en ese examen (los que tienen ese día en "último resultado").
  - Si no, `study.py due --todos --limite 10`: primero los vencidos y después los de mayor prioridad.
- Si la cola está vacía (`en_cola` = 0), decilo y sugerí `/study:exam` como diagnóstico o `/study:quiz` sobre un tema.

**Agrupá por subtema** y mostrá el plan del repaso. Por ejemplo: "3 subtemas, 8 conceptos, ~15 min".

## 2. Para cada subtema del grupo
1. **Diagnóstico del error:** a partir de la fila en `reviews.md` (y del examen, si lo hubo), decí en una línea qué estaba confundiendo.
2. **Re-explicación enfocada,** de 3 a 6 líneas sobre exactamente ese error, no sobre todo el subtema. Seguí `tutor.md`: con falsa seguridad, empezá por "¿por qué pensabas que era X?". Indicá dónde releer: la sección de `study/lecturas/<id> - <título>.md` y la fuente original (archivo y página).
3. **Re-test:** 2 preguntas por concepto, desde ángulos distintos al original, con el formato de `quiz-protocol.md` y la confianza.
4. **Actualizar la cola** con `study.py review-update <id> --correcta si|no --confianza N --modo repaso`, solo con la **primera** de las 2 preguntas; la segunda es práctica y no se registra. El script además ignora un segundo avance el mismo día (`"accion": "sin cambios"`), por ejemplo si el concepto ya se repasó hoy en `/study:next`.

## 3. Cierre
- Resumen con las salidas de `review-update`: conceptos repasados, cuántos salieron bien, cuántos quedaron aprendidos y cuándo vuelve cada grupo (`proximo`).
- Registrá con `study.py score` (las respuestas registradas) y `study.py log repaso "<alcance>" --resultado "<texto>" --calibracion "<calibracion>"`.
- Corré `study.py progress`, que con Obsidian actualiza los repasos vencidos en `study/Inicio.md`.
- Si un subtema tiene 3 o más conceptos en la cola (`por_subtema` en la salida de `due`), sugerí releerlo entero: "el problema parece ser el subtema completo, no un detalle".
