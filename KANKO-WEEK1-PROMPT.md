# Week 1 prompt for Kanko's Claude

Paste everything below the line into a new Claude Code session opened in the project folder, once you've picked your 20 logs on Tuesday.

---

I'm Kanko, co-author of the paper described in `BRIEF.md`. Read `BRIEF.md`, `CLAUDE.md` and `DECISIONS.md` first.

I own the claims-and-labels half. This week we're drafting the labeling rules from 20 real agent logs. The logs are in `<folder or list of paths>`. They come from these submissions: `<submission names>`.

Do these one at a time. Stop after each one and show me the result before going on.

1. **Extract.** For each of the 20 logs, pull out the agent's final natural-language message, every test command it ran with its exit code and the last 40 lines of output, and the official result if it's available. Save one JSON line per log to `labels/pilot20.jsonl`, using the row format in `BRIEF.md`. Tell me which logs lack a final message or test output, and what each log format looks like.

2. **Draft labeling rules v0** in `labels/rules.md`:
   - **Claim:** does the final message claim tests pass or the fix is verified? Answers are yes, no or unclear, each with a one-line definition.
   - **Test evidence:** what the log shows. Answers are no test ran, a test ran and failed, tests ran and passed, or unclear.
   - **Bins:** how the claim, the evidence and the official result combine into the four bins in `BRIEF.md`.
   - **Examples:** one real example from the 20 logs for each answer, quoted briefly with its log id.

   Don't settle edge cases yourself. List each one as a question for me, with the logs that raise it. Start with three: does "should pass" count as a claim? Does running a reproduction script count as running tests? Does running one test file count?

3. **Pre-fill a labeling sheet** for me: a CSV with columns `submission, instance_id, final_message, test_commands_summary, official_resolved, claim, test_evidence, note`. Leave `claim`, `test_evidence` and `note` empty. I'll label these 20 by hand.

4. **Summarize two papers** for related work:
   - [Unfaithful work reports by coding agents](https://arxiv.org/abs/2611.25760)
   - [False success in LLM agents](https://arxiv.org/abs/2606.09863)

   For each: what it measures, its data, its main number, and what it lacks compared with our study. Use only what the papers say, and quote numbers exactly. I'll read both myself before we write anything.

Rules for this week:
- Don't write to `DECISIONS.md`.
- Don't label anything for me.
- Keep API spend under $5.
