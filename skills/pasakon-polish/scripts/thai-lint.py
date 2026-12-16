#!/usr/bin/env python3
"""Zero-dependency deterministic linter for Thai AI-tells and spacing.

Classifies issues into:
- objective: mechanical errors (em-dash U+2014, นะค่ะ, Thai-ASCII missing space,
  emoji-bold listicle streaks, glaring AI filler cliches, stray foreign-script leaks)
- advisory: contextual signals where valid Thai counterexamples must be kept
  (e.g., คำขอถูกปฏิเสธ, ได้รับการอนุมัติแล้ว, ตรวจสอบโดยทีมบัญชี)
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys

EM_DASH = "\u2014"
THAI_CHAR_CLASS = r"[\u0E01-\u0E3A\u0E40-\u0E4E]"
VALID_REGISTERS = ("casual", "workplace", "editorial", "formal")
ADVISORY_NOTE = (
    "Advisory findings are contextual; keep original phrasing if editing would "
    "alter facts, invent actors, remove accountability, or erase uncertainty."
)


@dataclass(frozen=True)
class Finding:
    line: int
    col: int
    rule_id: str
    severity: str
    snippet: str
    hint: str


# Protected span patterns (order matters: outer structures before inline tokens).
FENCED_CODE_RE = re.compile(
    r"(?m)^[ \t]*(`{3,}|~{3,})[^\n]*(?:\n[\s\S]*?^[ \t]*\1[ \t]*$|\n[\s\S]*$)"
)
HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
INLINE_CODE_RE = re.compile(r"(`+)([^\n]*?)\1")
TABLE_DIVIDER_RE = re.compile(r"(?m)^[ \t]*\|[\s:|-]+\|[ \t]*$")
MD_LINK_DEST_RE = re.compile(r"(?<=\]\()[^)\n]+(?=\))")
URL_RE = re.compile(r"(?:https?|file)://[^\s)>\]\"']+")
EMAIL_RE = re.compile(r"[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]+")
HTML_TAG_RE = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s[^>\n]*)?/?>")
QUOTED_SPAN_RE = re.compile(r"“[^”\n]+”|\"[^\"\n]+\"|«[^»\n]+»")
CLI_FLAG_RE = re.compile(r"(?<![A-Za-z0-9_-])--[A-Za-z0-9][A-Za-z0-9_-]*")
FILE_PATH_RE = re.compile(
    r"(?<![A-Za-z0-9\u0E01-\u0E3A\u0E40-\u0E4E])"
    r"(?:(?:~|\.\.?)?/[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*|[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)+)"
    r"(?![\u0E01-\u0E3A\u0E40-\u0E4E])"
)
DOTTED_ID_RE = re.compile(
    r"(?<![A-Za-z0-9\u0E01-\u0E3A\u0E40-\u0E4E])"
    r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+"
    r"(?![\u0E01-\u0E3A\u0E40-\u0E4E])"
)
SNAKE_CASE_RE = re.compile(
    r"(?<![A-Za-z0-9\u0E01-\u0E3A\u0E40-\u0E4E])"
    r"[A-Za-z]+_[A-Za-z0-9_]+"
    r"(?![\u0E01-\u0E3A\u0E40-\u0E4E])"
)
VERSIONED_PRODUCT_RE = re.compile(
    r"(?<![A-Za-z0-9\u0E01-\u0E3A\u0E40-\u0E4E])"
    r"(?:iOS|macOS|iPadOS|watchOS|visionOS|Python|Node|GPT|HTTP|TLS|v)\s*[-/]?\d+(?:\.\d+)*"
    r"(?![A-Za-z0-9\u0E01-\u0E3A\u0E40-\u0E4E])"
)
NUMERIC_UNIT_RE = re.compile(
    r"(?<![A-Za-z0-9\u0E01-\u0E3A\u0E40-\u0E4E])"
    r"\d+(?:\.\d+)?\s*(?:ms|s|KB|MB|GB|TB|Hz|kHz|MHz|GHz|px|rem|em|%)\b"
    r"(?![\u0E01-\u0E3A\u0E40-\u0E4E])"
)

PROTECTED_PATTERNS = (
    FENCED_CODE_RE,
    HTML_COMMENT_RE,
    INLINE_CODE_RE,
    TABLE_DIVIDER_RE,
    MD_LINK_DEST_RE,
    URL_RE,
    EMAIL_RE,
    HTML_TAG_RE,
    QUOTED_SPAN_RE,
    CLI_FLAG_RE,
    FILE_PATH_RE,
    DOTTED_ID_RE,
    SNAKE_CASE_RE,
    VERSIONED_PRODUCT_RE,
    NUMERIC_UNIT_RE,
)

# Objective rule patterns.
EM_DASH_RE = re.compile(EM_DASH)
NA_KA_TYPO_RE = re.compile(r"นะค่ะ")
EMOJI_BOLD_BULLET_RE = re.compile(
    r"^\s*[-*]\s*[\U0001F300-\U0001FAFF\u2600-\u27BF]"
    r"[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE00-\uFE0F\u200D]*\s*"
    r"\*\*[^*\n]+(?:\*\*\s*:|:\*\*)"
)
THAI_ASCII_SPACE_RE = re.compile(
    rf"(?P<left>{THAI_CHAR_CLASS}+)?(?P<ascii>[A-Za-z]{{2,}})(?P<right>{THAI_CHAR_CLASS}+)?"
)
BANNED_CLICHE_RE = re.compile(
    r"ในยุคปัจจุบันที่เปลี่ยนแปลง|ถือเป็นก้าวสำคัญ|ปฏิเสธไม่ได้ว่า|เป็นสิ่งที่สำคัญอย่างยิ่ง|กล่าวโดยสรุปได้ว่า"
)
THAI_PRESENT_RE = re.compile(THAI_CHAR_CLASS)
FOREIGN_SCRIPT_LEAK_RE = re.compile(
    r"[\u0400-\u04FF\u3040-\u30FF\u3400-\u4DBF\u4E00-\u9FFF\uAC00-\uD7AF]+"
)

# Advisory rule patterns.
CONNECTIVE_SPAM_RE = re.compile(r"นอกจากนี้|ยิ่งไปกว่านั้น|อีกทั้ง|ในส่วนของ")
NOT_ONLY_BUT_ALSO_RE = re.compile(r"ไม่เพียง(?:แต่|แค่)[^\n]{1,120}?แต่ยัง")
LIGHT_VERB_THAMKAN_RE = re.compile(
    r"ทำการ(?:ตรวจสอบ|ตรวจ|ส่ง|แก้ไข|แก้|อัปเดต|ติดตั้ง|ลบ|สร้าง|บันทึก|คัดลอก|ดำเนินการ|เปิด|ปิด|เชื่อมต่อ|วิเคราะห์|ประมวลผล)"
)
PASSIVE_CALQUE_RE = re.compile(
    r"ถูก(?!(?:ต้อง(?![\u0E01-\u0E4E])|ใจ|วิธี|หลัก|กว่า|สุด|ที่))[\u0E01-\u0E2E]|ได้รับการ"
)
DOY_SUENG_TOKEN_RE = re.compile(r"ซึ่ง|โดย|อันเนื่องมาจาก")
POLITE_END_RE = re.compile(r"(?:ครับ|ค่ะ)[.!?\s\"'”’)\]]*$")
HEDGING_FILLER_RE = re.compile(r"มันเป็นสิ่งที่|ในการที่จะ")


def _mask_span(buf: list[str], start: int, end: int) -> None:
    for idx in range(start, end):
        if buf[idx] != "\n":
            buf[idx] = " "


def mask_protected_spans(text: str) -> str:
    """Replace protected spans with spaces while preserving newline offsets."""
    buf = list(text)
    for pattern in PROTECTED_PATTERNS:
        current = "".join(buf)
        for match in pattern.finditer(current):
            _mask_span(buf, match.start(), match.end())
    return "".join(buf)


def _build_line_starts(text: str) -> list[int]:
    starts = [0]
    for idx, ch in enumerate(text):
        if ch == "\n":
            starts.append(idx + 1)
    return starts


def _offset_to_line_col(line_starts: list[int], offset: int) -> tuple[int, int]:
    line_idx = bisect_right(line_starts, offset) - 1
    line_num = line_idx + 1
    col_num = (offset - line_starts[line_idx]) + 1
    return line_num, col_num


def _clip_snippet(text: str, start: int, end: int, pad: int = 12) -> str:
    line_start = text.rfind("\n", 0, start) + 1
    line_end = text.find("\n", end)
    if line_end == -1:
        line_end = len(text)
    left = max(line_start, start - pad)
    right = min(line_end, end + pad)
    return text[left:right].strip()


def lint_text(text: str, register: str = "workplace") -> list[Finding]:
    """Run objective and advisory Thai lint rules on text."""
    if register not in VALID_REGISTERS:
        raise ValueError(f"Unsupported register: {register}")

    masked = mask_protected_spans(text)
    line_starts = _build_line_starts(text)
    lines = masked.splitlines()
    raw_lines = text.splitlines()
    findings: list[Finding] = []

    def add_finding(offset: int, rule_id: str, severity: str, snippet: str, hint: str) -> None:
        line_num, col_num = _offset_to_line_col(line_starts, offset)
        findings.append(
            Finding(
                line=line_num,
                col=col_num,
                rule_id=rule_id,
                severity=severity,
                snippet=snippet,
                hint=hint,
            )
        )

    # Objective rules.
    for match in EM_DASH_RE.finditer(masked):
        add_finding(
            match.start(),
            "OBJ_EM_DASH",
            "objective",
            _clip_snippet(text, match.start(), match.end()),
            "Replace em-dash (U+2014) with a comma, period, or parentheses.",
        )

    for match in NA_KA_TYPO_RE.finditer(masked):
        add_finding(
            match.start(),
            "OBJ_NA_KA_TYPO",
            "objective",
            _clip_snippet(text, match.start(), match.end()),
            "Replace 'นะค่ะ' with 'นะคะ' (or 'นะ' if casual).",
        )

    for match in BANNED_CLICHE_RE.finditer(masked):
        add_finding(
            match.start(),
            "OBJ_BANNED_CLICHE",
            "objective",
            _clip_snippet(text, match.start(), match.end()),
            "Delete this AI-filler phrase and open directly with the core fact or claim.",
        )

    for match in THAI_ASCII_SPACE_RE.finditer(masked):
        if match.group("left") or match.group("right"):
            ascii_start = match.start("ascii")
            ascii_end = match.end("ascii")
            add_finding(
                ascii_start,
                "OBJ_THAI_ASCII_SPACE",
                "objective",
                _clip_snippet(text, ascii_start, ascii_end, pad=12),
                "Insert one space between Thai text and adjacent English words.",
            )

    # Detect 2+ consecutive emoji-bold listicle lines.
    idx = 0
    while idx < len(lines):
        if EMOJI_BOLD_BULLET_RE.match(lines[idx]):
            run_start = idx
            while idx + 1 < len(lines) and EMOJI_BOLD_BULLET_RE.match(lines[idx + 1]):
                idx += 1
            if idx > run_start:
                add_finding(
                    line_starts[run_start],
                    "OBJ_EMOJI_BOLD_LISTICLE",
                    "objective",
                    raw_lines[run_start].strip(),
                    "Use plain bullets or short prose instead of repeated emoji + bold-title listicles.",
                )
        idx += 1

    if THAI_PRESENT_RE.search(masked):
        for match in FOREIGN_SCRIPT_LEAK_RE.finditer(masked):
            add_finding(
                match.start(),
                "OBJ_FOREIGN_SCRIPT_LEAK",
                "objective",
                _clip_snippet(text, match.start(), match.end()),
                "Replace stray non-Thai/non-English script token with natural Thai (keep only inside verbatim quotes or code).",
            )

    # Advisory rules.
    connective_matches = list(CONNECTIVE_SPAM_RE.finditer(masked))
    if len(connective_matches) >= 2:
        for match in connective_matches:
            add_finding(
                match.start(),
                "ADV_CONNECTIVE_SPAM",
                "advisory",
                _clip_snippet(text, match.start(), match.end()),
                "Drop repetitive connective or merge clauses; keep at most one only if topic shifts.",
            )

    for match in NOT_ONLY_BUT_ALSO_RE.finditer(masked):
        add_finding(
            match.start(),
            "ADV_NOT_ONLY_BUT_ALSO",
            "advisory",
            _clip_snippet(text, match.start(), match.end()),
            "Simplify 'ไม่เพียงแต่...แต่ยัง...' to direct phrasing like 'ช่วยทั้ง A และ B' when natural.",
        )

    for match in LIGHT_VERB_THAMKAN_RE.finditer(masked):
        add_finding(
            match.start(),
            "ADV_LIGHT_VERB_THAMKAN",
            "advisory",
            _clip_snippet(text, match.start(), match.end()),
            "Drop 'ทำการ' and use the direct verb unless strict legal phrasing requires it.",
        )

    for match in PASSIVE_CALQUE_RE.finditer(masked):
        add_finding(
            match.start(),
            "ADV_PASSIVE_CALQUE",
            "advisory",
            _clip_snippet(text, match.start(), match.end()),
            "Contextual: keep if expressing real status/adverse state (e.g., คำขอถูกปฏิเสธ, ได้รับการอนุมัติแล้ว) or if removing it would invent an actor.",
        )

    for line_idx, masked_line in enumerate(lines):
        chain_matches = list(DOY_SUENG_TOKEN_RE.finditer(masked_line))
        if len(chain_matches) >= 2:
            offset = line_starts[line_idx] + chain_matches[0].start()
            add_finding(
                offset,
                "ADV_DOY_SUENG_CHAIN",
                "advisory",
                raw_lines[line_idx].strip(),
                "Contextual: break long ซึ่ง/โดย chain into shorter sentences, but keep โดย when it preserves accountability (e.g., ตรวจสอบโดยทีมบัญชี).",
            )

    # Detect 3+ consecutive non-empty lines ending with ครับ/ค่ะ.
    idx = 0
    while idx < len(lines):
        if lines[idx].strip() and POLITE_END_RE.search(lines[idx]):
            run_start = idx
            while idx + 1 < len(lines) and lines[idx + 1].strip() and POLITE_END_RE.search(lines[idx + 1]):
                idx += 1
            if (idx - run_start + 1) >= 3:
                add_finding(
                    line_starts[run_start],
                    "ADV_POLITE_PARTICLE_SPAM",
                    "advisory",
                    raw_lines[run_start].strip(),
                    "Keep polite particle (ครับ/ค่ะ) only at greeting or closing, not on every consecutive line.",
                )
        idx += 1

    for match in HEDGING_FILLER_RE.finditer(masked):
        add_finding(
            match.start(),
            "ADV_HEDGING_FILLER",
            "advisory",
            _clip_snippet(text, match.start(), match.end()),
            "Cut translationese filler ('มันเป็นสิ่งที่', 'ในการที่จะ') and state the verb directly.",
        )

    findings.sort(key=lambda item: (item.line, item.col, item.severity != "objective", item.rule_id))
    return findings


def build_report(findings: list[Finding]) -> dict[str, object]:
    objective_count = sum(1 for item in findings if item.severity == "objective")
    advisory_count = sum(1 for item in findings if item.severity == "advisory")
    return {
        "summary": {
            "objective": objective_count,
            "advisory": advisory_count,
        },
        "note": ADVISORY_NOTE,
        "findings": [asdict(item) for item in findings],
    }


def format_text_report(report: dict[str, object]) -> str:
    summary = report["summary"]
    findings = report["findings"]
    lines = [
        f"Summary: {summary['objective']} objective, {summary['advisory']} advisory",
        f"Note: {report['note']}",
    ]
    for item in findings:
        lines.append(
            f"L{item['line']}:{item['col']} [{item['severity'].upper()}] "
            f"{item['rule_id']}: {item['snippet']} -> {item['hint']}"
        )
    return "\n".join(lines)


def _read_input(target: str) -> str:
    if target == "-":
        return sys.stdin.read()
    path = Path(target)
    if not path.is_file():
        raise FileNotFoundError(f"Input file not found: {target}")
    return path.read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Thai AI-tells and boundary spacing linter."
    )
    parser.add_argument(
        "path",
        nargs="?",
        default="-",
        help="Path to text/markdown file, or '-' to read from stdin (default: '-').",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output.",
    )
    parser.add_argument(
        "--register",
        choices=VALID_REGISTERS,
        default="workplace",
        help="Target register context (default: workplace).",
    )
    args = parser.parse_args(argv)

    try:
        content = _read_input(args.path)
        if args.path == "-" and not content.strip():
            raise ValueError("empty stdin: pipe the draft or pass its file path")
        findings = lint_text(content, register=args.register)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    report = build_report(findings)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_text_report(report))

    return 1 if report["summary"]["objective"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
