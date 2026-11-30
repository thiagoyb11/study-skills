---
name: config
description: Muestra o cambia la configuración global del plugin study, compartida por todas las materias. Sirve para activar o desactivar Obsidian y cambiar la ruta de la bóveda. También permite activar o desactivar Obsidian en la materia actual. Usar con /study:config.
---

# Configuración

Leé `../../references/obsidian.md` (relativo al directorio base de esta skill). Ahí están el formato de la configuración global y cómo encontrar las bóvedas.

1. Mostrá la configuración actual:
   - **Global** (`~/.config/study-skills/config.md`). Si no existe, decí que todavía no se configuró.
   - **De la materia actual** (`study/config.md`, sección Obsidian), si existe.
2. Preguntá con AskUserQuestion qué quiere cambiar:
   - **Obsidian global:** sí, no o preguntar en cada materia.
   - **Ruta de la bóveda:** ofrecé las bóvedas detectadas o la opción de escribirla en "Other". Verificá que tenga `.obsidian/` adentro.
   - **Obsidian en esta materia:** activar o desactivar.
3. Aplicá el cambio.
   - **Activar Obsidian en una materia que ya tiene `study/`:** primero verificá que la carpeta esté dentro de la bóveda (si no, seguí el procedimiento de `/study:init`). Después convertí lo existente al formato de `obsidian.md`:
     - Renombrá las lecturas a `<id> - <título>.md`.
     - Agregales el frontmatter.
     - Pasá los links y las citas a wikilinks.
     - Creá `study/Inicio.md`.
     - Antes de convertir, avisá cuántos archivos vas a modificar.
   - **Desactivar Obsidian en una materia:** cambiá `obsidian: no`. Los archivos quedan como están, porque siguen siendo Markdown válido.
4. Confirmá en una línea lo que quedó configurado.
