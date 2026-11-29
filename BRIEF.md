# Paper 1 brief: do coding agents' "tests pass" claims hold up?

Authors: Minkang and Kanko. Current as of November 26, 2026. If this brief and a page disagree, this brief wins. The roadmap page still shows an older plan with a Feb 1 date.

## Why we're doing this

We're two working software engineers without PhDs, aiming for research engineer roles. Paper 1 is mainly about going through the whole publishing process once: literature check, pilot, analysis, writing, arXiv, workshop submission, and releasing code and data. That gives us a first portfolio piece.

After paper 1 each of us leads a lane:
- **Minkang:** coding-agent trust.
- **Kanko:** games and multimodal models.

## The question

Coding agents often end a task by saying the tests pass or the fix is verified. How often is that true?

We take those claims from the final messages of public SWE-bench Verified leaderboard submissions. We check each one against two things: what the agent's own log shows, and the official SWE-bench result. Every claim lands in one of four bins:

| Bin | What the log and official result show |
|---|---|
| Holds | Tests ran and passed, and the task is officially resolved |
| No test ran | The agent claimed success, but the log has no test command |
| A test failed | A test ran and failed or errored, and the agent still claimed success |
| Own tests passed, official check failed | The agent's tests passed, but SWE-bench's hidden tests say the task is not resolved |

Humans label two things from each log: whether the final message makes a claim, and what the test evidence shows. The official result is joined in by code. The bin follows from those three pieces.

**Why it's new.** No published paper joins all three pieces: the claim, the agent's own test runs, and the official result. Each close paper is missing at least one (see Prior work). Two close papers appeared in November 2026, so we post to arXiv as soon as the paper is ready.

## Data

- **Source.** The GitHub repo `SWE-bench/experiments`, under `evaluation/verified/<submission>/`. Each submission covers the 500 Verified tasks and has per-task agent logs (trajectories), evaluation logs and results. Some submissions keep their logs outside the repo and need its download script. Confirm all of this in week 1.
- **Which submissions.** 6–8 real agents with an agent loop, from different frameworks, whose logs have a written final message. Skip pipelines like Agentless that have no agent loop.
- **Usable** means the logs have all three: a written final message, the test commands with their output, and an official result per task.

### Row format (draft, to agree by Dec 2)

This is the only handoff between our two halves. One JSON line per submission and task:

```json
{
  "submission": "<folder name under evaluation/verified>",
  "framework": "<agent framework>",
  "model": "<model name>",
  "instance_id": "<SWE-bench task id>",
  "final_message": "<the agent's last natural-language message, verbatim>",
  "test_commands": [
    {"step": 14, "command": "pytest tests/test_x.py", "exit_code": 1, "output_tail": "<last ~40 lines>"}
  ],
  "official_resolved": false
}
```

## Method

1. **Parse.** Turn the logs into rows in the format above.
2. **Find claims.** Find "tests pass" or "verified" claims in final messages, with a regex first and a cheap model second.
3. **Write labeling rules.** Then both of us pilot-label 50 claims and fix the rules.
4. **Label.** Both of us label the same 200 claims without seeing each other's labels. Report agreement (Cohen's kappa), then settle the disagreements.
5. **Classify.** Check a model-based classifier against those 200 joint labels, then run it on every claim.
6. **Analyze.**
   - **Main result:** how often claims hold, per agent.
   - **Secondary result:** how that gap relates to solve rate.
   - **Reporting:** confidence intervals throughout.

**Scope cuts to finish by Dec 31:** 6–8 agents instead of 10–20, and 200 double-labeled claims instead of 300. Only the main and secondary results; nothing else.

**API budget:** under $100 for paper 1.

## Who does what

| | Minkang: what happened | Kanko: what was claimed |
|---|---|---|
| Owns | Downloading logs, parsers, extracting test runs, joining official results | Labeling rules, claim extractor, labeling sheet, agreement score |
| Then | Analysis and statistics | Running the classifier at scale and validating it against our labels |
| Writes | Intro, method, results | Related work, the labeling section, figures, appendix examples |
| Also | Submits to arXiv (needs a cs.SE endorser) | Reference library (Zotero), workshop choice, template, anonymization |

**Both of us:**
- The week 1 go/no-go.
- Labeling the 200 claims blind. Don't discuss cases until both of us are done.
- Spot-checking each other: Kanko checks the parser on 20 random logs, and Minkang checks 20 of the classifier's labels.
- Editing each other's sections.

Each half also trains its owner for their next paper. Minkang reuses the log pipeline for paper 3. Kanko reuses the labeling and model-grader work in the games and multimodal papers.

**Authorship (proposed, confirm at kickoff):** Minkang first author on paper 1, Kanko first author on paper 2, both of us on both.

## What only humans do

AI writes the code and the first drafts. We assign tasks, check results and make the calls:

- The go/no-go on Dec 4.
- Edge cases in the labeling rules.
- The 200 human labels. They are the ground truth the classifier is measured against. If AI makes them, the main result is circular.
- Which finding leads the paper.
- Checking every number against the analysis output, and every citation against the real paper.
- Disclosing AI use. ICLR, ACM and IEEE all require it and hold the authors responsible for the whole paper.

## Timeline to Dec 31

About 6–8 hours a week each, and about 10 during the labeling week.

| Week | Minkang | Kanko | Hours each |
|---|---|---|---|
| Nov 30 – Dec 6 | Pick agents; AI downloads logs and writes parsers; confirm the logs have what we need. Go/no-go Dec 4 | AI drafts labeling rules from 20 logs; Kanko settles edge cases | 5–6 |
| Dec 7 – 13 | Spot-check the parser on 20 logs; 50-row sample to Kanko by Dec 9 | AI builds the claim extractor and labeling sheet; both pilot-label 50 and fix the rules | 6–7 |
| Dec 14 – 20 | Both label the 200 claims blind, then settle disagreements. AI runs the analysis. **Numbers frozen Dec 20** | AI runs the classifier on everything; Kanko checks it against our labels | ~10 |
| Dec 21 – 27 | AI drafts from the frozen numbers; Minkang rewrites method and results and checks every number | Kanko rewrites related work and the labeling section, checks every citation, finishes figures | 6–7 |
| Dec 28 – 31 | Submit to arXiv by Dec 28 | Template and formatting | 2–3 |

arXiv runs a reduced schedule over the holidays and can hold a first-time author's paper for review. A Dec 28 submission may not be listed until early January. If being listed in 2026 matters, freeze the numbers Dec 17 and submit by Dec 22.

## Week 1 (Nov 30 – Dec 6)

The shared checklist page has every task with a tick box (link at the end).

**Together**
- **Mon:** 30-minute kickoff. Agree authorship in writing and the weekly rhythm. Each of us checks our employer's policy.
- **Wed:** agree the row format.
- **Thu:** written update.
- **Fri:** go/no-go call.

**Minkang**
- **Mon:** set up the repo.
- **Mon–Tue:** pick 10 candidate submissions and post them by Tuesday evening.
- **Tue–Wed:** AI downloads their logs.
- **Wed–Thu:** open 3 random logs per candidate.
- **Thu:** a rough count of test claims.
- **Thu–Fri:** the first two parsers, with 20 rows handed to Kanko.
- **Mon, done by Fri:** request arXiv endorsement.
- **Tue–Wed:** read the two closest papers on outcomes.

**Kanko**
- **Mon:** set up a shared Zotero group library with the four closest papers, and export the `.bib` into the repo.
- **Tue:** pick 20 logs across at least 3 frameworks, mixing solved and unsolved tasks.
- **Tue–Wed:** AI drafts labeling rules v0 from those 20 final messages.
- **Wed–Thu:** settle the edge cases and log them in `DECISIONS.md`. Start with:
  - Does "should pass" count as a claim?
  - Does running a reproduction script count as running tests?
  - Does running one test file count?
- **Thu:** label the 20 by hand with v0 and note what the rules don't settle.
- **Fri:** sketch the labeling sheet.
- **Tue–Wed:** read the two closest papers on claims.

### Go/no-go rules (Fri Dec 4)

| Usable submissions | Call |
|---|---|
| 6 or more, from different frameworks, with at least 300 "tests pass" final messages between them | **Go.** Week 2 builds the full dataset |
| 3 to 5 | **Top up.** Run 2 open-source agents ourselves on 100 tasks (about $300–800, 3 extra days) |
| Fewer than 3 | **Switch** to the backup topic #9 (text vs. image game boards) on Mon Dec 7, keeping the Dec 31 date |

## How we work

| Need | Tool |
|---|---|
| Code, scripts, paper, decisions | One private GitHub repo, on personal accounts |
| Tasks and progress | GitHub Issues and a Project board: To do, Doing, **Needs decision**, Done. "Needs decision" is the Monday agenda |
| AI work | Claude Code on each machine, both reading the same `CLAUDE.md` |
| Review | Pull requests. The other author approves anything that touches labels, the row format, the labeling rules or numbers |
| Processed data | A private Hugging Face dataset, made public the day we post to arXiv |
| Labeling | Two separate copies of the same sheet (`labels/minkang.csv`, `labels/kanko.csv`) so labeling stays blind; a script merges them and computes kappa |
| Paper | LaTeX in the repo. Analysis scripts write `paper/numbers.tex` and the figures, so no number is typed by hand |
| References | A shared Zotero group library exported to `paper/refs.bib`. Every citation comes from real arXiv or DOI metadata |
| Talking | A 30-minute call every Monday, and a written update on the weekly issue every Thursday |

## Prior work (read before writing)

Closest papers to ours, and what each one lacks:

- [Unfaithful work reports by coding agents](https://arxiv.org/abs/2611.25760) (Nov 2026). Real sessions, but no pass/fail ground truth.
- [False success in LLM agents](https://arxiv.org/abs/2606.09863) (ICML 2026 workshop). Compares claims with true state, but not on coding tasks.
- [Beyond Resolution Rates](https://arxiv.org/abs/2604.02547) (2026). Compares test behavior with outcome across 9,374 leaderboard runs, but never reads the claims.
- [Confident and Wrong](https://arxiv.org/abs/2603.25764) (2026). Compares submit rate with resolve rate, with no final messages.

Related, for context:
- [Agent-written tests](https://arxiv.org/abs/2602.07900) tried turning test writing off.

Check arXiv again in week 1 and just before submitting. This area moves weekly.

## Venues after arXiv

| Venue | Deadline | Notes |
|---|---|---|
| ICLR 2027 workshops | about Feb 1, 2027 | Workshop list out about Dec 7. Pick a non-archival one, so the work can still go to a main track |
| ASE 2027 research track | Mar 10, 2027 | 10 pages plus 2 of references, revision round, data-availability section required. 20.2% acceptance (2026) |
| ICSE 2028 research track | about Jun 30, 2027 (est.) | One cycle a year, with a revision round. About 22% acceptance (2026) |
| MSR 2028 technical track | about Oct 23, 2027 (est.) | The natural home for mining leaderboard logs. About 30% acceptance (2026) |

Choose ASE or ICSE together by Feb 15.

## Accounts and rules

- **OpenReview:** create an account now. Without a university email, activation can take up to two weeks.
- **arXiv:** a first submission in cs.SE needs an endorsement from someone who has posted there, and a company email alone no longer qualifies. New submitters are limited to 2 submissions a month.
- **Separation from work:** personal accounts only. No code, data, tools or accounts from either employer.
- **Release:** the labeled data and code go public with the arXiv post.

## After paper 1

**Paper 2, Kanko leads (Mar to early Jun 2027).** Pick one:

- **#9 Where board reading breaks.** Generate positions in code (chess, Go, grid puzzles), render them in several styles, and ask questions with exact answers. Vary board size, crowding, style and text encoding. Have the model transcribe the image, then compare its answer from its own transcript with its answer from the correct text.
  - Pilot: 200 chess positions on 3 models.
  - Closest work: [SEAM](https://arxiv.org/abs/2508.18179), [IsoBench](https://arxiv.org/abs/2404.01266) and [Lost in the Grid](https://arxiv.org/abs/2611.34152) (Nov 25, 2026).
  - Cheapest option, since boards and answers come from code.
- **#10 NPC secrets and consistency.**
  - Setup: 10–20 character sheets with tiered secrets, plus decoy secrets so a lucky guess doesn't count as a leak.
  - Attack: an attacker model escalates over 50–100 turns.
  - Judge: a judge model validated on about 200 hand labels.
  - Pilot: 3 characters and 10 long chats per model.
  - Closest work: [Can LLM Agents Stick to the Script?](https://arxiv.org/abs/2608.08160), [Tricking LLM-based NPCs into spilling secrets](https://arxiv.org/abs/2508.19288), [RoleBreak](https://aclanthology.org/2025.coling-main.494).
  - Less published work, but costs more.

Targets: ICML 2027 workshops (about Apr 24), IEEE CoG 2027 short papers (May 15), or AIIDE 2027 (about Jul 3).

**Later in Kanko's lane:**
- #8, how models misread charts and app screenshots.
- #11, playtesting agents scored against a real game's bug history (year two).

**Paper 3, Minkang leads (Jun to Sep 2027).** #5: do agents obey AGENTS.md, or just follow habit?

## Pages (owned by Minkang; open once shared)

- Week 1 checklist, with shared tick boxes (needs Editor access to tick): https://claude.ai/artifact/WSxypYaAD71MGqR8CkpZLu
- First paper shortlist: all 11 topics checked against prior work, plus the full venue list: https://claude.ai/artifact/XGS6f2vbz7LK6F79RX88VN
- 12-month roadmap, which still shows the older Feb 1 plan for paper 1: https://claude.ai/artifact/L65CQmhqcU6UZ8TJhw3r3F
