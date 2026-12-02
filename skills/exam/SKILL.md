---
name: exam
description: Examen final largo con todos los temas, en el formato real del examen y sin feedback hasta el final. Al terminar da la nota y el desempeño por tema, guarda cada error con su tema y subtema, y ofrece un repaso dirigido. También sirve como diagnóstico antes de estudiar. Usar con /study:exam.
---

# Examen final

Antes de empezar, leé `../../references/state-files.md` y `../../references/quiz-protocol.md` (relativo al directorio base de esta skill). Después leé `study/config.md`, `study/plan.md` y `study/reviews.md`.

Si no existe `study/`, sugerí `/study:init` y terminá.

Si quedan subtemas sin estudiar, avisalo y preguntá si quiere hacerlo igual **como diagnóstico**. En ese caso, el resultado no se guarda como examen final en `plan.md`, solo en el log.

## Armado
- La cantidad de preguntas, el formato, la escala y la duración salen de `config.md`. Si no están, usá 20 preguntas de opción múltiple con nota sobre 10.
- **Distribución:** proporcional al peso de cada tema, cubriendo todos los subtemas que se pueda. Agregá 1 o 2 preguntas extra sobre los conceptos con `⚠ falsa seguridad` que estén en la cola.
- **Intercaladas:** los temas van mezclados al azar.
- Preguntas **nuevas**: no repitas las de los quizzes anteriores.

## Dinámica
- Al empezar, avisá cuántas preguntas son y cuánto tiempo hay por pregunta en el examen real, y pedile que lo haga sin mirar el material.
- **Opción múltiple:** dos pares pregunta + confianza por cada llamada a AskUserQuestion.
- **Desarrollo o respuesta corta:** de a una, en texto, y después la confianza.
- **Sin feedback durante el examen**, ni siquiera ✅/❌. Si el alumno pregunta teoría en el medio, respondé que se la contestás al final.
- Si quiere abandonar, corregí lo que haya respondido hasta ese momento.

## Corrección
1. **Nota** en la escala del examen real.
2. **Tabla:** n° | tema · subtema | tu respuesta | correcta | confianza | ✅/❌. En las de desarrollo, poné el puntaje parcial.
3. **Explicación breve de cada error**, agrupados por tema. Los errores con falsa seguridad van primero y marcados.
4. **Desempeño por tema**, en forma de barra o fracción, ordenado del peor al mejor.
5. **Calibración:** de las respuestas con confianza 4, qué porcentaje acertó, y lo mismo con la 3. Si la confianza 4 está por debajo del 90%, decile que está sobreestimando lo que sabe.

## Registro
- Cargá cada error y cada acierto frágil en `study/reviews.md`, con su concepto y subtema, según `state-files.md`.
- Agregá una fila en `study/log.md`.
- Si `config.md` dice `obsidian: sí`, actualizá `study/Inicio.md` (el bloque "Avance" lo reescribe `pace.py progress`) y usá links a las secciones de las lecturas (ver `../../references/obsidian.md`).
- Si no fue diagnóstico, completá la sección "Examen final" de `plan.md` (`Estado: 2026-12-10 · 16/20 · 8,0`) y corré `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pace.py" progress` para actualizar el progreso (debería llegar al 100%). No hagas la cuenta a mano.

## Ofrecer el repaso
Con AskUserQuestion, ofrecé:
- **Repaso dirigido ahora** de los temas con más errores (`/study:review`). Es la opción recomendada.
- Repasar más tarde.
- Repasar un tema específico.

Si elige repasar ahora, seguí directamente con el procedimiento de `/study:review`.
