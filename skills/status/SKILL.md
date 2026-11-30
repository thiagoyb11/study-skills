---
name: status
description: Muestra cómo va el estudio. Incluye la barra de progreso con el tiempo hecho y el que falta, el avance por tema, los puntajes, los repasos pendientes y la calibración de confianza. Usar con /study:status.
---

# Estado del estudio

Leé `../../references/state-files.md` (relativo al directorio base de esta skill) y después todos los archivos de `study/`. Si no existe `study/`, sugerí `/study:init`.

No hagas preguntas ni cuestionarios: es una vista de solo lectura. La única excepción: si `config.md` dice `obsidian: sí`, reescribí `study/Inicio.md` con los datos actualizados, siguiendo `../../references/obsidian.md`. Mostrá:

1. **Progreso general:** la barra, con el tiempo hecho, el total y lo que queda, calculados como indica "Tiempo y progreso" en `state-files.md`. Agregá la fecha y el formato del examen, si están en `config.md`, solo como dato: no sugieras ritmos ni repartos por días.
2. **Avance por tema:** una barra por tema, más una línea por subtema con su estado (`[x]`, `[!]`, `[~]` o `[ ]`), sus minutos y su puntaje. Marcá los `[!]`.
3. **Lo que falta, por peso:** si quedan temas de peso alto sin estudiar, mencionalos con su tiempo estimado, para que el alumno decida qué priorizar.
4. **Repasos:** cuántos están vencidos hoy, cuántos vencen en los próximos 3 días, cuántos con `⚠ falsa seguridad` y cuántos ya aprendidos.
5. **Calibración**, a partir de `log.md`: el porcentaje de aciertos con cada nivel de confianza (1 a 4). Interpretalo en una línea:
   - Confianza 4 con menos del 90% de aciertos: sobreestimás lo que sabés.
   - Confianza 1 o 2 con más del 70% de aciertos: sabés más de lo que creés.
6. **Siguiente paso** recomendado, que normalmente es `/study:next`.

Que entre en una pantalla.
