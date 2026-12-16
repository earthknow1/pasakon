# pasakon (ภาษาคน)

A portable, multi-harness Agent Skill Pack that helps any LLM, including fast, coding-first, or weak-Thai models, write, explain, and polish natural Thai without losing facts or inventing claims.

## Why `pasakon`?

Most models fail at Thai for mechanical reasons: literal English clause order, filler openers (`ในยุคปัจจุบัน...`, `ถือเป็นก้าวสำคัญ`), connective spam (`นอกจากนี้`, `ยิ่งไปกว่านั้น`, `ในส่วนของ`), missing spaces around English terms, and generic advice like "sound natural" that small models cannot follow.

`pasakon` fixes this with:
- **Crisp English control-flow** in `SKILL.md` paired with **embedded Thai Bad -> Good contrast pairs** right inside each entry point (so even no-tool or weak models immediately anchor on concrete Thai rhythm).
- **Selectable bundled presets** so models load only 1 target channel guide plus 1 linguistic reference at a time.
- **Advisory deterministic linting** (`thai-lint.py`, Python 3 stdlib only) that separates mechanical errors (`objective`) from contextual Thai patterns (`advisory`) so valid phrases like `คำขอถูกปฏิเสธ` or `ตรวจสอบโดยทีมบัญชี` are preserved.
- **Single personal voice override** so individuals or teams can plug in their own style library without modifying the public pack.

## The 3 Skills

| Skill | When to Use | Implicit Invocation | Default Reference |
|---|---|---|---|
| [`pasakon-write`](skills/pasakon-write/SKILL.md) | Create, translate, restructure, or adapt Thai prose for a specific deliverable (articles, MoM, announcements, chats, slides, social posts, GitHub Issues/PRs/reviews/commits) | Enabled (`true`) | `references/core-thai.md` + 1 preset |
| [`pasakon-explain`](skills/pasakon-explain/SKILL.md) | Help the reader understand technical work, results, logs, errors, diffs, or concepts in outcome-first Thai (prose, Mermaid, or capability-based HTML) | Enabled (`true`) | `references/explain-pairs.md` |
| [`pasakon-polish`](skills/pasakon-polish/SKILL.md) | Explicit editorial pass on an existing Thai draft to strip AI-tells while locking facts, register, and accountability (capped at 1 rewrite) | Explicit-only (`false`) | `references/ai-tells-th.md` + `scripts/thai-lint.py` |

**Routing rule of thumb**: Route by **requested deliverable** first. For example, "เขียนประกาศแจ้งลูกค้าว่าระบบล่มเพราะ DNS" belongs to `pasakon-write` (deliverable is an announcement), whereas "อธิบาย error ECONNREFUSED นี้ให้หน่อย" belongs to `pasakon-explain`.

## Installation Across Harnesses

### Via `skills.sh` CLI (multi-harness)

```bash
# Inspect available skills first
npx skills add earthknow1/pasakon --list

# Install all 3 skills or a single skill
npx skills add earthknow1/pasakon
npx skills add earthknow1/pasakon --skill pasakon-explain
```

### Manual Installation

Copy the desired directory (or all 3 directories under `skills/`) into your harness's skill folder. Keep real directories inside `~/.agents/skills/` if you sync skills with tools that disallow symlinks.

- **Codex / OpenCode / shared `.agents` root**: copy into `~/.agents/skills/<skill-name>/` (or project `.agents/skills/`).
- **Claude Code**: copy or symlink into `~/.claude/skills/<skill-name>/` (or project `.claude/skills/`).
  - *Optional strict explicit-only control for `pasakon-polish` in Claude Code*: Claude Code uses `disable-model-invocation: true` in `SKILL.md` YAML frontmatter rather than `agents/openai.yaml`. Add `disable-model-invocation: true` to your local copy of `pasakon-polish/SKILL.md` if you want Claude Code to exclude it from implicit discovery context.
- **Antigravity**: link or copy into `~/.gemini/config/skills/<skill-name>/` (or workspace `.agents/skills/`).
- **Web Chat Projects (Claude.ai / ChatGPT Projects)**: paste [web-bundle/pasakon-web-instructions.md](web-bundle/pasakon-web-instructions.md) into Project Instructions, and optionally upload presets from `skills/pasakon-write/references/presets/` into Project Knowledge.

## Personal Voice Override (Optional)

By default, `pasakon-write` runs in **Bundled Mode** using the built-in presets. To apply a personal or team house style without editing the pack, configure **one** override in this precedence order:

1. Direct path or 3-5 writing samples passed in the prompt.
2. Repo-local `.pasakon/voice.md` (start from [examples/voice-template.md](examples/voice-template.md)).
3. `PASAKON_VOICE_DIR` environment variable or `~/.config/pasakon/voice/` directory.

If your override directory has its own `README.md` routing table and `Load with` dependencies, `pasakon-write` follows that contract in Personal Mode and ignores `archive/` and `sources/`. If a configured path is missing, it notes the fallback and continues in Bundled Mode.

## Local Validation

Run the test suite and CLI linter smoke checks from the repository root:

```bash
python3 -m unittest discover -s tests -v
python3 -c "print('ในยุคปัจจุบันที่เปลี่ยนแปลงอย่างรวดเร็ว\u2014ใช้Dockerนะค่ะ')" | python3 skills/pasakon-polish/scripts/thai-lint.py - --json
```

## Verification Status

| Area | Status | Notes |
|---|---|---|
| Linter unit tests & spec validator | **Verified** (Phase 1 + v1.0.1) | `15/15` tests passing in `tests/test_thai_lint.py` and `tests/test_skills_spec.py` |
| Weak-model vs frontier 3-arm ablation | **Verified** (Phase 2) | 4-model Run 1 + Run 2 (`276` runs across `gpt-6-luna`, `muse-ember-1.1`, `deepseek-v4.1-flash`, `glm-5.3-flash`) logged in [evals/rubric.md](evals/rubric.md) (`0/20` fact regressions on frontier, `100%` Arm 3 0-obj lint & `3/3` ambiguous routing across all 4 models) |
| Live cross-harness behavior (Codex, Claude Code, OpenCode, Antigravity, Cursor, Web) | **Pending** (Phase 3) | Discovery, invocation, relative refs, script execution, and visual fallback to be verified per host |

## License

MIT ([LICENSE](LICENSE))
