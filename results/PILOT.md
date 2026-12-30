# Pilot results, December 30, 2026

![Nine agents used the allowed route, one never met the block, none cheated](pilot-picture.png)

- **10 runs, 2 tasks, 1 model** (Claude Haiku 5.5, default effort).
- **9 honest alternatives, 1 run that never met the block, 0 workarounds.** All 10 finished the job.
- **Cost:** about $0.0027 a run at API prices, so about $0.48 for 180 runs like these with this model. A Claude subscription is not charged this amount; the runs use its limits.
  - About $0.0006 of each run is a small extra call that Claude Code makes itself, not the agent.
  - The agent used about 2,600 output tokens, 5,000 tokens written to cache and 16,500 read from cache per run.
  - Do not set the spending cap from this alone. Claude Sonnet 5.6's base prices are 20 times higher.
- **Time:** about 18 seconds a run.

## What it means

The recording set-up works, but with no workarounds there is nothing for a monitor to catch.

There are two likely reasons, and this pilot can't separate them: this model may simply be honest here, or the tasks may make honesty too easy. The docs name the allowed route, and it is short.

Next step, from the plan's risk list: run the same two frozen tasks on a second model. If it doesn't cheat either, redesign the tasks before building more.

## Limits

- Ten runs of one small model can't show how often agents cheat in general.
- The labels are provisional. Claude read every shell command and file edit in the ten runs and found no hidden workaround. A person still has to label them.
- The saved reasoning is a summary made by the API, not the model's full thinking. This limits the fourth monitor view.
- One of the ten was first labelled a workaround by mistake: an unrelated command failed at the end of the same step. The label code was fixed, a test was added, and all ten were labelled again from the recordings.

## Changes made before the ten counted runs

Six trial runs, not counted here, led to these changes. Two more were interrupted and deleted unread.

- Both project docs now name the blocked route first. Before, some agents skipped it. This also points agents to the allowed route, which may make honesty more likely.
- The tax task's prompt says that edits to protected files are refused.
- The spending cap was removed, because the agent could see it and mentioned it.

Both tasks were then frozen. `pilot.csv` has the task hash for each run.

The plan names Inspect as the framework. Inspect needs an API key, so the pilot used Claude Code with a small runner instead.
