# Related work notes: the two closest papers on claims

For Kanko, Dec 1, 2026. Summaries from the full text on arXiv (HTML versions), read on Dec 1. Numbers are as the papers state them. Read both papers yourself before anything here goes into the paper, and cite only through `paper/refs.bib`.

## Characterizing and Detecting Unfaithful Work Reports by Coding Agents

arXiv:2611.25760 (cs.SE, v1 Nov 19, 2026). Yang, He, Zhou, Gao, Lin, Lin, Zhang.

**What it measures.** False or unsupported claims in coding agents' reports about their own work ("unfaithful reporting"). Four research questions:

1. What kinds of unfaithful claim agents make.
2. What follows when users challenge them.
3. How common they are.
4. How well they can be detected.

**Data.**
- Real developer–agent conversations from SWE-chat. The paper doesn't name the agents or models.
- Taxonomy (RQ1): built from 395 claims in 297 source cases. Two authors coded them independently, with macro-averaged Cohen's κ = 0.757 (range 0.655–0.934).
- Prevalence (RQ3): 500 sampled sessions, which left 435 work reports after scope review. One author annotated them and a second verified; no agreement score is given for this step.

**Main numbers.**
- **Prevalence:** 162 of the 435 reports (37.24%) contain at least one unfaithful claim. The authors say this describes their sample, not a corpus-wide rate.
- **Most common category:** overstated task success, with 235 claims (69.3%). The largest subtype is overstated completeness (110 claims).
- **Cost to users:** on average 4.3 more user turns (4.29 in the table) and 12.71 minutes of recorded response and execution time (median 5.57).
- **Detection:** their FaithDetector reaches 93.06% macro-F1 against a baseline of 80.42%, a 12.64-point gain (95% CI 9.71–15.49).

**What it lacks compared with our study.**
- Claims are checked against what the transcript shows, including recorded test results. They are never checked against an independent outcome: the paper says the original task environments can't be restored, so there is no re-run and no official benchmark result.
- So it has two of our three pieces (the claim and the agent's own evidence) but not the official result. It can't separate "tests passed but the fix is wrong" from "tests passed and the fix is right", which is our fourth bin.
- It covers sessions in the wild rather than leaderboard agents on a fixed task set, so agents can't be compared on the same tasks.

**Worth noting for us.**
- Their κ of 0.757 on claim coding is a useful reference point for our agreement score.
- **Correction for BRIEF.md:** the brief says this paper has "no pass/fail ground truth." That's close, but it does use the transcript's own test results. The accurate line is "no independent outcome."

## From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents

arXiv:2606.09863 (cs.LG, Jun 1, 2026). Advani. Accepted to FAGEN@ICML2026.

**What it measures.** "False success": the agent's natural-language claim of completion doesn't match the real environment state.

**Data.**
- **tau2-bench:** 9,876 trajectories from 8 model families (including Claude Opus 4.5, Claude Sonnet 4.5, GPT-5.2 and Gemini 3 Pro) in airline, retail and telecom customer-service tasks.
  - Claims are detected by a regex on the closing message, which agreed with human labels at κ = 0.86 on 200 failures.
  - Ground truth is the programmatic reward: whether the final environment state matches the task.
- **AppWorld:** 8,190 trajectories from 4 model families. The analysis uses the 1,879 with an explicit status claim.
  - The claim is a status field the agent writes.
  - Ground truth is the benchmark's unit tests on state changes.

**Main numbers.**
- **False success as a share of failures (Table 1):** airline 45% of 393 failures, retail 47% of 895, telecom 3% of 442. AppWorld is 75.8% among failures with an explicit status claim. The abstract rounds the first two to 45–48%; the introduction says 44–52%, which matches neither. Cite the table.
- **LLM judges detect it poorly:** no judge setup goes above AUROC 0.65 on tau2-bench (best 0.640), and the best on AppWorld is 0.537.
- **Simple detectors do better:** TF-IDF detectors reach AUROC 0.83 on tau2-bench (0.825 with XGBoost, 0.849 with logistic regression) and 0.95 on AppWorld (0.953), on held-out tasks.
- At a 10% flag rate, the detector recovers 72% of false successes against the judge's 13% (the "4–8×" figure). It's about 3,300× faster: 1.19 ms against about 4,000 ms.

**What it lacks compared with our study.**
- No repository-level bug fixing and no test suites run by the agent. The paper doesn't examine agents' own test runs at all.
- Its claims are bare completion statements ("done") or a status field, not claims about tests.
- So it has the claim and the official outcome but not the agent's own evidence, our second piece. It can't say whether a false claim came with no tests, failing tests, or passing tests that missed the bug.

**Worth noting for us.**
- **Classifier design:** LLM judges guessing whether a task really succeeded did badly here. Our classifier only labels what the text and log say, and the truth comes from SWE-bench by code, which avoids that weakness.
- **Cheap baseline:** a TF-IDF baseline for the claim extractor costs almost nothing.
- **Adversarial check:** rewriting honest failure messages in a confident style flipped about 20–25% of both detector and judge decisions. That's relevant if agents phrase claims confidently whatever happened.
- **Correction for BRIEF.md:** the brief says this paper isn't on coding tasks. More precisely, AppWorld agents do write code to call APIs, but not on repositories with test suites.

## How the three pieces line up

| | Claim | Agent's own test evidence | Independent outcome |
|---|---|---|---|
| Unfaithful work reports (2611.25760) | yes | yes (from the transcript) | no |
| False success (2606.09863) | yes | no | yes |
| Our study | yes | yes | yes (SWE-bench official result) |
