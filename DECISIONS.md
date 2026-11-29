# Decisions

Only the authors edit this file. Add a row for every call that changes the paper, the data, the labels or the scope, and keep earlier rows. Status is `agreed`, or `proposed` until both authors agree.

## Made

| # | Date | Decision | Why | Status |
|---|---|---|---|---|
| 1 | 2026-11-26 | Paper 1 is "Do coding agents' 'tests pass' claims hold up?" on public SWE-bench Verified leaderboard logs. "Does the agent check its own work" (#2) folds into it | Of 11 topics checked against prior work, it has the clearest open gap, public data and the lowest cost (under $100) | proposed |
| 2 | 2026-11-26 | Post to arXiv by Dec 31, 2026. The same paper then goes to an ICLR 2027 workshop (about Feb 1), and a full version to ASE 2027 (Mar 10) or ICSE 2028 (about Jun 30), chosen by Feb 15 | Close papers came out in Nov 2026, so posting early matters. No conference deadline falls before Jan 1 | proposed |
| 3 | 2026-11-26 | Scope: 6–8 agents, 200 claims labeled by both authors blind, one main result (claims vs. reality per agent) and one secondary (relation to solve rate) | Fits 5 weeks at 6–8 h/week each | proposed |
| 4 | 2026-11-26 | Split: Minkang owns logs, parsers, official results and analysis. Kanko owns labeling rules, the claim extractor, the labeling sheet, agreement and the classifier | Each half feeds its owner's next paper | proposed |
| 5 | 2026-11-26 | Authorship: Minkang first author on paper 1, Kanko first author on paper 2, both on both | Paper 1 is in Minkang's lane; paper 2 is in Kanko's | proposed, confirm at kickoff |
| 6 | 2026-11-26 | Lanes after paper 1: Minkang takes coding-agent trust, Kanko takes games and multimodal models | Each of us builds a reputation in one area | proposed |
| 7 | 2026-11-26 | Backup topic if the logs fail the go/no-go: #9, where board reading breaks (text vs. image game boards) | Generated and graded entirely by code, so it is cheap and fast | proposed |
| 8 | 2026-11-26 | Tools: private GitHub repo with a project board, Claude Code with a shared `CLAUDE.md`, two separate label files, LaTeX in the repo, Zotero for references, a Hugging Face dataset made public at arXiv time | AI can read and write all of it, and no number or citation is typed by hand | proposed |
| 9 | 2026-11-26 | A 30-minute call every Monday and a written update every Thursday | Enough to assign work and make decisions without slowing it down | proposed |
| 10 | 2026-11-26 | Personal accounts only. Nothing from either employer goes into the project | Keeps the work clearly ours | proposed |

## Open

| Question | Owner | Due |
|---|---|---|
| Final row format | Both | Wed Dec 2 |
| Labeling edge cases: does "should pass" count as a claim? Does a reproduction script count as a test? Does one test file count? | Kanko | Thu Dec 3 |
| Go/no-go on the leaderboard logs | Both | Fri Dec 4 |
| Which ICLR 2027 workshop (list out about Dec 7) | Kanko | Dec 14 |
| Freeze on Dec 20 and submit Dec 28, or freeze Dec 17 and submit Dec 22 | Both | Dec 7 |
