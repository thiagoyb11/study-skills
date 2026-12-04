import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import study as engine  # noqa: E402

PLAN = """# Plan

Tiempo total estimado: 2 h 00 min (lectura 1 h 00 min × factor + quizzes intermedios y examen)
Factor de ritmo: 1,50 (inicial 1,50 · 0 mediciones)
Progreso: ░░░░░░░░░░░░░░░░░░░░ 0% · 0 min de 2 h 00 min · quedan ~2 h 00 min

## T1. Git — [en curso]
Quiz intermedio: —

- [x] 1.1 Commits (~10 min)
  - Fuente: `teoria/git.pdf` p. 1–4
  - Puntos clave: a; b; c
  - Resultado: pretest 1/3 · quiz 5/5 (100%) · 2026-11-30 · tiempo no medido
- [ ] 1.2 Ramas (~20 min)
  - Fuente: `teoria/git.pdf` p. 5–9
  - Puntos clave: a; b; c
  - Lectura: `study/lecturas/1.2 - Ramas.md`

## T2. Maven — [pendiente]
Quiz intermedio: —

- [ ] 2.1 POM (~30 min)
  - Fuente: `teoria/maven.pdf` p. 1–9
  - Puntos clave: a; b; c

## Examen final
Estado: pendiente
"""

CONFIG = """# Desarrollo — Parcial

## Examen
- Fecha: 2026-12-15
- Cantidad de preguntas y duración: 20 preguntas, 40 min

## Obsidian
- obsidian: sí
- ruta en la bóveda: Desarrollo de Software
"""

INICIO = """# Desarrollo
Links

## Avance
viejo

## Panel dinámico (requiere el plugin Dataview)
dataview
"""

REVIEWS = """# Repasos

| id | concepto | subtema | prioridad | racha | próximo | último resultado |
|---|---|---|---|---|---|---|
| r1 | a | 1.1 | ⚠ falsa seguridad | 0 | 2026-12-01 | ❌ |
| r2 | b | 1.1 | normal | 1 | 2026-12-09 | ✅ |
| r3 | [[Desarrollo de Software/study/lecturas/1.1 - Commits#Add\\|git add]] | 1.1 | frágil | 0 | 2026-12-02 | ✅ conf 2 |

## Aprendidos
| id | concepto | subtema | aprendido el |
|---|---|---|---|
| r0 | z | 1.1 | 2026-11-01 |
"""


class Rules(unittest.TestCase):
    def test_alpha_decays_to_floor(self):
        self.assertAlmostEqual(engine.alpha(1), 0.5)
        self.assertAlmostEqual(engine.alpha(2), 1 / 3)
        self.assertAlmostEqual(engine.alpha(3), 0.25)
        self.assertAlmostEqual(engine.alpha(6), 0.15)
        self.assertAlmostEqual(engine.alpha(50), 0.15)

    def test_update_factor(self):
        self.assertAlmostEqual(engine.update_factor(1.67, 2.17, 1), 1.92)

    def test_discard(self):
        self.assertIsNone(engine.discard_reason(30, 2.0, 1.5))
        self.assertIn("3 horas", engine.discard_reason(181, 2.0, 1.5))
        self.assertIn("bajo", engine.discard_reason(3, 0.3, 1.5))
        self.assertIn("alto", engine.discard_reason(100, 6.1, 1.5))
        self.assertEqual(engine.discard_reason(30, 2.0, 1.5, "retomado"), "retomado")
        self.assertEqual(engine.discard_reason(None, None, 1.5), "sin hora de inicio")

    def test_format(self):
        self.assertEqual(engine.fmt_min(45), "45 min")
        self.assertEqual(engine.fmt_min(125), "2 h 05 min")
        self.assertEqual(engine.bar(0.32, 20), "██████" + "░" * 14)
        self.assertEqual(engine.num(1.5), "1,50")

    def test_exam_minutes(self):
        self.assertEqual(engine.exam_minutes(CONFIG), 40)
        self.assertEqual(engine.exam_minutes("- Duración: 1 h 30 min"), 90)
        self.assertEqual(engine.exam_minutes(""), 30)

    def test_initial_factor_without_header(self):
        plan = engine.Plan("# Plan\n\n## T1. A\n- [ ] 1.1 X (~12 min)\n- [ ] 1.2 Y (~12 min)\n")
        self.assertEqual(plan.factor(), (1.67, 1.67, 0))


class Tables(unittest.TestCase):
    def test_escaped_pipe_in_wikilink(self):
        rows = engine.table_rows(REVIEWS)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[2]["concepto"],
                         "[[Desarrollo de Software/study/lecturas/1.1 - Commits#Add\\|git add]]")
        self.assertEqual(rows[2]["prioridad"], "frágil")
        self.assertEqual(rows[2]["próximo"], "2026-12-02")


class Commands(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self.tmp.name, "study")
        os.makedirs(self.dir)
        for name, text in (("plan.md", PLAN), ("config.md", CONFIG),
                           ("Inicio.md", INICIO), ("reviews.md", REVIEWS)):
            engine.write(os.path.join(self.dir, name), text)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        buf = StringIO()
        with redirect_stdout(buf):
            code = engine.main(["--dir", self.dir, *args])
        return code, json.loads(buf.getvalue())

    def file(self, name):
        return engine.read(os.path.join(self.dir, name))

    def test_progress(self):
        code, out = self.run_cli("progress")
        self.assertEqual(code, 0)
        # hecho: 1.1 sin medir = 10 × 1,5 = 15
        # restante: 1.2 = 30, 2.1 = 45, 2 quizzes = 20, examen = 40 → 135
        self.assertEqual(out["hecho_min"], 15)
        self.assertEqual(out["restante_min"], 135)
        self.assertEqual(out["pct"], 10)
        self.assertEqual(out["delta"], 10)
        self.assertEqual(out["siguiente"]["id"], "1.2")
        self.assertEqual(out["repasos_vencidos"], 2)
        self.assertEqual(out["repasos_falsa_seguridad"], 1)
        # el quiz intermedio entra en el total de su tema: T1 = 15 + 30 + 10, T2 = 45 + 10
        self.assertEqual([(t["hecho_min"], t["total_min"]) for t in out["temas"]],
                         [(15, 55), (0, 55)])
        self.assertEqual(sum(t["total_min"] for t in out["temas"]) + 40, out["total_min"])
        plan = self.file("plan.md")
        self.assertIn("Tiempo total estimado: 2 h 30 min (lectura 1 h 00 min", plan)
        self.assertIn("Progreso: ██░░░░░░░░░░░░░░░░░░ 10% · 15 min de 2 h 30 min", plan)
        inicio = self.file("Inicio.md")
        self.assertIn("**Repasos vencidos hoy:**", inicio)
        self.assertIn("[[Desarrollo de Software/study/lecturas/1.2 - Ramas|1.2 Ramas]]", inicio)
        self.assertIn("## Panel dinámico", inicio)
        self.assertNotIn("viejo", inicio)

    def test_progress_dry_run(self):
        self.run_cli("progress", "--sin-escribir")
        self.assertEqual(self.file("plan.md"), PLAN)

    def test_start_and_close(self):
        code, out = self.run_cli("start", "1.2", "--inicio", "2026-12-02 10:00")
        self.assertEqual(code, 0)
        self.assertFalse(out["retomado"])
        self.assertIn("- [~] 1.2 Ramas", self.file("plan.md"))
        self.assertIn("  - Inicio: 2026-12-02 10:00", self.file("plan.md"))

        _, again = self.run_cli("start", "1.2", "--inicio", "2026-12-02 18:00")
        self.assertTrue(again["retomado"])
        self.assertIn("Inicio: 2026-12-02 10:00", self.file("plan.md"))

        code, out = self.run_cli("close", "1.2", "--estado", "x", "--fin", "2026-12-02 10:50",
                                 "--pretest", "1/3", "--quiz", "4/5 (80%)",
                                 "--calibracion", "conf 4: 2/2")
        self.assertEqual(code, 0)
        # r = 50/20 = 2,5; f = 1,5 + 0,5·(2,5 − 1,5) = 2,0
        self.assertTrue(out["medido"])
        self.assertEqual(out["r"], 2.5)
        self.assertEqual(out["f_despues"], 2.0)
        self.assertEqual(out["mediciones"], 1)
        self.assertEqual(out["siguiente"]["tipo"], "quiz intermedio")
        plan = self.file("plan.md")
        self.assertIn("- [x] 1.2 Ramas", plan)
        self.assertIn("Resultado: pretest 1/3 · quiz 4/5 (80%) · 2026-12-02 · "
                      "tiempo 50 min (est. 30) · r = 2,50", plan)
        self.assertIn("Factor de ritmo: 2,00 (inicial 1,50 · 1 medición)", plan)
        self.assertIn("| 2026-12-02 | subtema | 1.2 | 4/5 (80%) | conf 4: 2/2 | "
                      "50 min (est. 30) · r 2,50 · f 1,50 → 2,00 |", self.file("log.md"))
        # hecho: 1.1 sin medir con el f nuevo = 10 × 2 = 20, más 50 → 70; restante 2.1 = 60, quizzes 20, examen 40 → 120
        self.assertEqual(out["hecho_min"], 70)
        self.assertEqual(out["restante_min"], 120)

        code, err = self.run_cli("close", "1.2", "--estado", "x")
        self.assertEqual(code, 1)
        self.assertIn("dos veces", err["error"])

    def test_close_discarded(self):
        self.run_cli("start", "1.2", "--inicio", "2026-12-02 10:00")
        _, out = self.run_cli("close", "1.2", "--estado", "!", "--fin", "2026-12-02 14:00")
        self.assertFalse(out["medido"])
        self.assertEqual(out["f_despues"], 1.5)
        self.assertEqual(out["mediciones"], 0)
        plan = self.file("plan.md")
        self.assertIn("- [!] 1.2 Ramas", plan)
        self.assertIn("2026-12-02 · tiempo no medido", plan)
        self.assertIn("no medido (más de 3 horas", self.file("log.md"))

    def test_old_plan_gets_header(self):
        old = PLAN.split("\n")
        old = "\n".join(l for l in old if not l.startswith(("Tiempo", "Factor", "Progreso")))
        engine.write(os.path.join(self.dir, "plan.md"), old)
        _, out = self.run_cli("progress")
        self.assertIsNone(out["delta"])
        plan = self.file("plan.md").split("\n")
        self.assertEqual(plan[0], "# Plan")
        self.assertEqual(plan[1], "")
        self.assertTrue(plan[2].startswith("Tiempo total estimado:"))
        self.assertTrue(plan[3].startswith("Factor de ritmo: 1,40 (inicial 1,40 · 0"))
        self.assertTrue(plan[4].startswith("Progreso:"))
        self.assertEqual(plan[5], "")
        self.assertTrue(plan[6].startswith("## T1."))

    def test_start_marks_topic_and_blocks_second_subtopic(self):
        self.run_cli("start", "2.1", "--inicio", "2026-12-02 10:00")
        self.assertIn("## T2. Maven — [en curso]", self.file("plan.md"))
        code, err = self.run_cli("start", "1.2")
        self.assertEqual(code, 1)
        self.assertIn("2.1 está en curso", err["error"])

    def test_pause_and_resume(self):
        self.run_cli("start", "1.2", "--inicio", "2026-12-02 10:00")
        _, out = self.run_cli("pause", "--hora", "2026-12-02 10:20")
        self.assertTrue(out["en_pausa"])
        _, again = self.run_cli("start", "1.2")
        self.assertTrue(again["retomado"])
        self.assertTrue(again["en_pausa"])
        _, out = self.run_cli("resume", "--hora", "2026-12-03 09:00")
        self.assertEqual(out["pausado_min"], 22 * 60 + 40)
        self.run_cli("pause", "--hora", "2026-12-03 09:10")
        self.run_cli("resume", "--hora", "2026-12-03 09:15")
        self.assertIn("Pausado: 1365 min", self.file("plan.md"))
        _, out = self.run_cli("close", "1.2", "--estado", "x", "--fin", "2026-12-03 09:35")
        # activo: 20 min el primer día + 10 + 20 el segundo = 50
        self.assertTrue(out["medido"])
        self.assertEqual(out["tiempo_min"], 50)
        plan = self.file("plan.md")
        self.assertNotIn("Pausa", plan)

    def test_close_while_paused_stops_at_pause(self):
        self.run_cli("start", "1.2", "--inicio", "2026-12-02 10:00")
        self.run_cli("pause", "--hora", "2026-12-02 10:40")
        _, out = self.run_cli("close", "1.2", "--estado", "x", "--fin", "2026-12-02 23:00")
        self.assertEqual(out["tiempo_min"], 40)

    def test_pause_without_current(self):
        code, err = self.run_cli("pause")
        self.assertEqual(code, 1)
        self.assertIn("en curso", err["error"])

    def test_topic_quiz_and_exam(self):
        code, err = self.run_cli("quiz-tema", "T1", "--resultado", "10/12 (83%)")
        self.assertEqual(code, 1)
        self.assertIn("sin cerrar", err["error"])
        self.run_cli("start", "1.2", "--inicio", "2026-12-02 10:00")
        self.run_cli("close", "1.2", "--estado", "x", "--fin", "2026-12-02 10:40")
        _, out = self.run_cli("quiz-tema", "t1", "--resultado", "10/12 (83%)",
                              "--calibracion", "conf 4: 5/6", "--fecha", "2026-12-03")
        plan = self.file("plan.md")
        self.assertIn("## T1. Git — [completo]\nQuiz intermedio: 2026-12-03 · 10/12 (83%)", plan)
        self.assertEqual(out["temas"][0]["quiz_intermedio"], 83)
        self.assertEqual(out["siguiente"]["id"], "2.1")
        self.assertIn("| 2026-12-03 | quiz intermedio | T1 | 10/12 (83%) | conf 4: 5/6 | — |",
                      self.file("log.md"))
        _, out = self.run_cli("examen", "--resultado", "16/20 · 8,0", "--fecha", "2026-12-10")
        self.assertIn("Estado: 2026-12-10 · 16/20 · 8,0", self.file("plan.md"))
        code, _ = self.run_cli("examen", "--resultado", "x")
        self.assertEqual(code, 1)

    # -- repaso espaciado

    def review(self, concepto, correcta, conf, fecha, modo="quiz", subtema="1.2"):
        args = ["review-update", concepto, "--correcta", correcta, "--confianza", str(conf),
                "--modo", modo, "--fecha", fecha]
        if subtema:
            args += ["--subtema", subtema]
        return self.run_cli(*args)

    def test_new_concept_enters_queue(self):
        _, out = self.review("merge vs rebase", "no", 4, "2026-12-02")
        self.assertEqual(out["accion"], "agregado")
        self.assertEqual(out["id"], "r4")
        self.assertEqual(out["prioridad"], "⚠ falsa seguridad")
        self.assertEqual(out["proximo"], "2026-12-03")
        self.assertIn("| r4 | merge vs rebase | 1.2 | ⚠ falsa seguridad | 0 | 2026-12-03 | "
                      "❌ conf 4 · 2026-12-02 |", self.file("reviews.md"))
        # el resto del archivo sigue igual, wikilink escapado incluido
        self.assertIn("#Add\\|git add]]", self.file("reviews.md"))
        self.assertIn("| r0 | z | 1.1 | 2026-11-01 |", self.file("reviews.md"))

    def test_new_concept_needs_subtopic(self):
        code, err = self.review("algo nuevo", "no", 2, "2026-12-02", subtema=None)
        self.assertEqual(code, 1)
        self.assertIn("--subtema", err["error"])

    def test_solid_answer_outside_queue_changes_nothing(self):
        _, out = self.review("nuevo", "si", 4, "2026-12-02")
        self.assertEqual(out["accion"], "sin cambios")
        self.assertEqual(self.file("reviews.md"), REVIEWS)

    def test_existing_concept_keeps_worst_priority(self):
        # r1 es falsa seguridad; un error común no la baja
        _, out = self.review("A", "no", 1, "2026-12-02")
        self.assertEqual(out["id"], "r1")
        self.assertEqual(out["prioridad"], "⚠ falsa seguridad")
        # r2 es normal con racha 1; un acierto frágil la reinicia, sigue normal
        _, out = self.review("r2", "si", 2, "2026-12-02")
        self.assertEqual((out["prioridad"], out["racha"], out["proximo"]),
                         ("normal", 0, "2026-12-03"))
        # match por el alias del wikilink
        _, out = self.review("git add", "no", 3, "2026-12-02")
        self.assertEqual((out["id"], out["prioridad"]), ("r3", "⚠ falsa seguridad"))

    def test_intervals_1_3_7_then_learned(self):
        # sin examen cerca: la fecha del examen (2026-12-15) no interfiere hasta el final
        self.review("fetch vs pull", "no", 2, "2026-11-01")
        _, out = self.review("fetch vs pull", "si", 3, "2026-11-02", "repaso")
        self.assertEqual((out["racha"], out["proximo"]), (1, "2026-11-05"))
        _, out = self.review("fetch vs pull", "si", 4, "2026-11-05", "repaso")
        self.assertEqual((out["racha"], out["proximo"]), (2, "2026-11-12"))
        _, out = self.review("fetch vs pull", "si", 4, "2026-11-12", "repaso")
        self.assertEqual(out["accion"], "aprendido")
        self.assertIn("| r4 | fetch vs pull | 1.2 | 2026-11-12 |", self.file("reviews.md"))
        # si lo vuelve a fallar en un quiz, vuelve a la cola con el mismo id
        _, out = self.review("fetch vs pull", "no", 4, "2026-11-20")
        self.assertEqual((out["accion"], out["id"]), ("vuelve a la cola", "r4"))

    def test_quiz_mode_does_not_add_streak(self):
        _, out = self.review("r2", "si", 4, "2026-12-09")
        self.assertEqual(out["accion"], "sin cambios")
        self.assertIn("solo los repasos", out["motivo"])

    def test_one_advance_per_day(self):
        self.review("x", "no", 2, "2026-11-01")
        self.review("x", "si", 4, "2026-11-02", "repaso")
        _, out = self.review("x", "si", 4, "2026-11-02", "repaso")
        self.assertEqual(out["accion"], "sin cambios")
        self.assertIn("una vez por día", out["motivo"])

    def test_failed_review_resets(self):
        _, out = self.review("r2", "no", 3, "2026-12-09", "repaso")
        self.assertEqual((out["racha"], out["proximo"], out["prioridad"]),
                         (0, "2026-12-10", "⚠ falsa seguridad"))

    def test_exam_date_caps_interval(self):
        # examen 2026-12-15: el último repaso posible es el 12-14
        self.review("y", "no", 2, "2026-12-01")
        self.review("y", "si", 4, "2026-12-02", "repaso")   # racha 1 → +3 = 12-05
        self.review("y", "si", 4, "2026-12-05", "repaso")   # racha 2 → +7 = 12-12
        self.review("y", "no", 2, "2026-12-06")
        self.review("y", "si", 4, "2026-12-07", "repaso")   # racha 1 → 12-10
        _, out = self.review("y", "si", 4, "2026-12-10", "repaso")
        # racha 2 pediría +7 (12-17), pero se acorta al 12-14
        self.assertEqual((out["racha"], out["proximo"]), (2, "2026-12-14"))
        self.review("z2", "no", 2, "2026-12-08")
        _, out = self.review("z2", "si", 4, "2026-12-09", "repaso")  # +3 = 12-12, ok
        self.assertEqual(out["proximo"], "2026-12-12")
        self.review("w", "no", 2, "2026-12-10")
        _, out = self.review("w", "si", 4, "2026-12-11", "repaso")  # +3 → 12-14
        self.assertEqual(out["proximo"], "2026-12-14")

    def test_next_review_date_rules(self):
        d = engine.dt.date
        exam = d(2026, 12, 15)
        self.assertEqual(engine.next_review_date(d(2026, 12, 1), 7, exam), d(2026, 12, 8))
        self.assertEqual(engine.next_review_date(d(2026, 12, 10), 7, exam), d(2026, 12, 14))
        # a 3 días o menos del examen, todo intervalo es de 1 día
        self.assertEqual(engine.next_review_date(d(2026, 12, 12), 3, exam), d(2026, 12, 13))
        # el día anterior al examen, el próximo cae el día del examen
        self.assertEqual(engine.next_review_date(d(2026, 12, 14), 3, exam), d(2026, 12, 15))
        # examen pasado o sin examen: sin ajuste
        self.assertEqual(engine.next_review_date(d(2026, 12, 20), 3, exam), d(2026, 12, 23))
        self.assertEqual(engine.next_review_date(d(2026, 12, 20), 3, None), d(2026, 12, 23))

    def test_due_order_and_counts(self):
        self.review("nuevo error", "no", 1, "2026-11-25")      # normal, vence 11-26
        _, out = self.run_cli("due", "--fecha", "2026-12-02")
        ids = [r["id"] for r in out["lista"]]
        # primero falsa seguridad, después normal, después frágil
        self.assertEqual(ids, ["r1", "r4", "r3"])
        self.assertEqual(out["vencidos"], 3)
        self.assertEqual(out["lista"][1]["dias_vencido"], 6)
        self.assertEqual(out["aprendidos"], 1)
        self.assertEqual(out["falsa_seguridad"], 1)
        _, out = self.run_cli("due", "--fecha", "2026-12-02", "--limite", "1")
        self.assertEqual((len(out["lista"]), out["quedan_fuera"]), (1, 2))
        _, out = self.run_cli("due", "--fecha", "2026-12-07", "--todos", "--alcance", "T1")
        self.assertEqual(out["en_cola"], 4)
        self.assertEqual(out["proximos_3_dias"], 1)            # r2 el 12-09
        _, out = self.run_cli("due", "--alcance", "2.1")
        self.assertEqual(out["en_cola"], 0)

    def test_log_and_calibration(self):
        self.run_cli("log", "repaso", "6 conceptos", "--resultado", "5/6",
                     "--calibracion", "conf 4: 4/5 · conf 2: 1/1")
        self.run_cli("log", "quiz", "2.3", "--calibracion", "conf 4: 3/3 · conf 1: 2/2")
        _, out = self.run_cli("calibration")
        self.assertEqual(out["niveles"]["4"], {"aciertos": 7, "total": 8, "pct": 88})
        self.assertEqual(out["niveles"]["3"]["pct"], None)
        self.assertIn("sobreestima", out["lectura"][0])
        self.assertIn("| repaso | 6 conceptos | 5/6 |", self.file("log.md"))


class Scoring(unittest.TestCase):
    def test_score_threshold_and_guesses(self):
        s = engine.score(engine.parse_answers(["c4", "c3", "i4", "c1", "c2"]), 80)
        # la correcta con confianza 1 no cuenta para el umbral
        self.assertEqual((s["aciertos"], s["correctas"], s["pct"]), (3, 4, 60))
        self.assertFalse(s["aprobado"])
        self.assertEqual(s["texto"], "3/5 (60%)")
        self.assertEqual(s["calibracion"], "conf 4: 1/2 · conf 3: 1/1 · conf 2: 1/1 · conf 1: 1/1")
        self.assertEqual(s["clasificacion"],
                         ["dominado", "sabido", "falsa seguridad", "frágil", "frágil"])

    def test_pretest_without_confidence(self):
        s = engine.score(engine.parse_answers(["c i c"]), 80)
        self.assertEqual(s["texto"], "2/3 (67%)")
        self.assertIsNone(s["calibracion"])

    def test_bad_token(self):
        with self.assertRaises(engine.PaceError):
            engine.parse_answers(["c5"])

    def test_cli_reads_threshold_without_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "study"))
            engine.write(os.path.join(tmp, "study", "config.md"), "- Umbral para avanzar: 60%\n")
            buf = StringIO()
            with redirect_stdout(buf):
                engine.main(["--dir", os.path.join(tmp, "study"), "score", "c4", "c3", "i2"])
            out = json.loads(buf.getvalue())
            self.assertEqual((out["umbral"], out["aprobado"]), (60, True))

    def test_classify(self):
        self.assertEqual(engine.classify(True, 4), "dominado")
        self.assertEqual(engine.classify(False, 2), "error")
        self.assertEqual(engine.classify(False, 3), "falsa seguridad")


if __name__ == "__main__":
    unittest.main()
