# Project: do coding agents' "tests pass" claims hold up?

A research paper by two authors:
- **Minkang:** owns logs, parsers, official results and analysis.
- **Kanko:** owns labeling rules, the claim extractor, labels and the classifier.

Full context is in `BRIEF.md`. Read it at the start of every session. Decisions are in `DECISIONS.md`.

## Rules

- **Humans make the calls.** Stop and ask, or add a "Needs decision" item, before you settle anything that changes:
  - what the paper claims,
  - how a case is labeled,
  - the row format,
  - which submissions are in the dataset,
  - or the scope.
- **Never edit human-owned files.** These are `DECISIONS.md` and the human label files `labels/minkang.csv` and `labels/kanko.csv`. Propose text instead.
- **Never invent a citation.** Cite only entries in `paper/refs.bib`, which is exported from the shared Zotero library. If a source you need is missing, say so.
- **Never type a number into the paper.** Numbers and tables come from scripts in `analysis/`, which write `paper/numbers.tex` and the figures.
- **Respect the freeze.** After the analysis freeze on Dec 20, 2026, don't rerun or change the analysis without a logged decision.
- **Keep raw logs out of git.** They go in `data/raw/`, which git ignores. Commit only scripts and processed JSONL.
- **Keep the row format stable.** It is defined in `BRIEF.md` § Row format. Don't add, rename or drop fields without a decision.
- **Keep labeling blind.** Never show one author's labels to the other before both label files are complete.
- **Watch API cost.** Paper 1's total budget is under $100. Run on a 20-item sample first, and print the estimated cost before any full run.
- **Log every run** in `analysis/LOG.md`: date, command, commit, result, and what it means.
- **Keep the code simple.** Plain Python scripts, the fewest functions that do the job, and no framework unless it does real work. Each script runs from the repo root with one command, written at its top.
- **Work through pull requests.** The other author reviews anything that touches labels, the row format, the labeling rules or numbers in the paper.
- **Nothing from either author's employer.** No company code, data, tools or accounts.

## Layout

```
CLAUDE.md  BRIEF.md  DECISIONS.md
data/       download and parse scripts; data/raw/ is ignored by git
labels/     rules.md, minkang.csv, kanko.csv, merged.csv, the merge and kappa script
analysis/   scripts that write paper/numbers.tex and the figures; LOG.md
paper/      LaTeX source and refs.bib
```
