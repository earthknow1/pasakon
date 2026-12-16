# Visuals and HTML Artifacts

Capability-based rules for rendering diagrams and interactive HTML explanations across any host environment.

## 1. Choose the Output Mechanism by Host Capability

1. **In-chat inline HTML renderer**: When the current host exposes an inline HTML preview or render tool and an interactive or comparison visual fits the explanation, use that tool and follow its fragment or document contract.
2. **Standalone local HTML**: When the user asks for a standalone HTML page, or the explanation needs interaction and the host lacks an inline HTML renderer, write one self-contained local HTML file in an authorized workspace directory and link its path.
3. **Hosted artifact service**: Use a remote or private hosted artifact platform only when the user explicitly requests hosted output.
4. **External page review / annotation tool**: Open the generated local HTML in an external annotation tool only when the user explicitly asks for it and that tool is installed; otherwise deliver the local HTML file directly.

## 2. Thai HTML & Typography Contract

- Set `lang="th"` on the root element (`<html lang="th">` for standalone files, or `lang="th"` on the root container for inline fragments).
- Include `<meta charset="utf-8">` in standalone documents.
- Write headings, buttons, legend labels, tooltips, and accessibility attributes (`aria-label`, `alt`) in natural Thai whenever they explain content; keep exact code symbols and identifiers verbatim.
- Use a Thai-capable font stack with clean system fallbacks, for example:
  `'Noto Sans Thai', 'Sarabun', 'Thonburi', 'Sukhumvit Set', system-ui, sans-serif`
- Allow normal browser line wrapping on Thai prose (`overflow-wrap: anywhere` only on long unbroken URLs or code identifiers) and keep line-height comfortable (at least `1.5` to `1.65`) so upper/lower Thai vowels and tone marks never collide or clip.
- Maintain clear contrast between foreground text, badge labels, and diagram surfaces.

## 3. Grounding & Verification Before Delivery

- Every node, state, metric, and branch shown in a diagram or interactive widget must come directly from observed code, logs, or user input. Put any inference in a clearly labeled note outside the main flow, and omit unsourced numbers.
- If preview or browser inspection tools are available, verify Thai text and diagram labels at both desktop and narrow mobile widths (e.g., ~390px) and exercise the primary interactive control before reporting completion.
