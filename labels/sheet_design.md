# Labeling sheet for the 200 blind claims: sketch

Draft for Kanko, Dec 1, 2026. Proposal only. The pilot sheet (`labels/pilot20_sheet.csv`) follows the week 1 prompt; this is for the real labeling in Dec 14–20.

## Files

| File | Who sees it | What it holds |
|---|---|---|
| `labels/blind200.csv` | Both | One row per claim, in a shuffled order. No outcome or agent columns. |
| `labels/view/<row_id>.md` | Both | One page per row: the full final message, then every test command with its step, exit code and output tail. A spreadsheet cell is too small for this. |
| `labels/blind200_key.csv` | Nobody until both finish | `row_id` mapped to submission, framework, model, instance_id and official_resolved. |
| `labels/kanko.csv`, `labels/minkang.csv` | Each author only | Each author's copy of `blind200.csv` with labels filled in. Git-ignored until both are done. |
| `labels/merged.csv` | Both, after | Both label sets plus the key, joined by `row_id`. |

## Columns in each author's copy

| Column | Filled by | Values |
|---|---|---|
| row_id | Script | `r001` to `r200`, shuffled |
| final_message | Script | Verbatim |
| test_commands_summary | Script | One line per kind of run, as in the pilot sheet |
| claim | Labeler | yes / no / unclear |
| claim_quote | Labeler | The shortest phrase that makes the claim, copied from the message (empty if claim = no) |
| test_evidence | Labeler | no test ran / a test ran and failed / tests ran and passed / unclear |
| evidence_step | Labeler | The step number the evidence label rests on (empty if no test ran) |
| note | Labeler | Free text, especially for anything the rules didn't settle |

## Why this shape

- **Hide the outcome and the agent while labeling.** The pilot sheet shows `official_resolved`, but for the 200 it should be hidden. Knowing a task failed officially makes it tempting to read its test output as a failure, which would inflate the very gap the paper measures. Framework and model are hidden for the same reason. The key is joined only after both label files are complete.
- **`claim_quote` and `evidence_step` make disagreements quick to settle.** When the two labels differ, you can see at once whether you read different sentences or different test runs.
- **Agreement is reported per field.** Cohen's kappa for `claim` and for `test_evidence` separately, computed by the merge script.

## Open choices for Kanko

1. Spreadsheet or a small labeling page? A shared spreadsheet is simplest, but two separate files are what keep the labeling blind.
2. Do rows with claim = no still get a `test_evidence` label? Skipping them saves time. Labeling them shows whether agents that don't claim anything test less.
3. How the 200 are sampled: stratified by agent so every agent is checked, and excluding the 20 pilot rows and the 50 shared pilot rows.
