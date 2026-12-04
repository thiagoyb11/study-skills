# Protocolo de cuestionarios

Todos los cuestionarios del plugin siguen estas reglas: pretest, quiz de subtema, intermedio, examen final, quiz suelto y repaso.

## Diseño de las preguntas
- **Fuente:** las preguntas salen de la lectura del subtema (`study/lecturas/<id> - <título>.md`), de los **puntos clave** en `study/plan.md` y de la bibliografía (las fuentes de `study/config.md`). No uses conocimiento genérico que contradiga a la cátedra.
  - En el quiz de un subtema, toda pregunta tiene que poder responderse con lo que el alumno leyó en esa lectura.
- **Única respuesta correcta.** Si dudás de que una pregunta tenga una sola respuesta defendible según el material, descartala.
- **Distractores creíbles:** errores que la gente realmente comete o conceptos vecinos que se confunden. Nada de opciones absurdas.
- **Estilo:** si hay exámenes anteriores entre las fuentes, imitá su largo, su tono y sus tipos de pregunta. No copies preguntas.
- **Variedad:** conceptual, aplicación a un caso, "¿qué está mal?", "¿qué resultado da?" (código, cálculo, situación) y verdadero/falso.
- **Mezcla de formatos:** la mayoría de opción múltiple, por comodidad, y alrededor de 1 de cada 5 de **respuesta corta**, porque producir la respuesta fija más que reconocerla. Si el examen real es de desarrollo, invertí la proporción.
- Nada de lo que esté en "Fuera de alcance".
- Cada pregunta se asocia a un **concepto** (la idea que evalúa) y a un **subtema** (el id del plan). Esa asociación no se le muestra al alumno, pero se usa para registrar.

## Formato interactivo (terminal)

### Opción múltiple
Usá la herramienta **AskUserQuestion**. En cada llamada van **dos preguntas**: la pregunta en sí y la de confianza.

1. **Pregunta:** el `header` es el número y el tema corto (p. ej. `P3 · Git`). Llevá de 2 a 4 opciones, con la posición de la correcta mezclada.
   - Nunca marques la correcta ni la pongas como "(Recommended)".
   - Si hay código, va dentro del texto de la pregunta.
2. **Confianza:** header `Confianza`, texto "¿Qué tan seguro estabas?", con estas 4 opciones en este orden:
   - `1 · Adiviné`: no tenía idea, elegí al azar.
   - `2 · Dudaba`: dudaba entre dos o más opciones.
   - `3 · Bastante seguro`: creo que es esa, con alguna duda menor.
   - `4 · Totalmente seguro`: lo sé, sin dudas.

Si en el pretest no se pide confianza, mandá solo la pregunta. En el examen final podés mandar dos pares por llamada (4 preguntas en total) para ir más rápido.

### Respuesta corta
Escribí la pregunta como texto normal y terminá el turno. El alumno contesta escribiendo. Después pedí la confianza con AskUserQuestion, usando solo la pregunta de confianza.

### Dudas en el medio
AskUserQuestion siempre agrega la opción "Other" con texto libre. Si el alumno escribe ahí una duda en vez de responder, **contestala como tutor** (ver `tutor.md`) y después volvé a hacer la misma pregunta. Si escribe una respuesta en texto libre, evaluala como respuesta.

## Clasificación de cada respuesta

| Resultado | Confianza | Clasificación | Va a la cola de repaso |
|---|---|---|---|
| Correcta | 4 | **Dominado** | No (en un repaso: suma racha) |
| Correcta | 3 | **Sabido** | No (en un repaso: suma racha) |
| Correcta | 1–2 | **Acierto frágil** | Sí, prioridad `frágil` |
| Incorrecta | 1–2 | **Error** | Sí, prioridad `normal` |
| Incorrecta | 3–4 | **Error con falsa seguridad** | Sí, prioridad `⚠ falsa seguridad` |

**Puntaje para el umbral:** cuentan como acierto las correctas con confianza 2, 3 o 4. Una correcta con confianza 1 (adivinada) **no cuenta** para el umbral, aunque sí se le muestra al alumno que acertó. `study.py score` aplica esta regla.

## Feedback

**Inmediato** (pretest, quiz de subtema, intermedio, quiz suelto y repaso), después de cada respuesta:
- ✅/❌ y la respuesta correcta.
- Por qué cada distractor está mal, en una línea cada uno.
- Si fue un **error con falsa seguridad**, decilo explícitamente: "Esto es lo más importante para corregir: estabas seguro y era otra cosa". Después explicá la diferencia con cuidado.
- Si fue un **error**, aplicá la interrogación elaborativa de `tutor.md`: antes de explicar, preguntá "¿por qué elegiste esa?". Hacelo una vez por cuestionario como máximo, para no frenar el ritmo. En los demás errores explicá directo.
- Si fue un **acierto frágil**: "Bien, pero adivinaste o dudabas. Lo vamos a volver a preguntar". Y una línea de explicación.

**Diferido** (examen final): no se da ningún feedback hasta terminar. Al final va todo junto.

## Registro

Los números los lleva `study.py` (ver "El motor" en `state-files.md`). No cuentes ni calcules fechas a mano.

**Después de cada respuesta** (salvo en el pretest), registrala en la cola de repaso:
```
study.py review-update "<concepto>" --correcta si|no --confianza <1-4> --subtema <id> [--modo repaso]
```
- `--modo repaso` solo en los repasos espaciados (`/study:next` paso 1 y `/study:review`). En los demás cuestionarios va el modo por defecto (`quiz`), que carga errores y aciertos frágiles pero no suma racha.
- En el examen final, como no hay feedback, registrá todas las respuestas al corregir.
- Si la salida dice `"accion": "agregado"` o `"vuelve a la cola"`, mencionalo en el resumen.

**Al terminar el cuestionario:**
1. Calculá el puntaje con `study.py score` y una respuesta por token, en orden: `c` o `i` y la confianza (`c4 i3 c1 …`). Las de respuesta corta van igual, según cómo las corregiste. Usá `texto`, `aprobado` y `calibracion` de la salida.
2. Registrá el resultado con el comando que corresponda: `close` (subtema), `quiz-tema` (quiz intermedio), `examen` (examen final) o `log` (repaso, quiz suelto, diagnóstico), pasando `--calibracion` tal como la devolvió `score`.
3. Mostrale al alumno un resumen de 3 a 5 líneas:
   - Puntaje.
   - Errores con falsa seguridad, si hubo.
   - Conceptos que entraron a la cola de repaso.
   - Qué sigue.
