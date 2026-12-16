# Checking the skill pack

Run the tests from the repository root.
To check for private terms, set `PASAKON_PRIVATE_TERMS` locally to a newline-separated list before running the suite.
Do not commit the list or copy any real project material into examples.
Review each fictional example for factual consistency, ownership and uncertainty.
Automated checks catch numeric differences and common identifiers but cannot establish anonymity or semantic equivalence.

The specialist skills use the Claude Code frontmatter extension `disable-model-invocation`.
The generic Codex quick validator rejects this extra key.
The repository tests check that extension and Codex's `agents/openai.yaml` policy together.

## Local Validation

Run the test suite and CLI linter smoke checks from the repository root.
The sample contains deliberate errors and should exit with code 1.
Exit 0 means no objective findings.
Exit 2 indicates an input error, including empty or whitespace-only stdin.

```bash
python3 -m unittest discover -s tests -v
python3 -c "print('ในยุคปัจจุบันที่เปลี่ยนแปลงอย่างรวดเร็ว\u2014ใช้Dockerนะค่ะ')" | python3 skills/pasakon-polish/scripts/thai-lint.py - --json
```

## Historical verification status

These results predate the main command and automatic visual selection.

| Area | Status | Notes |
|---|---|---|
| Linter unit tests & spec validator | **Verified** (Phase 3.1) | `17/17` tests passing in `tests/test_thai_lint.py` and `tests/test_skills_spec.py` |
| Weak-model vs frontier 3-arm ablation | **Verified** (Phase 2) | 4-model Run 1 + Run 2 (`276` runs across `gpt-6-luna`, `muse-ember-1.1`, `deepseek-v4.1-flash`, `glm-5.3-flash`) logged in [evals/rubric.md](rubric.md) (`0/20` fact regressions on frontier, `100%` Arm 3 0-obj lint & `3/3` ambiguous routing across all 4 models) |
| Cross-harness checks | **Retested with limits** (Phase 3.1) | [Baseline](phase3.md) and [changes, repeat counts and remaining limits](phase31.md) |

### Phase 3 results by host

The matrix combines the original installation checks with targeted Phase 3.1 repeats on macOS, 2026-12-16.
Counts apply to the named prompts only.
An unverified entry lacks live evidence.

| Host | Discovery (single / full pack) | Routing | Reference reads | Lint and manual fallback | Visual fallback |
|---|---|---|---|---|---|
| Codex CLI 0.178.0 | Each alone and full pack, links discovered | DNS → Write, error → Explain, Polish by name | Log guide 2/3 without project instructions and 3/3 with them | Two lint passes, restricted edit worked | Mermaid and standalone HTML |
| OpenCode 2.5.1, GPT-6 Luna | Each alone and full pack, links discovered | Write and Explain selected, Polish by editing intent | Project voice applied 5/5. Home reads needed permission. | Manual outputs clean 3/3, both guides read 2/3 | Mermaid and standalone HTML |
| Claude Code 2.1.345, Haiku 5.5 via OpenCode Go | Explain alone, linked and full pack | Strict Polish used `/pasakon-polish` | Error, voice and manual guides read | Two lint passes with matching permissions, manual edit worked | Both visual and text guides loaded, HTML previewed separately |
| Antigravity CLI 1.5.32, Gemini 4 Carbon Low | Project copies worked, external link failed | Legacy overlap observed in baseline | Solo log prompt read the project guides on retest | Lint and manual review worked in constrained runs | Mermaid rendered separately |
| Web bundle | Pasted into ChatGPT guest chat, Projects unverified | DNS notice kept the unknown recovery time | No uploads needed | Manual edit preserved facts | Tools-disabled run produced a comparison table |
| Cursor | unverified (no local CLI or app found) | unverified | unverified | unverified | unverified |

Automatic inline rendering, authenticated web Projects and the Antigravity T3 integration remain unverified.
