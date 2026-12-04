# Integración con Obsidian (opcional)

Se activa por materia con `obsidian: sí` en `study/config.md`. Si está apagada, todo funciona con Markdown común y este archivo no aplica.

Obsidian no necesita ninguna API: una bóveda es una carpeta con archivos Markdown y una subcarpeta `.obsidian/`. El plugin solo escribe archivos con el formato que Obsidian sabe mostrar.

## Configuración global
Vive en `~/.config/study-skills/config.md`, fuera del plugin, para que sobreviva a las actualizaciones:

```markdown
# study-skills — configuración global
- obsidian: sí | no | preguntar
- vault: /Users/<usuario>/Facultad
```

- `sí`: cada materia nueva usa Obsidian, siempre que esté dentro de la bóveda.
- `no`: nunca usa Obsidian, y no se pregunta.
- `preguntar`: se pregunta en cada `init`.

Lo crea `/study:init` la primera vez y se cambia con `/study:config`.

## Encontrar las bóvedas
Obsidian guarda la lista de bóvedas en `obsidian.json`, en este formato: `{"vaults": {"<id>": {"path": "...", "open": true}}}`. Según el sistema está en:

| Sistema | Ruta |
|---|---|
| macOS | `~/Library/Application Support/obsidian/obsidian.json` |
| Linux | `~/.config/obsidian/obsidian.json` (Flatpak: `~/.var/app/md.obsidian.Obsidian/config/obsidian/obsidian.json`; Snap: `~/snap/obsidian/current/.config/obsidian/obsidian.json`) |
| Windows | `%APPDATA%\obsidian\obsidian.json` |

Si no está ahí, buscá carpetas `.obsidian` desde la carpeta actual hacia arriba. Si el alumno escribe una ruta a mano, verificá que tenga `.obsidian/` adentro.

## Dónde va cada cosa
- La materia tiene que estar **dentro de la bóveda**, como una carpeta por materia, con su bibliografía adentro. Así las citas pueden ser links que abren el PDF en la página exacta.
- `study/` es una carpeta visible, que Obsidian indexa. Nunca uses carpetas con punto adelante para lo que el alumno tiene que ver, porque Obsidian las ignora.
- En `study/config.md` se guardan `obsidian: sí` y `ruta en la bóveda: <ruta de la materia relativa a la raíz de la bóveda>`, por ejemplo `Desarrollo de Software`. Todos los links se arman con esa ruta.

## Formato de los archivos

### Links
- Usá **wikilinks con la ruta completa desde la raíz de la bóveda**, porque los nombres de archivo se repiten entre materias: `[[Desarrollo de Software/study/lecturas/1.2 - Ramas y merge|1.2 Ramas y merge]]`.
- Para apuntar a una sección: `[[…/1.2 - Ramas y merge#Merge vs rebase|merge vs rebase]]`.
- **Citas a la bibliografía:**
  - En un PDF, con la página: `[[Desarrollo de Software/1-Teoria/11-GIT.pdf#page=14|11-GIT, p. 14]]`. Se abre en Obsidian justo en esa página.
  - En otros formatos (`.pptx`, `.docx`) no hay ancla de página: linkeá el archivo y aclará la diapositiva en el texto.

### Frontmatter de cada lectura
```yaml
---
subtema: "1.2"
tema: "T1 Git"
estado: pendiente        # pendiente | en-curso | aprobado | deuda
puntaje:                 # % del quiz del subtema
fecha:                   # fecha en que se aprobó
minutos: 12
fuentes: ["[[Desarrollo de Software/1-Teoria/11-GIT.pdf]]"]
tags: [study, desarrollo-de-software]
---
```
Cada vez que cambia el estado de un subtema en `plan.md`, actualizá también el frontmatter de su lectura.

### Recuadros (callouts) en las lecturas
| Uso | Sintaxis |
|---|---|
| Definición textual de la cátedra | `> [!quote] Definición` y abajo `> … — [[cita]]` |
| Ejemplo | `> [!example] Ejemplo` |
| Ejemplo resuelto paso a paso | `> [!example]- Ejemplo resuelto` (el `-` lo deja plegado) |
| Error común | `> [!warning] Error común` |
| Contenido complementario (💡) | `> [!tip] Complementario` |
| Hueco o error del material (⚠️) | `> [!caution] Ojo con el material` |

- Fórmulas en LaTeX (`$…$`, `$$…$$`).
- Diagramas en bloques ```` ```mermaid ````.
- Código en bloques con el lenguaje indicado.

### plan.md y reviews.md
- En `plan.md`, cada subtema linkea a su lectura y cada fuente a su archivo o página.
- En `reviews.md`, la columna "concepto" es un link a la sección de la lectura donde está explicado.

## Nota de inicio: `study/Inicio.md`
Es el panel de la materia en Obsidian. Lo crea `init` y lo reescriben `next`, `exam`, `review` y `status` al terminar, así que la barra en Obsidian se actualiza después de cada `/study:next`:

~~~markdown
# <Materia>
[[…/study/plan|Plan]] · [[…/study/reviews|Repasos]] · [[…/study/log|Historial]] · Examen: 2026-12-15

## Avance
`██████░░░░░░░░░░░░░░` **32%** · 2 h 05 min de 6 h 30 min · quedan ~4 h 25 min
Factor de ritmo: 1,82 (4 mediciones)

- T1 Git ██████████ 4/4 · 58 min · quiz intermedio 83%
- T2 Maven ███░░░░░░░ 1/3 · 20 de 65 min
…
**Repasos vencidos hoy:** 6 (2 ⚠ falsa seguridad)
**Siguiente:** [[…/study/lecturas/2.2 - Ciclo de vida|2.2 Ciclo de vida]]

## Panel dinámico (requiere el plugin Dataview)
```dataview
TABLE tema, estado, puntaje, minutos
FROM "Desarrollo de Software/study/lecturas"
SORT subtema ASC
```
~~~

La parte de arriba es texto fijo, así que se ve bien sin plugins. El bloque de Dataview es un extra.

Todo lo que está entre `## Avance` y el siguiente título `##` lo reescribe `scripts/study.py` (barra, factor, avance por tema, repasos vencidos y siguiente paso) cada vez que corre `close` o `progress`. No cambies ese título; el agente escribe el resto de la nota.

## Abrir en Obsidian desde la terminal
Codificá la ruta absoluta del archivo para URL y abrí el link `obsidian://open?path=<ruta-codificada>`:
- macOS: `open "obsidian://open?path=…"`
- Linux: `xdg-open "obsidian://open?path=…"`
- Windows: `start "" "obsidian://open?path=…"`

Para codificar la ruta: `python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "<ruta>"`.
