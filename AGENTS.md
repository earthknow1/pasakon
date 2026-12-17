# Public distribution

Treat every file in this repository as public, including documentation, skill guides, examples, web instructions, tests and evaluation prompts.

- Invent examples from scratch using everyday situations that anyone can understand.
- For live demos, ask fresh questions about public topics in an isolated session.
  Label excerpts, edits and illustrative answers, and verify technical claims against public documentation.
- Never reuse or paraphrase private conversations, personal experiences, client work, internal workflows, logs or voice samples, even with names changed.
- Use fictional details and reserved domains such as example.com when needed.
  Keep real public package coordinates, license attribution and verified test results accurate.
- Before sharing changes, review the diff and any generated assets for recognizable scenarios, personal identifiers, local paths, internal links and metadata.
  Replace questionable examples entirely, then check that all language versions agree and run `python3 -m unittest discover -s tests`.

## Product decisions

- Pasakon is a standalone Thai writing and explanation skill for public use.
  Keep the built-in voice useful immediately, without onboarding, personal files or other skills.
  Keep the main skill lightweight and load only the guide needed for the task.
- Only `pasakon` may activate automatically.
  An explicit specialist request replaces the main skill for that turn, including after an earlier `$pasakon`.
  Keep each specialist independently installable.
  Bare `$pasakon` answers the original question again without rerunning work.
  Bare `$pasakon-explain` explains the mechanism from existing evidence.
  Either may use visuals when helpful.
- Treat [voice setup](skills/pasakon/references/voice-setup.md) as the source of truth.
  Keep replies to the user separate from writing on their behalf.
  Setup is opt-in, conversational and usable without samples.
  Only use sources the user explicitly selects for setup.
  Preview with fictional material, default to chat only and confirm rules, scope and destination before saving.
  Never put a real profile in this repository.
- Keep [Thai](README.md) and [English](README.en.md) instructions, [web behavior](web-bundle/pasakon-web-instructions.md) and [routing examples](examples/project-routing.md) aligned.
  Lead with a concrete follow-up, show the main install first and keep setup steps discoverable.
  Credit demo models briefly and separate adapted visuals from direct excerpts.
  Keep host troubleshooting and run details out of the opening example.
- For routing changes, test a fresh conversation and a follow-up after the main skill.
  Check actual skill IDs and guide reads, not just the quality of the reply.
  Report host-specific limits and never present a single run as a guarantee.
  For profile changes, test preview, cancellation and saving only in isolated scratch directories.
