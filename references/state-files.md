# Archivos de estado (`study/`)

Todo el estado de una materia vive en `study/`, dentro de la carpeta de esa materia. Son archivos Markdown que el alumno puede leer y editar a mano. Antes de escribir uno, leé la versión actual y **actualizala sin perder datos**.

Fechas en formato `AAAA-MM-DD`. Usá la fecha de hoy del sistema.

`study/` es una carpeta visible a propósito: así Obsidian la indexa si se usa la integración (ver `obsidian.md`).

Además hay una **configuración global** del plugin, compartida por todas las materias, en `~/.config/study-skills/config.md`. Guarda si se usa Obsidian y dónde está la bóveda. El formato está en `obsidian.md`.

---

## `study/config.md`: la materia y el examen

```markdown
# <Materia> — <Examen>

## Examen
- Fecha: 2026-12-15
- Formato: opción múltiple en Moodle / desarrollo escrito / práctico / oral / mixto
- Cantidad de preguntas y duración: 20 preguntas, 30 min
- Escala: nota sobre 10, aprueba con 6
- Umbral para avanzar: 80%

## Obsidian
- obsidian: sí | no
- ruta en la bóveda: Desarrollo de Software   ← solo si obsidian: sí

## Temas (peso en el examen)
- T1 <Tema>: alto
- T2 <Tema>: medio

## Fuera de alcance
- <tema>: <por qué>

## Fuentes
- `<ruta>`: <tipo: resumen propio / teoría / práctica / examen anterior> — <notas, p. ej. "intento con 40%: respuestas no confiables">

## Notas
- <idioma, notación de la cátedra, qué le importa al profe…>
```

---

## `study/plan.md`: temas, subtemas y su estado

```markdown
# Plan

Tiempo total estimado: 6 h 30 min (lectura 4 h 10 min + actividades 2 h 20 min)
Progreso: ██████░░░░░░░░░░░░░░ 32% · 2 h 05 min de 6 h 30 min · quedan ~4 h 25 min

## T1. <Tema> — [en curso]
Quiz intermedio: — (o "2026-12-01 · 10/12 · 83%")

- [x] 1.1 <Subtema> (~12 min)
  - Fuente: `teoria/01-git.pdf` p. 3–8
  - Puntos clave: <idea 1>; <idea 2>; <idea 3>
  - Lectura: `study/lecturas/1.1 - <Subtema>.md`
  - Resultado: pretest 1/3 · quiz 5/5 (100%) · 2026-11-30
- [~] 1.2 <Subtema> (~10 min)
  - Fuente: `slides/git.pptx` diapositivas 12–20
  - Puntos clave: …
- [ ] 1.3 <Subtema> (~15 min)
  - …

## T2. <Tema> — [pendiente]
…

## Examen final
Estado: pendiente (o "2026-12-10 · 16/20 · 8,0")
```

Estados de un subtema:
- `[ ]` pendiente
- `[~]` en curso
- `[x]` aprobado (llegó al umbral)
- `[!]` aprobado con deuda: no llegó al umbral después de la revancha. Sus conceptos quedan en la cola de repaso.

### Tiempo y progreso
El plan se mide en **tiempo de estudio**, no en días. El alumno decide cuándo y cuánto estudia, así que nunca propongas un reparto por días ni un ritmo diario.

**Tiempo de cada paso del plan:**
| Paso | Tiempo |
|---|---|
| Subtema | los minutos de lectura estimados + **8 min** de actividades (pretest ~1, recuerdo libre ~2, quiz ~5) |
| Quiz intermedio | **10 min** por tema |
| Examen final | la duración del examen real según `config.md`, o **30 min** si no está |

- El **tiempo total** es la suma de todos los pasos. Se calcula en `init` y se recalcula cuando cambia el plan.
- El **progreso** es la suma de los pasos terminados dividida por el total:
  - Los subtemas `[x]` y `[!]` cuentan completos; `[~]` y `[ ]` no cuentan.
  - El quiz intermedio y el examen final cuentan cuando están hechos.
  - Los repasos espaciados **no** forman parte del total: son aparte y no mueven la barra.
- **Barra:** 20 caracteres, `█` para lo hecho y `░` para lo que falta, más el porcentaje y los tiempos. Por ejemplo: `██████░░░░░░░░░░░░░░ 32% · 2 h 05 min de 6 h 30 min · quedan ~4 h 25 min`.
- Las líneas "Tiempo total estimado" y "Progreso" de `plan.md` se actualizan **cada vez que se termina un paso del plan**.

Los **puntos clave** (3 a 5 por subtema) son el estándar con el que se evalúan el recuerdo libre y las preguntas. Cada uno tiene que ser una afirmación concreta, no un título.

---

## `study/lecturas/<id> - <título>.md`: texto de estudio de cada subtema

Es la teoría y los ejemplos que escribe el agente a partir de la bibliografía, la primera vez que se estudia el subtema. El formato y las reglas están en `lectura.md`. Las preguntas de los quizzes tienen que poder responderse con este texto.

---

## `study/reviews.md`: cola de repaso espaciado

Una fila por **concepto** (no por pregunta). Un concepto es una idea evaluable, como "diferencia entre fetch y pull" o "201 vs 200".

```markdown
# Repasos

| id | concepto | subtema | prioridad | racha | próximo | último resultado |
|---|---|---|---|---|---|---|
| r12 | fetch vs pull | 1.4 | ⚠ falsa seguridad | 0 | 2026-12-01 | ❌ conf 4 · 2026-11-30 |
| r13 | código 201 | 3.2 | normal | 1 | 2026-12-03 | ✅ conf 3 · 2026-11-30 |

## Aprendidos
| id | concepto | subtema | aprendido el |
|---|---|---|---|
```

### Cuándo entra un concepto a la cola
Entra según la clasificación de `quiz-protocol.md`:
- **Error con falsa seguridad** (incorrecta, confianza 3–4): entra con prioridad `⚠ falsa seguridad`.
- **Error** (incorrecta, confianza 1–2): prioridad `normal`.
- **Acierto frágil** (correcta, confianza 1–2): prioridad `frágil`.

Si el concepto ya estaba en la cola, se actualiza la fila existente en vez de duplicarla: la racha vuelve a 0, la prioridad pasa a la más grave y el próximo repaso es mañana. Las preguntas de **pretest no cargan nada** en la cola, porque fallarlas es esperable.

### Reaprendizaje sucesivo (intervalos)
Cuando se repasa un concepto:
- **Acierto sólido** (correcta, confianza 3–4): la racha sube 1 y el próximo repaso queda a:
  - racha 1 → +3 días
  - racha 2 → +7 días
  - racha 3 → **aprendido** (pasa a la tabla "Aprendidos")
- Cualquier otro resultado: la racha vuelve a 0 y el próximo repaso es **mañana**.

**Ajuste por la fecha del examen:** ningún repaso puede caer después del día anterior al examen. Si el intervalo se pasa, se acorta para que caiga como máximo ahí. Si el examen es en 3 días o menos, todos los intervalos pasan a ser de 1 día.

Un concepto está **vencido** cuando su fecha de próximo repaso es hoy o anterior. Orden para repasar: primero `⚠ falsa seguridad`, después `normal`, después `frágil`; dentro de cada grupo, el que lleva más tiempo vencido.

---

## `study/Inicio.md`: panel de la materia (solo con Obsidian)

El formato está en `obsidian.md`.

---

## `study/log.md`: historial

```markdown
# Historial

| fecha | actividad | alcance | resultado | calibración |
|---|---|---|---|---|
| 2026-11-30 | quiz subtema | 1.2 | 4/5 (80%) | conf 4: 2/2 ✅ · conf 3: 1/2 |
| 2026-11-30 | repaso | 6 conceptos | 5/6 | — |
```

La columna de **calibración** resume, para cada nivel de confianza, cuántas respuestas fueron correctas. `/study:status` la usa para decirle al alumno si está sobreestimando o subestimando lo que sabe.
