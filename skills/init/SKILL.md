---
name: init
description: Prepara una materia para estudiar. Recorre el material (PDFs, presentaciones, apuntes, exámenes viejos), pregunta la fecha y el formato del examen, y divide todo en temas y subtemas de 10 a 15 minutos de lectura. Si se elige, integra todo con Obsidian; la primera vez pregunta la bóveda y la guarda en una configuración global. Genera la carpeta study/ que usa el resto del plugin. Usar con /study:init al empezar una materia o cuando se agrega material.
---

# Preparar la materia

Antes de empezar, leé `../../references/state-files.md` (relativo al directorio base de esta skill). Ahí están los formatos exactos de los archivos que vas a crear.

## 0. Configuración global y Obsidian
Leé `~/.config/study-skills/config.md`. El formato está en `../../references/obsidian.md`.

- **Si no existe** (es la primera vez que se usa el plugin):
  1. Buscá las bóvedas de Obsidian como indica `obsidian.md`.
  2. Preguntá con AskUserQuestion: "¿Querés usar Obsidian para leer las lecturas y ver tu avance?". Las opciones son:
     - **Sí**, con cada bóveda encontrada como opción (hasta 3). Si es una sola, la opción es "Sí, en <ruta>".
     - **Sí, en otra bóveda**: el alumno escribe la ruta en "Other".
     - **No**.
     - **Preguntame en cada materia**.
  3. Creá el archivo con la respuesta. Avisá que se cambia con `/study:config`.
- **Si `obsidian: preguntar`**, preguntá solo si quiere usar Obsidian para esta materia.

Si para esta materia se usa Obsidian, chequeá que la carpeta actual esté **dentro de la bóveda**:
- **Está adentro:** anotá la ruta relativa a la bóveda.
- **No está adentro:** preguntá con AskUserQuestion:
  - **Mover la materia a la bóveda.** Proponé el destino `<vault>/<nombre de la carpeta>` y confirmalo con el alumno antes de mover. Movela con `mv`. Después decile que cierre Claude Code y lo abra en la nueva ruta para seguir con `/study:init`, y **terminá acá**.
  - **No usar Obsidian para esta materia.** Seguí con Markdown común.

Si Obsidian queda activo, leé `../../references/obsidian.md` y aplicá su formato en todos los archivos que escribas.

## Material ya inicializado
Si `study/` ya existe, **no lo pises**. Detectá qué material es nuevo, agregá sus temas y subtemas al plan sin tocar los estados ni los resultados que ya hay, y preguntá si cambió algo del examen.

## 1. Relevar el material
- Listá los archivos de estudio de forma recursiva: `.pdf`, `.pptx`, `.key`, `.docx`, `.md`, `.tex`, `.txt`, `.ipynb` y código. Ignorá `.git`, `node_modules`, `study/` y los builds.
- Clasificá cada archivo:
  - **Resumen propio:** apunte del alumno.
  - **Teoría:** apunte o slides de la cátedra.
  - **Práctica:** guías de ejercicios.
  - **Examen anterior.**
  - **Otro.**
- **Exámenes anteriores:** fijate si muestran la nota o las respuestas marcadas. Un intento con nota baja tiene respuestas poco confiables, así que anotalo en Fuentes. Usá los exámenes para inferir el formato y qué temas pesan más.

## 2. Preguntar lo que no se puede inferir
Hacé una sola tanda de preguntas con AskUserQuestion, de hasta 4, y saltá las que ya puedas responder con el material:
- Fecha del examen.
- Formato: opción múltiple, desarrollo, práctico, oral o mixto.
- Qué temas entran. Preguntalo si hay material que parece de otro año o de otro parcial.
- Si hay varias fuentes que cubren lo mismo (resumen propio y slides, por ejemplo), cuál es la que va a leer.

## 3. Dividir en temas y subtemas
- **Tema:** una unidad grande, como un capítulo, un archivo de teoría o una unidad del programa. Conviene que tenga de 2 a 6 subtemas.
- **Subtema:** un bloque coherente de **10 a 15 minutos de lectura**, que es solo una estimación. Cortá en títulos o secciones del material, nunca a la mitad de una idea.

### Estimar el tiempo de lectura
- **Texto técnico:** unas 150 palabras por minuto, así que un subtema tiene entre 1500 y 2200 palabras. Para contar palabras por rango de páginas: `pdftotext -f <desde> -l <hasta> -layout <archivo> - | wc -w`. Si no está `pdftotext`, usá la herramienta Read con `pages` y estimá.
- **Presentaciones:** entre 1 minuto (diapositiva liviana) y 2 minutos (densa o con código) por diapositiva, así que un subtema tiene de 8 a 15 diapositivas. En un `.pptx`, contá con `unzip -l <archivo> | grep -c 'ppt/slides/slide[0-9]*.xml'` y leé los títulos.
- Si un tema tiene mucho código o fórmulas, achicá el bloque.

### Cada subtema lleva
- La **fuente exacta**: archivo y rango de páginas o diapositivas.
- **3 a 5 puntos clave**: afirmaciones concretas que el alumno tiene que poder explicar después de leer. Para escribirlos, leé el contenido real del bloque, no solo el título.

### Orden y alcance
- Ordená los temas y subtemas según el orden del material, respetando las dependencias (lo básico primero).
- Excluí lo que esté fuera de alcance.

Si el material es muy grande (más de unas 150 páginas), podés leer cada archivo por partes. No hace falta leer todo palabra por palabra, pero sí lo suficiente para que los puntos clave sean fieles.

## 4. Escribir los archivos
- `study/config.md`
- `study/plan.md`, con todos los subtemas en `[ ]`. Las líneas del encabezado (tiempo total estimado, factor de ritmo inicial y barra en 0%) no las calcules: escribí el plan sin ellas y después corré `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/pace.py" progress`, que las agrega. Si el plan ya existía, el mismo comando recalcula el total con los subtemas nuevos.
- `study/reviews.md` y `study/log.md`, vacíos y con sus encabezados.
- La carpeta `study/lecturas/` queda vacía: el texto de cada subtema lo escribe `/study:next` cuando llega a ese subtema.
- **Con Obsidian:**
  - En `config.md`, agregá `obsidian: sí` y `ruta en la bóveda: <ruta relativa>`.
  - Creá `study/Inicio.md` según `obsidian.md`.
  - En el plan, escribí las fuentes como links con la página.

## 5. Mostrar el plan
- El árbol de temas y subtemas con los minutos estimados de cada uno y el subtotal por tema.
- El **tiempo total estimado** y el factor inicial `f₀`, tomados de la salida de `pace.py progress` (`total_min`, `lectura_min`, `f_inicial`). Explicale en una línea que el factor se ajusta a su ritmo real con cada `/study:next`, así que la estimación mejora a medida que estudia. Por ejemplo: "~6 h 30 min en total: 4 h 10 min de lectura + 2 h 20 min de quizzes y actividades".
- **No armes un cronograma por días.** El alumno decide cuándo estudia. Aclarale que cada `/study:next` es un paso de entre 15 y 25 minutos y que puede hacer los que quiera por sesión.
- Explicale el ciclo en 3 líneas: cada `/study:next` hace primero los repasos del día y después el siguiente paso (subtema → quiz; tema completo → quiz intermedio; todo completo → examen final).
- Con Obsidian, abrí `study/Inicio.md` en Obsidian (ver `obsidian.md`) y avisale que ahí va a ver el plan y su avance.
- Invitalo a arrancar con `/study:next`.
