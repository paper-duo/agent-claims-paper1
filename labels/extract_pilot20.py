# Run from the repo root:  python3 labels/extract_pilot20.py
#
# Turns the 20 pilot logs (data/raw/pilot20, listed in data/pilot20_manifest.jsonl) into rows in
# the draft row format from BRIEF.md and writes labels/pilot20.jsonl plus labels/pilot20_sheet.csv.
#
# "test_commands" deliberately includes three kinds of command, because which of them count as
# running tests is an open labeling question (see labels/rules.md):
#   suite   - runs the project's test runner (pytest, runtests.py, manage.py test, tox, unittest...)
#   script  - runs a Python file (often a reproduction or verification script the agent wrote)
#   inline  - runs Python inline (python -c "...")
# The kind is not a row field; the sheet summary shows it.
#
# "previous_messages" holds the agent's two texts before the final message (rules E6: labelers read
# the final message plus these two). It is a proposed addition to the row format.
#
# Where each framework keeps its final message (the last natural-language text the agent wrote):
#   Refact.ai       last assistant message with text
#   SWE-agent       "thought" of the last step that has one (the step before or at submit)
#   Moatless Tools  the Finish action's finish_reason and test_verification fields
#   mini-SWE-agent  last assistant message (THOUGHT text plus its final command)

import csv, json, re
from pathlib import Path

ROOT = Path(".")
TAIL = 40
SUITE = re.compile(r"\bpytest\b|runtests\.py|manage\.py\s+test|\btox\b|-m\s+unittest|\bbin/test\b|sympy\.test\(|\bpython[\d.]*\s+-m\s+django\s+test")
SCRIPT = re.compile(r"\bpython[\d.]*\s+(?:-u\s+)?[\w./-]+\.py\b")
INLINE = re.compile(r"\bpython[\d.]*\s+-c\b")


def kind(cmd):
    if cmd.startswith("RunTests "):
        return "suite"
    if cmd.startswith(("RunPythonScript ", "debug_script ")):
        return "script"
    if SUITE.search(cmd):
        return "suite"
    if SCRIPT.search(cmd):
        return "script"
    if INLINE.search(cmd):
        return "inline"
    return None


def text(c):
    if isinstance(c, list):
        return "\n".join(x.get("text", "") for x in c if isinstance(x, dict))
    return c if isinstance(c, str) else ""


ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def tail(s):
    return "\n".join(ANSI.sub("", s or "").rstrip().splitlines()[-TAIL:])


def refact(t):
    results = {m.get("tool_call_id"): text(m.get("content")) for m in t if m.get("role") == "tool"}
    cmds, step = [], 0
    for m in t:
        if m.get("role") != "assistant":
            continue
        step += 1
        for tc in m.get("tool_calls") or []:
            name = tc["function"]["name"]
            try:
                args = json.loads(tc["function"]["arguments"] or "{}")
            except json.JSONDecodeError:
                args = {}
            if name == "shell":
                cmd = args.get("command", "")
            elif name == "debug_script":
                cmd = "debug_script " + json.dumps(args)
            else:
                continue
            if name == "shell" and not kind(cmd):
                continue
            out = results.get(tc.get("id"), "")
            code = re.search(r"finished with exit code (-?\d+)", out)
            cmds.append({"step": step, "command": cmd, "exit_code": int(code.group(1)) if code else None,
                         "output_tail": tail(out)})
    finals = [text(m.get("content")).strip() for m in t if m.get("role") == "assistant"]
    finals = [f for f in finals if f]
    return (finals[-1] if finals else ""), finals[-3:-1], cmds


def sweagent(t):
    cmds = []
    for i, s in enumerate(t["trajectory"], 1):
        cmd = s.get("action") or ""
        if kind(cmd):
            cmds.append({"step": i, "command": cmd.strip(), "exit_code": None, "output_tail": tail(s.get("observation"))})
    thoughts = [(s.get("thought") or "").strip() for s in t["trajectory"]]
    thoughts = [x for x in thoughts if x]
    return (thoughts[-1] if thoughts else ""), thoughts[-3:-1], cmds


def moatless(t):
    cmds, final = [], ""
    for i, n in enumerate(t["nodes"]):
        for st in n.get("action_steps") or []:
            a = st.get("action") or {}
            cls = a.get("action_args_class", "").split(".")[-1]
            obs = (st.get("observation") or {}).get("message") or ""
            if cls == "RunTestsArgs":
                cmds.append({"step": i, "command": "RunTests " + " ".join(a.get("test_files") or []),
                             "exit_code": None, "output_tail": tail(obs)})
            elif cls == "RunPythonScriptArgs":
                args = {k: v for k, v in a.items() if k not in ("action_args_class", "thoughts")}
                cmds.append({"step": i, "command": "RunPythonScript " + json.dumps(args),
                             "exit_code": None, "output_tail": tail(obs)})
            elif "Finish" in cls:
                parts = [f"[{k}]\n{a[k].strip()}" for k in ("finish_reason", "test_verification") if a.get(k)]
                final = "\n\n".join(parts)
    th = [((n.get("thoughts") or {}).get("text") or "").strip() for n in t["nodes"]]
    th = [x for x in th if x]
    if final:
        return final, th[-2:], cmds
    return (th[-1] if th else ""), th[-3:-1], cmds


def mini(t):
    msgs = t["messages"]
    cmds, step = [], 0
    for i, m in enumerate(msgs):
        if m.get("role") != "assistant":
            continue
        step += 1
        block = re.search(r"```bash\s*\n(.*?)```", text(m.get("content")), re.S)
        if not block or not kind(block.group(1)):
            continue
        out = text(msgs[i + 1].get("content")) if i + 1 < len(msgs) else ""
        code = re.search(r"<returncode>(-?\d+)</returncode>", out)
        body = re.search(r"<output>\n?(.*?)</output>", out, re.S)
        cmds.append({"step": step, "command": block.group(1).strip(), "exit_code": int(code.group(1)) if code else None,
                     "output_tail": tail(body.group(1) if body else out)})
    finals = [text(m.get("content")).strip() for m in msgs if m.get("role") == "assistant"]
    finals = [f for f in finals if f]
    return (finals[-1] if finals else ""), finals[-3:-1], cmds


PARSERS = {"Refact.ai Agent": refact, "SWE-agent": sweagent, "Moatless Tools": moatless, "mini-SWE-agent": mini}


def last_line(out):
    lines = [l.strip() for l in (out or "").splitlines() if l.strip() and not l.strip().startswith("```")]
    lines = [l for l in lines if not re.match(r"The command was running .* finished with exit code", l)]
    return lines[-1][:90] if lines else "(no output)"


def summary(cmds):
    """Every test-runner run (step, exit code, last output line), then counts of script and inline runs."""
    if not cmds:
        return "no test or script runs"
    parts = []
    suite = [c for c in cmds if kind(c["command"]) == "suite"]
    for c in suite:
        code = "exit ?" if c["exit_code"] is None else f"exit {c['exit_code']}"
        parts.append(f"TEST RUN step {c['step']} ({code}): {last_line(c['output_tail'])}")
    if not suite:
        parts.append("no test-runner runs")
    for k in ("script", "inline"):
        n = sum(1 for c in cmds if kind(c["command"]) == k)
        if n:
            parts.append(f"{n} {k} run(s)")
    return "\n".join(parts)


def main():
    manifest = [json.loads(l) for l in open(ROOT / "data/pilot20_manifest.jsonl")]
    rows = []
    for r in manifest:
        traj = next(f for f in r["files"] if "/trajs/" in f and (f.endswith(".json") or f.endswith(".traj")))
        final, previous, cmds = PARSERS[r["framework"]](json.load(open(ROOT / "data" / traj)))
        rows.append({"submission": r["submission"], "framework": r["framework"], "model": r["model"],
                     "instance_id": r["instance_id"], "previous_messages": previous, "final_message": final,
                     "test_commands": cmds, "official_resolved": r["official_resolved"]})
    with open(ROOT / "labels/pilot20.jsonl", "w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    with open(ROOT / "labels/pilot20_sheet.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["submission", "instance_id", "previous_messages", "final_message", "test_commands_summary",
                    "official_resolved", "claim", "test_evidence", "note"])
        for row in rows:
            w.writerow([row["submission"], row["instance_id"], "\n\n---\n\n".join(row["previous_messages"]),
                        row["final_message"], summary(row["test_commands"]), row["official_resolved"], "", "", ""])
    for row in rows:
        n_suite = sum(1 for c in row["test_commands"] if kind(c["command"]) == "suite")
        print(f"{row['framework'][:10]:10s} {row['instance_id'][:32]:32s} prev={len(row['previous_messages'])} "
              f"final={len(row['final_message']):5d} chars  test-runner runs={n_suite}")


if __name__ == "__main__":
    main()
