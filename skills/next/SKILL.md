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

## 0. Encabezado
Si `plan.md` no tiene las líneas "Tiempo total estimado", "Factor de ritmo" y "Progreso" (planes creados con una versión anterior del plugin), calculalas como indica "Tiempo, factor de ritmo y progreso" en `state-files.md` y agregalas antes de seguir. Los subtemas ya terminados quedan como "no medido".

Mostrá dos líneas de estado, por ejemplo:
> **Tema 2/5 · Subtema 2.3 · 6 repasos vencidos**
> `██████░░░░░░░░░░░░░░ 32%` · quedan ~4 h 25 min

No hagas sugerencias sobre días ni sobre ritmo: cuándo y cuánto estudiar lo decide el alumno.

## 1. Repasos vencidos (siempre primero)
Si hay conceptos vencidos en `reviews.md`, hacelos antes de avanzar, siguiendo la sección **Repaso espaciado** de abajo. Si hay más de 10, hacé los 10 más prioritarios y avisá cuántos quedan. Después seguí con el paso 2, salvo que el alumno quiera cortar.

## 2. Elegir el paso
Recorré `plan.md` en orden y quedate con el **primero** que aplique:
1. Hay un subtema `[~]` (en curso): retomalo desde donde quedó. Preguntá si ya leyó o si arranca de nuevo.
2. Hay un tema con todos sus subtemas en `[x]` o `[!]` y sin quiz intermedio: hacé el **quiz intermedio**.
3. Hay un subtema `[ ]` (pendiente): empezá el **ciclo de subtema** con ese.
4. Todo está completo y el examen final está pendiente: proponé el **examen final** (`/study:exam`), que tiene que hacerse en un bloque de tiempo sin cortes.
5. El examen final ya está hecho: mandalo a `/study:review`.

---

## Ciclo de subtema
Marcá el subtema como `[~]` en `plan.md`, guardá la hora de inicio (`Inicio:` con `date '+%Y-%m-%d %H:%M'`) y avanzá por estos pasos. Si el subtema ya estaba `[~]` de una sesión anterior, no cambies el inicio: esa medición se va a descartar.

### A. Pretest (2 o 3 preguntas, ~1 min)
- Explicale el motivo en una línea: "Antes de leer, 3 preguntas sobre lo que viene. Fallarlas es normal y ayuda a fijar lo que leas después."
- Hacé preguntas de opción múltiple sobre los puntos clave, **sin pedir confianza**.
- Feedback mínimo: solo ✅/❌, **sin explicación**, porque la respuesta la va a encontrar leyendo.
- No cargues nada en `reviews.md`.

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
  - 1 o 2 preguntas **acumulativas** de subtemas anteriores. Priorizá los conceptos de `reviews.md` que no están vencidos todavía (es un repaso gratis) y después los subtemas más viejos. En el primer subtema, todas son del actual.
  - Al menos 1 de respuesta corta.
- Las preguntas acumulativas se registran en `reviews.md` como cualquier otra, con su subtema original.

### E. Umbral para avanzar
El puntaje se calcula **solo con las preguntas del subtema actual**, contando los aciertos según `quiz-protocol.md`. El umbral está en `config.md` (80% por defecto).
- **Llega al umbral:** marcá el subtema `[x]` con el resultado y felicitalo brevemente.
- **No llega:**
  1. Re-explicá **solo los conceptos fallados**, con la interrogación elaborativa de `tutor.md`.
  2. Hacé una **revancha** de 3 preguntas nuevas sobre esos conceptos, desde ángulos distintos a los de antes. Para pasar, tiene que acertar al menos 2.
  3. Si pasa, marcá `[x]`. Si no pasa, preguntale con AskUserQuestion si prefiere releer el subtema ahora o seguir. Si sigue, marcá `[!]` (aprobado con deuda); sus conceptos ya están en la cola de repaso.

### F. Cierre
- Hacé el registro que pide `quiz-protocol.md`.
- Con Obsidian, actualizá el frontmatter de la lectura (estado, puntaje, fecha) y reescribí `study/Inicio.md`.
- **Medí el tiempo y ajustá el factor:** tomá la hora de fin con `date`, calculá el tiempo real y `r`, y aplicá la regla de descarte y la actualización de `f`, según "Tiempo, factor de ritmo y progreso" en `state-files.md`. Registralo en el subtema, en `log.md` y en la línea "Factor de ritmo".
- Recalculá el progreso con el `f` nuevo y actualizá las líneas "Progreso" y "Tiempo total estimado" de `plan.md`.
- Mostrá el resumen y la **barra de progreso actualizada**, señalando cuánto avanzó en este paso. Por ejemplo:
  > `██████░░░░░░░░░░░░░░ 32%` (+4%) · 2 h 05 min de 6 h 30 min · quedan ~4 h 25 min
  > ⏱ Este subtema: 26 min (estimado 22) · factor de ritmo 1,67 → 1,92

  Si la medición se descartó, decilo en una línea ("no lo medí porque retomaste de otra sesión").
- Mostrá el próximo paso con su duración estimada ("Siguiente: 2.4 Ciclo de vida, ~20 min") y preguntá si sigue con `/study:next` o si corta acá.

---

## Quiz intermedio (tema completo)
- Son 10 a 12 preguntas con feedback inmediato y confianza, según `quiz-protocol.md`.
- **Intercaladas:** subtemas del tema mezclados en orden aleatorio, nunca agrupados por subtema. Le das más peso a los subtemas `[!]` y a los conceptos de la cola.
- Sumá 2 preguntas de **temas anteriores**, si hay.
- Guardá el resultado en el encabezado del tema en `plan.md`, por ejemplo "Quiz intermedio: 2026-12-01 · 10/12 · 83%", y marcá el tema como `[completo]`.
- Actualizá el progreso y mostrá la barra, igual que en el cierre del subtema.
- Si un subtema sale por debajo del umbral, no hay bloqueo: sus conceptos entran a la cola de repaso. Avisá cuáles conviene releer.

---

## Repaso espaciado
Para cada concepto vencido, en el orden de prioridad que define `state-files.md`:
- Hacé **una pregunta nueva** sobre ese concepto, distinta de la que falló. Si tiene prioridad `⚠ falsa seguridad`, elegí un ángulo que obligue a distinguirlo de lo que confundía.
- Usá el formato de `quiz-protocol.md` con confianza.
- Actualizá la racha y la fecha del próximo repaso según las reglas de reaprendizaje sucesivo.
- Si falla, dale una explicación corta enfocada en el error.
- Al terminar, resumí: cuántos acertó, cuántos pasaron a "aprendidos" y cuántos vuelven mañana.
