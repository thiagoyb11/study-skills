# Roadmap

**Objetivo a mediano y largo plazo:** pasar de un plugin de terminal a una aplicación que integre todo el ciclo de estudio con una interfaz propia, sin las limitaciones de la terminal. Mientras tanto, mejorar el plugin actual sin tirar nada de lo que ya funciona.

## Limitaciones actuales de la terminal

- **Cuestionarios:** como máximo 4 opciones por pregunta y 4 preguntas por pantalla (AskUserQuestion). No se puede medir el tiempo de cada pregunta.
- **Medición del tiempo:** el reloj corre del pretest al cierre del quiz sin poder pausarse, así que las pausas inflan la medición del factor de ritmo.
- **Lectura:** depende de Obsidian para verse bien. En la terminal, los textos largos son incómodos.
- **Gráficos:** no se puede visualizar la evolución del factor de ritmo, la calibración de confianza ni el avance por tema.
- **Avisos:** nada recuerda los repasos vencidos si el alumno no abre la terminal.
- **Celular:** no se puede usar.

## Principio de diseño: separar lo determinístico de lo que necesita un LLM

Hoy el agente hace las cuentas a partir de instrucciones en texto. Funciona, pero un LLM sumando fechas o actualizando `f` es la parte más propensa a errores.

| Determinístico (debería ser código con tests) | Necesita un LLM |
|---|---|
| Fechas del repaso espaciado, rachas, prioridades | Dividir el material en temas y subtemas |
| Factor de ritmo, medición del tiempo, barra de progreso | Escribir las lecturas desde la bibliografía |
| Puntaje, umbral para avanzar, calibración | Generar preguntas y distractores |
| Presentar el cuestionario y registrar respuestas | Corregir respuestas abiertas y el recuerdo libre |
| Panel de avance y estadísticas | Tutor de teoría, interrogación elaborativa |

## Etapas

### 1. Motor determinístico dentro del plugin
- [x] `scripts/pace.py`, sin dependencias externas: factor de ritmo y progreso.
  - `pace.py start <subtema>`: marca el subtema en curso y guarda la hora de inicio.
  - `pace.py close <subtema>`: mide `r`, aplica el descarte de atípicos, actualiza `f`, escribe el resultado y el log, y recalcula el progreso.
  - `pace.py progress`: recalcula el tiempo total, el progreso y la barra, y actualiza `plan.md` e `Inicio.md`.
- [ ] Sumar al motor (en `pace.py` o en un `study.py` que lo absorba) los repasos y la calibración:
  - `study.py review-update <concepto> <correcta> <confianza>`: actualiza la racha, la prioridad y la próxima fecha.
  - `study.py due`: lista los repasos vencidos en orden de prioridad.
  - `study.py calibration`: aciertos por nivel de confianza.
- [x] Tests de `α = max(0,15; 1/(n+1))`, descarte de atípicos y progreso ponderado por tiempo (`tests/test_pace.py`).
- [ ] Tests de los intervalos 1 → 3 → 7 con ajuste por la fecha del examen.
- [x] Las skills dejan de hacer las cuentas de tiempo y progreso y llaman al script.
- [ ] Lo mismo para los repasos y la calibración.
- [ ] Comando de pausa y reanudación para el reloj del factor de ritmo.

Mejora la confiabilidad del plugin actual, y este motor es el núcleo de la futura app.

### 2. Formato de datos estable
- [ ] Datos estructurados en JSON, además del Markdown, con un esquema versionado:
  - Plan: temas, subtemas, fuentes, puntos clave, estado y tiempos.
  - Banco de preguntas por subtema, generado por el agente: enunciado, opciones, correcta, concepto, explicación de cada distractor.
  - Resultados: respuesta, confianza, tiempo por pregunta y clasificación.
  - Cola de repaso y factor de ritmo.
- [ ] Generar el Markdown (`plan.md`, `Inicio.md`, `reviews.md`) **a partir** del JSON, para que siga siendo legible en Obsidian o en cualquier editor.
- [ ] Así cualquier interfaz puede tomar un quiz sin depender del agente en ese momento.

### 3. Interfaz sobre los mismos archivos
Hay dos opciones, a evaluar:
- **Plugin de Obsidian:** encaja con el flujo actual, porque la lectura ya se hace ahí.
- **App web local:** más libertad de diseño, y abre la puerta al celular.

Lo que tendría que hacer la interfaz:
- [ ] Cuestionarios con UI real: cualquier cantidad de opciones, código resaltado, confianza de 4 niveles y tiempo por pregunta.
- [ ] Lector de lecturas con citas clickeables a la página del PDF.
- [ ] Reloj con pausa para medir el ritmo con precisión.
- [ ] Panel: progreso, evolución del factor de ritmo, calibración, avance por tema y mapa de conceptos flojos.
- [ ] Avisos de repasos vencidos.

El agente sigue generando las lecturas y las preguntas y haciendo de tutor. El plugin y la interfaz conviven porque comparten `study/`.

### 4. App independiente (a largo plazo)
- [ ] La app llama directamente a la API de Claude para generar lecturas y preguntas, corregir y hacer de tutor, sin depender de Claude Code. Esto implica costo por uso de la API, aparte de la suscripción.
- [ ] Sincronización entre dispositivos y uso desde el celular.
- [ ] Importar material desde más fuentes, como el campus virtual o Google Drive.

## Ideas sueltas
- Repaso espaciado basado en cantidad de sesiones en vez de días, como opción.
- Exportar el banco de preguntas para practicar con compañeros.
- Estadísticas por tipo de pregunta: en cuáles se falla más (conceptual, aplicación, "¿qué está mal?").
