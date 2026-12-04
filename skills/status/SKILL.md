---
name: status
description: Muestra cómo va el estudio. Incluye la barra de progreso con el tiempo hecho y el que falta, el avance por tema, los puntajes, los repasos pendientes y la calibración de confianza. Usar con /study:status.
---

# Estado del estudio

Leé `../../references/state-files.md` (relativo al directorio base de esta skill) y después todos los archivos de `study/`. Si no existe `study/`, sugerí `/study:init`.

No hagas preguntas ni cuestionarios: es una vista de solo lectura. Usá el motor (ver "El motor" en `state-files.md`) en vez de hacer las cuentas:
- `study.py progress`: recalcula el encabezado de `plan.md` y, con Obsidian, el bloque "Avance" de `study/Inicio.md`. Es lo único que escribe.
- `study.py due`: los totales de la cola de repaso.
- `study.py calibration`: los aciertos por nivel de confianza.

Mostrá:

1. **Progreso general:** la `barra`, con el tiempo hecho, el total y lo que queda. Mostrá también el factor de ritmo: el actual (`f`), el inicial (`f_inicial`) y cuántas `mediciones` tiene, con la evolución de las últimas (`historial_f`, por ejemplo `1,67 → 1,92 → 1,85 → 1,82`). Si `f` es mayor que el inicial, el alumno estudia más despacio que la estimación por defecto; si es menor, más rápido. Agregá la fecha y el formato del examen, si están en `config.md`, solo como dato: no sugieras ritmos ni repartos por días.
2. **Avance por tema:** una barra por tema (de `temas`), más una línea por subtema con su estado (`[x]`, `[!]`, `[~]` o `[ ]`), sus minutos y su puntaje. Marcá los `[!]`.
3. **Lo que falta, por peso:** si quedan temas de peso alto sin estudiar, mencionalos con su tiempo estimado, para que el alumno decida qué priorizar.
4. **Repasos**, de `due`: cuántos están vencidos hoy (`vencidos`), cuántos vencen en los próximos 3 días (`proximos_3_dias`), cuántos con `⚠ falsa seguridad` (`falsa_seguridad`) y cuántos ya aprendidos (`aprendidos`).
5. **Calibración**, de `calibration`: el porcentaje de aciertos con cada nivel de confianza (1 a 4), e interpretalo en una línea según `lectura`:
   - `sobreestima`: con confianza 4 acierta menos del 90%, así que sobreestima lo que sabe.
   - `subestima`: con confianza 1 o 2 acierta más del 70%, así que sabe más de lo que cree.
   - `pocos datos todavía`: decilo y no saques conclusiones.
6. **Siguiente paso** recomendado, que normalmente es `/study:next`.

Que entre en una pantalla.
