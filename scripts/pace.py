#!/usr/bin/env python3
"""Factor de ritmo y progreso del plan de estudio.

Hace las cuentas que antes hacía el agente a mano, siempre igual:

  pace.py start <subtema> [--inicio "AAAA-MM-DD HH:MM"]
      Marca el subtema en curso [~] y guarda la hora de inicio.

  pace.py close <subtema> --estado x|! [--fin "AAAA-MM-DD HH:MM"]
                [--pretest 1/3] [--quiz "4/5 (80%)"] [--calibracion "..."]
                [--descartar "motivo"]
      Mide el tiempo y r, aplica el descarte y actualiza f, escribe el
      Resultado del subtema y la fila de log.md, y recalcula el progreso.

  pace.py progress [--sin-escribir]
      Recalcula hecho, restante, total y la barra, reescribe el encabezado
      de plan.md y el bloque "Avance" de Inicio.md (si se usa Obsidian).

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
        return "pasaron más de 3 horas entre el inicio y el fin"
    if r < 0.25 * f:
        return "r muy bajo: probablemente se salteó parte del subtema"
    if r > 4 * f:
        return "r muy alto: probablemente quedó la sesión abierta"
    return None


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
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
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

    def start(self, sid, inicio):
        s = self.plan.sub(sid)
        if s["mark"] in "x!":
            raise PaceError(f"el subtema {sid} ya está cerrado")
        resumed = s["mark"] == "~" and "Inicio" in s["children"]
        if not resumed:
            self.plan.set_mark(sid, "~")
            self.plan.set_child(sid, "Inicio", inicio)
            write(self.plan_path, self.plan.text())
        s = self.plan.sub(sid)
        return {"subtema": sid, "inicio": s["children"]["Inicio"], "retomado": resumed,
                "estimado_min": round(s["read"] * self.plan.factor()[0])}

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
                minutes = int(round((fin_dt - ini).total_seconds() / 60))
                r = minutes / s["read"]
            except ValueError:
                pass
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

    args = ap.parse_args(argv)
    try:
        study = Study(args.dir)
        if args.cmd == "start":
            out = study.start(args.subtema, args.inicio or now())
        elif args.cmd == "close":
            out = study.close(args.subtema, args.estado, args.fin or now(), args.pretest,
                              args.quiz, args.calibracion, args.descartar)
        else:
            out = study.progress(write_files=not args.sin_escribir)
    except (PaceError, ValueError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 1
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
