---
name: status
description: Muestra cómo va el estudio. Incluye la barra de progreso con el tiempo hecho y el que falta, el avance por tema, los puntajes, los repasos pendientes y la calibración de confianza. Usar con /study:status.
---

# Estado del estudio

Leé `../../references/state-files.md` (relativo al directorio base de esta skill) y después todos los archivos de `study/`. Si no existe `study/`, sugerí `/study:init`.

No hagas preguntas ni cuestionarios: es una vista de solo lectura. Lo único que se escribe son los números del progreso: corré `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pace.py" progress`, que recalcula el encabezado de `plan.md` y, con Obsidian, el bloque "Avance" de `study/Inicio.md`. Usá su salida JSON en vez de hacer las cuentas. Mostrá:

1. **Progreso general:** la `barra`, con el tiempo hecho, el total y lo que queda. Mostrá también el factor de ritmo: el actual (`f`), el inicial (`f_inicial`) y cuántas `mediciones` tiene, con la evolución de las últimas (`historial_f`, por ejemplo `1,67 → 1,92 → 1,85 → 1,82`). Si `f` es mayor que el inicial, el alumno estudia más despacio que la estimación por defecto; si es menor, más rápido. Agregá la fecha y el formato del examen, si están en `config.md`, solo como dato: no sugieras ritmos ni repartos por días.
2. **Avance por tema:** una barra por tema (de `temas`), más una línea por subtema con su estado (`[x]`, `[!]`, `[~]` o `[ ]`), sus minutos y su puntaje. Marcá los `[!]`.
3. **Lo que falta, por peso:** si quedan temas de peso alto sin estudiar, mencionalos con su tiempo estimado, para que el alumno decida qué priorizar.
4. **Repasos:** cuántos están vencidos hoy, cuántos vencen en los próximos 3 días, cuántos con `⚠ falsa seguridad` y cuántos ya aprendidos.
5. **Calibración**, a partir de `log.md`: el porcentaje de aciertos con cada nivel de confianza (1 a 4). Interpretalo en una línea:
   - Confianza 4 con menos del 90% de aciertos: sobreestimás lo que sabés.
   - Confianza 1 o 2 con más del 70% de aciertos: sabés más de lo que creés.
6. **Siguiente paso** recomendado, que normalmente es `/study:next`.

Que entre en una pantalla.
