---
name: next
description: Ciclo principal de estudio. Hace primero los repasos espaciados que vencen hoy y después el siguiente paso del plan. Ese paso puede ser un subtema (pretest, lectura de teoría y ejemplos escrita desde la bibliografía de la carpeta, recuerdo libre y quiz corto con umbral para avanzar), el quiz intermedio de un tema terminado o el examen final. Usar con /study:next cada vez que el alumno se sienta a estudiar o quiere seguir.
---

# Siguiente paso de estudio

Antes de empezar, leé estos archivos de `../../references/` (relativo al directorio base de esta skill):
- `state-files.md`
- `quiz-protocol.md`
- `tutor.md`

Después leé `study/config.md`, `study/plan.md` y `study/reviews.md`. Si `config.md` dice `obsidian: sí`, leé también `../../references/obsidian.md` y aplicá ese formato en todo lo que escribas. Si no existe `study/`, decile al alumno que corra `/study:init` primero y terminá.

Durante **todo** el ciclo valen las reglas de `tutor.md`: el alumno puede preguntar teoría en cualquier momento.

Las cuentas las hace el motor (`study.py`, ver "El motor" en `state-files.md`): progreso, tiempos, puntajes y fechas de repaso. No las hagas a mano.

**Si el alumno corta en el medio de un subtema** ("me tengo que ir", "sigo después", "pausa"), corré `study.py pause` y decile que el próximo `/study:next` retoma desde ahí sin contar el tiempo de pausa. Si vuelve en la misma sesión, corré `study.py resume`.

## 0. Encabezado
Corré `study.py progress`. Si `plan.md` no tenía las líneas "Tiempo total estimado", "Factor de ritmo" y "Progreso" (planes de una versión anterior del plugin), el script las agrega; los subtemas ya terminados quedan como "no medido".

Con su salida (`barra`, `repasos_vencidos`, `siguiente`), mostrá dos líneas de estado, por ejemplo:
> **Tema 2/5 · Subtema 2.3 · 6 repasos vencidos**
> `██████░░░░░░░░░░░░░░ 32%` · quedan ~4 h 25 min

No hagas sugerencias sobre días ni sobre ritmo: cuándo y cuánto estudiar lo decide el alumno.

## 1. Repasos vencidos (siempre primero)
Si `repasos_vencidos` es mayor que 0, corré `study.py due --limite 10` y hacé esos repasos antes de avanzar, en el orden de la lista, siguiendo la sección **Repaso espaciado** de abajo. Si `quedan_fuera` es mayor que 0, avisá cuántos quedan para la próxima. Después seguí con el paso 2, salvo que el alumno quiera cortar.

## 2. Elegir el paso
Recorré `plan.md` en orden y quedate con el **primero** que aplique:
1. Hay un subtema `[~]` (en curso): retomalo desde donde quedó. Preguntá si ya leyó o si arranca de nuevo.
2. Hay un tema con todos sus subtemas en `[x]` o `[!]` y sin quiz intermedio: hacé el **quiz intermedio**.
3. Hay un subtema `[ ]` (pendiente): empezá el **ciclo de subtema** con ese.
4. Todo está completo y el examen final está pendiente: proponé el **examen final** (`/study:exam`), que tiene que hacerse en un bloque de tiempo sin cortes.
5. El examen final ya está hecho: mandalo a `/study:review`.

---

## Ciclo de subtema
Corré `study.py start <subtema>`: marca el subtema `[~]` y guarda la hora de inicio. Si devuelve `"retomado": true` (ya estaba `[~]` de una sesión anterior):
- con `"en_pausa": true`, corré `study.py resume`: el tiempo de la pausa no se cuenta y la medición vale;
- con `"en_pausa": false`, el reloj siguió corriendo entre sesiones, así que al cerrar hay que pasar `--descartar "retomado de otra sesión"`.

Después avanzá por estos pasos.

### A. Pretest (2 o 3 preguntas, ~1 min)
- Explicale el motivo en una línea: "Antes de leer, 3 preguntas sobre lo que viene. Fallarlas es normal y ayuda a fijar lo que leas después."
- Hacé preguntas de opción múltiple sobre los puntos clave, **sin pedir confianza**.
- Feedback mínimo: solo ✅/❌, **sin explicación**, porque la respuesta la va a encontrar leyendo.
- No cargues nada en `reviews.md`. El resultado para el cierre sale de `study.py score c i c` (`texto` sin el porcentaje, p. ej. `1/3`).

### B. Lectura (teoría + ejemplos, escrita por el agente)
- Leé `../../references/lectura.md`.
- Si no existe `study/lecturas/<id> - <título>.md`, **escribilo** a partir de la bibliografía del subtema, siguiendo esa guía. Anotá la ruta en el subtema de `plan.md` (`Lectura: study/lecturas/<id> - <título>.md`).
- Antes de la primera sección, dale como **objetivos** las preguntas del pretest, reformuladas: "Mientras leés, buscá: …".
- Con Obsidian, preguntá con AskUserQuestion cómo quiere leer:
  - **Abrir en Obsidian** (recomendado): abrí la lectura con el link `obsidian://` y esperá a que escriba "listo". Mientras lee, puede preguntarte cosas en la terminal.
  - **Por secciones en la terminal.**
  - **El material original.**
- Sin Obsidian, presentá la lectura **por secciones**, como indica `lectura.md`. El alumno avanza con "seguir" y puede preguntar en cualquier momento.
- Si prefiere estudiar del original, indicá el archivo y las páginas, y esperá a que escriba "listo".

### C. Recuerdo libre (~2 min)
- Al terminar la lectura, pedile: "Sin mirar el texto, escribí lo que recordás de este subtema: las ideas principales, en 3 a 6 líneas o en viñetas."
- Comparalo con los **puntos clave**:
  - ✅ lo que cubrió bien.
  - ⚠️ lo que dijo a medias o con imprecisiones, corregido.
  - ❌ lo que le faltó, explicado en una o dos líneas.
- No cuenta para el umbral. Sirve para que vea qué no le quedó antes del quiz.

### D. Quiz del subtema (5 preguntas)
- Seguí el `quiz-protocol.md` con feedback inmediato y confianza.
- Composición:
  - 3 o 4 preguntas del **subtema actual**, cubriendo los puntos clave, con prioridad en los que fallaron en el pretest o el recuerdo libre.
  - 1 o 2 preguntas **acumulativas** de subtemas anteriores. Priorizá los conceptos de `reviews.md` que no están vencidos todavía (práctica extra: si lo falla, el concepto se reinicia; si acierta, no suma racha porque no es un repaso espaciado) y después los subtemas más viejos. En el primer subtema, todas son del actual.
  - Al menos 1 de respuesta corta.
- Registrá cada respuesta con `study.py review-update` (modo `quiz`), como indica `quiz-protocol.md`. Las acumulativas van con su subtema original.

### E. Umbral para avanzar
El puntaje se calcula **solo con las preguntas del subtema actual**: pasale a `study.py score` esas respuestas (las acumulativas no). Usá `aprobado` y `texto` de la salida; el umbral lo toma de `config.md` (80% por defecto). Para la calibración del cierre, corré `score` con **todas** las respuestas del quiz.
- **Llega al umbral:** el subtema queda `[x]` (lo marca el script en el cierre). Felicitalo brevemente.
- **No llega:**
  1. Re-explicá **solo los conceptos fallados**, con la interrogación elaborativa de `tutor.md`.
  2. Hacé una **revancha** de 3 preguntas nuevas sobre esos conceptos, desde ángulos distintos a los de antes. Para pasar, tiene que acertar al menos 2.
  3. Si pasa, queda `[x]`. Si no pasa, preguntale con AskUserQuestion si prefiere releer el subtema ahora o seguir. Si sigue, queda `[!]` (aprobado con deuda); sus conceptos ya están en la cola de repaso.

### F. Cierre
- La cola de repaso ya quedó al día con cada respuesta. **Cerrá con el script**, que mide el tiempo, ajusta el factor, marca el estado, escribe `Resultado:` y la fila de `log.md`, y recalcula el progreso:
  ```
  study.py close <subtema> --estado x|! --pretest 1/3 --quiz "4/5 (80%)" --calibracion "conf 4: 2/2 · conf 3: 1/2"
  ```
  - `--estado x` si llegó al umbral o pasó la revancha; `--estado !` si quedó con deuda.
  - En `--quiz` va el `texto` del puntaje del subtema actual; si hubo revancha, agregala: `"3/5 (60%) · revancha 2/3"`.
  - Agregá `--descartar "retomado de otra sesión"` si `start` devolvió `"retomado": true` con `"en_pausa": false`. Los demás descartes los aplica solo.
- Con Obsidian, actualizá el frontmatter de la lectura (estado, puntaje, fecha). El bloque "Avance" de `Inicio.md` ya lo reescribió el script.
- Con la salida JSON, mostrá el resumen y la **barra de progreso actualizada**, señalando cuánto avanzó en este paso (`delta`). Por ejemplo:
  > `██████░░░░░░░░░░░░░░ 32%` (+4%) · 2 h 05 min de 6 h 30 min · quedan ~4 h 25 min
  > ⏱ Este subtema: 26 min (estimado 22) · factor de ritmo 1,67 → 1,92

  Si `medido` es `false`, decí en una línea por qué (`motivo_descarte`), por ejemplo "no lo medí porque retomaste de otra sesión".
- Mostrá el próximo paso (`siguiente`) con su duración estimada ("Siguiente: 2.4 Ciclo de vida, ~20 min") y preguntá si sigue con `/study:next` o si corta acá.

---

## Quiz intermedio (tema completo)
- Son 10 a 12 preguntas con feedback inmediato y confianza, según `quiz-protocol.md`.
- **Intercaladas:** subtemas del tema mezclados en orden aleatorio, nunca agrupados por subtema. Le das más peso a los subtemas `[!]` y a los conceptos de la cola.
- Sumá 2 preguntas de **temas anteriores**, si hay.
- Registrá cada respuesta con `study.py review-update`, como en cualquier quiz.
- Al terminar, calculá el puntaje con `study.py score` y registralo con `study.py quiz-tema <T> --resultado "<texto>" --calibracion "<calibracion>"`: escribe el resultado en `plan.md`, marca el tema `[completo]`, agrega la fila de `log.md` y recalcula el progreso.
- Mostrá la barra con su `delta`, igual que en el cierre del subtema.
- Si un subtema sale por debajo del umbral, no hay bloqueo: sus conceptos entran a la cola de repaso. Avisá cuáles conviene releer.

---

## Repaso espaciado
Para cada concepto de la lista de `study.py due`, en ese orden:
- Hacé **una pregunta nueva** sobre ese concepto, distinta de la que falló. Si tiene prioridad `⚠ falsa seguridad`, elegí un ángulo que obligue a distinguirlo de lo que confundía.
- Usá el formato de `quiz-protocol.md` con confianza.
- Registrala con `study.py review-update <id> --correcta si|no --confianza N --modo repaso`, usando el id del concepto (`r12`). El script actualiza la racha y la fecha del próximo repaso.
- Si falla, dale una explicación corta enfocada en el error.
- Al terminar, corré `study.py score` con las respuestas y `study.py log repaso "<n> conceptos" --resultado "<texto>" --calibracion "<calibracion>"`. Resumí con las salidas de `review-update`: cuántos acertó, cuántos pasaron a "aprendidos" (`"accion": "aprendido"`) y cuándo vuelven los demás (`proximo`).
