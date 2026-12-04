# Roadmap

**Objetivo a mediano plazo:** una **aplicación de escritorio** que corre Claude Code de fondo y le da al ciclo de estudio una interfaz propia, sin las limitaciones de la terminal. La app vive en un **repo aparte**; este repo sigue siendo el plugin, y la app lo usa.

**A largo plazo:** cuando la app llame directamente a la API de Claude, portarla a web y al celular.

## Decisiones tomadas

- **Escritorio primero, web después.** La versión web llega cuando la app use la API en lugar de Claude Code.
- **El agente tiene el control.** Él arma el plan, escribe las lecturas, crea las preguntas y los cuestionarios y decide el siguiente paso. La app muestra, toma las respuestas y mide; no edita el plan.
- **La edición por parte del alumno no es prioridad.** Si quiere cambiar algo, lo pide por chat y el agente lo hace.
- **Las cuentas son código, no LLM.** Todo lo determinístico lo hace `scripts/study.py`, con tests, y es el núcleo que va a usar la app.

## Limitaciones actuales de la terminal

- **Cuestionarios:** como máximo 4 opciones por pregunta y 4 preguntas por pantalla (AskUserQuestion). No se puede medir el tiempo de cada pregunta.
- **Lectura:** depende de Obsidian para verse bien. En la terminal, los textos largos son incómodos.
- **Gráficos:** no se puede visualizar la evolución del factor de ritmo, la calibración de confianza ni el avance por tema.
- **Avisos:** nada recuerda los repasos vencidos si el alumno no abre la terminal.
- **Celular:** no se puede usar.

## Principio de diseño: separar lo determinístico de lo que necesita un LLM

| Determinístico (código con tests en `study.py`) | Necesita un LLM (el agente) |
|---|---|
| Fechas del repaso espaciado, rachas, prioridades | Dividir el material en temas y subtemas |
| Factor de ritmo, medición del tiempo con pausas, barra de progreso | Escribir las lecturas desde la bibliografía |
| Puntaje, umbral para avanzar, calibración | Generar preguntas y distractores |
| Presentar el cuestionario y registrar respuestas (en la app) | Corregir respuestas abiertas y el recuerdo libre |
| Panel de avance y estadísticas | Tutor de teoría, interrogación elaborativa |

## Etapas

### 1. Motor determinístico dentro del plugin ✅
- [x] `scripts/study.py`, sin dependencias externas (antes `pace.py`):
  - Tiempo y progreso: `start`, `pause`, `resume`, `close`, `quiz-tema`, `examen`, `progress`.
  - Cuestionarios: `score` (puntaje, umbral, calibración y clasificación de cada respuesta).
  - Repaso espaciado: `review-update` (cola, prioridad, racha, intervalos 1 → 3 → 7 ajustados por la fecha del examen, un avance por día) y `due` (vencidos en orden de prioridad).
  - Historial: `log` y `calibration`.
- [x] Tests (`tests/test_study.py`): `α`, descarte de atípicos, progreso ponderado por tiempo, pausas, intervalos, ajuste por el examen, cola, orden de los vencidos, puntaje y calibración.
- [x] Las skills dejan de hacer cuentas y llaman al motor.

### 2. Formato de datos para la app
Lo que la app necesita leer y escribir sin pasar por el agente:
- [ ] **Banco de preguntas en JSON**, generado por el agente: enunciado, opciones, correcta, concepto, subtema, explicación de cada distractor. Con esto la app presenta el cuestionario sola: cualquier cantidad de opciones, código resaltado y tiempo por pregunta.
- [ ] **Resultados en JSON**: respuesta, confianza, tiempo por pregunta y clasificación. El motor los procesa (`score`, `review-update`) igual que hoy.
- [ ] `study.py` con una salida estructurada del estado completo (plan, cola, progreso, calibración) para que la app arme su panel con una sola llamada.
- [ ] Decidir si el estado pasa a JSON como fuente de verdad, con el Markdown generado para leerlo en Obsidian, o si el Markdown sigue siendo la fuente y la app lo lee a través del motor. Como el alumno no edita a mano, cualquiera de las dos funciona; la primera es más simple para la app.

### 3. App de escritorio (repo aparte)
**Cómo se integra con Claude Code:** la app lanza `claude -p` (entrada y salida en `stream-json`) dentro de la carpeta de la materia y con este plugin instalado, usando el login de Claude Code del alumno. El agente sigue haciendo lo mismo que hoy, pero en vez de usar AskUserQuestion genera el banco de preguntas y la app lo presenta.

No se usa el Claude Agent SDK: funciona con API key y Anthropic no permite que productos de terceros ofrezcan el login o los límites de claude.ai sin aprobación previa. `claude -p` es Claude Code en modo no interactivo con el login propio, pensado para uso personal. Antes de distribuir la app hay que confirmar con Anthropic si este esquema vale para otros usuarios; si no, la salida es la etapa 4 (API key).

Lo que tendría que hacer:
- [ ] Chat con el agente (tutor, pedidos de cambios) con streaming, al estilo de Claude Desktop.
- [ ] Cuestionarios con UI real: cualquier cantidad de opciones, código resaltado, confianza de 4 niveles y tiempo por pregunta.
- [ ] Lector de lecturas con Markdown, LaTeX, Mermaid y citas clickeables a la página del PDF.
- [ ] Reloj con pausa automática (al cerrar o minimizar la app).
- [ ] Panel: progreso, evolución del factor de ritmo, calibración, avance por tema y mapa de conceptos flojos.
- [ ] Avisos de repasos vencidos (notificaciones del sistema, ícono en la barra).

**Tecnología, con prioridad en el bajo uso de memoria y un look moderno parecido a Claude Desktop:**
- **Recomendado: Tauri 2 + React + TypeScript + Tailwind + shadcn/ui.** Usa la webview del sistema en lugar de empaquetar Chromium, así que la app ocupa unos pocos MB y usa bastante menos memoria que Electron. La interfaz es web, así que se puede lograr el estilo de Claude Desktop, y la mayor parte del frontend se reutiliza en la versión web. El backend en Rust lanza el proceso `claude` y lee su `stream-json`, sin necesitar Node.
- **Electron, descartado:** su ventaja era correr el Agent SDK de TypeScript en el mismo proceso, y sin el SDK no aporta nada frente a Tauri más que su consumo de memoria. Lanzar `claude -p` y leer su `stream-json` es igual de simple desde Rust.
- **También descartadas:** nativo (SwiftUI o WinUI), porque obliga a una app por sistema y no se reutiliza en web; Flutter, porque se aleja del look web y del ecosistema de componentes.
- Ojo: Claude Code corriendo de fondo es un proceso Node que ya usa memoria por su cuenta. La elección del framework afecta a la app, no a ese proceso.

### 4. App independiente y web (a largo plazo)
- [ ] La app llama directamente a la API de Claude para generar lecturas y preguntas, corregir y hacer de tutor, sin depender de Claude Code. Esto implica costo por uso de la API, aparte de la suscripción.
- [ ] Portar a web reutilizando el frontend.
- [ ] Sincronización entre dispositivos y uso desde el celular.
- [ ] Importar material desde más fuentes, como el campus virtual o Google Drive.

## Ideas sueltas
- Repaso espaciado basado en cantidad de sesiones en vez de días, como opción.
- Exportar el banco de preguntas para practicar con compañeros.
- Estadísticas por tipo de pregunta: en cuáles se falla más (conceptual, aplicación, "¿qué está mal?").
