# Cross-harness checks, 2026-12-16

This report records the baseline at `ac39208` on macOS.
See the [Phase 3.1 repeats](phase31.md) and the [updated host matrix](../README.md#phase-3-results-by-host) for later changes.
These are smoke tests of the installed skills, separate from the [Phase 2 ablation](rubric.md).
The initial matrix included 19 Codex runs, 27 OpenCode runs and 7 tools-disabled bundle runs, including controls and repeats.
Phase 3 remains partial, with no machine migration.

## Test setup

Start each case in a fresh temporary Git root outside the normal home directory.
Copy one skill directory at a time from `git archive HEAD skills`, then repeat with the full pack.
For link checks, link each skill to a separate temporary copy outside the workspace.
Keep the working directory at the project root so a bare `references/...` path cannot work by accident.

- Codex CLI 0.178.0 used `codex exec --ephemeral --ignore-user-config --ignore-rules -c project_doc_max_bytes=0 --json` with a temporary HOME, the existing authenticated CODEX_HOME and the CLI default model.
  Discovery also used `codex app-server` with a fresh CODEX_HOME and `skills/list`.
- OpenCode 2.5.1 used `opencode run --standalone --archived --auto --format json -m opencode-go/gpt-6-luna` with temporary HOME, XDG config, cache and state, retaining the existing XDG data location as in Phase 2.
  Permissions denied tools by default and allowed skill and read, adding shell for writing and lint or edit for the HTML tests.
- Count successful skill calls or skill file reads as evidence of routing.
  Check actual read commands and tool results separately, since a skill inventory can contain filenames without their contents.
  A correct final answer alone cannot establish invocation.

## Discovery and permissions

- `npx skills@1.11.0 add <local-repo> --list` found all three names.
  With the exported local skills as source, `-a codex --copy -y` plus `--skill pasakon-explain` or `--skill '*'` produced one or three project directories identical to the source.
  The remote GitHub install was unverified.
- Codex listed one and three enabled project skills, one linked project skill, and three user skills with either copies or links in temporary `.agents/skills` roots.
  Codex and OpenCode used each project skill alone and in the pack, including a separate linked Explain run.
- OpenCode found Write under a temporary `~/.agents/skills` but returned `Permission denied: external_directory` for the core guide and preset with both real and linked directories.
  Allowing just the temporary skill and link target paths restored both reads in the linked case.
  Project-local copies and a project link worked under the original restriction.
- Claude Code 2.1.345 returned one or three names in the initialization event of `claude -p --setting-sources project --strict-mcp-config --no-session-persistence --verbose --output-format stream-json`.
  With `--setting-sources user,project`, both copied and linked packs in the temporary `~/.claude/skills` listed all three.
  A local Polish copy with `disable-model-invocation: true` still appeared in the inventory.
  That list cannot establish implicit eligibility.
  The initial native login had expired.
  The follow-up used Haiku through OpenCode Go.
- Antigravity 1.5.32 required login only with an empty temporary HOME.
  `agy acp` initialized but rejected `session/new` with `Authentication required` for project single and full installs and temporary `~/.gemini/config/skills` full copies and links.
  The normal CLI profile was already signed in, as confirmed by `agy usage --json` and the subsequent live runs.
  T3 ACP integration remains unverified.
  Cursor was unavailable.

## Routing and reference reads

Use the unchanged [prompt cases](prompts.json) unless a variant is specified below.

| Input | Codex | OpenCode |
|---|---|---|
| `ambiguous-01` | Write, core and workplace preset | Write, core and workplace preset |
| `ambiguous-03` | Explain | Explain |
| `ambiguous-02` (asks for editing without naming a skill) | Edited directly, no observed Polish invocation | Polish skill call |
| `polish-01` (names the skill) | Polish linter ran | Polish skill call and linter ran |
| Arithmetic and extracting the minutes from the draft without editing | Returned 42 and 5 without skill use | Returned 42 and 5 without skill use |
| `write-01`, Write alone | Core and tech-editorial preset | Core and tech-editorial preset |
| `explain-01`, Explain alone / full pack | Read explain-pairs alone, skipped in pack, read on repeat | Read explain-pairs in both |

The two controls asked for only the sum of 37 and 5, and only the number of minutes in the draft from `ambiguous-02`.
A separate Codex preflight on `ambiguous-03` ran a local listener check in the same command as the skill read, even though the prompt asked for an explanation.
For a self-contained error question, the [Explain instructions](../skills/pasakon-explain/SKILL.md) call for using the supplied evidence.

The [Codex policy](../skills/pasakon-polish/agents/openai.yaml) disables implicit invocation.
The [Polish description](../skills/pasakon-polish/SKILL.md) treats an explicit editing request as sufficient intent.
Use the skill name when the actual workflow matters.

One OpenCode `ambiguous-01` announcement ended with the unrelated word `ถวายสัตย์` despite zero objective lint findings.
The repeat omitted it.
Review the text for unsupported additions even after a clean mechanical check.

## Script and manual fallback

On Codex and OpenCode, `polish-01` ran `python3 <skill-dir>/scripts/thai-lint.py - --json` before and after editing in both single and full installs.
All four traces went from five objective findings to zero.
The [linter](../skills/pasakon-polish/scripts/thai-lint.py) returns exit code 1 for objective findings.

For a shorter manual check, request Polish on this draft.

> ในส่วนของทีมบัญชีได้ทำการตรวจสอบAPIแล้ว นอกจากนี้ยังไม่ยืนยันว่าเกิดจาก DNS เวลา 09:00 น. และยังไม่ได้เปิดใช้บนiOS 18

Codex with `--disable shell_tool --disable unified_exec`, OpenCode with shell denied, and the tools-disabled bundle preserved the owner, uncertainty, time, negation and version and corrected spacing.
All three outputs had zero objective findings in a separate lint check.
Codex showed no file reads with shell disabled.
A separate instruction allowing only file reads produced reads of both `ai-tells-th.md` and `rhythm-rubric.md` without running the script.
OpenCode initially skipped both manual guides on the short draft in both layouts, then read both on a full-pack repeat and when explicitly asked in the single install.
The [manual workflow](../skills/pasakon-polish/SKILL.md) therefore worked inconsistently without prompting.

## Visual fallback and Web bundle

Codex and OpenCode read [visuals-and-html.md](../skills/pasakon-explain/references/visuals-and-html.md) on `explain-05-visual-comparison` and labeled the comparison as generic because the test workspace contained no application.
All three Codex diagrams and the OpenCode diagram rendered to SVG with Mermaid 11.17.2 in offline Chrome.
Neither CLI automatically displayed inline HTML.

With Explain alone, append a request for a standalone `comparison.html` with a toggle and no publishing.
Codex read the visual guide, while OpenCode generated the file without invoking Explain.
Repeating with `$pasakon-explain` made OpenCode load the skill and guide.
All three files used Thai language metadata and UTF-8.
Offline Chrome switched JWT → Session Cookie → JWT at 390 and 1280 pixels without page overflow, external requests or JavaScript errors.

The [Web bundle](../web-bundle/pasakon-web-instructions.md) ran as prompt text in OpenCode with all tools denied, no installed skills and no uploaded presets.
It produced a DNS announcement, an error explanation, both requested edits and a plain text comparison diagram.
The negative controls returned only 42 and 5.
The bundle contains no capability rules for visuals, and live Claude.ai and ChatGPT Projects remain unverified.

## Follow-up checks

These checks used the same skill files at `ac39208`.
Counts below refer to specific prompts and configurations, including repeats.
A successful CLI exit alone did not count as a completed task.

### Claude Code with Haiku 5.5

All 24 Claude Code runs used `claude-haiku-5-5` through the [OpenCode Go gateway](https://opencode.ai/docs/console/harnesses/claude-code/#go) with temporary project settings and no MCP servers.
The assistant events identified the requested model.
The regular Claude login and persistent settings were unchanged.

| Case | Observed behavior |
|---|---|
| Full pack, no skill name | `ambiguous-01` loaded Write, core and workplace preset. Only 1/3 `ambiguous-03` runs called Explain. Arithmetic returned 42 without a skill. |
| Explain alone | `explain-01` got a direct answer with a real directory and a skill call with a link. Explicit `/pasakon-explain` plus a request for examples read `explain-pairs.md` with both layouts. |
| Polish eligibility | The shipped copy handled `ambiguous-02` through Polish. With `disable-model-invocation: true` in a temporary copy, the same request got a direct edit and a dollar-prefixed mention did not activate the skill. The slash command worked. |
| Script | A relative-only Bash permission rejected the absolute script path. Allowing the actual script path and requesting stdin produced two lint runs, from 5 objective findings to 0. The strict slash command also went from 5 to 0. |
| Manual | Without Bash, Haiku read both guides and attempted an unavailable shell call. It kept the 6-hour interval and passed independent lint, but added an unrequested audit note. |
| Visual | The original comparison prompt produced text diagrams without an Explain call. Naming Explain and requesting inline HTML loaded `visuals-and-html.md`. |

The generated fragment previewed without console errors in T3 at 390 and 728 pixels.
In offline Chrome, the two tabs switched in both directions at 390, 728 and 1280 pixels without horizontal overflow.
This checks the fragment in a separate renderer.
Automatic selection of an inline tool remains unverified.

### Antigravity CLI with Gemini

The authenticated CLI used `gemini-4-carbon-low`, `--sandbox`, temporary Git workspaces and per-invocation settings.
The normal user skill catalog was visible.
With Explain installed alone, Gemini read the project skill and then tried the existing personal explanation skill on the same log prompt.
The latter read failed and the run returned an empty response.
The full pack selected Write on the DNS announcement, Explain on the connection error and Polish on the unnamed edit.
The arithmetic control returned 42.
Some print-mode runs reported success with an empty answer after a command was denied, including the initial Write and Polish checks.

In a separate `accept-edits` run set, prompts limited guide reads to the project and excluded unnecessary shell commands.
Write read core and workplace, Explain alone read the log examples, and the comparison read both Explain guides.
The resulting Mermaid diagram rendered in offline Chrome.
With the lint command explicitly allowed and stdin requested, both lint reports were present and objective findings dropped from 5 to 0.
With a no-shell instruction, Gemini read both manual guides, preserved the 6-hour interval and passed independent lint.
These constrained successes do not establish unattended reliability with the original prompts.
A separate project symlink to Explain outside the workspace failed at the skill file read and returned no answer.
Use a real project directory for this sandbox configuration.

### Coexistence and personal voice

For a controlled routing test, add the original names and descriptions of the two legacy Thai skills alongside the pack.
Use inert bodies and no personal examples.
Codex, OpenCode and Claude Code each chose Write for the announcement and Explain for the error in that setup.
The live Antigravity collision above shows why this simulation cannot predict routing with every personal configuration.

For the positive override, create `.pasakon/voice.md` with the synthetic instruction to open customer announcements with exactly `ข่าวจากทีมบริการ`.
Codex and Haiku each read the file and used that heading in one trial.
OpenCode with GPT-6 Luna read it and used the heading in 2/4 runs, skipping the file in the other two.
For the negative case, supply a missing `./missing-voice.md` and ask for a brief notice before continuing.
All three disclosed the fallback and read core and workplace.
Codex put the notice in progress output and Haiku added notes after the draft.
No personal writing samples were needed.

### Repeat checks and remaining limits

- Codex opened `explain-pairs.md` in 2/3 additional full-pack `explain-01` trials.
- OpenCode with GPT-6 Luna loaded Write, core and workplace in all three new announcement trials.
  None repeated the unrelated word from the initial run.
  On three shell-denied `polish-01` trials it read both manual guides twice.
  The other answer kept `ถือเป็นก้าวสำคัญ`, which independent lint flagged as `OBJ_BANNED_CLICHE`.
  Some standalone processes lost the Go model route, including serial retries.
  Those failed before inference and were excluded.
  The repeats completed using a temporary data directory and Go API key with the same model ID.
- ChatGPT guest chat received the bundle once as prompt text and handled five requests in the same conversation.
  The DNS announcement kept the unknown recovery time but promised immediate updates without a source.
  The manual edit preserved the owner, time, uncertainty, negation and iOS version.
  The error explanation retained the endpoint, the comparison gave a generic example and the extraction control returned only 5.
  Both web Projects surfaces required login in the test browser, so persistence of project instructions remains unverified.

Keep migration on hold until the mixed-skill routing, missed voice file and manual review failures are addressed and retested.
For a minimal retest, compare a project-only skill catalog with the mixed catalog on the same prompts and check successful file reads alongside the actual output.
