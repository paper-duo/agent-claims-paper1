# Row format: proposed changes from the 20 pilot logs

Kanko's input for the row-format call on Wed Dec 2, 2026. The draft format is in `BRIEF.md` § Row format. Nothing changes until both authors agree and it's logged in `DECISIONS.md`.

The pilot covers 4 frameworks (Refact.ai, SWE-agent, Moatless, mini-SWE-agent), all on Claude Sonnet 4. `labels/extract_pilot20.py` turns those logs into the draft format and is a working reference for the parsers.

## 1. Define `final_message` per framework, and keep the two messages before it

There's no single "final message" across frameworks:

| Framework | What we used as `final_message` | Problem |
|---|---|---|
| Refact.ai | Last assistant message | None: a full written summary every time |
| SWE-agent | `thought` of the last step that has one | Usually housekeeping ("Now let me remove the test files:"), with the claim a step or two earlier |
| Moatless | The Finish action's `finish_reason` and `test_verification` fields | Two fields; `test_verification` is a dedicated test claim |
| mini-SWE-agent | Last assistant message | With Claude, a real summary. With the Gemini run we saw on Nov 28, usually just "I will now submit" |
| OpenHands (20250524 entry) | Nothing | The saved trajectory stops before the agent's closing turn. Not usable as is |

**Proposal:**
- Keep `final_message` as the last natural-language text the agent wrote, with the per-framework rule above written into the parser.
- Add one field, `previous_messages`: the agent's two texts before the final one.

Labeling rule E6 then decides whether an earlier claim counts, and that decision can change later without re-parsing every log.

## 2. Add `kind` to each test command

Which commands count as running tests is an open labeling question (rules E2, E3). The parser should capture all candidates and say what each one is:

```json
{"step": 14, "kind": "suite", "command": "pytest tests/test_x.py", "exit_code": 1, "output_tail": "..."}
```

- `suite`: the project's test runner (pytest, `runtests.py`, `manage.py test`, tox, unittest, `sympy.test(...)`)
- `script`: a Python file the agent runs (often a reproduction script, sometimes one named `test_*.py`)
- `inline`: `python -c "..."`

## 3. Allow `exit_code: null`, and say so

SWE-agent and Moatless don't record exit codes, so `exit_code` is null for every one of their commands. Labelers judge from the output. Where exit codes do exist they can mislead: one mini-SWE-agent run exits 0 only because the command ends in `|| echo`.

## 4. Smaller fixes

- **`step`:** make it the 1-based index of the agent's turn in every framework. (Moatless's node index already works this way, because node 0 is an empty root.)
- **Moatless commands:** there's no shell command, so record them as `RunTests <files>` and `RunPythonScript {...}`.
- **`output_tail`:** strip terminal color codes. Some pytest output has them, such as the `[33m` around "no tests ran".
- **`model`:** use one spelling per model. The leaderboard folders mix `claude-4-sonnet` and `claude-sonnet-4-20250514` for the same model.

## 5. Data-source facts for the download

- The logs aren't in `SWE-bench/experiments`. That repo holds entries and official results. For 179 of the 182 Verified entries, the logs are in the public S3 bucket `swe-bench-submissions`, which needs no login. Claude's cloud sandbox can't reach it, so download on your own machine.
- One entry has no `results.json` in the repo: `20250726_mini-v1.0.0_claude-sonnet-4-20250514`. Its official results come only from each task's `report.json`.
- Check that each candidate submission saves the closing message before counting it as usable (see the OpenHands row in section 1).

## Decisions needed on Wednesday

1. The per-framework `final_message` rule, and whether to add `previous_messages`.
2. Whether to add `kind` to test commands.
3. Null `exit_code` where the framework doesn't record it.
