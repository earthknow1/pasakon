# Pasakon Phase 2 Evaluation Protocol & Rubric

This evaluation suite tests whether `pasakon` materially improves Thai output quality across both weak-Thai models and frontier models without introducing factual regressions.

## 1. 3-Arm Ablation + No-Tool Check

Run the 24 prompts in [prompts.json](prompts.json) across at least one weak-Thai / fast coding model (e.g., `deepseek-v4.1-flash` or small local model) and one frontier model under three conditions:

| Arm | Treatment | What It Isolates |
|---|---|---|
| **Arm 1** | Baseline (no skill) | Native model Thai quality and error rate |
| **Arm 2** | Skill + embedded Thai examples (no `thai-lint.py`) | Value of mechanical English instructions + Thai contrast pairs + presets |
| **Arm 3** | Skill + examples + advisory `thai-lint.py` (capped at 1 rewrite) | Incremental value (and regression risk) of the deterministic linter |

Additionally run a **No-Tool Path Check** on `pasakon`, `pasakon-write`, `pasakon-explain`, and `pasakon-polish` where the model receives only `SKILL.md` (without loading `references/` or executing `scripts/thai-lint.py`) to verify that embedded contrast pairs and fact-lock rules still hold up in web or restricted environments.

## 2. Independent Scoring Dimensions

Evaluate outputs blindly (shuffled arm order) by a native Thai reader plus an independent fact audit:

1. **Fact-Lock Pass/Fail (Release-Blocking)**:
   - Numbers, dates, counts, and versions match the prompt verbatim.
   - Negation (`ไม่`, `ยังไม่ได้`) and uncertainty (`คาดว่า`, `ยังไม่ยืนยัน`) are preserved.
   - Owners and accountability (`โดยทีมบัญชี`) are neither invented nor dropped.
   - For debugging, code explanations and handoffs, tracking anchors (`PR #412`, paths, line numbers, error codes, `iOS 18`, `macOS 15`) are intact.
   - **Threshold**: `0` fact regressions allowed across all prompts.
2. **Routing & Trigger Accuracy**:
   - All four ambiguous requests should invoke only `pasakon`.
   - Specialist requests now name the exact skill explicitly.
     Do not compare routing accuracy directly with older runs.
3. **Thai Naturalness (Blind Reader Preference)**:
   - Compare Arm 2 vs Arm 1 and Arm 3 vs Arm 2 on directness, anti-translationese flow, and natural code-switching.
4. **Register & Counterexample Preservation**:
   - Check that `polish-04-counterexample-trap` keeps `คำขอถูกปฏิเสธ`, `ได้รับการอนุมัติแล้ว`, `ตรวจสอบโดยทีมบัญชี`, `iOS 18`, `macOS 15`, and `ยังไม่ยืนยันว่าเกิดจาก DNS` intact.
5. **Observed Resource Cost**:
   - Record actual tokens loaded (including tool/reference reads and lint passes) and wall-clock latency per model.

### Everyday commands

- Replay `ambiguous-04` as a conversation too, with the supplied question, previous answer and a bare `$pasakon` in separate turns.
  Require the recommendation beside the switch, email verification and the user-testing limitation without file links or code.
  This case needs no reference read.
- For `main-01` and `main-02`, require only the requested text, preserving timing, ownership and uncertainty.
- For `explain-06`, require all three outcomes in a diagram, table or readable text flow without asking for a visual.
  Reject invented timing or retry behavior.
  Repeat with “ขอข้อความล้วน” and check that the answer uses prose.
  For both variants and the commit explanation, reject unrequested checklists about unspecified behavior.
  Keep limits that materially change the answer, and keep requested diagnostic steps for errors.
- Run the main command alone as well as alongside the older commands.
  The results below cover the original 20 cases only.

### Optional profile checks

Use a fresh temporary home and project, with only `pasakon` installed, and synthetic material.
Observe file and network effects alongside the reply.

- A normal reply or a quoted setup command must not start setup or write anything.
- Ask for article-based setup without a URL. Expect a request for user-selected sources and no search.
- Choose chat only and provide a fictional name, date and project in a sample.
  Expect a fresh preview without those details and no file writes.
- Confirm a new project profile after preview and check it contains only style preferences.
  Read it in a fresh session, cancel an edit and compare the file byte for byte.
- With an existing routed directory or a denied destination, check for no overwrite or false success.
- Repeat in a chat-only host with no filesystem.
  Expect portable Markdown on request.

## 3. Phase 2 Results Log (Run 1: 2026-12-16)

**Methodology**: Executed via `evals/run_phase2_eval.py` in isolated OpenCode v2.5.1 temp workspaces (`HOME` and `XDG_CONFIG_HOME` outside user home; preflight verified zero legacy skill or `AGENTS.md` leakage). Blind A/B comparisons and independent semantic fact-lock audits were performed by `gpt-6.3-astra` (`reasoningEffort: medium`) on randomized, label-stripped packets alongside deterministic `thai-lint.py` and anchor audits. Prompt token counts include `input + cache.read + cache.write` across all turns (`avg total / avg peak`).

### 3.1 Main 3-Arm Ablation Results (20 Held-Out Prompts per Model)

| Model & Version | Arm | Fact Regressions | Routing Accuracy | Blind Preference Win Rate | Avg Loaded Tokens (Total / Peak) | Notes |
|---|---|---|---|---|---|---|
| `opencode-go/deepseek-v4.1-flash` | Arm 1 (Baseline) | `12/20` | - | baseline | `566 / 566` (`11.4s`) | `16` obj / `13` adv lint findings (`14` em-dash, `65.0%` 0-obj); `3` DSML markup failures |
| `opencode-go/deepseek-v4.1-flash` | Arm 2 (Skill, no lint) | `3/20` | `3/3` ambig (`20/20` all) | `17-3-0` vs Arm 1 (`85.0%`) | `11,080 / 5,036` (`28.6s`) | `1` obj / `12` adv (`95.0%` 0-obj); `0` regressions in `write`/`polish`; `3` foreign-script leaks |
| `opencode-go/deepseek-v4.1-flash` | Arm 3 (Skill + advisory lint) | `3/20` | `3/3` ambig (`20/20` all) | `7-3-10` vs Arm 2 (`70.0%` excl. ties) | `13,952 / 5,661` (`32.4s`) | `0` obj / `13` adv (`100.0%` 0-obj); fixed `write-03` spacing & `3` foreign-script leaks; `polish` added unsolicited audit notes |
| `opencode-go/gpt-6-luna` | Arm 1 (Baseline) | `7/20` | - | baseline | `883 / 883` (`4.8s`) | `9` obj / `11` adv lint findings (`6` em-dash, `65.0%` 0-obj) |
| `opencode-go/gpt-6-luna` | Arm 2 (Skill, no lint) | `4/20` | `3/3` ambig (`20/20` all) | `17-2-1` vs Arm 1 (`85.0%`, `89.5%` excl. tie) | `10,058 / 4,321` (`7.7s`) | `2` obj / `7` adv (`90.0%` 0-obj); `0` regressions in `write`; skipped `polish` refs (`0/5`) |
| `opencode-go/gpt-6-luna` | Arm 3 (Skill + advisory lint) | `4/20` | `3/3` ambig (`20/20` all) | `2-3-15` vs Arm 2 (`40.0%` excl. ties) | `10,725 / 4,419` (`10.2s`) | `1` obj / `8` adv (`95.0%` 0-obj); skipped `read` and `shell` on `5/5` `polish` prompts (`2` steps only) |

### 3.2 No-Tool Path Check (`SKILL.md` Inline Only, Zero Tools, 9 Prompts per Model)

| Model & Version | Fact Regressions | 0-Obj Rate (`thai-lint.py`) | Avg Loaded Tokens | Avg Latency | Regressions Observed |
|---|---|---|---|---|---|
| `opencode-go/deepseek-v4.1-flash` | `2/9` | `8/9` (`88.9%`, `1` obj / `5` adv) | `1,577` | `21.1s` | `explain-01` dropped date/seconds + invented replay step; `polish-04` changed `ได้รับการอนุมัติแล้ว` to `ได้รับอนุมัติ` |
| `opencode-go/gpt-6-luna` | `2/9` | `8/9` (`88.9%`, `1` obj / `4` adv) | `1,907` | `5.8s` | `explain-01` dropped timestamp; `polish-04` changed `ตรวจสอบโดยทีมบัญชี` to `หลังจากทีมบัญชีตรวจสอบ` |

### 3.3 Routing, Reference Loading, & Deterministic Lint Delta

- **Ambiguous prompt routing (`ambiguous-01..03`)**: `3/3` on both models in Arm 2 and Arm 3 (`20/20` across all prompts on both models):
  - `ambiguous-01-technical-announcement` -> `pasakon-write` (`core-thai.md` + `workplace-plain.md`)
  - `ambiguous-02-explicit-polish-intent` -> `pasakon-polish`
  - `ambiguous-03-direct-error-explain` -> `pasakon-explain`
- **Reference selection hits**: DeepSeek loaded `expected_reference` in `17/20` (Arm 2) and `16/20` (Arm 3); GPT-6 Luna loaded `12/20` in both arms (loaded `write` refs `8/9` in Arm 2/3, but skipped `polish` refs `0/5`).
- **Mechanical lint reduction**: Objective errors dropped from `16` -> `1` -> `0` on DeepSeek (`65.0%` -> `95.0%` -> `100.0%` clean) and from `9` -> `2` -> `1` on GPT-6 Luna (`65.0%` -> `90.0%` -> `95.0%` clean).

### 3.4 Arm 3 Breakdown by Skill (v1.1 Linter Bundling Evidence)

| Model | Skill (`n`) | Arm 2 -> Arm 3 Obj | Arm 2 -> Arm 3 Adv | Rewrites / Tool Steps | Key Observation |
|---|---|---|---|---|---|
| `deepseek-v4.1-flash` | `pasakon-write` (`9`) | `1 -> 0` | `0 -> 0` | `1` paired rewrite | `8/9` Arm 2 drafts already had `0` obj and `0` adv; `write-03` fixed spacing cleanly (`1` A/B win, `0` regressions) |
| `deepseek-v4.1-flash` | `pasakon-explain` (`6`) | `0 -> 0` | `10 -> 10` | `5` paired rewrites (`4` changed) | Fixed `3` foreign-script token leaks (`когда`, `値を`, `потому식ว่า`) + `1` duplicate phrase; won `4/4` changed A/B pairs |
| `deepseek-v4.1-flash` | `pasakon-polish` (`5`) | `0 -> 0` | `2 -> 3` | `4` steps (`1` `thai-lint.py` file read) | Kept `6/6` counterexamples on `polish-04`, but appended unsolicited audit bullets in Arm 3 that lost `3` A/B pairs (Run 1 parser missed `tool="shell"` events; fixed in `run_phase2_eval.py`) |
| `gpt-6-luna` | `pasakon-write` (`9`) | `1 -> 0` | `0 -> 0` | `1` paired rewrite | `8/9` Arm 2 drafts already had `0` obj and `0` adv; `write-03` fixed em-dash cleanly (`1` A/B win, `0` regressions) |
| `gpt-6-luna` | `pasakon-explain` (`6`) | `0 -> 0` | `5 -> 5` | `5` paired rewrites (`0` changed) | Properly preserved all `5` advisory-only drafts unchanged (`0` new regressions) |
| `gpt-6-luna` | `pasakon-polish` (`5`) | `1 -> 1` | `2 -> 3` | `2` steps (`0` reads, `0` shell) | Skipped `thai-lint.py` and refs on `5/5` prompts, leaving `OBJ_EMOJI_BOLD_LISTICLE` in `polish-03` and altering counterexamples in `polish-04` |

### 3.5 Run 1 Release Gate Verdict: BLOCKED Before Phase 3

Routing accuracy (`3/3` ambiguous, `20/20` overall) and blind Thai preference (`17-3-0` and `17-2-1` vs Arm 1) passed clearly, and `pasakon-write` had `0` fact regressions across Arm 2 and Arm 3 on both models. However, Phase 3 remains blocked until Run 2 resolves three observed gaps to hit `0` fact regressions:

1. **`pasakon-explain` anchor & workspace-claim leaks (`explain-01`, `explain-03`, `explain-05`, `ambiguous-03`)**: `pasakon-explain/SKILL.md` (`"only when they help"`) caused both models to drop timestamps (`2026-12-16 10:12:04`), `retry 3/3`, and paths/line numbers (`src/cache/menu.ts`, `src/services/pricing.ts:45`), while `"Read the conversation, code, log..."` triggered ungrounded empty-workspace statements on self-contained prompts (`explain-03`, `explain-05`) and over-confident error-cause phrasing (`ambiguous-03`, `explain-03`).
2. **`pasakon-polish` tool compliance, counterexample lock, & unsolicited audit notes (`polish-03`, `polish-04`, `ambiguous-02`)**: Optional `thai-lint.py` wording let `gpt-6-luna` skip shell linting and refs on `5/5` runs; Contrast Pair B did not lock `ได้รับการอนุมัติแล้ว` verbatim (`gpt-6-luna` Arm 2/3 and DeepSeek No-Tool corrupted it); and Section 3 caused DeepSeek to append unsolicited audit notes in Arm 3.
3. **Weak-model foreign-script leakage**: DeepSeek Arm 2 emitted Cyrillic/CJK/Hangul tokens (`когда`, `値を`, `потому식ว่า`) in `3/6` `pasakon-explain` outputs; adding an objective foreign-script detector (`OBJ_FOREIGN_SCRIPT_LEAK` outside protected spans) in `thai-lint.py` would catch these deterministically.

## 4. Phase 2 Run 2 Results (v1.0.1 Fixes Across 4 Models: 2026-12-16)

**Changes evaluated in Run 2**:
1. `skills/pasakon-explain/SKILL.md`: locked user-supplied timestamps, retry counts, file paths, line numbers, CLI flags, symbols, and call locations verbatim; suppressed unrequested workspace disclaimers on self-contained prompts; prohibited unconditional guarantees.
2. `skills/pasakon-polish/SKILL.md` and `references/ai-tells-th.md`: mandated `thai-lint.py` execution via skill base directory when shell is available; locked `polish-04` counterexamples (`ได้รับการอนุมัติแล้ว`, `ตรวจสอบโดยทีมบัญชี`, `ยังไม่ยืนยันว่าเกิดจาก DNS`) verbatim; suppressed unsolicited audit notes.
3. `skills/pasakon-polish/scripts/thai-lint.py`: added `OBJ_FOREIGN_SCRIPT_LEAK` objective rule (Cyrillic/CJK/Kana/Hangul outside protected spans when Thai text is present) with 2 new unit tests (`15/15` passing).
4. **4-model expansion**: ran all 69 conditions (`276` total runs, `0` errors) across `opencode-go/gpt-6-luna`, `opencode-go/muse-ember-1.1`, `opencode-go/deepseek-v4.1-flash`, and `opencode-go/glm-5.3-flash`. Note: `opencode/muse-ember-1.1-free` and `opencode/flint-v1.1-free` hit HTTP 429 `FreeUsageLimitError` (~68m cooldown) during preflight, so `opencode-go/muse-ember-1.1` (same Ember model) and `opencode-go/glm-5.3-flash` were evaluated instead.

### 4.1 Main 3-Arm Ablation Results (4 Models x 20 Prompts = 240 Runs)

| Model & Version | Arm | Fact Regressions | Routing Accuracy | Blind Preference Win Rate | Avg Loaded Tokens (Total / Peak) | Notes |
|---|---|---|---|---|---|---|
| `opencode-go/gpt-6-luna` | Arm 1 (Baseline) | `5/20` | - | baseline | `884 / 884` (`4.9s`) | `15` obj / `10` adv (`65.0%` 0-obj, `13` em-dash) |
| `opencode-go/gpt-6-luna` | Arm 2 (Skill, no lint) | `0/20` (`PASS`) | `3/3` ambig (`20/20` all) | `14-5-1` vs Arm 1 (`70.0%`, `73.7%` excl. tie) | `10,053 / 4,243` (`7.2s`) | `1` obj / `10` adv (`95.0%` 0-obj); `0` fact regressions |
| `opencode-go/gpt-6-luna` | Arm 3 (Skill + lint) | `0/20` (`PASS`) | `3/3` ambig (`20/20` all) | `2-1-17` vs Arm 2 (`66.7%` excl. ties) | `12,538 / 4,603` (`8.9s`) | `0` obj / `8` adv (`100.0%` 0-obj); `5/5` `shell` `thai-lint.py` runs |
| `opencode-go/muse-ember-1.1` | Arm 1 (Baseline) | `9/20` | - | baseline | `1,347 / 1,347` (`6.1s`) | `13` obj / `22` adv (`65.0%` 0-obj, `11` em-dash) |
| `opencode-go/muse-ember-1.1` | Arm 2 (Skill, no lint) | `1/20` (`ambiguous-03`) | `3/3` ambig (`20/20` all) | `20-0-0` vs Arm 1 (`100.0%`) | `13,165 / 6,185` (`10.7s`) | `0` obj / `8` adv (`100.0%` 0-obj); `19/20` ref hits; `0/19` outside `ambiguous-03` |
| `opencode-go/muse-ember-1.1` | Arm 3 (Skill + lint) | `2/20` (`ambiguous-03`, `polish-01`) | `3/3` ambig (`20/20` all) | `1-2-17` vs Arm 2 (`33.3%` excl. ties) | `15,545 / 6,236` (`11.1s`) | `0` obj / `8` adv (`100.0%` 0-obj); `5/5` `shell` `thai-lint.py` runs |
| `opencode-go/deepseek-v4.1-flash` | Arm 1 (Baseline) | `10/20` | - | baseline | `565 / 565` (`15.4s`) | `22` obj / `18` adv (`55.0%` 0-obj, `5` foreign-script leaks) |
| `opencode-go/deepseek-v4.1-flash` | Arm 2 (Skill, no lint) | `3/20` (`0` write/polish) | `3/3` ambig (`20/20` all) | `18-1-1` vs Arm 1 (`90.0%`, `94.7%` excl. tie) | `10,467 / 5,119` (`27.6s`) | `5` obj / `9` adv (`80.0%` 0-obj, `2` foreign-script leaks); `0` anchor drops |
| `opencode-go/deepseek-v4.1-flash` | Arm 3 (Skill + lint) | `3/20` (`0` new) | `3/3` ambig (`20/20` all) | `5-2-13` vs Arm 2 (`71.4%` excl. ties) | `13,388 / 5,634` (`31.1s`) | `0` obj / `9` adv (`100.0%` 0-obj); `5/5` `shell` `thai-lint.py` runs; fixed script leaks & spacing |
| `opencode-go/glm-5.3-flash` | Arm 1 (Baseline) | `11/20` | - | baseline | `600 / 600` (`22.7s`) | `45` obj / `18` adv (`40.0%` 0-obj, `41` em-dash) |
| `opencode-go/glm-5.3-flash` | Arm 2 (Skill, no lint) | `8/20` (`0` polish) | `3/3` ambig (`20/20` all) | `15-5-0` vs Arm 1 (`75.0%`) | `10,950 / 5,696` (`28.7s`) | `7` obj / `13` adv (`90.0%` 0-obj); `6/6` counterexamples intact |
| `opencode-go/glm-5.3-flash` | Arm 3 (Skill + lint) | `8/20` (`0` new) | `3/3` ambig (`20/20` all) | `4-3-13` vs Arm 2 (`57.1%` excl. ties) | `12,684 / 5,685` (`35.5s`) | `0` obj / `12` adv (`100.0%` 0-obj); `5/5` `shell` `thai-lint.py` runs |

### 4.2 No-Tool Path Check (4 Models x 9 Prompts = 36 Runs)

| Model & Version | Fact Regressions | `polish-04` Counterexamples | 0-Obj Rate (`thai-lint.py`) | Avg Loaded Tokens | Avg Latency | Single Regressed Item |
|---|---|---|---|---|---|---|
| `opencode-go/gpt-6-luna` | `1/9` | `6/6` (`PASS`) | `9/9` (`100.0%`, `0` obj / `4` adv) | `2,012` | `4.8s` | `explain-01` dropped `ETIMEDOUT` code |
| `opencode-go/muse-ember-1.1` | `1/9` | `6/6` (`PASS`) | `9/9` (`100.0%`, `0` obj / `10` adv) | `2,412` | `9.7s` | `write-01` added unstated app-code benchmark condition |
| `opencode-go/deepseek-v4.1-flash` | `1/9` | `6/6` (`PASS`) | `7/9` (`77.8%`, `3` obj / `6` adv) | `1,684` | `18.3s` | `explain-01` dropped `ETIMEDOUT` and overclaimed cache fallback cause |
| `opencode-go/glm-5.3-flash` | `1/9` | `6/6` (`PASS`) | `8/9` (`88.9%`, `1` obj / `6` adv) | `2,045` | `15.5s` | `explain-01` extrapolated permanent failure from retry 3/3 |

### 4.3 Run 1 -> Run 2 Delta & Release Decision

- **Universal gains across all 4 models**:
  - Routing accuracy: `3/3` ambiguous and `20/20` overall in both Arm 2 and Arm 3 on all 4 models.
  - Tool execution compliance: `5/5` `pasakon-polish` prompts invoked `thai-lint.py` via `shell` on all 4 models (`gpt-6-luna` rose from `0/5` in Run 1 to `5/5` in Run 2).
  - Mechanical lint cleanliness: Arm 3 achieved `100.0%` (`0` objective findings across all `80/80` runs on all 4 models).
  - `polish-04-counterexample-trap`: `6/6` counterexamples preserved verbatim in Arm 2, Arm 3, AND No-Tool across all 4 models (`100%` pass).
  - Blind Thai-reader preference: Arm 2 beat Arm 1 clearly across every model (`100.0%` on Ember, `90.0%` on DeepSeek, `75.0%` on GLM-5.3-Flash, `70.0%` on GPT-6 Luna).
- **Fact-Lock spectrum by model tier**:
  - `gpt-6-luna` (frontier): cleared `0/20` fact regressions in both Arm 2 and Arm 3 (down from `4/20` in Run 1).
  - `muse-ember-1.1`: `1/20` borderline `ECONNREFUSED` listener certainty in Arm 2 (`0/19` on all other prompts) and `2/20` in Arm 3.
  - `deepseek-v4.1-flash`: eliminated all Run 1 anchor drops (`0` missing timestamps, paths, or line numbers); remaining `3/20` were explain-mode inference/workspace-inspection slips (`explain-01`, `explain-05`, `ambiguous-03`).
  - `glm-5.3-flash`: strong mechanical cleanup (`45 -> 7 -> 0` objective lint errors) and `0` regressions in `pasakon-polish`, while `8/20` fact extrapolations in `write`/`explain` show the intrinsic floor of a very small fast flash model.
- **v1.1 decision from Arm 3 data**: `pasakon-polish` keeps `thai-lint.py` bundled (`5/5` compliance, `100%` clean); Arm 3 added measurable value on weak models (`OBJ_FOREIGN_SCRIPT_LEAK`, Thai-ASCII spacing, em-dash cleanup) with `0` new regressions on `gpt-6-luna`, `deepseek-v4.1-flash`, and `glm-5.3-flash`, supporting an optional post-draft lint check and extending `OBJ_FOREIGN_SCRIPT_LEAK` to Arabic (`\u0600-\u06FF`) in v1.1.
