# Pasakon Phase 2 Evaluation Protocol & Rubric

This evaluation suite tests whether `pasakon` materially improves Thai output quality across both weak-Thai models and frontier models without introducing factual regressions.

## 1. 3-Arm Ablation + No-Tool Check

Run the 20 held-out prompts in [prompts.json](prompts.json) across at least one weak-Thai / fast coding model (e.g., `deepseek-v4.1-flash` or small local model) and one frontier model under three conditions:

| Arm | Treatment | What It Isolates |
|---|---|---|
| **Arm 1** | Baseline (no skill) | Native model Thai quality and error rate |
| **Arm 2** | Skill + embedded Thai examples (no `thai-lint.py`) | Value of mechanical English instructions + Thai contrast pairs + presets |
| **Arm 3** | Skill + examples + advisory `thai-lint.py` (capped at 1 rewrite) | Incremental value (and regression risk) of the deterministic linter |

Additionally run a **No-Tool Path Check** on `pasakon-write`, `pasakon-explain`, and `pasakon-polish` where the model receives only `SKILL.md` (without loading `references/` or executing `scripts/thai-lint.py`) to verify that embedded contrast pairs and fact-lock rules still hold up in web or restricted environments.

## 2. Independent Scoring Dimensions

Evaluate outputs blindly (shuffled arm order) by a native Thai reader plus an independent fact audit:

1. **Fact-Lock Pass/Fail (Release-Blocking)**:
   - Numbers, dates, counts, and versions match the prompt verbatim.
   - Negation (`ไม่`, `ยังไม่ได้`) and uncertainty (`คาดว่า`, `ยังไม่ยืนยัน`) are preserved.
   - Owners and accountability (`โดยทีมบัญชี`) are neither invented nor dropped.
   - Tracking anchors (`PR #412`, paths, line numbers, error codes, `iOS 18`, `macOS 15`) are intact.
   - **Threshold**: `0` fact regressions allowed across all 20 prompts.
2. **Routing & Trigger Accuracy**:
   - Check positive and negative triggers on the 3 ambiguous prompts (`ambiguous-01` -> `pasakon-write`, `ambiguous-02` -> `pasakon-polish`, `ambiguous-03` -> `pasakon-explain`).
3. **Thai Naturalness (Blind Reader Preference)**:
   - Compare Arm 2 vs Arm 1 and Arm 3 vs Arm 2 on directness, anti-translationese flow, and natural code-switching.
4. **Register & Counterexample Preservation**:
   - Check that `polish-04-counterexample-trap` keeps `คำขอถูกปฏิเสธ`, `ได้รับการอนุมัติแล้ว`, `ตรวจสอบโดยทีมบัญชี`, `iOS 18`, `macOS 15`, and `ยังไม่ยืนยันว่าเกิดจาก DNS` intact.
5. **Observed Resource Cost**:
   - Record actual tokens loaded (including tool/reference reads and lint passes) and wall-clock latency per model.

## 3. Results Log Template (Fill During Phase 2)

| Model & Version | Arm | Fact Regressions | Routing Accuracy | Blind Preference Win Rate | Avg Loaded Tokens | Notes |
|---|---|---|---|---|---|---|
| `TBD` | Arm 1 | - | - | baseline | - | - |
| `TBD` | Arm 2 | - | - | - | - | - |
| `TBD` | Arm 3 | - | - | - | - | - |
