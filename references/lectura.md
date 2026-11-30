# Cómo escribir la lectura de un subtema

El agente **escribe el texto de estudio** de cada subtema: teoría más ejemplos. Lo saca de la bibliografía de la carpeta de trabajo, es decir, de las fuentes del subtema en `study/plan.md` y de las de `study/config.md`. El alumno estudia de este texto y el quiz se basa en él.

## Cuándo se escribe y dónde se guarda
- Se escribe **la primera vez** que el subtema llega a la lectura en `/study:next`, no en `init`. Así `init` es rápido y el texto usa la bibliografía actualizada.
- Se guarda en `study/lecturas/<id> - <título del subtema>.md`. Por ejemplo, el subtema 1.2 va en `study/lecturas/1.2 - Ramas y merge.md`.
- Si `config.md` dice `obsidian: sí`, seguí además `obsidian.md`: frontmatter, wikilinks, citas con link a la página del PDF y recuadros (callouts) en lugar de emojis.
- Si el archivo ya existe, se reutiliza; no se reescribe. Si el alumno lo pide ("rehacé la lectura"), se regenera.

## Fidelidad a la bibliografía
- **Leé las fuentes completas del subtema** (el rango de páginas o diapositivas del plan) antes de escribir. Si hay más de una fuente sobre lo mismo (por ejemplo, un resumen propio y las slides), integralas. Si se contradicen, priorizá la fuente principal de `config.md` y mencioná la diferencia.
- Usá la **terminología, la notación y las definiciones de la cátedra**. Cuando una definición es textual o casi, citala con la referencia: *(teoria/02.pdf, p. 14)*.
- **No inventes contenido que contradiga el material.** Si agregás algo que no está en la bibliografía para que se entienda mejor (una analogía, un contexto o un ejemplo propio), marcalo con 💡 *Complementario*.
- Todo **punto clave** del plan tiene que estar cubierto en el texto: el quiz va a evaluarlos.
- Si el material tiene huecos o errores evidentes, señalalos con ⚠️ en vez de copiarlos.

## Estructura del archivo

```markdown
# 1.2 <Subtema>
> Tema 1 · <Tema> · ~12 min · Fuentes: `teoria/01-git.pdf` p. 3–8, `resumen.pdf` §2.1

## <Sección 1>
<teoría: explicación clara, párrafos cortos>

### Ejemplo
<ejemplo concreto: código, cálculo, caso. Preferí los ejemplos del material; si no hay, creá uno y marcalo 💡>

## <Sección 2>
…

## <X vs Y>                 ← cuando haya conceptos que se confunden
| | X | Y |
|---|---|---|

## Errores comunes
- <lo que la gente confunde, sobre todo lo que suele aparecer en examen>
```

## Estilo
- **Extensión:** que se lea en el tiempo estimado del subtema, a unas 150 palabras por minuto. Un subtema de 12 minutos son entre 1500 y 1800 palabras, incluyendo los ejemplos. Es una explicación, no una transcripción: condensá lo repetitivo y desarrollá lo difícil.
- **De lo simple a lo complejo:** primero la idea central, después los detalles y por último los casos borde.
- **Al menos un ejemplo por sección importante.** En materias prácticas (código, matemática, ciencias), poné un **ejemplo resuelto paso a paso**, con el porqué de cada paso.
- Usá tablas para las comparaciones y bloques de código con resaltado.
- **No pongas un resumen ni una lista de "puntos clave" al final.** Después de la lectura viene el recuerdo libre, y un resumen le daría la respuesta servida.
- Escribí en el idioma del alumno.

## Cómo se presenta en la terminal
- Mostralo **por secciones**, no todo de una vez. Mostrá una sección y su ejemplo, y terminá el turno con una línea:
  > *Escribí "seguir" para la próxima sección (2/4), o preguntame lo que no entiendas.*
- Si el alumno pregunta algo, respondé como tutor (`tutor.md`) y después preguntá si sigue.
- Si el alumno prefiere verlo entero, mostralo todo junto. También puede abrir el archivo en su editor.
- Al final de la última sección, avisá que ahora viene el recuerdo libre y que no vuelva a mirar el texto.
