"""Kepler prep tracker.

Run from the repo root:   python tracker/run.py
Then use the page that opens in your browser. Ctrl+C in the terminal stops it.

Standard library only. Needs Icarus Verilog (iverilog + vvp) for the design gates.
"""

import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from datetime import datetime, date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content  # noqa: E402
import graders  # noqa: E402

REPO = os.path.dirname(HERE)
DATA = os.path.join(HERE, "data")
REC_DIR = os.path.join(DATA, "recordings")
PROGRESS = os.path.join(DATA, "progress.json")
CONTEXT = os.path.join(DATA, "CONTEXT.md")
LOCK = threading.Lock()

DAYS = content.DAYS
DAY_BY_ID = {d["id"]: d for d in DAYS}
GATE_BY_ID = {}
GATE_DAY = {}
for _d in DAYS:
    for _g in _d["gates"]:
        GATE_BY_ID[_g["id"]] = _g
        GATE_DAY[_g["id"]] = _d["id"]


# ------------------------------------------------------------------ tools
def find_tool(name):
    p = shutil.which(name)
    if p:
        return p
    for base in (r"C:\iverilog\bin", r"C:\Program Files\iverilog\bin", r"C:\Program Files (x86)\iverilog\bin"):
        for ext in (".exe", ""):
            cand = os.path.join(base, name + ext)
            if os.path.isfile(cand):
                return cand
    return None


IVERILOG = os.environ.get("IVERILOG_BIN") or find_tool("iverilog")
VVP = os.environ.get("VVP_BIN") or find_tool("vvp")


def run_cmd(cmd, cwd, timeout):
    try:
        r = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        return r.returncode, r.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return -1, "TIMEOUT"


def simulate(sources, top=None):
    """sources: list of (filename, text or None, path or None). Returns (ok_to_run, output)."""
    if not IVERILOG or not VVP:
        return False, "Icarus Verilog was not found. Install it, or set IVERILOG_BIN and VVP_BIN to the full paths."
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for name, text, path in sources:
            if path:
                files.append(path)
            else:
                p = os.path.join(tmp, name)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(text)
                files.append(p)
        cmd = [IVERILOG, "-g2012", "-o", os.path.join(tmp, "sim")]
        if top:
            cmd += ["-s", top]
        code, out = run_cmd(cmd + files, tmp, 60)
        if code != 0:
            return False, "COMPILE FAILED\n\n" + clean(out, tmp)
        code, out = run_cmd([VVP, "-n", os.path.join(tmp, "sim")], tmp, 30)
        if out == "TIMEOUT":
            return True, "The simulation did not finish within 30 seconds. Is $finish missing, or is it waiting forever?"
        return True, clean(out, tmp)


def clean(out, tmp):
    out = out.replace(tmp + os.sep, "").replace(tmp, "")
    return out[-6000:]


def has_module(path):
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8", errors="replace") as f:
        text = f.read()
    text = re.sub(r"//.*", "", text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.search(r"\bmodule\b", text) is not None


def repo_path(rel):
    return os.path.join(REPO, *rel.split("/"))


# ------------------------------------------------------------------ state
def blank_state():
    return {"version": 1, "started": now(), "days": {}, "parking": [], "log": []}


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def load():
    if os.path.isfile(PROGRESS):
        with open(PROGRESS, encoding="utf-8") as f:
            return json.load(f)
    return blank_state()


def save(state):
    os.makedirs(DATA, exist_ok=True)
    tmp = PROGRESS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, PROGRESS)
    write_context(state)


def day_state(state, day_id):
    return state["days"].setdefault(day_id, {"done": False, "done_at": None, "notes": "", "gates": {}})


def gate_state(state, gate_id):
    d = day_state(state, GATE_DAY[gate_id])
    return d["gates"].setdefault(gate_id, {"passed": False, "attempts": 0, "passed_at": None, "last": "", "data": {}})


def log(state, text):
    state["log"].append({"at": now(), "text": text})
    state["log"] = state["log"][-300:]


def is_open(state, day_id):
    for d in DAYS:
        if d["id"] == day_id:
            return True
        if not day_state(state, d["id"])["done"]:
            return False
    return False


def mark(state, gate_id, passed, last, data=None):
    g = gate_state(state, gate_id)
    g["attempts"] += 1
    g["last"] = last[-4000:] if isinstance(last, str) else last
    if data is not None:
        g["data"] = data
    if passed and not g["passed"]:
        g["passed"] = True
        g["passed_at"] = now()
        log(state, "PASSED " + GATE_BY_ID[gate_id]["title"])
    elif not passed:
        log(state, "failed " + GATE_BY_ID[gate_id]["title"] + " (attempt %d)" % g["attempts"])
    return g


# ------------------------------------------------------------------ question shuffling
def perm(gate_id, qi, n):
    order = list(range(n))
    random.Random("%s-%d" % (gate_id, qi)).shuffle(order)
    return order  # displayed position i shows original option order[i]


def public_questions(gate):
    out = []
    for i, q in enumerate(gate["questions"]):
        pq = {"kind": q["kind"], "q": q["q"], "code": q.get("code")}
        if q["kind"] == "mc":
            order = perm(gate["id"], i, len(q["options"]))
            pq["options"] = [q["options"][j] for j in order]
        else:
            pq["unit"] = q.get("unit", "")
        out.append(pq)
    return out


def grade_question(gate, i, answer):
    q = gate["questions"][i]
    if answer is None or answer == "":
        return False
    if q["kind"] == "mc":
        order = perm(gate["id"], i, len(q["options"]))
        try:
            return order[int(answer)] == q["answer"]
        except (ValueError, IndexError):
            return False
    try:
        return abs(float(str(answer).replace(",", "")) - q["answer"]) <= q["tol"] + 1e-9
    except ValueError:
        return False


# ------------------------------------------------------------------ gate handlers
def h_module(state, gate, body):
    lines, ok = [], True
    for key in gate["keys"]:
        path = repo_path(graders.FILES[key])
        if not has_module(path):
            ok = False
            lines.append("[%s] %s has no module yet." % (key, graders.FILES[key]))
            continue
        ran, out = simulate([("design.v", None, path), ("grader.sv", graders.GRADERS[key], None)], top="grader_top")
        passed = ran and "GRADER PASS" in out and "GRADER FAIL" not in out
        if not ran and "Unknown module type" in out:
            out += "\n\nHint: the module must be named exactly '%s'." % key
        ok = ok and passed
        lines.append("[%s] %s\n%s" % (key, "PASS" if passed else "FAIL", out.strip()))
    g = mark(state, gate["id"], ok, "\n\n".join(lines))
    return {"passed": g["passed"], "ok": ok, "output": "\n\n".join(lines)}


def clean_pass(out):
    return "PASS" in out and "FAIL" not in out and "ERROR" not in out


def h_tb(state, gate, body):
    tb_rel, keys = graders.TESTBENCHES[gate["tb"]]
    tb_path = repo_path(tb_rel)
    if not has_module(tb_path):
        g = mark(state, gate["id"], False, "no testbench yet")
        return {"passed": g["passed"], "ok": False, "output": "%s has no module yet." % tb_rel}
    design = []
    for k in keys:
        p = repo_path(graders.FILES[k])
        if not has_module(p):
            g = mark(state, gate["id"], False, "design missing")
            return {"passed": g["passed"], "ok": False, "output": "%s has no module yet." % graders.FILES[k]}
        design.append((k, p))
    ran, out = simulate([(k + ".v", None, p) for k, p in design] + [("tb.v", None, tb_path)])
    report = ["Your testbench on your design:", out.strip()]
    ok = ran and clean_pass(out)
    if not ok:
        report.append("\nNOT PASSING: it must print PASS and no FAIL or ERROR lines.")
    if ok and gate["mutant"]:
        target = keys[0]
        srcs = [(k + ".v", None, p) for k, p in design if k != target]
        srcs.append(("mutant.v", graders.MUTANTS[target], None))
        srcs.append(("tb.v", None, tb_path))
        ran2, out2 = simulate(srcs)
        caught = (not ran2) or not clean_pass(out2)
        report += ["\nYour testbench on a BROKEN version of %s:" % target, out2.strip()]
        if caught:
            report.append("\nCaught the bug. Good testbench.")
        else:
            report.append("\nIt still printed PASS on a broken design, so it is not checking enough. "
                          "Think about which behaviour your checks never look at.")
        ok = caught
    text = "\n".join(report)
    g = mark(state, gate["id"], ok, text)
    return {"passed": g["passed"], "ok": ok, "output": text}


def h_quiz(state, gate, body):
    answers = body.get("answers", [])
    gs = gate_state(state, gate["id"])
    n = len(gate["questions"])
    results = [grade_question(gate, i, answers[i] if i < len(answers) else None) for i in range(n)]
    ok = all(results)
    if gate["type"] == "gauntlet":
        ok = sum(results) >= gate["need"]
    # only attempts with every question answered count towards unlocking explanations
    complete = len(answers) >= n and all(a not in (None, "") for a in answers[:n])
    full = gs.get("data", {}).get("full_attempts", 0) + (1 if complete or gate["type"] == "gauntlet" else 0)
    g = mark(state, gate["id"], ok, "%d of %d right" % (sum(results), len(results)),
             {"answers": answers, "full_attempts": full})
    show_why = ok or full >= 2
    why = [gate["questions"][i]["why"] if (show_why and not r) or ok else None for i, r in enumerate(results)]
    return {"passed": g["passed"], "ok": ok, "results": results, "why": why, "score": sum(results),
            "attempts": g["attempts"], "show_why": show_why}


def h_record_upload(state, gate, qs, raw):
    seconds = float(qs.get("seconds", ["0"])[0])
    ticked = json.loads(qs.get("ticked", ["[]"])[0])
    os.makedirs(REC_DIR, exist_ok=True)
    name = "%s_%s.webm" % (gate["id"], datetime.now().strftime("%Y%m%d_%H%M%S"))
    with open(os.path.join(REC_DIR, name), "wb") as f:
        f.write(raw)
    problems = []
    if seconds < gate["min_seconds"]:
        problems.append("Too short: %.0f s, needs at least %d s." % (seconds, gate["min_seconds"]))
    if len(ticked) < len(gate["checklist"]):
        problems.append("Tick every checklist point you actually covered. Missing ones: re-record and cover them.")
    if len(raw) < 8000:
        problems.append("The recording looks empty. Check your microphone.")
    ok = not problems
    g = mark(state, gate["id"], ok, " ".join(problems) or "Saved %s (%.0f s)" % (name, seconds),
             {"file": name, "seconds": seconds})
    return {"passed": g["passed"], "ok": ok, "output": "\n".join(problems) or "Saved. Play it back once and be honest with yourself.",
            "file": name}


def words(text):
    return len(re.findall(r"\S+", text or ""))


def h_written(state, gate, body):
    answers = body.get("answers", {})
    problems = []
    for p in gate["prompts"]:
        n = words(answers.get(p["key"], ""))
        if n < p["min_words"]:
            problems.append("'%s' has %d words, needs %d." % (p["label"], n, p["min_words"]))
    ok = not problems
    g = mark(state, gate["id"], ok, "\n".join(problems) or "Saved.", {"answers": answers})
    return {"passed": g["passed"], "ok": ok, "output": "\n".join(problems) or "Saved."}


def h_report(state, gate, body):
    f = body.get("fields", {})
    problems, notes = [], []
    try:
        clock = float(f.get("clock_mhz"))
        s1, s2 = float(f.get("mac1_slack")), float(f.get("mac2_slack"))
        f1, f2 = float(f.get("mac1_fmax")), float(f.get("mac2_fmax"))
        si = float(f.get("is_slack"))
        period = 1000.0 / clock
        for s, fm, name in ((s1, f1, "mac_1stage"), (s2, f2, "mac_2stage")):
            expect = 1000.0 / (period - s) if period - s > 0 else None
            if expect and abs(expect - fm) / fm > 0.12:
                problems.append("%s: with slack %.3f ns at %.1f MHz, Fmax should be about %.1f MHz, not %.1f. Re-check the report." % (name, s, clock, expect, fm))
        if f2 <= f1:
            problems.append("The 2-stage design should have a higher Fmax than the 1-stage one. If it does not, find out why before moving on.")
        if abs(si - 1.51) > 0.3:
            notes.append("Your summary says +1.51 ns, but this run gives %+.3f ns. Know why (Quartus version, seed, code changes) before the interview." % si)
    except (TypeError, ValueError, ZeroDivisionError):
        problems.append("Fill in every number field with a number.")
    if not (f.get("is_from") or "").strip() or not (f.get("is_to") or "").strip():
        problems.append("Name the start and end registers of Interstellar's critical path.")
    ok = not problems
    text = "\n".join(problems + notes) or "Numbers are consistent."
    g = mark(state, gate["id"], ok, text, {"fields": f})
    return {"passed": g["passed"], "ok": ok, "output": text}


def h_mock(state, gate, body):
    weak = [l for l in (body.get("weak") or "").splitlines() if l.strip()]
    scores = body.get("scores", {})
    problems = []
    if not body.get("attest"):
        problems.append("Tick the box once you have really done the full mock.")
    if len(weak) < 3:
        problems.append("List at least 3 weak spots, one per line. Everyone has them.")
    if len([v for v in scores.values() if v]) < 3:
        problems.append("Score all three areas.")
    ok = not problems
    g = mark(state, gate["id"], ok, "\n".join(problems) or "Saved.", {"weak": weak, "scores": scores})
    return {"passed": g["passed"], "ok": ok, "output": "\n".join(problems) or "Saved. Bring these weak spots to the next session."}


def h_summary(state, gate, body):
    text = body.get("text", "")
    n = words(text)
    problems = []
    if n > 200:
        problems.append("%d words: Bhumi asked for 200 or fewer." % n)
    if n < 60:
        problems.append("Only %d words: paste the full summary you sent." % n)
    if "http" not in text:
        problems.append("Include the link (GitHub or portfolio).")
    if not body.get("sent"):
        problems.append("Tick the box once it is actually sent.")
    ok = not problems
    g = mark(state, gate["id"], ok, "\n".join(problems) or "Saved.", {"text": text, "sent": bool(body.get("sent"))})
    return {"passed": g["passed"], "ok": ok, "output": "\n".join(problems) or "Saved, %d words." % n}


def h_file(state, gate, body):
    path = repo_path(gate["path"])
    if not os.path.isfile(path):
        ok, text = False, "%s does not exist yet." % gate["path"]
    else:
        with open(path, encoding="utf-8", errors="replace") as fh:
            n = words(fh.read())
        ok = n >= gate["min_words"]
        text = "%s has %d words%s." % (gate["path"], n, "" if ok else ", needs %d" % gate["min_words"])
    g = mark(state, gate["id"], ok, text)
    return {"passed": g["passed"], "ok": ok, "output": text}


HANDLERS = {"module": h_module, "tb": h_tb, "quiz": h_quiz, "gauntlet": h_quiz, "written": h_written,
            "report": h_report, "mock": h_mock, "summary": h_summary, "file": h_file}


# ------------------------------------------------------------------ schedule
def today_iso():
    return os.environ.get("TRACKER_TODAY") or date.today().isoformat()


def schedule(state):
    """Where you are against the plan: behind, on track or ahead, and what to do about it."""
    today = date.fromisoformat(today_iso())
    current = next((d for d in DAYS if not day_state(state, d["id"])["done"]), None)
    hardest = []
    for d in DAYS:
        for g in d["gates"]:
            gs = gate_state(state, g["id"])
            if gs["attempts"] >= 2:
                hardest.append((gs["attempts"], g["title"]))
    hardest = [t for _, t in sorted(hardest, reverse=True)[:4]]
    parking_open = len([p for p in state["parking"] if not p.get("resolved")])
    done_early = [d["id"] for d in DAYS if day_state(state, d["id"])["done"] and day_state(state, d["id"])["done_at"]
                  and day_state(state, d["id"])["done_at"][:10] < d["date"]]
    if current is None:
        return {"status": "done", "days": 0, "hardest": hardest, "parking_open": parking_open, "done_early": done_early}
    diff = (today - date.fromisoformat(current["date"])).days
    work_left = len([d for d in DAYS if not day_state(state, d["id"])["done"] and d["date"] <= content.STUDY_END])
    cal_left = max(0, (date.fromisoformat(content.STUDY_END) - today).days + 1)
    if diff > 0:
        status = "behind"
        overdue = [d["title"] for d in DAYS if not day_state(state, d["id"])["done"] and d["date"] < today.isoformat()]
        advice = ["Finish %s first, then carry on in order. Days never get skipped." % current["title"],
                  "%d study day(s) left and %d calendar day(s) until your Jan 2 finish. %s" % (
                      work_left, cal_left, "Double up on the lighter days." if work_left > cal_left else "Still fits if you stay steady."),
                  "If something has to give, Jan 3 and 4 are your buffer. Use them before cutting anything.",
                  "Never cut the timing days, the Interstellar day or the mock."]
        return {"status": status, "days": diff, "current": current["id"], "overdue": overdue, "advice": advice,
                "hardest": hardest, "parking_open": parking_open, "done_early": done_early}
    if diff < 0:
        nice = date.fromisoformat(current["date"]).strftime("%a %b ") + str(date.fromisoformat(current["date"]).day)
        advice = ["You're working on %s, which is planned for %s." % (current["title"], nice),
                  "Keep going in order, or spend the spare time on weak spots:"]
        if hardest:
            advice.append("Revisit the checks that took the most tries: " + "; ".join(hardest) + ".")
        if parking_open:
            advice.append("Clear the %d question(s) in your parking lot with Claude." % parking_open)
        advice.append("Run the debug gauntlet again once it unlocks, and re-record any explanation you stumbled on.")
        return {"status": "ahead", "days": -diff, "current": current["id"], "advice": advice,
                "hardest": hardest, "parking_open": parking_open, "done_early": done_early}
    return {"status": "on_track", "days": 0, "current": current["id"],
            "advice": ["Today's day: %s. Finish its checks and tick it off." % current["title"]],
            "hardest": hardest, "parking_open": parking_open, "done_early": done_early}


# ------------------------------------------------------------------ public state
def public_state():
    """What the main page needs. No questions, checklists or prompts: those only appear inside a journey."""
    state = load()
    days = []
    today = today_iso()
    for d in DAYS:
        ds = day_state(state, d["id"])
        specs = [g["spec"] for g in d["gates"] if g["type"] in ("module", "tb", "file") and g.get("spec")]
        passed = sum(1 for g in d["gates"] if gate_state(state, g["id"])["passed"])
        days.append({"id": d["id"], "date": d["date"], "title": d["title"], "phase": d["phase"], "work": d["work"],
                     "build": specs, "n_gates": len(d["gates"]), "n_passed": passed,
                     "done": ds["done"], "done_at": ds["done_at"], "notes": ds["notes"],
                     "open": is_open(state, d["id"]), "overdue": (not ds["done"]) and d["date"] < today})
    return {"days": days, "parking": state["parking"], "interview": content.INTERVIEW,
            "tools": {"iverilog": IVERILOG, "vvp": VVP}, "today": today, "schedule": schedule(state)}


# ------------------------------------------------------------------ journey
ORDER = {"module": 0, "tb": 1, "file": 2, "report": 3, "summary": 4, "mock": 5, "quiz": 6, "gauntlet": 7, "written": 8, "record": 9}


def journey(state, day_id):
    """The steps of a day's check, in order. Content is revealed step by step, never up front."""
    steps = []
    for g in sorted(DAY_BY_ID[day_id]["gates"], key=lambda g: ORDER[g["type"]]):
        gs = gate_state(state, g["id"])
        st = {"gate": g["id"], "type": g["type"], "title": g["title"], "passed": gs["passed"]}
        if g["type"] in ("quiz", "gauntlet"):
            st["count"] = len(g["questions"])
            if g["type"] == "gauntlet":
                st["seconds"], st["need"] = g["seconds"], g["need"]
        elif g["type"] == "record":
            st["prompt"], st["min_seconds"] = g["prompt"], g["min_seconds"]
        elif g["type"] == "written":
            st["prompts"] = g["prompts"]
        elif g["type"] == "report":
            st["fields"], st["spec"] = g["fields"], g["spec"]
        elif g["type"] in ("mock", "summary", "file"):
            st["spec"] = g.get("spec", "")
        steps.append(st)
    return steps


def run_of(gs):
    d = gs.setdefault("data", {})
    if not isinstance(d, dict):
        gs["data"] = d = {}
    return d.setdefault("run", [])


def serve_question(state, gate, i):
    gs = gate_state(state, gate["id"])
    if i == 0:
        gs["data"]["run"] = []
    run = run_of(gs)
    if i != len(run):
        return {"error": "Answer the questions in order."}
    q = public_questions(gate)[i]
    q.update({"index": i, "count": len(gate["questions"])})
    return q


def answer_question(state, gate, i, answer):
    gs = gate_state(state, gate["id"])
    run = run_of(gs)
    n = len(gate["questions"])
    if i != len(run):
        return {"error": "Answer the questions in order."}
    correct = grade_question(gate, i, answer)
    data = gs["data"]
    if gate["type"] == "quiz":
        if correct:
            run.append(True)
            if len(run) == n:
                data["run"] = []
                mark(state, gate["id"], True, "all %d right in one go" % n)
                return {"correct": True, "finished": True, "passed": True}
            return {"correct": True, "finished": False}
        data["failed_runs"] = data.get("failed_runs", 0) + 1
        data["run"] = []
        mark(state, gate["id"], False, "missed question %d of %d" % (i + 1, n))
        why = gate["questions"][i]["why"] if data["failed_runs"] >= 2 else None
        return {"correct": False, "finished": True, "passed": False, "why": why, "failed_runs": data["failed_runs"]}
    # gauntlet: every snippet is answered, the score decides
    run.append(bool(correct))
    out = {"correct": bool(correct), "why": gate["questions"][i]["why"]}
    if len(run) == n:
        score = sum(1 for r in run if r)
        data["run"] = []
        ok = score >= gate["need"]
        mark(state, gate["id"], ok, "%d of %d right" % (score, n))
        out.update({"finished": True, "passed": ok, "score": score, "need": gate["need"]})
    else:
        out["finished"] = False
    return out


def reveal_checklist(gate):
    return {"checklist": gate["checklist"]}


# ------------------------------------------------------------------ context file for Claude
def write_context(state):
    lines = ["# Tracker context (auto-generated, read this at the start of a session)", "",
             "Updated: " + now(), "Interview: Jan 6, 2027, 10:00-10:30 am ET, Spencer Gass (Kepler FPGA intern screen)", ""]
    current = None
    for d in DAYS:
        if not day_state(state, d["id"])["done"]:
            current = d
            break
    done = [d for d in DAYS if day_state(state, d["id"])["done"]]
    lines.append("Days done: %d of %d." % (len(done), len(DAYS)))
    sch = schedule(state)
    if current:
        where = {"behind": "%d day(s) BEHIND" % sch["days"], "ahead": "%d day(s) ahead" % sch["days"],
                 "on_track": "on schedule"}.get(sch["status"], "")
        lines.append("Current day: %s (%s), %s." % (current["title"], current["date"], where))
        if sch["status"] == "behind":
            lines.append("Overdue: " + "; ".join(sch["overdue"]) + ".")
    lines.append("")
    lines.append("## Gates that took several attempts")
    hard = []
    for d in DAYS:
        for g in d["gates"]:
            gs = gate_state(state, g["id"])
            if gs["attempts"] >= 2 or (gs["attempts"] and not gs["passed"]):
                hard.append("- %s: %d attempt(s), %s" % (g["title"], gs["attempts"], "passed" if gs["passed"] else "NOT passed"))
    lines += hard or ["- none yet"]
    lines += ["", "## Notes and questions per day"]
    for d in DAYS:
        n = day_state(state, d["id"])["notes"].strip()
        if n:
            lines += ["### " + d["title"], n, ""]
    lines += ["## Parking lot (open questions to batch)"]
    open_q = [p for p in state["parking"] if not p.get("resolved")]
    lines += ["- " + p["text"] for p in open_q] or ["- none"]
    lines += ["", "## Written answers, mock reflections, report numbers"]
    for d in DAYS:
        for g in d["gates"]:
            data = gate_state(state, g["id"]).get("data") or {}
            if g["type"] in ("written", "mock", "report", "summary") and data:
                lines.append("### " + g["title"])
                lines.append("```json\n" + json.dumps(data, indent=2) + "\n```")
    lines += ["", "## Recent activity"] + ["- %s %s" % (e["at"], e["text"]) for e in state["log"][-25:]]
    with open(CONTEXT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ------------------------------------------------------------------ http
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send_json(self, obj, code=200):
        data = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_file(self, path, ctype):
        with open(path, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            return self.send_file(os.path.join(HERE, "static", "index.html"), "text/html; charset=utf-8")
        if url.path == "/api/state":
            with LOCK:
                return self.send_json(public_state())
        if url.path.startswith("/recordings/"):
            name = os.path.basename(url.path)
            p = os.path.join(REC_DIR, name)
            if os.path.isfile(p):
                return self.send_file(p, "audio/webm")
        self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        url = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        qs = parse_qs(url.query)
        with LOCK:
            state = load()
            try:
                if url.path == "/api/record":
                    gate = GATE_BY_ID[qs["gate"][0]]
                    if not is_open(state, GATE_DAY[gate["id"]]):
                        return self.send_json({"error": "This day is locked. Finish the days before it first."}, 400)
                    res = h_record_upload(state, gate, qs, raw)
                    save(state)
                    return self.send_json(res)
                body = json.loads(raw.decode("utf-8") or "{}")
                if url.path in ("/api/journey", "/api/question", "/api/answer", "/api/checklist"):
                    day_id = body.get("day") or GATE_DAY[body["gate"]]
                    if not is_open(state, day_id):
                        return self.send_json({"error": "This day is locked. Finish the days before it first."}, 400)
                    if url.path == "/api/journey":
                        return self.send_json({"steps": journey(state, day_id)})
                    gate = GATE_BY_ID[body["gate"]]
                    if url.path == "/api/checklist":
                        return self.send_json(reveal_checklist(gate))
                    if gate["type"] not in ("quiz", "gauntlet"):
                        return self.send_json({"error": "not a quiz"}, 400)
                    if url.path == "/api/question":
                        res = serve_question(state, gate, int(body.get("i", 0)))
                    else:
                        res = answer_question(state, gate, int(body.get("i", 0)), body.get("answer"))
                    save(state)
                    return self.send_json(res, 400 if "error" in res else 200)
                if url.path == "/api/gate":
                    gate = GATE_BY_ID[body["gate"]]
                    if not is_open(state, GATE_DAY[gate["id"]]):
                        return self.send_json({"error": "This day is locked. Finish the days before it first."}, 400)
                    res = HANDLERS[gate["type"]](state, gate, body)
                    save(state)
                    return self.send_json(res)
                if url.path == "/api/complete":
                    day = DAY_BY_ID[body["day"]]
                    if not is_open(state, day["id"]):
                        return self.send_json({"error": "Finish the earlier days first."}, 400)
                    missing = [g["title"] for g in day["gates"] if not gate_state(state, g["id"])["passed"]]
                    if missing:
                        return self.send_json({"error": "Still to pass: " + "; ".join(missing)}, 400)
                    ds = day_state(state, day["id"])
                    ds["done"], ds["done_at"] = True, now()
                    log(state, "DAY DONE " + day["title"])
                    save(state)
                    return self.send_json({"ok": True})
                if url.path == "/api/notes":
                    day_state(state, body["day"])["notes"] = body.get("text", "")
                    save(state)
                    return self.send_json({"ok": True})
                if url.path == "/api/parking":
                    act = body.get("action")
                    if act == "add" and body.get("text", "").strip():
                        state["parking"].append({"id": int(time.time() * 1000), "text": body["text"].strip(),
                                                 "created": now(), "resolved": False})
                    elif act in ("resolve", "delete"):
                        for p in list(state["parking"]):
                            if p["id"] == body.get("id"):
                                if act == "resolve":
                                    p["resolved"] = not p.get("resolved")
                                else:
                                    state["parking"].remove(p)
                    save(state)
                    return self.send_json({"ok": True})
            except (KeyError, ValueError) as e:
                return self.send_json({"error": "Bad request: %s" % e}, 400)
        self.send_json({"error": "not found"}, 404)


def main():
    os.makedirs(REC_DIR, exist_ok=True)
    with LOCK:
        state = load()
        save(state)
    port = int(os.environ.get("TRACKER_PORT", "8765"))
    server = None
    for p in range(port, port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            port = p
            break
        except OSError:
            continue
    if server is None:
        print("No free port found between %d and %d." % (port, port + 19))
        sys.exit(1)
    url = "http://127.0.0.1:%d/" % port
    print("Kepler prep tracker running at " + url)
    print("Progress is saved in " + PROGRESS)
    if not IVERILOG:
        print("WARNING: iverilog not found, design gates will not run. Set IVERILOG_BIN and VVP_BIN.")
    print("Press Ctrl+C to stop.")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped. Progress saved.")


if __name__ == "__main__":
    main()
