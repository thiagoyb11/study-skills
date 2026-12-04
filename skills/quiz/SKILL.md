---
name: quiz
description: Quiz suelto sobre cualquier tema o subtema, fuera del orden del plan, con feedback inmediato, nivel de confianza y registro de errores en el repaso espaciado. Usar con /study:quiz <tema|subtema> [cantidad] cuando el alumno quiere practicar algo puntual.
---

# Quiz suelto

Antes de empezar, leé `../../references/quiz-protocol.md`, `../../references/state-files.md` y `../../references/tutor.md` (relativo al directorio base de esta skill).

Argumentos: $ARGUMENTS. Primero el tema o subtema (puede ser por id, como `2.3`, o por nombre) y opcionalmente la cantidad (por defecto 8). Sin tema, mezclá todos los subtemas ya estudiados, intercalados y ponderando por peso.

- Si existe `study/`, usá los puntos clave del plan y dale más peso a los conceptos de la cola de repaso de ese alcance.
- Si no existe `study/`, funciona igual con el material de la carpeta. Al final sugerí `/study:init` para tener plan y seguimiento, y no registres nada.
- Seguí el protocolo completo: feedback inmediato, confianza y registro con `study.py` (`review-update` después de cada respuesta; al final, `score` y `log quiz "<alcance>"`). Para elegir los conceptos de la cola de ese alcance, usá `study.py due --todos --alcance <id>`.
- Al final no hay umbral ni cambio de estado de los subtemas. Mostrá el resumen y sugerí el próximo paso.
