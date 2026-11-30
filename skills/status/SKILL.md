---
name: status
description: Muestra cómo va el estudio. Incluye el avance del plan por tema, los puntajes, los repasos vencidos y pendientes, los días hasta el examen, el ritmo necesario y la calibración de confianza. Usar con /study:status.
---

# Estado del estudio

Leé `../../references/state-files.md` (relativo al directorio base de esta skill) y después todos los archivos de `study/`. Si no existe `study/`, sugerí `/study:init`.

No hagas preguntas ni cuestionarios: es una vista de solo lectura. La única excepción: si `config.md` dice `obsidian: sí`, reescribí `study/Inicio.md` con los datos actualizados, siguiendo `../../references/obsidian.md`. Mostrá:

1. **Examen:** fecha, días que faltan y formato.
2. **Avance del plan:** un árbol compacto de temas con barras de progreso, más una línea por subtema con su estado (`[x]`, `[!]`, `[~]` o `[ ]`) y su puntaje. Marcá los `[!]`.
3. **Ritmo:** subtemas que faltan contra días disponibles (dejando 1 o 2 días para el final), y cuántos subtemas por día hacen falta. Si no llega, sugerí qué priorizar según el peso de cada tema.
4. **Repasos:** cuántos están vencidos hoy, cuántos vencen en los próximos 3 días, cuántos con `⚠ falsa seguridad` y cuántos ya aprendidos.
5. **Calibración**, a partir de `log.md`: el porcentaje de aciertos con cada nivel de confianza (1 a 4). Interpretalo en una línea:
   - Confianza 4 con menos del 90% de aciertos: sobreestimás lo que sabés.
   - Confianza 1 o 2 con más del 70% de aciertos: sabés más de lo que creés.
6. **Siguiente paso** recomendado, que normalmente es `/study:next`.

Que entre en una pantalla.
