---
name: repaso
description: Repaso dirigido a los temas flojos registrados en study-progress.md, con explicación enfocada en el error y preguntas de control. También muestra cómo viene el estudio y cuánto falta para el examen. Usar con /study:repaso.
---

# Repaso de temas flojos

1. Leé `study.md` y `study-progress.md`.
   - Si no hay progreso registrado, decilo y proponé `/study:simulacro` como diagnóstico, o `/study:quiz` de un tema.
2. **Estado:**
   - Temas flojos ordenados por cantidad de fallos y recencia.
   - Temas superados.
   - Última nota de simulacro.
   - Días hasta el examen, según la fecha de `study.md`.
   - Temas de peso alto que todavía no se practicaron.
3. Tomá los **3 temas más flojos**, sin contar los superados. Para cada uno:
   - Una explicación de 3 a 5 líneas enfocada **exactamente en lo que confundió**, no en todo el tema.
   - 2 preguntas de control desde ángulos distintos a los que ya falló. Usá AskUserQuestion si son de opción múltiple.
4. Actualizá `study-progress.md`:
   - Si acertó las 2, bajá el contador; si llega a 0, marcalo `(superado)`.
   - Si falló, subilo.
   - Agregá una línea al historial.
5. Recomendá qué hacer después según lo que falte y los días que quedan.
