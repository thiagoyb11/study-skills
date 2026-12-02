import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import pace  # noqa: E402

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
        self.assertAlmostEqual(pace.alpha(1), 0.5)
        self.assertAlmostEqual(pace.alpha(2), 1 / 3)
        self.assertAlmostEqual(pace.alpha(3), 0.25)
        self.assertAlmostEqual(pace.alpha(6), 0.15)
        self.assertAlmostEqual(pace.alpha(50), 0.15)

    def test_update_factor(self):
        self.assertAlmostEqual(pace.update_factor(1.67, 2.17, 1), 1.92)

    def test_discard(self):
        self.assertIsNone(pace.discard_reason(30, 2.0, 1.5))
        self.assertIn("3 horas", pace.discard_reason(181, 2.0, 1.5))
        self.assertIn("bajo", pace.discard_reason(3, 0.3, 1.5))
        self.assertIn("alto", pace.discard_reason(100, 6.1, 1.5))
        self.assertEqual(pace.discard_reason(30, 2.0, 1.5, "retomado"), "retomado")
        self.assertEqual(pace.discard_reason(None, None, 1.5), "sin hora de inicio")

    def test_format(self):
        self.assertEqual(pace.fmt_min(45), "45 min")
        self.assertEqual(pace.fmt_min(125), "2 h 05 min")
        self.assertEqual(pace.bar(0.32, 20), "██████" + "░" * 14)
        self.assertEqual(pace.num(1.5), "1,50")

    def test_exam_minutes(self):
        self.assertEqual(pace.exam_minutes(CONFIG), 40)
        self.assertEqual(pace.exam_minutes("- Duración: 1 h 30 min"), 90)
        self.assertEqual(pace.exam_minutes(""), 30)

    def test_initial_factor_without_header(self):
        plan = pace.Plan("# Plan\n\n## T1. A\n- [ ] 1.1 X (~12 min)\n- [ ] 1.2 Y (~12 min)\n")
        self.assertEqual(plan.factor(), (1.67, 1.67, 0))


class Tables(unittest.TestCase):
    def test_escaped_pipe_in_wikilink(self):
        rows = pace.table_rows(REVIEWS)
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
            pace.write(os.path.join(self.dir, name), text)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args):
        buf = StringIO()
        with redirect_stdout(buf):
            code = pace.main(["--dir", self.dir, *args])
        return code, json.loads(buf.getvalue())

    def file(self, name):
        return pace.read(os.path.join(self.dir, name))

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
        self.assertIn("no medido (pasaron más de 3 horas", self.file("log.md"))

    def test_old_plan_gets_header(self):
        old = PLAN.split("\n")
        old = "\n".join(l for l in old if not l.startswith(("Tiempo", "Factor", "Progreso")))
        pace.write(os.path.join(self.dir, "plan.md"), old)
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


if __name__ == "__main__":
    unittest.main()
