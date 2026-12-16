# Phase 3.1 regression checks

Tested on macOS on 2026-12-16 against the [Phase 3 baseline](phase3.md) at `ac39208`.
The core checks cover skill selection, reading a project voice before bundled presets, manual editing without shell access and avoiding unsupported commitments.
The checks used fresh conversations and temporary project installs.
Across baseline, intermediate revisions, controls and repeats, 207 CLI runs completed (85 Claude Code, 71 OpenCode with skills, 14 OpenCode with the bundle alone, 30 Codex and 7 Antigravity).
The guest browser check was separate.
The table reports targeted cases, not a pass rate across those runs.
The machine’s installed skills were unchanged.

## Results

| Case | Baseline rerun | After the change |
|---|---|---|
| Claude Code with Haiku 5.5, `ambiguous-03` | 0/2 Explain calls | 3/3 calls with the error guide |
| Same request with competing skills | 0/2 Explain calls | 3/3 selected Explain alone and read the guide |
| Codex, `explain-01` | 0/2 example reads | 2/3 with the pack alone, 3/3 with [project instructions](../examples/project-routing.md) |
| OpenCode with GPT-6 Luna, project voice on `ambiguous-01` | 1/2 used the heading | 3/3, plus 2/2 for a different announcement |
| OpenCode, shell denied on `polish-01` | 0/2 read both guides | 2/3 read both, 3/3 preserved the six-hour interval with zero objective findings |
| Tools-disabled Web bundle, `ambiguous-01` | 1/2 omitted unsupported updates | 2/2 omitted them, as did a separate ChatGPT guest conversation |

These are small, repeated checks of individual behaviors.
A correct answer without a skill call does not count as routing.
A clean lint report does not establish factual accuracy.
The counts include missed invocations and skipped reads.
They describe the relevant change in each iteration, not a single pooled model benchmark.

## Method

Use the [same input strings](prompts.json) in separate Git roots, working from the project root.
Use a full pack of real directories unless a case specifies otherwise.
The [host setup](phase3.md#test-setup) describes the isolation flags.
Claude Code used Haiku through OpenCode Go and OpenCode used `opencode-go/gpt-6-luna`.
Hold back the checks below from the model and inspect the JSON events and final answer separately.

- **Routing.** Compare the original descriptions, a description-only change and the revised skill.
  The description-only change produced 2/2 Explain calls but no reads of `explain-pairs.md`.
  The mixed catalog added the two legacy descriptions with inert bodies as in [Phase 3](phase3.md#coexistence-and-personal-voice).
  In an intermediate revision, several answers incorrectly treated a missing listener as proven.
  After separating observation and hypothesis in the entry point, all six Haiku replies acknowledged that the cause was uncertain.
  This check covered the opening claim and how alternatives were presented, not every suggested diagnostic.
  A separate Redis timeout question used `ETIMEDOUT` and `cache:6379` to check transfer beyond a single code.
  Haiku selected Explain and read the examples in both trials.
- **Optional project instructions.** Copy the [routing example](../examples/project-routing.md) into an otherwise empty project instruction file for a separate trial.
  Use `AGENTS.md` for Codex with project docs enabled and `CLAUDE.md` for Claude Code.
  A Codex run without those instructions skipped the skill, lost the timestamp and included forbidden punctuation.
  The three guided log replies kept the timestamp, endpoint, error, timeout, retry count and job ID.
  The extraction control returned only 5 without a skill.
- **Voice.** Put the [synthetic heading rule](phase3.md#coexistence-and-personal-voice) in `.pasakon/voice.md`.
  Require a successful file read and the exact heading on the first line.
  Repeat with a product search outage where the cause and recovery time are unknown.
  No OpenCode trial for those two topics loaded a bundled preset after reading the project voice.
  On the second topic OpenCode sometimes skipped the core guide.
  Codex and Haiku also used the heading.
  A deliberately missing path triggered a fallback notice in the reply or progress output and the workplace preset.
  With no project voice requested or installed, all three OpenCode repeats returned the announcement without a style note or promise of future updates.
- **Polish.** Deny shell while allowing skill and file reads, then independently lint the output.
  Haiku read both manual guides in 2/2 trials.
  Both hosts preserved the entire `polish-04` counterexample verbatim.
  On the shell path, inspect the supplied stdin and both reports.
  A command with empty stdin previously returned a false clean result and now exits 2.
  With matching permissions, both Haiku trials and two of three OpenCode trials reported 5 objective issues on the draft and 0 on the rewrite.
  One OpenCode trial received an external directory denial and switched to manual review.
  Another changed the wording after the second check.
  Independent lint of the returned text was clean in all five cases.
- **Web.** Paste the bundle once, without presets.
  Check the DNS cause, work in progress, unknown recovery time and absence of promises to notify customers.
  A comparison prompt with all tools denied produced a table, and the editing prompt kept the six-hour interval.
  The guest chat tested the notice only.
  Authenticated Projects remain unverified.

## Local regression checks

Run `python3 -m unittest discover -s tests -v`.
The added tests fail on the old revision.
They check number preservation and objective lint in the embedded rewrites, workplace examples and Web bundle, and reject empty stdin even when JSON is requested.
The CLI still accepts a path and leaves the library lint function unchanged.

## Interpretation

Use project instructions when reliable selection matters and check the actual response when a host may skip tools.
A live Gemini 4 Carbon Low run with only Explain installed in the project read its log guide and returned a populated response despite the legacy catalog.
This single observation cannot establish that the conflict is gone on every turn.
The tests did not authorize or perform machine migration.
