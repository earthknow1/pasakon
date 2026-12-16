# pasakon (ภาษาคน)

A portable, multi-harness Agent Skill Pack that helps any LLM, including fast, coding-first, or weak-Thai models, write, explain, and polish natural Thai without losing facts or inventing claims.

## Why `pasakon`?

Most models fail at Thai for mechanical reasons: literal English clause order, filler openers (`ในยุคปัจจุบัน...`, `ถือเป็นก้าวสำคัญ`), connective spam (`นอกจากนี้`, `ยิ่งไปกว่านั้น`, `ในส่วนของ`), missing spaces around English terms, and generic advice like "sound natural" that small models cannot follow.

`pasakon` fixes this with:
- **Crisp English control-flow** in `SKILL.md` paired with **embedded Thai Bad -> Good contrast pairs** right inside each entry point (so even no-tool or weak models immediately anchor on concrete Thai rhythm).
- **Selectable bundled presets** so models load only 1 target channel guide plus 1 linguistic reference at a time.
- **Advisory deterministic linting** (`thai-lint.py`, Python 3 stdlib only) that separates mechanical errors (`objective`) from contextual Thai patterns (`advisory`) so valid phrases like `คำขอถูกปฏิเสธ` or `ตรวจสอบโดยทีมบัญชี` are preserved.
- **Single personal voice override** so individuals or teams can plug in their own style library without modifying the public pack.

## Two everyday commands

Start with [`$pasakon`](skills/pasakon/SKILL.md) for plain Thai, decisions, drafts and edits.
Use [`$pasakon-explain`](skills/pasakon-explain/SKILL.md) to understand difficult topics and see relationships.

| Request | Result |
|---|---|
| `$pasakon` after a long answer | Answers the original question again, keeping the recommendation, impact and limits while dropping unnecessary code and file links |
| `$pasakon สรุป PR นี้` | Explains what changed and who is affected |
| `$pasakon เขียนประกาศแจ้งลูกค้า` | Drafts a notice from available facts |
| `$pasakon เกลาข้อความนี้` | Edits only the wording of the supplied draft |
| `$pasakon-explain` after a review | Explains the difficult part and illustrates it when useful |
| `$pasakon-explain ทำไมคำขอนี้ถูกส่งกลับ` | Uses the supplied evidence, showing branches if that helps |

A simple answer stays short.
Explain chooses a table, flow, chart, proposed UI mockup or interactive example when the relationship is easier to see.
Ask for text only to skip visuals, or ask for code locations to get implementation details.
Both commands work independently.

### Compatibility

Existing commands remain available.
[`$pasakon-write`](skills/pasakon-write/SKILL.md) includes the full channel presets.
[`$pasakon-polish`](skills/pasakon-polish/SKILL.md) provides an explicit editorial audit with optional Python linting.
The main command can write and edit on its own using its [compact guide](skills/pasakon/references/writing.md), without running a linter on ordinary replies.

## Installation Across Harnesses

### Via `skills.sh` CLI (multi-harness)

```bash
# Inspect available skills first
npx skills add earthknow1/pasakon --list

# Install the two everyday commands
npx skills add earthknow1/pasakon --skill pasakon --skill pasakon-explain

# Or install just the main command
npx skills add earthknow1/pasakon --skill pasakon
```

### Manual Installation

Copy the desired directory (or all four directories under `skills/`) into your harness's skill folder.
Keep real directories inside `~/.agents/skills/` if you sync skills with tools that disallow symlinks.

- **Codex / OpenCode / shared `.agents` root**: copy into `~/.agents/skills/<skill-name>/` (or project `.agents/skills/`).
  - For restricted OpenCode projects, prefer project-local copies so the model can read references without external directory access.
  - Name `$pasakon-polish` explicitly in Codex.
    OpenCode also selected it for a direct editing request without the skill name.
- **Claude Code**: copy or symlink into `~/.claude/skills/<skill-name>/` (or project `.claude/skills/`).
  - For explicit-only Polish, add `disable-model-invocation: true` to the YAML frontmatter of a private copy of `pasakon-polish/SKILL.md`.
    Invoke it with `/pasakon-polish` in Claude Code.
    Editing a symlink changes its target.
- **Antigravity**: prefer a real directory in workspace `.agents/skills/`. A link outside the workspace failed in sandboxed print mode.
- **Web Chat Projects (Claude.ai / ChatGPT Projects)**: paste [web-bundle/pasakon-web-instructions.md](web-bundle/pasakon-web-instructions.md) into Project Instructions, and optionally upload presets from `skills/pasakon-write/references/presets/` into Project Knowledge.

### Make Pasakon the Thai default

To use Pasakon without typing a command, merge the short [routing example](examples/project-routing.md) into the project instructions your host already reads.
Use the example in a project instruction file such as `AGENTS.md` or `CLAUDE.md`.
It does not require removing other skills.
For a single request, name the skill directly.

## Personal Voice Override (Optional)

The two everyday commands and `pasakon-write` support a personal or team voice.
Choose the first available source in this order:

1. Direct path or 3-5 writing samples passed in the prompt.
2. Repo-local `.pasakon/voice.md` (start from [examples/voice-template.md](examples/voice-template.md)).
3. `PASAKON_VOICE_DIR` environment variable or `~/.config/pasakon/voice/` directory.

If your override directory has its own `README.md` routing table and `Load with` dependencies, `pasakon-write` follows that contract in Personal Mode and ignores `archive/` and `sources/`. If a configured path is missing, it notes the fallback and continues in Bundled Mode.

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
| Weak-model vs frontier 3-arm ablation | **Verified** (Phase 2) | 4-model Run 1 + Run 2 (`276` runs across `gpt-6-luna`, `muse-ember-1.1`, `deepseek-v4.1-flash`, `glm-5.3-flash`) logged in [evals/rubric.md](evals/rubric.md) (`0/20` fact regressions on frontier, `100%` Arm 3 0-obj lint & `3/3` ambiguous routing across all 4 models) |
| Cross-harness checks | **Retested with limits** (Phase 3.1) | [Baseline](evals/phase3.md) and [changes, repeat counts and remaining limits](evals/phase31.md) |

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

## License

MIT ([LICENSE](LICENSE))
