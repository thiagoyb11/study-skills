---
name: simulacro
description: Simulacro completo de examen con todos los temas, respetando el formato, la cantidad de preguntas y la escala del examen real según estudio.md. Sin feedback hasta el final; termina con la nota y el desempeño por tema. Usar con /estudio:simulacro.
---

# Simulacro de examen

## Armado
- Leé `estudio.md`. El formato, la cantidad de preguntas, la duración y la escala salen de ahí.
  - Si no existe, sugerí `/estudio:init`.
  - Si el alumno quiere seguir igual, usá por defecto 20 preguntas de opción múltiple con nota sobre 10.
- Repartí las preguntas entre los temas **proporcionalmente a su peso**.
- Si hay exámenes anteriores, calibrá el estilo y la dificultad con ellos, pero escribí **preguntas nuevas**: no copies.
- Nada de lo que esté en "Fuera de alcance".

## Dinámica
- Al empezar, avisá la cantidad de preguntas y el tiempo aproximado por pregunta del examen real.
- **Opción múltiple:** usá AskUserQuestion, de a 4 preguntas por llamada.
- **Desarrollo o ejercicios:** presentá los enunciados de a uno y el alumno responde en texto.
- **No des feedback durante el examen.**
- Si el alumno abandona, corregí lo que respondió hasta ahí.

## Corrección
- Nota en la escala del examen real.
- Tabla: n° | tema | tu respuesta | correcta | ✅/❌. En las de desarrollo, poné el puntaje parcial y qué faltó.
- Una explicación breve por cada error.
- Desempeño por tema y cuál conviene reforzar primero, teniendo en cuenta el peso y los días que faltan.
- Actualizá `estudio-progreso.md` con los temas flojos y una línea de historial con la nota.
