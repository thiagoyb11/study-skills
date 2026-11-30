---
name: init
description: Prepara una carpeta de estudio. Recorre el material (PDFs, apuntes, slides, exámenes viejos), detecta los temas y le pregunta al alumno el formato y la fecha del examen. Genera estudio.md, que usan las demás skills de estudio. Usar con /estudio:init al empezar a estudiar una materia o cuando cambia el material.
---

# Preparar la carpeta de estudio

El objetivo es escribir `estudio.md` en la raíz de la carpeta actual siguiendo la plantilla `templates/estudio.md` de este plugin (la estructura está más abajo). Todas las demás skills dependen de ese archivo.

Si `estudio.md` ya existe, leelo y actualizalo en vez de pisarlo: agregá el material nuevo y preguntá si cambió algo del examen.

## 1. Relevar el material
- Listá los archivos de estudio de forma recursiva: `.pdf`, `.md`, `.tex`, `.txt`, `.docx`, `.pptx`, `.ipynb` y código fuente. Ignorá `node_modules`, `.git` y los builds.
- Para cada archivo relevante, leé lo suficiente para saber qué cubre: el índice, los títulos y las primeras páginas. Para PDFs usá la herramienta Read con `pages`, o `pdftotext -layout` si está instalado. No hace falta leer todo.
- Clasificá cada archivo: resumen propio, teoría, práctica, examen anterior u otro.
- **Exámenes anteriores:** fijate si muestran la nota o si las respuestas están marcadas. Un intento con nota baja tiene respuestas poco confiables, así que anotalo. Usalos para inferir el formato del examen y el peso de cada tema.

## 2. Preguntar lo que no se puede inferir
Usá AskUserQuestion, en una sola tanda de hasta 4 preguntas. Saltá las que ya puedas responder con el material:
- Fecha del examen.
- Formato: opción múltiple, desarrollo escrito, práctico en máquina, oral o mixto.
- Temas que entran o no entran. Si hay material de años anteriores con temas que ya no se dan, preguntá cuáles.
- Cuál es la fuente principal, si hay varias que compiten.

## 3. Escribir `estudio.md`
Usá esta estructura:

```markdown
# <Materia> — <Examen>

## Examen
- Fecha / Formato / Duración y cantidad de preguntas / Escala

## Temas
1. <Tema> — <peso: alto/medio/bajo> — <subtemas clave>

## Fuera de alcance
## Material
- Fuente principal / Teoría / Práctica / Exámenes anteriores (con nota de confiabilidad)
## Notas
```

- Los temas tienen que ser concretos y salir del material, no genéricos. El peso se estima según cuánto aparecen en los exámenes anteriores y en el material.
- Creá también `estudio-progreso.md` si no existe:

```markdown
# Progreso

## Temas flojos
<!-- tema — qué confunde — fallos — última vez -->

## Historial
<!-- fecha — skill — tema — resultado -->
```

## 4. Cerrar
Mostrá un resumen de los temas detectados, cuántos días faltan para el examen y un plan sugerido. Por ejemplo: arrancar con `/estudio:simulacro` como diagnóstico y después `/estudio:repaso`.
