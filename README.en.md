# Pasakon (ภาษาคน)

[ภาษาไทย](README.md)

Use `$pasakon` to answer, explain, draft and edit in natural Thai.
The built-in voice works without a profile or other skills.

## Installation

```sh
npx skills add earthknow1/pasakon --skill pasakon
```

For manual installation, copy the entire [main skill directory](skills/pasakon) into your host's skills directory.

- Codex or OpenCode: `~/.agents/skills/pasakon/` or a project-local `.agents/skills/pasakon/`.
- Claude Code: `~/.claude/skills/pasakon/` or `.claude/skills/pasakon/`.
  Invoke with `/pasakon`, including `/pasakon setup`.
- Antigravity: prefer a real project-local copy under `.agents/skills/` if external links are restricted.
- Web projects: paste the [web instructions](web-bundle/pasakon-web-instructions.md) into Project Instructions.
  Commands are conversational cues in this mode.

Use [project routing](examples/project-routing.md) to default Thai replies to Pasakon.
The main skill is the only automatic entry point in the pack.
The optional [Explain](skills/pasakon-explain), [Write](skills/pasakon-write) and [Polish](skills/pasakon-polish) skills are for explicit use with advanced visuals, channel presets and editorial checks respectively.
The pack sets [Codex invocation policy](https://learn.chatgpt.com/docs/build-skills) and [Claude Code invocation controls](https://code.claude.com/docs/en/skills).
For hosts that ignore these controls, install only the main skill.

## Everyday use

Send `$pasakon` after a long response for a clearer answer to the original question.
Ask for a recommendation, a draft or a light edit in the same command.
Explanations can use visuals when useful.
Ask for text only or for code locations to control detail.

## Optional voice

`$pasakon setup` separates replies to you from writing in your name.
Pick fictional A/B samples, describe your preferences, paste redacted text or choose specific article URLs yourself.
The model only needs the style preferences.
Material you share is still part of the chat.
Never submit sensitive sources.
Preview a fresh example before choosing a scope.

Chat only is the default.
Confirm the proposed preferences and destination before saving.
Use `$pasakon voice`, `$pasakon voice edit` and `$pasakon voice reset` to inspect, change or reset preferences.
If writes are unavailable, keep the Markdown yourself.

When file access is permitted, the first applicable source wins.

1. Explicit instructions or designated samples.
2. Project `.pasakon/voice.md`, which may be shared with collaborators.
3. `PASAKON_VOICE_DIR`, then `~/.config/pasakon/voice/`.

A voice directory may contain a routing README and audience guides or a single [voice.md](examples/voice-template.md).
Keep private profiles outside repositories.

[Validation and historical results](evals/verification.md) · [MIT license](LICENSE)
