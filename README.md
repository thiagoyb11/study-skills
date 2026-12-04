# study-skills

Skills para estudio asistido por agentes de IA.

Plugin de [Claude Code](https://claude.com/claude-code) que convierte la bibliografía de tu carpeta (PDFs, presentaciones, apuntes, exámenes viejos) en un plan de estudio por bloques cortos. El agente escribe la teoría y los ejemplos de cada bloque a partir de ese material, y suma cuestionarios interactivos en la terminal, un tutor de teoría y repaso espaciado de lo que fallás.

> *Claude Code plugin that turns the bibliography in your folder into short study blocks (theory + examples written by the agent from your materials), with interactive terminal quizzes, an on-demand tutor and spaced review of your mistakes. Built on evidence-based learning techniques. Skills are written in Spanish but answer in your language.*

## Instalación

Dentro de Claude Code:

```
/plugin marketplace add thiagoyb11/study-skills
/plugin install study@study-skills
```

## Uso

Abrí Claude Code en la carpeta de la materia y:

```
/study:init     # una vez: arma el plan
/study:next     # cada vez que te sentás a estudiar
```

`/study:next` siempre sabe qué toca. En cualquier momento podés preguntarle teoría: funciona como tutor.

### El ciclo

```
/study:init → temas → subtemas de ~10-15 min de lectura

cada /study:next:
  0. repasos espaciados que vencen hoy (siempre primero)
  1. subtema:  pretest → lectura escrita por el agente desde tu bibliografía (teoría + ejemplos)
               → recuerdo libre → quiz corto → umbral 80%
               └─ si no llega: re-explicación de lo fallado → revancha
  2. tema completo → quiz intermedio, con preguntas intercaladas
  3. todo completo → examen final largo → errores por tema → repaso dirigido
  └─ al terminar cada paso: barra de progreso actualizada (tiempo hecho / total)
```

El plan se mide en **horas totales**. La estimación de cada subtema es `minutos de lectura × factor de ritmo`, y el factor **se aprende de tu ritmo real**. Con cada `/study:next` se compara el tiempo estimado con el que tardaste y el factor se corrige un paso chico hacia lo observado, como el peso de un modelo: `f ← f + α·(r − f)`, con una tasa de aprendizaje que decae y descarte de valores atípicos (por ejemplo, si dejaste la sesión abierta). Así el "quedan ~X h" se va volviendo más preciso. Si tenés que cortar en el medio de un subtema, avisale ("sigo después"): el reloj se pausa y el próximo `/study:next` retoma sin contar la pausa. No hay cronograma por días: vos decidís cuándo y cuánto estudiar, y cada `/study:next` es un paso de 15 a 25 minutos.

### Comandos

| Comando | Qué hace |
|---|---|
| `/study:init` | Revisa el material, pregunta fecha y formato del examen, y divide todo en temas y subtemas |
| `/study:next` | Ciclo principal: repasos del día y después el siguiente paso del plan |
| `/study:tutor <duda>` | Explica teoría con tu material |
| `/study:quiz <tema> [n]` | Quiz suelto de un tema o subtema, fuera del orden del plan |
| `/study:exam` | Examen final en formato real, sin feedback hasta el final. También sirve como diagnóstico |
| `/study:review [tema]` | Repaso dirigido de los conceptos fallados |
| `/study:status` | Barra de progreso (tiempo hecho y restante), avance por tema, repasos pendientes y calibración |
| `/study:config` | Configuración global: activar o desactivar Obsidian y cambiar la ruta de la bóveda |

## Integración con Obsidian (opcional)

Si usás [Obsidian](https://obsidian.md), `/study:init` te pregunta la primera vez si querés integrarlo:
- Detecta tus bóvedas solo.
- Guarda tu respuesta en `~/.config/study-skills/config.md`, así no te lo vuelve a preguntar en cada materia.
- Se cambia con `/study:config`.

Con la integración activa:
- **Las lecturas se abren en Obsidian:** ves bien las tablas, el código, las fórmulas LaTeX y los diagramas Mermaid. Los ejemplos y los errores comunes van en recuadros (callouts).
- **Las citas son links a la página exacta del PDF**, por ejemplo `[[…/11-GIT.pdf#page=14]]`, así verificás contra la bibliografía con un clic.
- **`study/Inicio.md` es el panel de la materia:** muestra el avance, los repasos vencidos y el siguiente subtema, con una tabla dinámica opcional si tenés el plugin Dataview.
- Cada lectura tiene frontmatter (estado, puntaje, fecha) y los conceptos de la cola de repaso linkean a la sección donde se explican.

**Organización recomendada:** una bóveda general para la facultad, con una carpeta por materia que incluya su bibliografía. Así configurás Obsidian una sola vez, podés enlazar entre materias y las citas a los PDFs funcionan. Abrí Claude Code en la carpeta de la materia.

```
Facultad/                      ← bóveda
├── Desarrollo de Software/    ← acá corrés /study:init
│   ├── Teoria/*.pdf
│   └── study/                 ← plan, lecturas, repasos, Inicio.md
└── Probabilidad/
```

Si no usás Obsidian, todo funciona igual con Markdown común.

## Las técnicas detrás

| Técnica | Cómo se aplica | Evidencia |
|---|---|---|
| **Práctica de evocación** (*testing effect*) | Cuestionario al final de cada subtema, cada tema y todo el material | Roediger & Karpicke (2006); Dunlosky et al. (2013): utilidad alta |
| **Pretesting** | 2 o 3 preguntas antes de leer cada subtema; fallarlas guía la atención | Richland, Kornell & Kao (2009) |
| **Recuerdo libre** | "Escribí lo que recordás" antes del quiz | Karpicke & Blunt (2011) |
| **Práctica espaciada y reaprendizaje sucesivo** | Cada concepto fallado se re-evalúa a 1 → 3 → 7 días, hasta acertarlo 3 veces seguidas | Cepeda et al. (2008); Rawson & Dunlosky (2011) |
| **Intercalado** (*interleaving*) | Los quizzes repreguntan subtemas anteriores y mezclan temas | Rohrer & Taylor (2007) |
| **Calibración de confianza** | 4 niveles de confianza en cada respuesta; los errores con seguridad alta tienen prioridad y los aciertos adivinados se repasan | Butterfield & Metcalfe (2001), *hypercorrection effect* |
| **Aprendizaje para el dominio** (*mastery learning*) | Umbral del 80% para avanzar, con re-explicación y revancha | Bloom (1968) |
| **Interrogación elaborativa y autoexplicación** | El tutor pregunta "¿por qué elegiste esa?" antes de explicar | Chi et al. (1994); Dunlosky et al. (2013) |
| **Ejemplos resueltos que se van retirando** | En materias prácticas: ejemplo resuelto → con huecos → resolverlo solo | Renkl & Atkinson (2003) |

Todas las cuentas (tiempos, factor de ritmo, progreso, puntajes, calibración y fechas de repaso) las hace `scripts/study.py`, con tests, no el agente. El agente escribe las lecturas, genera y corrige las preguntas y hace de tutor.

## Archivos que genera

Todo queda en `study/`, dentro de la carpeta de la materia. Son archivos Markdown que podés leer y editar con cualquier editor o con Obsidian:

| Archivo | Contenido |
|---|---|
| `config.md` | Examen (fecha, formato, escala, umbral), temas con su peso, fuentes, lo que no entra |
| `plan.md` | Temas → subtemas con fuente exacta, tiempo estimado, puntos clave, estado y resultados |
| `lecturas/<id> - <título>.md` | Texto de estudio de cada subtema (teoría + ejemplos), escrito desde la bibliografía con citas a la fuente |
| `reviews.md` | Cola de repaso espaciado por concepto: prioridad, racha y próxima fecha |
| `log.md` | Historial de sesiones con puntajes y calibración |
| `Inicio.md` | Panel de la materia (solo con Obsidian) |

Los formatos están en [`references/state-files.md`](references/state-files.md).

## Estructura del repo

```
.claude-plugin/        plugin.json y marketplace.json
skills/<comando>/      una skill por comando
references/            protocolo compartido: lecturas, cuestionarios, tutor, archivos de estado, Obsidian
scripts/study.py       motor determinístico: factor de ritmo, progreso, puntajes, calibración y repaso espaciado (requiere python3)
tests/                 tests del motor: python3 -m unittest discover -s tests
```

## Roadmap

El plan a futuro (formato de datos para la app y una app de escritorio que corre Claude Code de fondo) está en [`ROADMAP.md`](ROADMAP.md).

## Contribuir

Issues y PRs bienvenidos.

## Licencia

MIT
