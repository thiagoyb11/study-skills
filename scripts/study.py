#!/usr/bin/env python3
"""Motor determinístico del plan de estudio.

Hace las cuentas que antes hacía el agente a mano, siempre igual. El agente
decide qué preguntar y cómo explicar; este script lleva los números.

Tiempo y progreso:
  study.py start <subtema>            marca el subtema [~] y guarda el inicio
  study.py pause | resume             pausa o reanuda el reloj del subtema en curso
  study.py close <subtema> --estado x|! [--pretest 1/3] [--quiz "4/5 (80%)"]
                 [--calibracion "..."] [--descartar "motivo"]
      Mide el tiempo activo y r, aplica el descarte y actualiza f, escribe
      el Resultado y la fila de log.md, y recalcula el progreso.
  study.py quiz-tema <T1> --resultado "10/12 (83%)" [--calibracion "..."]
  study.py examen --resultado "16/20 · 8,0" [--calibracion "..."]
  study.py progress [--sin-escribir]

Cuestionarios y repaso espaciado:
  study.py score c4 c3 i4 c1 ...      puntaje, umbral y calibración de un quiz
  study.py review-update <concepto> --correcta si|no --confianza 1-4
                 [--subtema 1.2] [--modo quiz|repaso]
  study.py due [--limite 10] [--alcance 2.3|T2] [--todos]
  study.py calibration
  study.py log <actividad> <alcance> [--resultado ...] [--calibracion ...]

Lee y escribe en ./study (o en --dir). La salida es JSON. Las reglas están
en references/state-files.md. Solo usa la biblioteca estándar.
"""

import argparse
import datetime as dt
import json
import os
import re
import sys

BAR_LEN = 20
TOPIC_BAR_LEN = 10
QUIZ_MIN = 10
EXAM_DEFAULT_MIN = 30
ACTIVITY_MIN = 8
MAX_SESSION_MIN = 180
ALPHA_MIN = 0.15
TIME_FMT = "%Y-%m-%d %H:%M"
DEFAULT_THRESHOLD = 80

# repaso espaciado
PRIORITIES = ["⚠ falsa seguridad", "normal", "frágil"]   # de más grave a menos
PRIORITY_OF = {"falsa seguridad": "⚠ falsa seguridad", "error": "normal",
               "frágil": "frágil"}
INTERVALS = {1: 3, 2: 7}       # racha → días hasta el próximo repaso
LEARNED_STREAK = 3
SHORT_EXAM_DAYS = 3            # con el examen así de cerca, todo intervalo es de 1 día
REVIEW_COLS = ["id", "concepto", "subtema", "prioridad", "racha", "próximo",
               "último resultado"]
LEARNED_COLS = ["id", "concepto", "subtema", "aprendido el"]
CALIBRATION_MIN_SAMPLE = 5


class PaceError(Exception):
    pass


# ---------------------------------------------------------------- formato

def mediciones(n):
    return f"{n} medición" if n == 1 else f"{n} mediciones"


def num(x, decimals=2):
    return f"{x:.{decimals}f}".replace(".", ",")


def parse_num(s):
    return float(s.replace(",", "."))


def fmt_min(m):
    m = int(round(m))
    if m < 60:
        return f"{m} min"
    return f"{m // 60} h {m % 60:02d} min"


def bar(fraction, length):
    fraction = min(max(fraction, 0.0), 1.0)
    filled = int(round(fraction * length))
    return "█" * filled + "░" * (length - filled)


def has_date(text):
    return bool(re.search(r"\d{4}-\d{2}-\d{2}", text or ""))


def alpha(n):
    """Tasa de aprendizaje; n = mediciones válidas contando la actual."""
    return max(ALPHA_MIN, 1.0 / (n + 1))


def update_factor(f, r, n):
    return f + alpha(n) * (r - f)


def discard_reason(minutes, r, f, forced=None):
    if forced:
        return forced
    if minutes is None:
        return "sin hora de inicio"
    if minutes <= 0:
        return "la hora de fin es anterior al inicio"
    if minutes > MAX_SESSION_MIN:
        return "más de 3 horas de reloj activo"
    if r < 0.25 * f:
        return "r muy bajo: probablemente se salteó parte del subtema"
    if r > 4 * f:
        return "r muy alto: probablemente quedó la sesión abierta"
    return None


def classify(correct, conf):
    """Clasificación de una respuesta según quiz-protocol.md."""
    if correct:
        return {4: "dominado", 3: "sabido"}.get(conf, "frágil")
    return "falsa seguridad" if conf >= 3 else "error"


def counts_for_threshold(correct, conf):
    """Una correcta adivinada (confianza 1) no cuenta para el umbral."""
    return correct and (conf is None or conf >= 2)


def next_review_date(today, interval, exam=None):
    """Fecha del próximo repaso, ajustada para no pasarse del día anterior al examen."""
    if exam and exam > today:
        if (exam - today).days <= SHORT_EXAM_DAYS:
            interval = 1
        limit = exam - dt.timedelta(days=1)
        return max(today + dt.timedelta(days=1),
                   min(today + dt.timedelta(days=interval), limit))
    return today + dt.timedelta(days=interval)


ANSWER_RE = re.compile(r"^([ci])([1-4])?$")


def parse_answers(tokens):
    """`c4` = correcta con confianza 4, `i2` = incorrecta con 2, `c` = sin confianza."""
    answers = []
    for tok in tokens:
        for t in tok.replace(",", " ").split():
            m = ANSWER_RE.match(t.strip().lower())
            if not m:
                raise PaceError(f"respuesta inválida: {t!r} (formato: c4, i2, c…)")
            answers.append((m.group(1) == "c", int(m.group(2)) if m.group(2) else None))
    if not answers:
        raise PaceError("no hay respuestas para puntuar")
    return answers


def calibration_text(answers):
    levels = {}
    for correct, conf in answers:
        if conf is not None:
            hit, tot = levels.get(conf, (0, 0))
            levels[conf] = (hit + correct, tot + 1)
    return " · ".join(f"conf {c}: {h}/{t}" for c, (h, t) in
                      sorted(levels.items(), reverse=True)) or None


def score(answers, threshold):
    hits = sum(counts_for_threshold(c, k) for c, k in answers)
    total = len(answers)
    pct = int(round(100 * hits / total))
    raw = sum(c for c, _ in answers)
    return {
        "aciertos": hits, "correctas": raw, "total": total, "pct": pct,
        "umbral": threshold, "aprobado": pct >= threshold,
        "adivinadas": raw - hits,
        "texto": f"{hits}/{total} ({pct}%)",
        "calibracion": calibration_text(answers),
        "clasificacion": [classify(c, k) if k is not None else ("correcta" if c else "incorrecta")
                          for c, k in answers],
    }


CAL_RE = re.compile(r"conf\s*([1-4])\s*:\s*(\d+)\s*/\s*(\d+)")


def calibration_from_log(log_text):
    levels = {k: [0, 0] for k in (1, 2, 3, 4)}
    for row in table_rows(log_text):
        for m in CAL_RE.finditer(row.get("calibración", "")):
            levels[int(m.group(1))][0] += int(m.group(2))
            levels[int(m.group(1))][1] += int(m.group(3))
    out = {}
    for k, (hit, tot) in levels.items():
        out[str(k)] = {"aciertos": hit, "total": tot,
                       "pct": int(round(100 * hit / tot)) if tot else None}

    def pct_of(keys):
        hit = sum(levels[k][0] for k in keys)
        tot = sum(levels[k][1] for k in keys)
        return (hit / tot if tot else None), tot

    p4, n4 = pct_of([4])
    plow, nlow = pct_of([1, 2])
    lectura = []
    if n4 >= CALIBRATION_MIN_SAMPLE and p4 < 0.9:
        lectura.append("sobreestima: con confianza 4 acierta menos del 90%")
    if nlow >= CALIBRATION_MIN_SAMPLE and plow > 0.7:
        lectura.append("subestima: con confianza 1–2 acierta más del 70%")
    if n4 + nlow < CALIBRATION_MIN_SAMPLE:
        lectura.append("pocos datos todavía")
    return {"niveles": out, "lectura": lectura}


# ---------------------------------------------------------------- plan.md

TOPIC_RE = re.compile(r"^## (T\d+)\.\s*(.+?)(?:\s+—\s+\[([^\]]*)\])?\s*$")
SUB_RE = re.compile(r"^- \[(.)\] (\d+(?:\.\d+)*)\s+(.*?)\s*\(~\s*(\d+)\s*min\)\s*$")
CHILD_RE = re.compile(r"^\s+- ([^:]+):\s*(.*)$")
FACTOR_RE = re.compile(
    r"^Factor de ritmo:\s*([\d.,]+)\s*\(inicial\s*([\d.,]+)\s*·\s*(\d+)\s*medici")
PROGRESS_PCT_RE = re.compile(r"^Progreso:.*?(\d+)%")


class Plan:
    def __init__(self, text):
        self.lines = text.split("\n")
        self.parse()

    def text(self):
        return "\n".join(self.lines)

    def parse(self):
        self.topics = []
        self.subs = {}
        self.exam_done = False
        self.exam_line = None
        self.header = {}
        topic = None
        in_exam = False
        i = 0
        while i < len(self.lines):
            line = self.lines[i]
            for key, prefix in (("total", "Tiempo total estimado:"),
                                ("factor", "Factor de ritmo:"),
                                ("progress", "Progreso:")):
                if line.startswith(prefix) and key not in self.header:
                    self.header[key] = i
            m = TOPIC_RE.match(line)
            if m:
                topic = {"id": m.group(1), "title": m.group(2).strip(),
                         "state": m.group(3), "quiz": None, "quiz_line": None,
                         "subs": []}
                self.topics.append(topic)
                in_exam = False
            elif line.startswith("## "):
                topic = None
                in_exam = line.strip().lower().startswith("## examen final")
            elif in_exam and line.startswith("Estado:"):
                self.exam_line = i
                self.exam_done = has_date(line)
            elif topic is not None and line.startswith("Quiz intermedio:"):
                topic["quiz"] = line.split(":", 1)[1].strip()
                topic["quiz_line"] = i
            else:
                m = SUB_RE.match(line)
                if m and topic is not None:
                    sub = {"line": i, "mark": m.group(1), "id": m.group(2),
                           "title": m.group(3).strip(), "read": int(m.group(4)),
                           "children": {}, "child_lines": {}, "last": i,
                           "topic": topic["id"]}
                    j = i + 1
                    while j < len(self.lines) and self.lines[j][:1] in (" ", "\t") \
                            and self.lines[j].strip():
                        cm = CHILD_RE.match(self.lines[j])
                        if cm:
                            key = cm.group(1).strip()
                            sub["children"][key] = cm.group(2).strip()
                            sub["child_lines"][key] = j
                        sub["last"] = j
                        j += 1
                    topic["subs"].append(sub)
                    self.subs[sub["id"]] = sub
            i += 1

    # -- lectura de valores

    def factor(self):
        """Devuelve (f, f0, n). Si no hay línea, calcula f0 desde los subtemas."""
        i = self.header.get("factor")
        if i is not None:
            m = FACTOR_RE.match(self.lines[i])
            if m:
                return parse_num(m.group(1)), parse_num(m.group(2)), int(m.group(3))
        reads = [s["read"] for s in self.subs.values()]
        if not reads:
            raise PaceError("plan.md no tiene subtemas con minutos de lectura")
        f0 = round(sum(r + ACTIVITY_MIN for r in reads) / sum(reads), 2)
        return f0, f0, 0

    def previous_pct(self):
        i = self.header.get("progress")
        if i is None:
            return None
        m = PROGRESS_PCT_RE.match(self.lines[i])
        return int(m.group(1)) if m else None

    def sub(self, sid):
        if sid not in self.subs:
            raise PaceError(f"no encontré el subtema {sid} en plan.md")
        return self.subs[sid]

    # -- escritura

    def set_mark(self, sid, mark):
        s = self.sub(sid)
        line = self.lines[s["line"]]
        self.lines[s["line"]] = line[:3] + mark + line[4:]

    def set_child(self, sid, key, value):
        s = self.sub(sid)
        new = f"  - {key}: {value}"
        if key in s["child_lines"]:
            self.lines[s["child_lines"][key]] = new
        else:
            self.lines.insert(s["last"] + 1, new)
        self.parse()

    def remove_child(self, sid, key):
        s = self.sub(sid)
        if key in s["child_lines"]:
            del self.lines[s["child_lines"][key]]
            self.parse()

    def topic(self, tid):
        tid = tid.upper()
        for t in self.topics:
            if t["id"] == tid:
                return t
        raise PaceError(f"no encontré el tema {tid} en plan.md")

    def topic_line(self, tid):
        for i, line in enumerate(self.lines):
            m = TOPIC_RE.match(line)
            if m and m.group(1) == tid:
                return i
        raise PaceError(f"no encontré el tema {tid} en plan.md")

    def set_topic_state(self, tid, state):
        t = self.topic(tid)
        self.lines[self.topic_line(t["id"])] = f"## {t['id']}. {t['title']} — [{state}]"
        self.parse()

    def set_topic_quiz(self, tid, value):
        t = self.topic(tid)
        new = f"Quiz intermedio: {value}"
        if t["quiz_line"] is not None:
            self.lines[t["quiz_line"]] = new
        else:
            self.lines.insert(self.topic_line(t["id"]) + 1, new)
        self.parse()

    def set_exam(self, value):
        new = f"Estado: {value}"
        if self.exam_line is not None:
            self.lines[self.exam_line] = new
        else:
            while self.lines and not self.lines[-1].strip():
                self.lines.pop()
            self.lines += ["", "## Examen final", new, ""]
        self.parse()

    def current(self):
        for s in self.subs.values():
            if s["mark"] == "~":
                return s
        return None

    def set_header(self, total_line, factor_line, progress_line):
        new = {"total": total_line, "factor": factor_line, "progress": progress_line}
        missing = []
        for key in ("total", "factor", "progress"):
            if key in self.header:
                self.lines[self.header[key]] = new[key]
            else:
                missing.append(new[key])
        if missing:
            # planes viejos: el encabezado va después del título, entre líneas en blanco
            title = next((k for k, l in enumerate(self.lines) if l.startswith("# ")), -1)
            at = title + 1
            while at < len(self.lines) and not self.lines[at].strip():
                at += 1
            self.lines[title + 1:at] = [""] + missing + [""]
        self.parse()


# ---------------------------------------------------------------- progreso

def measured_minutes(sub):
    m = re.search(r"tiempo (\d+) min", sub["children"].get("Resultado", ""))
    return int(m.group(1)) if m else None


def paused_minutes(sub):
    m = re.search(r"(\d+)", sub["children"].get("Pausado", ""))
    return int(m.group(1)) if m else 0


def exam_minutes(config_text):
    for line in (config_text or "").split("\n"):
        if "duración" in line.lower():
            h = re.search(r"(\d+)\s*h\b", line)
            m = re.search(r"(\d+)\s*min", line)
            if h or m:
                return (int(h.group(1)) * 60 if h else 0) + (int(m.group(1)) if m else 0)
    return EXAM_DEFAULT_MIN


def next_step(plan, f, exam_min):
    for t in plan.topics:
        for s in t["subs"]:
            if s["mark"] == "~":
                return {"tipo": "subtema", "id": s["id"], "titulo": s["title"],
                        "min": round(s["read"] * f), "en_curso": True}
    for t in plan.topics:
        if t["subs"] and all(s["mark"] in "x!" for s in t["subs"]) \
                and not has_date(t["quiz"]):
            return {"tipo": "quiz intermedio", "id": t["id"], "titulo": t["title"],
                    "min": QUIZ_MIN}
    for t in plan.topics:
        for s in t["subs"]:
            if s["mark"] == " ":
                return {"tipo": "subtema", "id": s["id"], "titulo": s["title"],
                        "min": round(s["read"] * f), "en_curso": False}
    if not plan.exam_done:
        return {"tipo": "examen final", "min": exam_min}
    return {"tipo": "repaso"}


def compute_progress(plan, f, exam_min):
    done = remaining = reading = 0.0
    topics = []
    for t in plan.topics:
        t_done = t_rem = 0.0
        n_done = 0
        for s in t["subs"]:
            reading += s["read"]
            est = s["read"] * f
            if s["mark"] in "x!":
                real = measured_minutes(s)
                t_done += real if real is not None else est
                n_done += 1
            else:
                t_rem += est
        # el quiz intermedio cuenta dentro de su tema: temas + examen = total
        quiz_done = has_date(t["quiz"])
        if t["subs"]:
            if quiz_done:
                t_done += QUIZ_MIN
            else:
                t_rem += QUIZ_MIN
        done += t_done
        remaining += t_rem
        qpct = re.search(r"(\d+)%", t["quiz"] or "")
        topics.append({
            "id": t["id"], "titulo": t["title"], "subtemas": len(t["subs"]),
            "terminados": n_done, "hecho_min": round(t_done),
            "total_min": round(t_done + t_rem),
            "quiz_intermedio": int(qpct.group(1)) if qpct and quiz_done else None,
        })
    if plan.exam_done:
        done += exam_min
    else:
        remaining += exam_min
    total = done + remaining
    frac = done / total if total else 0.0
    return {
        "hecho_min": round(done), "restante_min": round(remaining),
        "total_min": round(total), "lectura_min": round(reading),
        "fraccion": frac, "pct": int(round(frac * 100)), "temas": topics,
    }


def header_lines(p, f, f0, n):
    total = (f"Tiempo total estimado: {fmt_min(p['total_min'])} "
             f"(lectura {fmt_min(p['lectura_min'])} × factor + quizzes intermedios y examen)")
    factor = f"Factor de ritmo: {num(f)} (inicial {num(f0)} · {mediciones(n)})"
    progress = f"Progreso: {progress_text(p)}"
    return total, factor, progress


def progress_text(p):
    return (f"{bar(p['fraccion'], BAR_LEN)} {p['pct']}% · {fmt_min(p['hecho_min'])} "
            f"de {fmt_min(p['total_min'])} · quedan ~{fmt_min(p['restante_min'])}")


# ---------------------------------------------------------------- otros archivos

def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def table_rows(text, stop_at_heading=True):
    """Filas de la primera tabla Markdown, como dicts por encabezado."""
    rows, header = [], None
    for line in (text or "").split("\n"):
        if stop_at_heading and header and line.startswith("#"):
            break
        if not line.startswith("|"):
            if header and rows:
                break
            continue
        # en Obsidian, el alias de un wikilink dentro de una tabla va como \| y no separa celdas
        cells = split_cells(line)
        if header is None:
            header = cells
        elif set("".join(cells)) <= set("-: "):
            continue
        else:
            rows.append(dict(zip(header, cells)))
    return rows


def due_reviews(reviews_text, today):
    due = warn = 0
    for row in table_rows(reviews_text):
        m = re.search(r"\d{4}-\d{2}-\d{2}", row.get("próximo", ""))
        if m and m.group(0) <= today:
            due += 1
            if "falsa seguridad" in row.get("prioridad", ""):
                warn += 1
    return due, warn


def factor_history(log_text):
    hist = []
    for line in (log_text or "").split("\n"):
        m = re.search(r"\bf ([\d,]+) → ([\d,]+)", line)
        if m:
            if not hist:
                hist.append(parse_num(m.group(1)))
            hist.append(parse_num(m.group(2)))
    return hist


def append_log_row(path, row):
    text = read(path)
    if text is None:
        text = ("# Historial\n\n| fecha | actividad | alcance | resultado | calibración | tiempo |\n"
                "|---|---|---|---|---|---|\n")
    lines = text.rstrip("\n").split("\n")
    last = max((i for i, l in enumerate(lines) if l.startswith("|")), default=None)
    if last is None:
        lines += ["", "| fecha | actividad | alcance | resultado | calibración | tiempo |",
                  "|---|---|---|---|---|---|", row]
    else:
        lines.insert(last + 1, row)
    write(path, "\n".join(lines) + "\n")


def split_cells(line):
    # en Obsidian, el alias de un wikilink dentro de una tabla va como \| y no separa celdas
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def escape_cell(value):
    return re.sub(r"(?<!\\)\|", r"\\|", value.strip())


def concept_key(value):
    """Texto comparable de un concepto: el alias de un wikilink, sin mayúsculas."""
    v = value.strip()
    m = re.fullmatch(r"\[\[(.+?)\]\]", v)
    if m:
        inner = m.group(1)
        parts = re.split(r"\\?\|", inner, maxsplit=1)
        v = parts[1] if len(parts) > 1 else inner.split("#")[-1].split("/")[-1]
    return re.sub(r"\s+", " ", v).strip().lower()


class Reviews:
    """reviews.md: la cola de repaso y la tabla de aprendidos.

    Se reescribe completo en el formato canónico; se conserva lo que haya
    antes de la primera tabla (título y notas).
    """

    def __init__(self, text):
        self.preamble = ["# Repasos", ""]
        self.queue, self.learned = [], []
        if not text:
            return
        lines = text.split("\n")
        first = next((i for i, l in enumerate(lines) if l.startswith("|")), None)
        if first is not None:
            self.preamble = lines[:first]
            while self.preamble and not self.preamble[-1].strip():
                self.preamble.pop()
            self.preamble.append("")
        target, header = None, None
        for line in lines[first or 0:]:
            if line.startswith("#"):
                target = "learned" if "aprendid" in line.lower() else None
                header = None
                continue
            if not line.startswith("|"):
                continue
            cells = split_cells(line)
            if header is None:
                header = cells
                if target is None:
                    target = "learned" if "aprendido el" in cells else "queue"
                continue
            if set("".join(cells)) <= set("-: "):
                continue
            row = dict(zip(header, cells))
            (self.learned if target == "learned" else self.queue).append(row)

    def text(self):
        out = list(self.preamble)
        for cols, rows, title in ((REVIEW_COLS, self.queue, None),
                                  (LEARNED_COLS, self.learned, "## Aprendidos")):
            if title:
                out += ["", title]
            out.append("| " + " | ".join(cols) + " |")
            out.append("|" + "---|" * len(cols))
            for r in rows:
                out.append("| " + " | ".join(r.get(c, "") for c in cols) + " |")
        return "\n".join(out) + "\n"

    def next_id(self):
        nums = [int(m.group(1)) for r in self.queue + self.learned
                for m in [re.fullmatch(r"r(\d+)", r.get("id", ""))] if m]
        return f"r{max(nums, default=0) + 1}"

    def find(self, concept):
        """Busca por id (`r12`) o por texto del concepto. Devuelve (tabla, fila)."""
        c = concept.strip()
        for table in (self.queue, self.learned):
            for r in table:
                if r.get("id") == c:
                    return table, r
        key = concept_key(c)
        for table in (self.queue, self.learned):
            for r in table:
                if concept_key(r.get("concepto", "")) == key:
                    return table, r
        return None, None


def row_date(row, col):
    m = re.search(r"\d{4}-\d{2}-\d{2}", row.get(col, ""))
    return dt.date.fromisoformat(m.group(0)) if m else None


def priority_rank(p):
    for i, name in enumerate(PRIORITIES):
        if name in p or name.lstrip("⚠ ") in p:
            return i
    return len(PRIORITIES)


def review_view(row, today):
    nxt = row_date(row, "próximo")
    return {"id": row.get("id"), "concepto": row.get("concepto"),
            "subtema": row.get("subtema"), "prioridad": row.get("prioridad"),
            "racha": int(row.get("racha") or 0),
            "proximo": nxt.isoformat() if nxt else None,
            "dias_vencido": (today - nxt).days if nxt and nxt <= today else None,
            "ultimo": row.get("último resultado")}


def in_scope(sub_id, scope):
    if not scope:
        return True
    scope = scope.strip()
    if scope.upper().startswith("T"):
        return sub_id.split(".")[0] == scope[1:]
    return sub_id == scope or sub_id.startswith(scope + ".")


def exam_date(config_text):
    v = config_value(config_text, "fecha")
    m = re.search(r"\d{4}-\d{2}-\d{2}", v or "")
    return dt.date.fromisoformat(m.group(0)) if m else None


def threshold(config_text):
    v = config_value(config_text, "umbral para avanzar")
    m = re.search(r"(\d+)", v or "")
    return int(m.group(1)) if m else DEFAULT_THRESHOLD


def config_value(config_text, key):
    m = re.search(rf"^\s*-?\s*{re.escape(key)}:\s*(.+?)\s*$", config_text or "",
                  re.MULTILINE | re.IGNORECASE)
    return m.group(1) if m else None


def uses_obsidian(config_text):
    v = config_value(config_text, "obsidian")
    return bool(v) and v.lower().startswith("s")


def lectura_link(sub, vault_path):
    label = f"{sub['id']} {sub['title']}"
    value = sub["children"].get("Lectura", "")
    if "[[" in value:
        return value
    m = re.search(r"`([^`]+?)(?:\.md)?`", value)
    if m and vault_path:
        return f"[[{vault_path}/{m.group(1)}|{label}]]"
    return label


def avance_block(p, f, n, nxt, plan, reviews_text, today, vault_path):
    lines = [f"`{bar(p['fraccion'], BAR_LEN)}` **{p['pct']}%** · {fmt_min(p['hecho_min'])} "
             f"de {fmt_min(p['total_min'])} · quedan ~{fmt_min(p['restante_min'])}",
             f"Factor de ritmo: {num(f)} ({mediciones(n)})", ""]
    for t in p["temas"]:
        frac = t["hecho_min"] / t["total_min"] if t["total_min"] else 0
        line = f"- {t['id']} {t['titulo']} {bar(frac, TOPIC_BAR_LEN)} {t['terminados']}/{t['subtemas']} · "
        if t["hecho_min"] >= t["total_min"]:
            line += fmt_min(t["total_min"])
            if t["quiz_intermedio"] is not None:
                line += f" · quiz intermedio {t['quiz_intermedio']}%"
        else:
            line += f"{fmt_min(t['hecho_min'])} de {fmt_min(t['total_min'])}"
        lines.append(line)
    due, warn = due_reviews(reviews_text, today)
    lines += ["", f"**Repasos vencidos hoy:** {due}"
              + (f" ({warn} ⚠ falsa seguridad)" if warn else "")]
    if nxt["tipo"] == "subtema":
        what = lectura_link(plan.subs[nxt["id"]], vault_path)
    elif nxt["tipo"] == "quiz intermedio":
        what = f"Quiz intermedio {nxt['id']} {nxt['titulo']}"
    elif nxt["tipo"] == "examen final":
        what = "Examen final (`/study:exam`)"
    else:
        what = "Repaso (`/study:review`)"
    if nxt.get("min"):
        what += f" · ~{fmt_min(nxt['min'])}"
    lines.append(f"**Siguiente:** {what}")
    return lines


def rewrite_avance(path, block):
    text = read(path)
    if text is None:
        return False
    lines = text.split("\n")
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == "## Avance")
    except StopIteration:
        return False
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    tail = [""] if end < len(lines) else []
    lines[start + 1:end] = block + tail
    write(path, "\n".join(lines))
    return True


# ---------------------------------------------------------------- comandos

class Study:
    def __init__(self, directory):
        self.dir = directory
        self.plan_path = os.path.join(directory, "plan.md")
        text = read(self.plan_path)
        if text is None:
            raise PaceError(f"no existe {self.plan_path}: corré /study:init primero")
        self.plan = Plan(text)
        self.config = read(os.path.join(directory, "config.md")) or ""

    def progress(self, write_files=True, pct_before=None, today=None):
        today = today or dt.date.today().isoformat()
        plan = self.plan
        if pct_before is None:
            pct_before = plan.previous_pct()
        f, f0, n = plan.factor()
        exam_min = exam_minutes(self.config)
        p = compute_progress(plan, f, exam_min)
        nxt = next_step(plan, f, exam_min)
        updated = []
        if write_files:
            plan.set_header(*header_lines(p, f, f0, n))
            write(self.plan_path, plan.text())
            updated.append(self.plan_path)
            if uses_obsidian(self.config):
                inicio = os.path.join(self.dir, "Inicio.md")
                block = avance_block(p, f, n, nxt, plan,
                                     read(os.path.join(self.dir, "reviews.md")), today,
                                     config_value(self.config, "ruta en la bóveda"))
                if rewrite_avance(inicio, block):
                    updated.append(inicio)
        due, warn = due_reviews(read(os.path.join(self.dir, "reviews.md")), today)
        return {
            "f": f, "f_inicial": f0, "mediciones": n,
            "historial_f": factor_history(read(os.path.join(self.dir, "log.md"))),
            "pct_antes": pct_before, "pct": p["pct"],
            "delta": None if pct_before is None else p["pct"] - pct_before,
            "hecho_min": p["hecho_min"], "restante_min": p["restante_min"],
            "total_min": p["total_min"], "lectura_min": p["lectura_min"],
            "barra": progress_text(p), "temas": p["temas"], "siguiente": nxt,
            "repasos_vencidos": due, "repasos_falsa_seguridad": warn,
            "archivos_actualizados": updated,
        }

    def save_plan(self):
        write(self.plan_path, self.plan.text())

    def start(self, sid, inicio):
        s = self.plan.sub(sid)
        if s["mark"] in "x!":
            raise PaceError(f"el subtema {sid} ya está cerrado")
        other = self.plan.current()
        if other and other["id"] != sid:
            raise PaceError(f"el subtema {other['id']} está en curso: cerralo antes de empezar otro")
        resumed = s["mark"] == "~" and "Inicio" in s["children"]
        if not resumed:
            self.plan.set_mark(sid, "~")
            self.plan.set_child(sid, "Inicio", inicio)
            t = self.plan.topic(s["topic"])
            if not t["state"] or t["state"].strip().lower() == "pendiente":
                self.plan.set_topic_state(t["id"], "en curso")
            self.save_plan()
        s = self.plan.sub(sid)
        return {"subtema": sid, "inicio": s["children"]["Inicio"], "retomado": resumed,
                "en_pausa": "Pausa" in s["children"],
                "estimado_min": round(s["read"] * self.plan.factor()[0])}

    def _current_or(self, sid):
        s = self.plan.sub(sid) if sid else self.plan.current()
        if s is None or s["mark"] != "~":
            raise PaceError("no hay ningún subtema en curso")
        return s

    def pause(self, sid, at):
        s = self._current_or(sid)
        if "Pausa" in s["children"]:
            return {"subtema": s["id"], "en_pausa": True, "desde": s["children"]["Pausa"],
                    "ya_estaba": True}
        self.plan.set_child(s["id"], "Pausa", at)
        self.save_plan()
        return {"subtema": s["id"], "en_pausa": True, "desde": at, "ya_estaba": False}

    def resume(self, sid, at):
        s = self._current_or(sid)
        if "Pausa" not in s["children"]:
            return {"subtema": s["id"], "en_pausa": False, "pausado_min": paused_minutes(s),
                    "ya_estaba": True}
        since = dt.datetime.strptime(s["children"]["Pausa"], TIME_FMT)
        gap = max(0, int(round((dt.datetime.strptime(at, TIME_FMT) - since)
                               .total_seconds() / 60)))
        total = paused_minutes(s) + gap
        self.plan.remove_child(s["id"], "Pausa")
        self.plan.set_child(s["id"], "Pausado", f"{total} min")
        self.save_plan()
        return {"subtema": s["id"], "en_pausa": False, "esta_pausa_min": gap,
                "pausado_min": total, "ya_estaba": False}

    def close(self, sid, estado, fin, pretest=None, quiz=None, calibracion=None,
              descartar=None):
        plan = self.plan
        s = plan.sub(sid)
        if s["mark"] in "x!" and has_date(s["children"].get("Resultado")):
            raise PaceError(f"el subtema {sid} ya tiene resultado: no lo cierro dos veces")
        pct_before = plan.previous_pct()
        f, f0, n = plan.factor()
        est = round(s["read"] * f)
        fin_dt = dt.datetime.strptime(fin, TIME_FMT)
        minutes = r = None
        if "Inicio" in s["children"]:
            try:
                ini = dt.datetime.strptime(s["children"]["Inicio"], TIME_FMT)
                # si se cierra en pausa, el reloj se detuvo al pausar
                end = (dt.datetime.strptime(s["children"]["Pausa"], TIME_FMT)
                       if "Pausa" in s["children"] else fin_dt)
                minutes = int(round((end - ini).total_seconds() / 60)) - paused_minutes(s)
                r = minutes / s["read"]
            except ValueError:
                pass
        for key in ("Pausa", "Pausado"):
            plan.remove_child(sid, key)
        reason = discard_reason(minutes, r, f, descartar)
        f_new, n_new = f, n
        if reason is None:
            n_new = n + 1
            f_new = round(update_factor(f, r, n_new), 2)

        fecha = fin_dt.date().isoformat()
        parts = []
        if pretest:
            parts.append(f"pretest {pretest}")
        if quiz:
            parts.append(f"quiz {quiz}")
        parts.append(fecha)
        if reason is None:
            parts.append(f"tiempo {minutes} min (est. {est}) · r = {num(r)}")
            log_time = (f"{minutes} min (est. {est}) · r {num(r)} · "
                        f"f {num(f)} → {num(f_new)}")
        else:
            parts.append("tiempo no medido")
            log_time = f"no medido ({reason}) · f {num(f)}"
        plan.set_mark(sid, estado)
        plan.set_child(sid, "Resultado", " · ".join(parts))
        # el factor nuevo queda en el encabezado antes de recalcular el progreso
        plan.set_header("Tiempo total estimado: —",
                        f"Factor de ritmo: {num(f_new)} (inicial {num(f0)} · {mediciones(n_new)})",
                        plan.lines[plan.header["progress"]] if "progress" in plan.header
                        else "Progreso: —")
        append_log_row(os.path.join(self.dir, "log.md"),
                       f"| {fecha} | subtema | {sid} | {quiz or '—'} | {calibracion or '—'} "
                       f"| {log_time} |")
        out = self.progress(pct_before=pct_before, today=fecha)
        out.update({
            "subtema": sid, "estado": estado, "medido": reason is None,
            "motivo_descarte": reason, "tiempo_min": minutes, "estimado_min": est,
            "r": None if r is None else round(r, 2),
            "f_antes": f, "f_despues": f_new,
        })
        out["archivos_actualizados"].append(os.path.join(self.dir, "log.md"))
        return out

    def quiz_tema(self, tid, resultado, calibracion, fecha):
        plan = self.plan
        t = plan.topic(tid)
        if not t["subs"] or not all(s["mark"] in "x!" for s in t["subs"]):
            raise PaceError(f"el tema {t['id']} tiene subtemas sin cerrar")
        if has_date(t["quiz"]):
            raise PaceError(f"el tema {t['id']} ya tiene quiz intermedio: {t['quiz']}")
        pct_before = plan.previous_pct()
        plan.set_topic_quiz(t["id"], f"{fecha} · {resultado}")
        plan.set_topic_state(t["id"], "completo")
        self.save_plan()
        self.log("quiz intermedio", t["id"], resultado, calibracion, fecha=fecha)
        out = self.progress(pct_before=pct_before, today=fecha)
        out["tema"] = t["id"]
        return out

    def examen(self, resultado, calibracion, fecha):
        plan = self.plan
        if plan.exam_done:
            raise PaceError("el examen final ya está registrado en plan.md")
        pct_before = plan.previous_pct()
        plan.set_exam(f"{fecha} · {resultado}")
        self.save_plan()
        self.log("examen final", "todo", resultado, calibracion, fecha=fecha)
        return self.progress(pct_before=pct_before, today=fecha)

    def log(self, actividad, alcance, resultado=None, calibracion=None, tiempo=None,
            fecha=None):
        fecha = fecha or dt.date.today().isoformat()
        cells = [fecha, actividad, alcance, resultado or "—", calibracion or "—", tiempo or "—"]
        append_log_row(os.path.join(self.dir, "log.md"),
                       "| " + " | ".join(escape_cell(c) for c in cells) + " |")
        return {"log": cells}

    # -- repaso espaciado

    def reviews_path(self):
        return os.path.join(self.dir, "reviews.md")

    def review_update(self, concept, correct, conf, subtema=None, modo="quiz", today=None):
        today = today or dt.date.today()
        rv = Reviews(read(self.reviews_path()))
        table, row = rv.find(concept)
        cls = classify(correct, conf)
        mark = f"{'✅' if correct else '❌'} conf {conf} · {today.isoformat()}"
        exam = exam_date(self.config)
        out = {"clasificacion": cls, "cuenta_umbral": counts_for_threshold(correct, conf)}

        def done(accion, r, motivo=None):
            write(self.reviews_path(), rv.text())
            out.update({"accion": accion, "id": r.get("id"), "concepto": r.get("concepto"),
                        "subtema": r.get("subtema"), "prioridad": r.get("prioridad"),
                        "racha": int(r.get("racha") or 0) if "racha" in r else None,
                        "proximo": r.get("próximo"), "motivo": motivo})
            return out

        if cls in ("dominado", "sabido"):
            if row is None or table is rv.learned:
                out.update({"accion": "sin cambios", "motivo": "no está en la cola"})
                return out
            if modo != "repaso":
                out.update({"accion": "sin cambios", "id": row["id"],
                            "motivo": "solo los repasos suman racha"})
                return out
            if row_date(row, "último resultado") == today:
                out.update({"accion": "sin cambios", "id": row["id"],
                            "motivo": "ya se repasó hoy: un concepto avanza una vez por día"})
                return out
            streak = int(row.get("racha") or 0) + 1
            row["último resultado"] = mark
            if streak >= LEARNED_STREAK:
                rv.queue.remove(row)
                learned = {"id": row["id"], "concepto": row["concepto"],
                           "subtema": row["subtema"], "aprendido el": today.isoformat()}
                rv.learned.append(learned)
                out["racha"] = streak
                return done("aprendido", learned)
            row["racha"] = str(streak)
            row["próximo"] = next_review_date(today, INTERVALS[streak], exam).isoformat()
            return done("racha", row)

        # error, falsa seguridad o acierto frágil: entra o vuelve a empezar
        prio = PRIORITY_OF[cls]
        tomorrow = next_review_date(today, 1, exam).isoformat()
        if row is None:
            if not subtema:
                raise PaceError(f"el concepto {concept!r} es nuevo: falta --subtema")
            row = {"id": rv.next_id(), "concepto": escape_cell(concept), "subtema": subtema,
                   "prioridad": prio, "racha": "0", "próximo": tomorrow,
                   "último resultado": mark}
            rv.queue.append(row)
            return done("agregado", row)
        accion = "actualizado"
        if table is rv.learned:
            rv.learned.remove(row)
            row = {"id": row["id"], "concepto": row["concepto"], "subtema": row["subtema"]}
            rv.queue.append(row)
            accion = "vuelve a la cola"
        old = row.get("prioridad", "")
        row["prioridad"] = prio if priority_rank(prio) < priority_rank(old) or not old else old
        row["racha"] = "0"
        row["próximo"] = tomorrow
        row["último resultado"] = mark
        return done(accion, row)

    def due(self, limit=None, scope=None, include_all=False, today=None):
        today = today or dt.date.today()
        rv = Reviews(read(self.reviews_path()))
        rows = [r for r in rv.queue if in_scope(r.get("subtema", ""), scope)]
        far = dt.date.max

        def key(r):
            return (priority_rank(r.get("prioridad", "")), row_date(r, "próximo") or far)

        due = sorted((r for r in rows if (row_date(r, "próximo") or far) <= today), key=key)
        soon = today + dt.timedelta(days=3)
        listed = sorted(rows, key=key) if include_all else due
        shown = listed[:limit] if limit else listed
        return {
            "hoy": today.isoformat(),
            "vencidos": len(due),
            "lista": [review_view(r, today) for r in shown],
            "quedan_fuera": len(listed) - len(shown),
            "proximos_3_dias": sum(1 for r in rows
                                   if today < (row_date(r, "próximo") or far) <= soon),
            "en_cola": len(rows),
            "falsa_seguridad": sum(1 for r in rows if priority_rank(r.get("prioridad", "")) == 0),
            "aprendidos": len([r for r in rv.learned if in_scope(r.get("subtema", ""), scope)]),
            "por_subtema": count_by(rows, "subtema"),
        }

    def calibration(self):
        return calibration_from_log(read(os.path.join(self.dir, "log.md")))


def count_by(rows, col):
    out = {}
    for r in rows:
        out[r.get(col, "")] = out.get(r.get(col, ""), 0) + 1
    return out


def now():
    return dt.datetime.now().strftime(TIME_FMT)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dir", default="study", help="carpeta study/ (por defecto ./study)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    st = sub.add_parser("start", help="marcar un subtema en curso y guardar el inicio")
    st.add_argument("subtema")
    st.add_argument("--inicio", default=None, help="AAAA-MM-DD HH:MM (por defecto, ahora)")

    cl = sub.add_parser("close", help="cerrar un subtema: tiempo, r, factor y progreso")
    cl.add_argument("subtema")
    cl.add_argument("--estado", choices=["x", "!"], required=True,
                    help="x = aprobado, ! = aprobado con deuda")
    cl.add_argument("--fin", default=None, help="AAAA-MM-DD HH:MM (por defecto, ahora)")
    cl.add_argument("--pretest", help='p. ej. "1/3"')
    cl.add_argument("--quiz", help='p. ej. "4/5 (80%%)" o "3/5 (60%%) · revancha 2/3"')
    cl.add_argument("--calibracion", help='p. ej. "conf 4: 2/2 ✅ · conf 3: 1/2"')
    cl.add_argument("--descartar", metavar="MOTIVO",
                    help="no medir (p. ej. el subtema se retomó de otra sesión)")

    pr = sub.add_parser("progress", help="recalcular el progreso y la barra")
    pr.add_argument("--sin-escribir", action="store_true",
                    help="solo calcular, sin modificar archivos")

    for name, hlp in (("pause", "pausar el reloj del subtema en curso"),
                      ("resume", "reanudar el reloj del subtema en curso")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("subtema", nargs="?", help="por defecto, el que está [~]")
        p.add_argument("--hora", default=None, help="AAAA-MM-DD HH:MM (por defecto, ahora)")

    qt = sub.add_parser("quiz-tema", help="registrar el quiz intermedio de un tema")
    qt.add_argument("tema", help="p. ej. T1")
    qt.add_argument("--resultado", required=True, help='p. ej. "10/12 (83%%)"')
    qt.add_argument("--calibracion")
    qt.add_argument("--fecha", default=None)

    ex = sub.add_parser("examen", help="registrar el examen final en plan.md")
    ex.add_argument("--resultado", required=True, help='p. ej. "16/20 · 8,0"')
    ex.add_argument("--calibracion")
    ex.add_argument("--fecha", default=None)

    sc = sub.add_parser("score", help="puntaje, umbral y calibración de un cuestionario")
    sc.add_argument("respuestas", nargs="+",
                    help="c = correcta, i = incorrecta, seguida de la confianza: c4 i3 c1 …")
    sc.add_argument("--umbral", type=int, default=None,
                    help="por defecto, el de config.md (80%%)")

    ru = sub.add_parser("review-update", help="registrar una respuesta en la cola de repaso")
    ru.add_argument("concepto", help="texto del concepto o id (r12)")
    ru.add_argument("--correcta", choices=["si", "sí", "no"], required=True)
    ru.add_argument("--confianza", type=int, choices=[1, 2, 3, 4], required=True)
    ru.add_argument("--subtema", help="obligatorio si el concepto es nuevo")
    ru.add_argument("--modo", choices=["quiz", "repaso"], default="quiz",
                    help="repaso: un acierto sólido suma racha; quiz: solo carga errores")
    ru.add_argument("--fecha", default=None, help="AAAA-MM-DD (por defecto, hoy)")

    du = sub.add_parser("due", help="repasos vencidos, en orden de prioridad")
    du.add_argument("--limite", type=int, default=None)
    du.add_argument("--alcance", help="subtema (2.3) o tema (T2)")
    du.add_argument("--todos", action="store_true", help="incluir los que no vencieron")
    du.add_argument("--fecha", default=None)

    sub.add_parser("calibration", help="aciertos por nivel de confianza, desde log.md")

    lg = sub.add_parser("log", help="agregar una fila a log.md")
    lg.add_argument("actividad", help="quiz, repaso, examen diagnóstico…")
    lg.add_argument("alcance", help="p. ej. 2.3, T2, 6 conceptos")
    lg.add_argument("--resultado")
    lg.add_argument("--calibracion")
    lg.add_argument("--tiempo")

    args = ap.parse_args(argv)
    try:
        date = getattr(args, "fecha", None)
        day = dt.date.fromisoformat(date) if date else dt.date.today()
        if args.cmd == "score":
            cfg = read(os.path.join(args.dir, "config.md")) or ""
            out = score(parse_answers(args.respuestas),
                        args.umbral if args.umbral is not None else threshold(cfg))
        else:
            study = Study(args.dir)
            if args.cmd == "start":
                out = study.start(args.subtema, args.inicio or now())
            elif args.cmd == "close":
                out = study.close(args.subtema, args.estado, args.fin or now(), args.pretest,
                                  args.quiz, args.calibracion, args.descartar)
            elif args.cmd == "pause":
                out = study.pause(args.subtema, args.hora or now())
            elif args.cmd == "resume":
                out = study.resume(args.subtema, args.hora or now())
            elif args.cmd == "quiz-tema":
                out = study.quiz_tema(args.tema, args.resultado, args.calibracion,
                                      day.isoformat())
            elif args.cmd == "examen":
                out = study.examen(args.resultado, args.calibracion, day.isoformat())
            elif args.cmd == "review-update":
                out = study.review_update(args.concepto, args.correcta != "no",
                                          args.confianza, args.subtema, args.modo, day)
            elif args.cmd == "due":
                out = study.due(args.limite, args.alcance, args.todos, day)
            elif args.cmd == "calibration":
                out = study.calibration()
            elif args.cmd == "log":
                out = study.log(args.actividad, args.alcance, args.resultado,
                                args.calibracion, args.tiempo)
            else:
                out = study.progress(write_files=not args.sin_escribir)
    except (PaceError, ValueError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
