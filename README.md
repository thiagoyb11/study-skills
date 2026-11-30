# study-skills

Skills para estudio asistido por agentes de IA.

Plugin de [Claude Code](https://claude.com/claude-code) para estudiar **cualquier materia** con tu propio material: apuntes, PDFs de la cátedra y exámenes anteriores.

> *Claude Code plugin for studying any subject from your own materials: explanations, quizzes, mock exams, exercises, flashcards and spaced review of weak topics. Skills are written in Spanish but answer in your language.*

## Instalación

Dentro de Claude Code:

```
/plugin marketplace add thiagoyb11/study-skills
/plugin install estudio@study-skills
```

## Uso

1. Abrí Claude Code en la carpeta de la materia, donde tengas los PDFs, apuntes y exámenes.
2. Corré `/estudio:init`. Revisa el material, te hace algunas preguntas (fecha, formato del examen, qué entra) y genera `estudio.md`.
3. Estudiá:

| Comando | Qué hace |
|---|---|
| `/estudio:init` | Arma `estudio.md` con los temas, el peso de cada uno, el material, el formato del examen y lo que no entra |
| `/estudio:explicar <tema>` | Explica el tema con tu material: conceptos, ejemplo, trampas de examen |
| `/estudio:quiz <tema> [n]` | Preguntas de a una, con corrección y por qué cada opción incorrecta está mal |
| `/estudio:simulacro` | Examen completo en el formato real, sin feedback hasta el final, con nota y desempeño por tema |
| `/estudio:ejercicios <tema>` | Ejercicios de respuesta abierta: encontrar el error, predecir el resultado, resolver. Corrige el razonamiento |
| `/estudio:flashcards <tema>` | Rondas rápidas para memorizar; repite las que fallás |
| `/estudio:repaso` | Ataca tus temas flojos y te muestra cómo venís y cuántos días faltan |

### Flujo recomendado

```
/estudio:init  →  /estudio:simulacro (diagnóstico)  →  /estudio:repaso + /estudio:quiz de los temas flojos  →  /estudio:simulacro
```

## Cómo funciona

- **`estudio.md`** es la configuración de cada materia: temas con su peso, rutas al material, formato y fecha del examen, y lo que no entra. Lo genera `init`, pero podés editarlo a mano. Hay una plantilla en [`templates/estudio.md`](templates/estudio.md).
- **`estudio-progreso.md`** guarda lo que vas fallando. `quiz`, `simulacro`, `ejercicios` y `flashcards` escriben ahí, y `repaso` lo usa para insistir en lo que te cuesta hasta que lo superes.
- Las preguntas se basan en **tu material**, no en conocimiento genérico. Si tenés exámenes anteriores, se usan para copiar el estilo y estimar el peso de los temas, nunca para copiar preguntas.

Los dos archivos quedan en la carpeta de la materia, así que cada materia tiene su propio progreso.

## Contribuir

Issues y PRs bienvenidos. Cada skill es un `SKILL.md` en `skills/<nombre>/`.

## Licencia

MIT
