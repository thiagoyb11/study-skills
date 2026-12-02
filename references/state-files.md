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

Tiempo total estimado: 6 h 30 min (lectura 4 h 10 min × factor + quizzes intermedios y examen)
Factor de ritmo: 1,82 (inicial 1,67 · 4 mediciones)
Progreso: ██████░░░░░░░░░░░░░░ 32% · 2 h 05 min de 6 h 30 min · quedan ~4 h 25 min

## T1. <Tema> — [en curso]
Quiz intermedio: — (o "2026-12-01 · 10/12 · 83%")

- [x] 1.1 <Subtema> (~12 min)
  - Fuente: `teoria/01-git.pdf` p. 3–8
  - Puntos clave: <idea 1>; <idea 2>; <idea 3>
  - Lectura: `study/lecturas/1.1 - <Subtema>.md`
  - Inicio: 2026-11-30 18:42
  - Resultado: pretest 1/3 · quiz 5/5 (100%) · 2026-11-30 · tiempo 26 min (est. 22) · r = 2,17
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

### Tiempo, factor de ritmo y progreso
El plan se mide en **tiempo de estudio**, no en días. El alumno decide cuándo y cuánto estudia, así que nunca propongas un reparto por días ni un ritmo diario.

**Las cuentas no se hacen a mano.** Las hace `scripts/pace.py`, que lee y escribe `plan.md`, `log.md` e `Inicio.md` siguiendo estas reglas y devuelve un resumen en JSON. Se corre desde la carpeta de la materia (la que contiene `study/`):

| Comando | Cuándo | Qué hace |
|---|---|---|
| `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pace.py" start <subtema>` | Al empezar el pretest | Marca el subtema `[~]` y guarda `Inicio:`. Si ya estaba `[~]` con inicio, no lo toca y devuelve `"retomado": true`. |
| `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pace.py" close <subtema> --estado x\|! --pretest 1/3 --quiz "4/5 (80%)" --calibracion "conf 4: 2/2 ✅ · conf 3: 1/2" [--descartar "motivo"]` | Al cerrar el subtema | Toma la hora de fin, mide el tiempo y `r`, aplica el descarte y la actualización de `f`, marca el estado, escribe `Resultado:` y la fila de `log.md`, y recalcula el progreso. |
| `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pace.py" progress` | Después de cualquier otro paso del plan (quiz intermedio, examen) o para mostrar el estado | Recalcula hecho, restante y total, y reescribe las tres líneas del encabezado de `plan.md` y el bloque "Avance" de `Inicio.md`. Con `--sin-escribir` solo calcula. |

Si `${CLAUDE_PLUGIN_ROOT}` no está definida, el script está en `../../scripts/pace.py` relativo al directorio base de la skill. La salida trae `pct`, `delta` (cuánto avanzó), `barra`, `f_antes`/`f_despues`, `tiempo_min`, `estimado_min`, `medido`, `motivo_descarte`, `temas`, `historial_f`, `repasos_vencidos` y `siguiente`: usala para el resumen en vez de recalcular. Si devuelve `{"error": …}`, mostralo y corregí el archivo antes de seguir.

Las reglas de abajo son la especificación del script. Sirven para entender y explicar los números, no para calcularlos.

#### Estimación por paso
| Paso | Tiempo estimado |
|---|---|
| Subtema | `minutos de lectura × f`, donde `f` es el **factor de ritmo** del alumno |
| Quiz intermedio | **10 min** por tema (fijo) |
| Examen final | la duración del examen real según `config.md`, o **30 min** si no está (fijo) |

#### Factor de ritmo `f`
`f` resume cuánto tarda el alumno en estudiar un subtema completo (pretest, lectura, recuerdo libre, quiz y revancha, incluidas las preguntas al tutor) por cada minuto de lectura estimada. Se aprende de las mediciones, como el peso de un modelo.

- **Valor inicial**, calculado en `init`: `f₀ = Σ(lectura + 8) / Σ lectura` sobre todos los subtemas. Son 8 min de actividades por subtema, así que con subtemas de 12 min da aproximadamente 1,67. Se redondea a 2 decimales.
- **Medición** (solo en subtemas):
  - Al empezar el pretest se guarda la hora de inicio en la línea del subtema (`pace.py start`): `Inicio: 2026-11-30 18:42`.
  - Al cerrar el subtema se toma la hora de fin (`pace.py close`). El tiempo real es la diferencia en minutos.
  - La medición observada es `r = tiempo real / minutos de lectura del subtema`.
- **Descartar la medición** (el factor no cambia y se anota "no medido") cuando:
  - el subtema se retomó en otra sesión (estaba `[~]` al empezar el `/study:next`; el script no lo puede saber, así que se pasa `--descartar "retomado de otra sesión"`), o pasaron más de 3 horas entre el inicio y el fin;
  - `r < 0,25·f` o `r > 4·f`: casi seguro quedó la sesión abierta o se salteó parte del subtema.
- **Actualización**, un paso pequeño hacia la observación:
  - `f ← f + α · (r − f)`
  - `α = max(0,15 ; 1/(n+1))`, donde `n` es la cantidad de mediciones válidas, contando esta.

  Es descenso por gradiente sobre el error cuadrático con una tasa de aprendizaje que decae: la primera medición mueve el factor un 50%, la segunda un 33%, la tercera un 25%, y a partir de la sexta queda fijo en 15%. Así se adapta rápido al principio y después no lo desestabiliza una sesión rara.
- Los quizzes intermedios y el examen final **no** actualizan `f`: miden otra cosa y tienen estimación fija.

#### Registro
- En el encabezado de `plan.md`: `Factor de ritmo: 1,82 (inicial 1,67 · 4 mediciones)`. Si la línea no existe, el script calcula `f₀` y la agrega.
- En el resultado del subtema: `· tiempo 26 min (est. 22) · r = 2,17`, o `· tiempo no medido`.
- En `log.md`: la medición (`r`) y el factor antes y después, en la columna "tiempo".

#### Progreso
- **Hecho:** suma del tiempo real de los pasos terminados. Si un paso no tiene medición, se usa su estimación.
- **Restante:** suma de las estimaciones de los pasos que faltan, con el `f` **actual**.
- **Total:** hecho + restante. **Progreso** = hecho / total.
- Los subtemas `[x]` y `[!]` cuentan como terminados; `[~]` y `[ ]` como restantes. El quiz intermedio y el examen final cuentan cuando están hechos.
- **Por tema:** el tiempo de un tema incluye sus subtemas **y su quiz intermedio** (10 min). Así, la suma de los temas más el examen final da el total. Un tema está completo en la barra cuando también tiene hecho el quiz intermedio. Los repasos espaciados **no** entran: son aparte y no mueven la barra.
- **Barra:** 20 caracteres, `█` para lo hecho y `░` para lo que falta, más el porcentaje y los tiempos. Por ejemplo: `██████░░░░░░░░░░░░░░ 32% · 2 h 05 min de 6 h 30 min · quedan ~4 h 25 min`.
- Las líneas "Tiempo total estimado", "Progreso" y "Factor de ritmo" de `plan.md` se actualizan **cada vez que se termina un paso del plan**. Cuando cambia `f`, cambia el restante: el total se va corrigiendo solo.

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

| fecha | actividad | alcance | resultado | calibración | tiempo |
|---|---|---|---|---|---|
| 2026-11-30 | subtema | 1.2 | 4/5 (80%) | conf 4: 2/2 ✅ · conf 3: 1/2 | 26 min (est. 22) · r 2,17 · f 1,67 → 1,92 |
| 2026-11-30 | repaso | 6 conceptos | 5/6 | — | — |
```

La columna de **calibración** resume, para cada nivel de confianza, cuántas respuestas fueron correctas. `/study:status` la usa para decirle al alumno si está sobreestimando o subestimando lo que sabe.
