# Archivos de estado (`study/`)

Todo el estado de una materia vive en `study/`, dentro de la carpeta de esa materia. Son archivos Markdown que el alumno puede leer y editar a mano. Los números los escribe `scripts/study.py` (ver abajo); lo demás lo escribe el agente: antes de modificar un archivo, leé la versión actual y **actualizala sin perder datos**.

Fechas en formato `AAAA-MM-DD`. Usá la fecha de hoy del sistema.

`study/` es una carpeta visible a propósito: así Obsidian la indexa si se usa la integración (ver `obsidian.md`).

Además hay una **configuración global** del plugin, compartida por todas las materias, en `~/.config/study-skills/config.md`. Guarda si se usa Obsidian y dónde está la bóveda. El formato está en `obsidian.md`.

---

## El motor: `scripts/study.py`

**Las cuentas no se hacen a mano.** Tiempos, factor de ritmo, progreso, puntajes, calibración y fechas del repaso espaciado los calcula `scripts/study.py`, que lee y escribe los archivos de `study/` y devuelve JSON. El agente decide qué preguntar, cómo explicar y cómo clasificar una respuesta abierta; el script lleva los números. Usá su salida para los resúmenes en vez de recalcular.

Se corre desde la carpeta de la materia (la que contiene `study/`). En los ejemplos, `study.py` abrevia `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/study.py"`; si `${CLAUDE_PLUGIN_ROOT}` no está definida, el script está en `../../scripts/study.py` relativo al directorio base de la skill. Si devuelve `{"error": …}`, mostralo y corregí la causa antes de seguir.

| Comando | Cuándo | Qué hace |
|---|---|---|
| `study.py start <subtema>` | Al empezar el pretest | Marca el subtema `[~]` (y su tema `[en curso]`) y guarda `Inicio:`. Si ya estaba `[~]`, no lo toca y devuelve `"retomado": true` y si quedó `"en_pausa"`. |
| `study.py pause` / `study.py resume` | Cuando el alumno corta o retoma en el medio de un subtema | Detiene o reanuda el reloj del subtema `[~]`. Las pausas se descuentan del tiempo medido. |
| `study.py score c4 c3 i4 c1 c2` | Al terminar cualquier cuestionario | Una respuesta por token: `c`/`i` (correcta/incorrecta) y la confianza (sin confianza en el pretest: `c i c`). Devuelve el puntaje para el umbral (`texto`, `pct`, `aprobado`), la `calibracion` lista para el log y la clasificación de cada una. |
| `study.py review-update "<concepto>" --correcta si\|no --confianza 1-4 [--subtema 1.2] [--modo quiz\|repaso]` | Después de cada respuesta registrable | Agrega o actualiza el concepto en `reviews.md` según las reglas de abajo. `--subtema` es obligatorio si el concepto es nuevo. |
| `study.py close <subtema> --estado x\|! --pretest 1/3 --quiz "4/5 (80%)" --calibracion "conf 4: 2/2 · conf 3: 1/2" [--descartar "motivo"]` | Al cerrar el subtema | Mide el tiempo activo y `r`, aplica el descarte y la actualización de `f`, marca el estado, escribe `Resultado:` y la fila de `log.md`, y recalcula el progreso. |
| `study.py quiz-tema T1 --resultado "10/12 (83%)" --calibracion "…"` | Al terminar un quiz intermedio | Escribe `Quiz intermedio:`, marca el tema `[completo]`, agrega la fila de `log.md` y recalcula el progreso. |
| `study.py examen --resultado "16/20 · 8,0" --calibracion "…"` | Al terminar el examen final (no el diagnóstico) | Completa "Examen final" en `plan.md`, agrega la fila de `log.md` y recalcula el progreso. |
| `study.py log <actividad> <alcance> --resultado … --calibracion …` | Cuestionarios que no son de un subtema, tema o examen final: repaso, quiz suelto, examen diagnóstico | Agrega una fila a `log.md`. |
| `study.py due [--limite 10] [--alcance 2.3\|T2] [--todos]` | Para elegir qué repasar o mostrar el estado | Lista los conceptos vencidos en el orden de repaso, con los totales de la cola (`vencidos`, `proximos_3_dias`, `falsa_seguridad`, `aprendidos`, `por_subtema`). Con `--todos` incluye los que no vencieron. |
| `study.py calibration` | En `/study:status` | Aciertos por nivel de confianza sumando todo `log.md`, con su `lectura` (sobreestima, subestima o pocos datos). |
| `study.py progress` | Al empezar `/study:next`, en `/study:status` y después de cualquier cambio | Recalcula hecho, restante y total, y reescribe las tres líneas del encabezado de `plan.md` y el bloque "Avance" de `Inicio.md`. Con `--sin-escribir` solo calcula. |

La salida de `close`, `quiz-tema`, `examen` y `progress` trae `pct`, `delta` (cuánto avanzó), `barra`, `temas`, `historial_f`, `repasos_vencidos` y `siguiente`; la de `close`, además, `f_antes`/`f_despues`, `tiempo_min`, `estimado_min`, `medido` y `motivo_descarte`.

Las reglas de este archivo son la especificación del script. Sirven para entender y explicar los números, no para calcularlos.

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
Quiz intermedio: — (o "2026-12-01 · 10/12 (83%)")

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

Los calcula `study.py` (ver "El motor" arriba).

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
  - Al empezar el pretest se guarda la hora de inicio en la línea del subtema (`study.py start`): `Inicio: 2026-11-30 18:42`.
  - Si el alumno corta en el medio, el reloj se pausa (`study.py pause`, que escribe `Pausa: <hora>`) y se reanuda al volver (`study.py resume`, que suma el tramo a `Pausado: N min`). Si se cierra en pausa, el reloj se detuvo al pausar.
  - Al cerrar el subtema se toma la hora de fin (`study.py close`). El **tiempo activo** es la diferencia en minutos menos lo pausado.
  - La medición observada es `r = tiempo activo / minutos de lectura del subtema`.
- **Descartar la medición** (el factor no cambia y se anota "no medido") cuando:
  - el subtema se retomó en otra sesión **sin haberse pausado** (`start` devolvió `"retomado": true` y `"en_pausa": false`; se pasa `--descartar "retomado de otra sesión"`). Si estaba en pausa, se reanuda y la medición vale;
  - el tiempo activo supera las 3 horas;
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

Si el concepto ya estaba en la cola, se actualiza la fila existente en vez de duplicarla: la racha vuelve a 0, la prioridad pasa a la más grave y el próximo repaso es mañana. Si ya estaba aprendido, vuelve a la cola con el mismo id. Las preguntas de **pretest no cargan nada** en la cola, porque fallarlas es esperable.

Todo esto lo hace `study.py review-update`: buscá el concepto por su id (`r12`) o por su texto (con Obsidian, compara el alias del wikilink) y, si es nuevo, pasá `--subtema`. Nombrá los conceptos de forma corta y estable ("fetch vs pull"), para que una misma idea no quede en dos filas.

### Reaprendizaje sucesivo (intervalos)
Cuando se repasa un concepto:
- **Acierto sólido** (correcta, confianza 3–4): la racha sube 1 y el próximo repaso queda a:
  - racha 1 → +3 días
  - racha 2 → +7 días
  - racha 3 → **aprendido** (pasa a la tabla "Aprendidos")
- Cualquier otro resultado: la racha vuelve a 0 y el próximo repaso es **mañana**.
- Solo un **repaso** (`--modo repaso`: `/study:next` paso 1 y `/study:review`) suma racha. Un acierto sólido en un quiz común no cambia la fila: sin espaciado no hay evidencia de retención. Un error en cualquier cuestionario sí la reinicia.
- Un concepto avanza **una vez por día** como máximo: un segundo acierto sólido el mismo día no suma.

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
| 2026-11-30 | subtema | 1.2 | 4/5 (80%) | conf 4: 2/2 · conf 3: 1/2 | 26 min (est. 22) · r 2,17 · f 1,67 → 1,92 |
| 2026-11-30 | repaso | 6 conceptos | 5/6 | conf 4: 4/4 · conf 2: 1/2 | — |
```

Las filas las escribe el script: `close`, `quiz-tema` y `examen` las agregan solos, y para el resto se usa `study.py log`. La columna de **calibración** resume, para cada nivel de confianza, cuántas respuestas fueron correctas, con el formato que devuelve `study.py score` (`conf 4: 2/2 · conf 3: 1/2`). `study.py calibration` la suma para que `/study:status` le diga al alumno si está sobreestimando o subestimando lo que sabe.
