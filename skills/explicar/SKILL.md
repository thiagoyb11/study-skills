---
name: explicar
description: Explica un tema de la materia que se está estudiando a partir del material del alumno, con ejemplos, comparaciones y las trampas típicas de examen. Usar con /estudio:explicar <tema> o cuando el alumno pide que le expliquen un tema para estudiar.
---

# Explicar un tema

Tema pedido: $ARGUMENTS. Si viene vacío, preguntá qué tema.

## Contexto
Leé `estudio.md` en la raíz de la carpeta. Si no existe, explicá igual a partir del material que encuentres y sugerí `/estudio:init` al final. Respondé en el idioma del alumno.

## Pasos
1. **Buscá en el material primero.** Arrancá por la fuente principal de `estudio.md` y después la teoría o práctica que corresponda. Usá la terminología, la notación y los ejemplos de la cátedra. Si algo no está en el material, aclaralo.
2. **Estructura de la respuesta:**
   - **En una línea:** la idea central.
   - **Conceptos clave**, con tablas cuando haya comparaciones (X vs Y).
   - **Ejemplo concreto**: código, un ejercicio resuelto o un caso, según la materia.
   - **Trampas de examen:** qué se confunde y cómo lo preguntarían, según el formato de `estudio.md`.
   - **Para recordar:** una regla o resumen de 1 o 2 líneas.
3. Si el tema aparece en un examen anterior, mencionalo ("esto lo tomaron así: …").
4. Si el tema está en "Fuera de alcance", avisalo antes de explicar.
5. Cerrá ofreciendo `/estudio:quiz <tema>` para practicarlo.

Que sea concreto, sin relleno.
