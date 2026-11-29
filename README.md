# Do coding agents' "tests pass" claims hold up?

Paper 1 by Minkang and Kanko. Private until we post to arXiv.

Start with `BRIEF.md` (the plan), then `DECISIONS.md` (what's agreed so far). `CLAUDE.md` holds the rules Claude Code follows in this repo. `HANDOFF.md` is the original handoff note from Nov 26.

## Layout

```
data/       download and parse scripts, manifests, processed JSONL (data/raw/ is not committed)
labels/     labeling rules, labeling sheet, merge and kappa script
analysis/   scripts that write paper/numbers.tex and the figures; LOG.md
paper/      LaTeX source and refs.bib
```

## Raw logs

Raw logs come from the public SWE-bench submissions bucket (`s3://swe-bench-submissions`) and are not stored here. Download them on your own computer; Claude's cloud workspace can't reach the bucket.

```
python3 data/get_pilot_logs.py
```

To confirm your copy matches the one we labeled (prints `OK` per file):

```
cd data/raw && shasum -a 256 -c ../pilot20_sha256.txt
```

## Blind labeling

`labels/minkang.csv` and `labels/kanko.csv` are git-ignored so neither author sees the other's labels early. When both are complete, remove those two lines from `.gitignore` and commit both files together in one pull request.
