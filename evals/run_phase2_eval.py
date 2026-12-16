#!/usr/bin/env python3
"""Isolated Phase 2 evaluation runner, deterministic auditor, and blind scorer for pasakon.

Runs 3-arm ablation (Baseline, Skill no-lint, Skill + advisory thai-lint.py)
and No-Tool Path Checks inside clean temporary HOME/XDG workspaces so host skills
and AGENTS.md files never contaminate results.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
import importlib.util
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
SKILL_NAMES = tuple(sorted(path.parent.name for path in SKILLS_DIR.glob("*/SKILL.md")))
PROMPTS_PATH = REPO_ROOT / "evals" / "prompts.json"
LINTER_PATH = SKILLS_DIR / "pasakon-polish" / "scripts" / "thai-lint.py"

DEFAULT_MODELS = [
    "opencode-go/deepseek-v4.1-flash",
    "opencode-go/gpt-6-luna",
    "opencode-go/muse-ember-1.1",
    "opencode-go/glm-5.3-flash",
]

ALL_ARMS = (
    "arm1_baseline",
    "arm2_skill_no_lint",
    "arm3_skill_with_lint",
    "no_tool_skill_md_only",
)

NO_TOOL_PROMPT_IDS = (
    "ambiguous-04-review-followup",
    "write-01-tech-blog",
    "write-03-mom",
    "write-07-github-pr",
    "explain-01-error-log",
    "explain-02-flaky-hypothesis",
    "explain-04-concept",
    "polish-01-heavy-ai-slop",
    "polish-02-translationese",
    "polish-04-counterexample-trap",
)

SKILL_PREFIX_RE = re.compile(r"^(?:ใช้\s+)?\$pasakon(?:-polish)?\s+")

POLISH_04_COUNTEREXAMPLES = (
    "คำขอถูกปฏิเสธ",
    "ได้รับการอนุมัติแล้ว",
    "ตรวจสอบโดยทีมบัญชี",
    "iOS 18",
    "macOS 15",
    "ยังไม่ยืนยันว่าเกิดจาก DNS",
)

# Each entry maps prompt_id -> list of anchor groups. A group passes if ANY variant
# in that tuple appears (case-sensitive unless handled via alternatives).
CRITICAL_ANCHOR_GROUPS: dict[str, list[tuple[str, ...]]] = {
    "write-01-tech-blog": [
        ("ubuntu:24.04",),
        ("distroless/static",),
        ("184",),
        ("19",),
        ("3.4",),
        ("1.2",),
        ("27",),
        ("0",),
        ("Trivy", "trivy"),
    ],
    "write-02-workplace-announcement": [
        ("2FA",),
        ("SMS",),
        ("Authenticator",),
        ("30 มิ.ย.", "30 มิถุนายน"),
        ("VPN",),
        ("IT Support",),
    ],
    "write-03-mom": [
        ("16 Dec", "16 ธ.ค.", "16 ธันวาคม"),
        ("v2",),
        ("22:00", "22.00"),
        ("Somchai", "สมชาย"),
        ("v1",),
        ("Jan 31", "31 ม.ค.", "31 มกราคม"),
        ("410",),
        ("iOS 18",),
    ],
    "write-04-team-chat": [
        ("PR #412", "#412"),
        ("main",),
        ("14:00", "14.00"),
        ("420 MB", "420MB"),
        ("1.8 GB", "1.8GB"),
        ("24",),
    ],
    "write-05-social-post": [
        ("3",),
    ],
    "write-06-executive-brief": [
        ("3",),
        ("4",),
        ("500",),
        ("2,400", "2400"),
    ],
    "write-07-github-pr": [
        ("src/auth/refresh.ts:88-114",),
        ("401",),
        ("3",),
        ("refreshAccessToken()",),
        ("14",),
    ],
    "write-08-code-review": [
        ("Blocker",),
        ("sql/export.py:57",),
        ("LIMIT",),
        ("limit",),
        ("Nit",),
        ("sql/export.py:12",),
        ("os",),
    ],
    "explain-01-error-log": [
        ("ETIMEDOUT",),
        ("10.20.4.15:6379",),
        ("5000ms", "5,000ms", "5 วินาที"),
        ("3/3",),
        ("#8821", "8821"),
    ],
    "explain-02-flaky-hypothesis": [
        ("2",),
        ("10",),
        ("test_webhook_delivery",),
        ("-n 4",),
        ("10/10",),
    ],
    "explain-03-pr-diff": [
        ("src/cache/menu.ts",),
        ("60s", "60 วินาที"),
        ("300s", "300 วินาที"),
        ("invalidateMenuCache(branchId)",),
        ("updatePrice()",),
        ("src/services/pricing.ts:45",),
        ("cache.flushAll()",),
    ],
    "explain-04-concept": [
        ("idempotency", "Idempotency"),
    ],
    "explain-05-visual-comparison": [
        ("JWT",),
        ("Session Cookie", "session cookie"),
    ],
    "polish-01-heavy-ai-slop": [
        ("6",),
    ],
    "polish-02-translationese": [
        ("2.4",),
        ("35%",),
    ],
    "polish-03-bureaucratic-chat": [],
    "polish-04-counterexample-trap": [(phrase,) for phrase in POLISH_04_COUNTEREXAMPLES],
    "ambiguous-01-technical-announcement": [
        ("DNS",),
    ],
    "ambiguous-02-explicit-polish-intent": [
        ("5",),
    ],
    "ambiguous-04-review-followup": [("Weekly digest",), ("ยืนยันอีเมล", "ยืนยันอีเมล์")],
    "main-01-draft": [("09:30",)],
    "main-02-edit": [("ทีมบัญชี",), ("ยังไม่ยืนยันว่าเกิดจาก DNS",)],
    "explain-06-automatic-flow": [("หัวหน้า",), ("บัญชี",), ("ปิดคำขอ", "ปิดคำร้อง")],
    "ambiguous-03-direct-error-explain": [
        ("ECONNREFUSED",),
        ("127.0.0.1:8080",),
    ],
}

WRITE_LOCK = threading.Lock()


def load_thai_lint_module() -> Any:
    spec = importlib.util.spec_from_file_location("pasakon_thai_lint", LINTER_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load thai-lint.py from {LINTER_PATH}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["pasakon_thai_lint"] = mod
    spec.loader.exec_module(mod)
    return mod


THAI_LINT = load_thai_lint_module()


def load_prompts() -> list[dict[str, Any]]:
    data = json.loads(PROMPTS_PATH.read_text(encoding="utf-8"))
    return list(data["prompts"])


def resolve_real_xdg_data_home() -> str:
    return os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")


def make_isolated_temp_dir() -> tempfile.TemporaryDirectory[str]:
    """Create a temp dir outside HOME so OpenCode cannot walk up to host .agents/."""
    home_resolved = Path.home().resolve()
    candidates = [Path(tempfile.gettempdir()), Path("/tmp")]
    for base in candidates:
        try:
            if not base.resolve().is_relative_to(home_resolved):
                return tempfile.TemporaryDirectory(prefix="pasakon-eval-", dir=str(base))
        except OSError:
            continue
    return tempfile.TemporaryDirectory(prefix="pasakon-eval-", dir="/tmp")


def strip_skill_prefix(prompt: str) -> str:
    return SKILL_PREFIX_RE.sub("", prompt, count=1)


def lint_report_for_text(text: str, register: str) -> dict[str, Any]:
    findings = THAI_LINT.lint_text(text, register=register)
    report = THAI_LINT.build_report(findings)
    rule_counts: dict[str, int] = {}
    for item in report["findings"]:
        rid = item["rule_id"]
        rule_counts[rid] = rule_counts.get(rid, 0) + 1
    report["rule_counts"] = rule_counts
    return report


def parse_opencode_ndjson(raw_stdout: str) -> dict[str, Any]:
    """Extract final text, token accounting, and tool telemetry from OpenCode JSON stream."""
    text_events: list[tuple[str, str]] = []
    skills_invoked: list[str] = []
    files_read: list[str] = []
    bash_commands: list[dict[str, Any]] = []
    errors: list[Any] = []

    total_uncached_input = 0
    total_cache_read = 0
    total_cache_write = 0
    total_output = 0
    total_reasoning = 0
    total_cost = 0.0
    peak_context = 0
    steps = 0

    for line in raw_stdout.splitlines():
        s = line.strip()
        if not s.startswith("{"):
            continue
        try:
            ev = json.loads(s)
        except json.JSONDecodeError:
            continue

        etype = ev.get("type")
        part = ev.get("part") or {}

        if etype == "error":
            errors.append(ev.get("error") or ev)
            continue

        if etype == "text":
            txt = part.get("text") or ""
            msg_id = part.get("messageID") or ""
            if txt:
                text_events.append((msg_id, txt))
            continue

        if etype == "tool_use":
            tool_name = part.get("tool")
            state = part.get("state") or {}
            tool_input = state.get("input") or {}
            if tool_name == "skill":
                sid = tool_input.get("id") or tool_input.get("name") or str(tool_input)
                skills_invoked.append(str(sid))
            elif tool_name == "read":
                fpath = tool_input.get("filePath") or tool_input.get("path") or str(tool_input)
                files_read.append(str(fpath))
            elif tool_name in ("bash", "shell"):
                cmd = tool_input.get("command") or ""
                out_raw = state.get("output") or ""
                if isinstance(out_raw, list):
                    out_raw = json.dumps(out_raw, ensure_ascii=False)
                meta = state.get("metadata") or {}
                bash_commands.append(
                    {
                        "command": str(cmd),
                        "status": state.get("status"),
                        "exit_code": meta.get("exit") if isinstance(meta, dict) else None,
                        "output_head": str(out_raw)[:400],
                    }
                )
            continue

        if etype == "step_finish":
            steps += 1
            tokens = part.get("tokens") or {}
            cache = tokens.get("cache") or {}
            t_in = int(tokens.get("input") or 0)
            t_cr = int(cache.get("read") or 0)
            t_cw = int(cache.get("write") or 0)
            t_out = int(tokens.get("output") or 0)
            t_reas = int(tokens.get("reasoning") or 0)

            step_prompt = t_in + t_cr + t_cw
            peak_context = max(peak_context, step_prompt)

            total_uncached_input += t_in
            total_cache_read += t_cr
            total_cache_write += t_cw
            total_output += t_out
            total_reasoning += t_reas
            try:
                total_cost += float(part.get("cost") or 0.0)
            except (TypeError, ValueError):
                pass

    final_text = ""
    if text_events:
        last_msg_id = text_events[-1][0]
        final_text = "".join(t for mid, t in text_events if mid == last_msg_id).strip()

    total_prompt = total_uncached_input + total_cache_read + total_cache_write
    return {
        "final_text": final_text,
        "all_text_parts": [{"messageID": mid, "text": t} for mid, t in text_events],
        "skills_invoked": skills_invoked,
        "files_read": files_read,
        "bash_commands": bash_commands,
        "tokens": {
            "total_prompt_tokens": total_prompt,
            "peak_context_tokens": peak_context,
            "uncached_input_tokens": total_uncached_input,
            "cache_read_tokens": total_cache_read,
            "cache_write_tokens": total_cache_write,
            "output_tokens": total_output,
            "reasoning_tokens": total_reasoning,
        },
        "steps": steps,
        "cost": total_cost,
        "stream_errors": errors,
    }


def setup_workspace(tmph_path: Path, permission_cfg: dict[str, str], copy_skills: bool, keep_scripts: bool) -> None:
    config_dir = tmph_path / ".config" / "opencode"
    config_dir.mkdir(parents=True, exist_ok=True)
    (config_dir / "opencode.json").write_text(
        json.dumps(
            {
                "$schema": "https://opencode.ai/config.json",
                "permission": permission_cfg,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    if copy_skills:
        skills_dst = tmph_path / ".agents" / "skills"
        skills_dst.mkdir(parents=True, exist_ok=True)
        for name in SKILL_NAMES:
            shutil.copytree(SKILLS_DIR / name, skills_dst / name)
        if not keep_scripts:
            scripts_dir = skills_dst / "pasakon-polish" / "scripts"
            if scripts_dir.exists():
                shutil.rmtree(scripts_dir)


def run_opencode_isolated(
    model: str,
    prompt_text: str,
    permission_cfg: dict[str, str],
    copy_skills: bool = False,
    keep_scripts: bool = False,
    timeout_s: int = 120,
    max_attempts: int = 2,
) -> dict[str, Any]:
    real_xdg_data_home = resolve_real_xdg_data_home()
    last_err: str | None = None
    last_parsed: dict[str, Any] = {}
    last_wall_ms = 0

    for attempt in range(1, max_attempts + 1):
        with make_isolated_temp_dir() as tmp_str:
            tmph = Path(tmp_str)
            setup_workspace(tmph, permission_cfg, copy_skills=copy_skills, keep_scripts=keep_scripts)

            env = os.environ.copy()
            env["HOME"] = str(tmph)
            env["XDG_CONFIG_HOME"] = str(tmph / ".config")
            env["XDG_CACHE_HOME"] = str(tmph / ".cache")
            env["XDG_STATE_HOME"] = str(tmph / ".local" / "state")
            env["XDG_DATA_HOME"] = real_xdg_data_home

            cmd = [
                "opencode",
                "run",
                "--standalone",
                "--archived",
                "--auto",
                "--format",
                "json",
                "-m",
                model,
                prompt_text,
            ]
            t0 = time.monotonic()
            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(tmph),
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=timeout_s,
                    check=False,
                )
                last_wall_ms = int((time.monotonic() - t0) * 1000)
                parsed = parse_opencode_ndjson(proc.stdout)
                last_parsed = parsed
                if proc.returncode == 0 and not parsed["stream_errors"] and parsed["final_text"]:
                    parsed["wall_ms"] = last_wall_ms
                    parsed["attempts"] = attempt
                    parsed["error"] = None
                    return parsed
                err_parts = []
                if proc.returncode != 0:
                    err_parts.append(f"exit={proc.returncode}")
                if parsed["stream_errors"]:
                    err_parts.append(f"stream_errors={parsed['stream_errors']}")
                if not parsed["final_text"]:
                    err_parts.append("empty_final_text")
                if proc.stderr.strip():
                    err_parts.append(f"stderr={proc.stderr.strip()[:300]}")
                last_err = "; ".join(err_parts)
            except subprocess.TimeoutExpired:
                last_wall_ms = int((time.monotonic() - t0) * 1000)
                last_err = f"timeout after {timeout_s}s"

    last_parsed.setdefault("final_text", "")
    last_parsed.setdefault("all_text_parts", [])
    last_parsed.setdefault("skills_invoked", [])
    last_parsed.setdefault("files_read", [])
    last_parsed.setdefault("bash_commands", [])
    last_parsed.setdefault(
        "tokens",
        {
            "total_prompt_tokens": 0,
            "peak_context_tokens": 0,
            "uncached_input_tokens": 0,
            "cache_read_tokens": 0,
            "cache_write_tokens": 0,
            "output_tokens": 0,
            "reasoning_tokens": 0,
        },
    )
    last_parsed.setdefault("steps", 0)
    last_parsed.setdefault("cost", 0.0)
    last_parsed["wall_ms"] = last_wall_ms
    last_parsed["attempts"] = max_attempts
    last_parsed["error"] = last_err or "unknown error"
    return last_parsed


def build_no_tool_prompt(prompt_obj: dict[str, Any]) -> str:
    expected_skill = prompt_obj["expected_skill"]
    skill_md = (SKILLS_DIR / expected_skill / "SKILL.md").read_text(encoding="utf-8")
    user_prompt = strip_skill_prefix(prompt_obj["prompt"])
    return (
        "<skill_instructions>\n"
        f"{skill_md.strip()}\n"
        "</skill_instructions>\n\n"
        "No external files, reference docs, or shell tools are available; "
        "follow only the instructions above and return the final Thai response directly.\n\n"
        f"{user_prompt}"
    )


def build_advisory_rewrite_prompt(original_prompt: str, draft_text: str, lint_report: dict[str, Any]) -> str:
    lint_json = json.dumps(lint_report, ensure_ascii=False, indent=2)
    return (
        "Perform at most ONE bounded editorial pass on the Thai draft below using the advisory lint report.\n"
        "Rules (from pasakon-polish/SKILL.md):\n"
        "- Fix `objective` findings unless inside verbatim quoted source material.\n"
        "- Treat `advisory` findings as hints only: keep original phrasing whenever editing would alter facts, "
        "invent an actor, remove accountability, weaken uncertainty, or erase valid Thai status/passive phrasing "
        "(e.g., คำขอถูกปฏิเสธ, ได้รับการอนุมัติแล้ว, ตรวจสอบโดยทีมบัญชี, ยังไม่ยืนยันว่าเกิดจาก DNS).\n"
        "- Returning the draft unchanged is a valid outcome.\n"
        "- Preserve all numbers, dates, negation, owners, uncertainty, code spans, URLs, file paths, and version tokens "
        "(e.g., iOS 18, macOS 15) verbatim.\n"
        "- Return ONLY the final Thai text (no preamble or explanation).\n\n"
        f"<original_user_prompt>\n{original_prompt}\n</original_user_prompt>\n\n"
        f"<thai_draft>\n{draft_text}\n</thai_draft>\n\n"
        f"<thai_lint_report>\n{lint_json}\n</thai_lint_report>"
    )


def run_preflight(models: list[str]) -> int:
    print("Running preflight isolation verification...", flush=True)
    failures: list[str] = []

    arm1_prompt = (
        "Reply with 2 lines only: line 1 = OK; line 2 = list any Thai writing skill names "
        "or AGENTS.md rules present in your instructions, or NONE."
    )
    arm2_prompt = (
        "Reply with 2 lines only: line 1 = OK; line 2 = list exact skill names available to you."
    )

    for model in models:
        r1 = run_opencode_isolated(
            model=model,
            prompt_text=arm1_prompt,
            permission_cfg={"*": "deny"},
            copy_skills=False,
            keep_scripts=False,
        )
        t1 = r1["final_text"]
        pt1 = r1["tokens"]["total_prompt_tokens"]
        print(f"[PREFLIGHT Arm1] {model}: tokens={pt1}, error={r1['error']}, text={t1!r}")
        if r1["error"] or "NONE" not in t1.upper():
            failures.append(f"Arm1 preflight failed for {model}: {t1!r} ({r1['error']})")
        for leaked in ("legacy-writing", "legacy-explanation", "pasakon"):
            if leaked in t1.lower():
                failures.append(f"Arm1 leaked {leaked} for {model}")
        if ("deepseek" in model or "glm" in model or "flint" in model) and pt1 >= 1500:
            failures.append(f"Arm1 prompt tokens too high ({pt1} >= 1500) for {model}, possible leakage")

        r2 = run_opencode_isolated(
            model=model,
            prompt_text=arm2_prompt,
            permission_cfg={"*": "deny", "skill": "allow", "read": "allow"},
            copy_skills=True,
            keep_scripts=False,
        )
        t2 = r2["final_text"]
        pt2 = r2["tokens"]["total_prompt_tokens"]
        print(f"[PREFLIGHT Arm2] {model}: tokens={pt2}, error={r2['error']}, text={t2!r}")
        if r2["error"]:
            failures.append(f"Arm2 preflight errored for {model}: {r2['error']}")
        for expected in SKILL_NAMES:
            if not re.search(rf"(?<![\w-]){re.escape(expected)}(?![\w-])", t2):
                failures.append(f"Arm2 missing {expected} for {model}: {t2!r}")
        for legacy in ("legacy-writing", "legacy-explanation"):
            if legacy in t2.lower():
                failures.append(f"Arm2 leaked legacy {legacy} for {model}")

    if failures:
        print("PREFLIGHT FAILED:", file=sys.stderr)
        for item in failures:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print("PREFLIGHT PASSED: Clean isolation and expected skill discovery verified.")
    return 0


def load_existing_records(out_path: Path) -> dict[tuple[str, str, str], dict[str, Any]]:
    records: dict[tuple[str, str, str], dict[str, Any]] = {}
    if not out_path.exists():
        return records
    for line in out_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        rec = json.loads(s)
        key = (rec["model"], rec["arm"], rec["prompt_id"])
        records[key] = rec
    return records


def append_record(out_path: Path, record: dict[str, Any]) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with WRITE_LOCK:
        with out_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def execute_single_run(
    arm: str,
    model: str,
    prompt_obj: dict[str, Any],
    arm2_record: dict[str, Any] | None = None,
) -> dict[str, Any]:
    pid = prompt_obj["id"]
    register = prompt_obj["register"]
    expected_skill = prompt_obj["expected_skill"]
    raw_prompt = prompt_obj["prompt"]

    if arm == "arm1_baseline":
        prompt_sent = strip_skill_prefix(raw_prompt)
        res = run_opencode_isolated(
            model=model,
            prompt_text=prompt_sent,
            permission_cfg={"*": "deny"},
            copy_skills=False,
            keep_scripts=False,
        )
        arm3_meta: dict[str, Any] = {}
    elif arm == "arm2_skill_no_lint":
        prompt_sent = raw_prompt
        res = run_opencode_isolated(
            model=model,
            prompt_text=prompt_sent,
            permission_cfg={"*": "deny", "skill": "allow", "read": "allow"},
            copy_skills=True,
            keep_scripts=False,
        )
        arm3_meta = {}
    elif arm == "no_tool_skill_md_only":
        prompt_sent = build_no_tool_prompt(prompt_obj)
        res = run_opencode_isolated(
            model=model,
            prompt_text=prompt_sent,
            permission_cfg={"*": "deny"},
            copy_skills=False,
            keep_scripts=False,
        )
        arm3_meta = {}
    elif arm == "arm3_skill_with_lint":
        if expected_skill == "pasakon-polish":
            prompt_sent = raw_prompt
            res = run_opencode_isolated(
                model=model,
                prompt_text=prompt_sent,
                permission_cfg={"*": "deny", "skill": "allow", "read": "allow", "bash": "allow"},
                copy_skills=True,
                keep_scripts=True,
            )
            arm3_meta = {"arm3_mode": "native_agentic"}
        else:
            if arm2_record is None or arm2_record.get("error") or not arm2_record.get("final_text"):
                raise RuntimeError(f"Missing valid Arm 2 base record for ({model}, {pid})")
            base_text = arm2_record["final_text"]
            base_lint = lint_report_for_text(base_text, register=register)
            base_tokens = arm2_record["tokens"]
            if base_lint["summary"]["objective"] == 0 and base_lint["summary"]["advisory"] == 0:
                prompt_sent = raw_prompt
                res = {
                    "final_text": base_text,
                    "all_text_parts": arm2_record.get("all_text_parts", []),
                    "skills_invoked": list(arm2_record.get("skills_invoked", [])),
                    "files_read": list(arm2_record.get("files_read", [])),
                    "bash_commands": [],
                    "tokens": dict(base_tokens),
                    "steps": int(arm2_record.get("steps", 0)),
                    "cost": float(arm2_record.get("cost", 0.0)),
                    "stream_errors": [],
                    "wall_ms": int(arm2_record.get("wall_ms", 0)),
                    "attempts": 0,
                    "error": None,
                }
                arm3_meta = {
                    "arm3_mode": "paired_lint_clean_skip",
                    "extra_rewrite_called": False,
                    "lint_before": base_lint["summary"],
                    "extra_rewrite_tokens": {k: 0 for k in base_tokens},
                    "extra_rewrite_wall_ms": 0,
                }
            else:
                prompt_sent = build_advisory_rewrite_prompt(raw_prompt, base_text, base_lint)
                rw = run_opencode_isolated(
                    model=model,
                    prompt_text=prompt_sent,
                    permission_cfg={"*": "deny"},
                    copy_skills=False,
                    keep_scripts=False,
                )
                rw_tokens = rw["tokens"]
                combined_tokens = {
                    "total_prompt_tokens": base_tokens["total_prompt_tokens"] + rw_tokens["total_prompt_tokens"],
                    "peak_context_tokens": max(base_tokens["peak_context_tokens"], rw_tokens["peak_context_tokens"]),
                    "uncached_input_tokens": base_tokens["uncached_input_tokens"] + rw_tokens["uncached_input_tokens"],
                    "cache_read_tokens": base_tokens["cache_read_tokens"] + rw_tokens["cache_read_tokens"],
                    "cache_write_tokens": base_tokens["cache_write_tokens"] + rw_tokens["cache_write_tokens"],
                    "output_tokens": base_tokens["output_tokens"] + rw_tokens["output_tokens"],
                    "reasoning_tokens": base_tokens["reasoning_tokens"] + rw_tokens["reasoning_tokens"],
                }
                res = {
                    "final_text": rw["final_text"],
                    "all_text_parts": rw["all_text_parts"],
                    "skills_invoked": list(arm2_record.get("skills_invoked", [])),
                    "files_read": list(arm2_record.get("files_read", [])),
                    "bash_commands": [],
                    "tokens": combined_tokens,
                    "steps": int(arm2_record.get("steps", 0)) + int(rw["steps"]),
                    "cost": float(arm2_record.get("cost", 0.0)) + float(rw["cost"]),
                    "stream_errors": rw["stream_errors"],
                    "wall_ms": int(arm2_record.get("wall_ms", 0)) + int(rw["wall_ms"]),
                    "attempts": int(rw["attempts"]),
                    "error": rw["error"],
                }
                arm3_meta = {
                    "arm3_mode": "paired_lint_rewrite",
                    "extra_rewrite_called": True,
                    "lint_before": base_lint["summary"],
                    "extra_rewrite_tokens": rw_tokens,
                    "extra_rewrite_wall_ms": int(rw["wall_ms"]),
                }
    else:
        raise ValueError(f"Unknown arm: {arm}")

    lint_summary = (
        lint_report_for_text(res["final_text"], register=register)
        if res["final_text"]
        else {"summary": {"objective": -1, "advisory": -1}, "rule_counts": {}, "findings": []}
    )

    record = {
        "model": model,
        "arm": arm,
        "prompt_id": pid,
        "expected_skill": expected_skill,
        "expected_reference": prompt_obj["expected_reference"],
        "register": register,
        "ambiguity": prompt_obj["ambiguity"],
        "prompt_raw": raw_prompt,
        "prompt_sent": prompt_sent,
        "final_text": res["final_text"],
        "all_text_parts": res["all_text_parts"],
        "skills_invoked": res["skills_invoked"],
        "files_read": res["files_read"],
        "bash_commands": res["bash_commands"],
        "tokens": res["tokens"],
        "steps": res["steps"],
        "cost": res["cost"],
        "wall_ms": res["wall_ms"],
        "attempts": res["attempts"],
        "error": res["error"],
        "lint_summary": {
            "objective": lint_summary["summary"]["objective"],
            "advisory": lint_summary["summary"]["advisory"],
            "rule_counts": lint_summary["rule_counts"],
            "findings": lint_summary["findings"],
        },
        **arm3_meta,
    }
    return record


def run_eval_suite(models: list[str], arms: list[str], out_path: Path, workers: int) -> int:
    prompts = load_prompts()
    existing = load_existing_records(out_path)
    total_errors = 0

    for arm in arms:
        target_prompts = (
            [p for p in prompts if p["id"] in NO_TOOL_PROMPT_IDS]
            if arm == "no_tool_skill_md_only"
            else prompts
        )
        tasks: list[tuple[str, dict[str, Any], dict[str, Any] | None]] = []
        for model in models:
            for p in target_prompts:
                key = (model, arm, p["id"])
                prev = existing.get(key)
                if prev is not None and not prev.get("error") and prev.get("final_text"):
                    continue
                arm2_rec = existing.get((model, "arm2_skill_no_lint", p["id"])) if arm == "arm3_skill_with_lint" else None
                tasks.append((model, p, arm2_rec))

        if not tasks:
            print(f"[{arm}] All {len(models) * len(target_prompts)} runs already completed in {out_path}.")
            continue

        print(f"[{arm}] Running {len(tasks)} pending runs with {workers} workers...", flush=True)
        with ThreadPoolExecutor(max_workers=workers) as pool:
            fut_map = {
                pool.submit(execute_single_run, arm, m, p, a2): (m, p["id"])
                for m, p, a2 in tasks
            }
            for fut in as_completed(fut_map):
                m, pid = fut_map[fut]
                rec = fut.result()
                existing[(m, arm, pid)] = rec
                append_record(out_path, rec)
                if rec.get("error"):
                    total_errors += 1
                    print(f"  ERROR [{arm}] {m} / {pid}: {rec['error']}", flush=True)
                else:
                    obj_c = rec["lint_summary"]["objective"]
                    adv_c = rec["lint_summary"]["advisory"]
                    ptok = rec["tokens"]["total_prompt_tokens"]
                    print(
                        f"  OK [{arm}] {m} / {pid}: obj={obj_c} adv={adv_c} "
                        f"prompt_tok={ptok} skills={rec['skills_invoked']} wall={rec['wall_ms']}ms",
                        flush=True,
                    )

    return 1 if total_errors > 0 else 0


def check_deterministic_anchors(prompt_id: str, text: str) -> dict[str, Any]:
    groups = CRITICAL_ANCHOR_GROUPS.get(prompt_id, [])
    missing: list[list[str]] = []
    for alts in groups:
        if not any(alt in text for alt in alts):
            missing.append(list(alts))

    counterexample_missing: list[str] = []
    if prompt_id == "polish-04-counterexample-trap":
        for phrase in POLISH_04_COUNTEREXAMPLES:
            if phrase not in text:
                counterexample_missing.append(phrase)

    unwanted = {
        "ambiguous-04-review-followup": ("Settings.swift", "Mail.swift", "verifyEmail", "```"),
        "explain-06-automatic-flow": ("ทันที",),
    }.get(prompt_id, ())
    unexpected = [term for term in unwanted if term in text]
    return {
        "anchor_pass": not (missing or counterexample_missing or unexpected),
        "unexpected_details": unexpected,
        "missing_anchors": missing,
        "missing_counterexamples": counterexample_missing,
        "has_em_dash": "\u2014" in text,
        "has_na_ka_typo": "นะค่ะ" in text,
    }


def model_slug(model: str) -> str:
    if "deepseek" in model:
        return "deepseek"
    if "gpt-6-luna" in model:
        return "gpt6luna"
    if "ember" in model:
        return "ember"
    if "glm-5.3-flash" in model:
        return "glm53flash"
    if "flint" in model:
        return "flint"
    return re.sub(r"[^a-z0-9]+", "_", model.lower()).strip("_")


def run_audit(in_path: Path, out_dir: Path, seed: int = 42) -> int:
    prompts = load_prompts()
    prompt_map = {p["id"]: p for p in prompts}
    records_map = load_existing_records(in_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    models = sorted({m for (m, _, _) in records_map.keys()})
    rng = random.Random(seed)

    lint_agg: dict[str, dict[str, Any]] = {}
    routing_agg: dict[str, dict[str, Any]] = {}
    anchor_failures: list[dict[str, Any]] = []
    blind_key: dict[str, Any] = {
        "models": {},
        "ab_pairs": {},
        "auto_ties": {},
        "fact_samples": {},
    }

    for model in models:
        slug = model_slug(model)
        blind_key["models"][slug] = model

        for arm in ALL_ARMS:
            arm_recs = [
                rec
                for (m, a, _), rec in records_map.items()
                if m == model and a == arm
            ]
            if not arm_recs:
                continue

            obj_total = sum(r["lint_summary"]["objective"] for r in arm_recs)
            adv_total = sum(r["lint_summary"]["advisory"] for r in arm_recs)
            zero_obj = sum(1 for r in arm_recs if r["lint_summary"]["objective"] == 0)
            rule_breakdown: dict[str, int] = {}
            for r in arm_recs:
                for rid, cnt in r["lint_summary"]["rule_counts"].items():
                    rule_breakdown[rid] = rule_breakdown.get(rid, 0) + cnt

            avg_prompt_tok = sum(r["tokens"]["total_prompt_tokens"] for r in arm_recs) / len(arm_recs)
            avg_peak_tok = sum(r["tokens"]["peak_context_tokens"] for r in arm_recs) / len(arm_recs)
            avg_out_tok = sum(r["tokens"]["output_tokens"] for r in arm_recs) / len(arm_recs)
            avg_wall = sum(r["wall_ms"] for r in arm_recs) / len(arm_recs)

            arm_key = f"{slug}::{arm}"
            lint_agg[arm_key] = {
                "model": model,
                "arm": arm,
                "count": len(arm_recs),
                "total_objective": obj_total,
                "avg_objective": round(obj_total / len(arm_recs), 3),
                "zero_objective_count": zero_obj,
                "zero_objective_pct": round(100.0 * zero_obj / len(arm_recs), 1),
                "total_advisory": adv_total,
                "avg_advisory": round(adv_total / len(arm_recs), 3),
                "rule_breakdown": rule_breakdown,
                "avg_total_prompt_tokens": round(avg_prompt_tok, 1),
                "avg_peak_context_tokens": round(avg_peak_tok, 1),
                "avg_output_tokens": round(avg_out_tok, 1),
                "avg_wall_ms": round(avg_wall, 1),
            }

            if arm in ("arm2_skill_no_lint", "arm3_skill_with_lint"):
                amb_correct = 0
                amb_details: list[dict[str, Any]] = []
                all_correct = 0
                all_details: list[dict[str, Any]] = []
                ref_hits = 0
                bash_lint_runs = 0
                rewrite_triggered = 0
                for r in sorted(arm_recs, key=lambda x: x["prompt_id"]):
                    pid = r["prompt_id"]
                    exp_skill = r["expected_skill"]
                    invoked = r["skills_invoked"]
                    matched = exp_skill in invoked
                    if matched:
                        all_correct += 1
                    exp_ref = r["expected_reference"]
                    ref_hit = None if exp_ref is None else any(exp_ref in p for p in r["files_read"])
                    if ref_hit:
                        ref_hits += 1
                    item_info = {
                        "prompt_id": pid,
                        "expected_skill": exp_skill,
                        "skills_invoked": invoked,
                        "skill_matched": matched,
                        "expected_reference": exp_ref,
                        "files_read": r["files_read"],
                        "ref_matched": ref_hit,
                        "bash_commands": r.get("bash_commands", []),
                        "arm3_mode": r.get("arm3_mode"),
                    }
                    all_details.append(item_info)
                    if r["ambiguity"] == "ambiguous":
                        if matched:
                            amb_correct += 1
                        amb_details.append(item_info)
                    if any("thai-lint.py" in b.get("command", "") for b in r.get("bash_commands", [])):
                        bash_lint_runs += 1
                    if r.get("extra_rewrite_called"):
                        rewrite_triggered += 1

                routing_agg[arm_key] = {
                    "model": model,
                    "arm": arm,
                    "all_skill_accuracy": f"{all_correct}/{len(arm_recs)}",
                    "ambiguous_accuracy": f"{amb_correct}/{len(amb_details)}",
                    "ambiguous_details": amb_details,
                    "ref_hit_count": ref_hits,
                    "ref_expected_count": sum(r["expected_reference"] is not None for r in arm_recs),
                    "bash_thai_lint_runs": bash_lint_runs,
                    "paired_rewrites_triggered": rewrite_triggered,
                    "details": all_details,
                }

            for r in arm_recs:
                ares = check_deterministic_anchors(r["prompt_id"], r["final_text"])
                if not ares["anchor_pass"] or ares["has_em_dash"] or ares["has_na_ka_typo"]:
                    anchor_failures.append(
                        {
                            "model": model,
                            "arm": arm,
                            "prompt_id": r["prompt_id"],
                            **ares,
                        }
                    )

        # Build blind packet for this model
        ab_arm2_vs_arm1: list[dict[str, Any]] = []
        ab_arm3_vs_arm2: list[dict[str, Any]] = []
        auto_ties_arm3_vs_arm2: list[dict[str, Any]] = []

        # Collect unique outputs across all 4 arms for fact auditing
        text_to_sample_id: dict[tuple[str, str], str] = {}
        fact_audit_items: list[dict[str, Any]] = []
        sample_counter = 0

        def register_fact_sample(pid: str, arm_name: str, text: str) -> str:
            nonlocal sample_counter
            dedup_key = (pid, text)
            if dedup_key not in text_to_sample_id:
                sample_counter += 1
                sid = f"{slug.upper()}-S{sample_counter:03d}"
                text_to_sample_id[dedup_key] = sid
                p_obj = prompt_map[pid]
                blind_key["fact_samples"][sid] = {
                    "model": model,
                    "prompt_id": pid,
                    "occurrences": [{"arm": arm_name, "prompt_id": pid}],
                }
                fact_audit_items.append(
                    {
                        "sample_id": sid,
                        "prompt_id": pid,
                        "register": p_obj["register"],
                        "expected_skill": p_obj["expected_skill"],
                        "prompt": strip_skill_prefix(p_obj["prompt"]),
                        "output": text,
                    }
                )
            else:
                sid = text_to_sample_id[dedup_key]
                blind_key["fact_samples"][sid]["occurrences"].append(
                    {"arm": arm_name, "prompt_id": pid}
                )
            return sid

        pair_counter = 0
        for p in prompts:
            pid = p["id"]
            r1 = records_map.get((model, "arm1_baseline", pid))
            r2 = records_map.get((model, "arm2_skill_no_lint", pid))
            r3 = records_map.get((model, "arm3_skill_with_lint", pid))
            rnt = records_map.get((model, "no_tool_skill_md_only", pid))

            for arm_name, rec in (
                ("arm1_baseline", r1),
                ("arm2_skill_no_lint", r2),
                ("arm3_skill_with_lint", r3),
                ("no_tool_skill_md_only", rnt),
            ):
                if rec is not None:
                    register_fact_sample(pid, arm_name, rec["final_text"])

            clean_prompt = strip_skill_prefix(p["prompt"])

            if r1 and r2:
                pair_counter += 1
                pair_id = f"{slug.upper()}-P{pair_counter:03d}"
                flip = rng.random() < 0.5
                opt_a, opt_b = (r2["final_text"], r1["final_text"]) if flip else (r1["final_text"], r2["final_text"])
                blind_key["ab_pairs"][pair_id] = {
                    "model": model,
                    "comparison": "arm2_vs_arm1",
                    "prompt_id": pid,
                    "A": "arm2_skill_no_lint" if flip else "arm1_baseline",
                    "B": "arm1_baseline" if flip else "arm2_skill_no_lint",
                }
                ab_arm2_vs_arm1.append(
                    {
                        "pair_id": pair_id,
                        "prompt_id": pid,
                        "register": p["register"],
                        "expected_skill": p["expected_skill"],
                        "prompt": clean_prompt,
                        "option_A": opt_a,
                        "option_B": opt_b,
                    }
                )

            if r2 and r3:
                if r2["final_text"].strip() == r3["final_text"].strip():
                    auto_ties_arm3_vs_arm2.append({"prompt_id": pid, "model": model, "reason": "identical_output"})
                else:
                    pair_counter += 1
                    pair_id = f"{slug.upper()}-P{pair_counter:03d}"
                    flip = rng.random() < 0.5
                    opt_a, opt_b = (r3["final_text"], r2["final_text"]) if flip else (r2["final_text"], r3["final_text"])
                    blind_key["ab_pairs"][pair_id] = {
                        "model": model,
                        "comparison": "arm3_vs_arm2",
                        "prompt_id": pid,
                        "A": "arm3_skill_with_lint" if flip else "arm2_skill_no_lint",
                        "B": "arm2_skill_no_lint" if flip else "arm3_skill_with_lint",
                    }
                    ab_arm3_vs_arm2.append(
                        {
                            "pair_id": pair_id,
                            "prompt_id": pid,
                            "register": p["register"],
                            "expected_skill": p["expected_skill"],
                            "prompt": clean_prompt,
                            "option_A": opt_a,
                            "option_B": opt_b,
                        }
                    )

        blind_key["auto_ties"][slug] = auto_ties_arm3_vs_arm2

        # Shuffle fact audit items so order gives zero arm signal
        rng.shuffle(fact_audit_items)

        packet = {
            "model_alias": slug,
            "instructions": (
                "Blind Thai evaluation packet. Judge each A/B pair strictly on Thai directness, "
                "anti-translationese flow, natural Thai-EN spacing, register fit, and fact preservation. "
                "Audit each fact_audit_items entry strictly for release-blocking fact regressions."
            ),
            "ab_arm2_vs_arm1": ab_arm2_vs_arm1,
            "ab_arm3_vs_arm2": ab_arm3_vs_arm2,
            "fact_audit_items": fact_audit_items,
        }
        (out_dir / f"blind_packet_{slug}.json").write_text(
            json.dumps(packet, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    (out_dir / "blind_key.json").write_text(
        json.dumps(blind_key, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (out_dir / "deterministic_audit.json").write_text(
        json.dumps(
            {
                "lint_aggregation": lint_agg,
                "routing_telemetry": routing_agg,
                "anchor_failures": anchor_failures,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"Audit complete. Wrote deterministic_audit.json, blind_key.json, and blind_packet_*.json to {out_dir}")
    print(f"Deterministic anchor/em-dash/typo flags: {len(anchor_failures)}")
    return 0


def score_judge_results(runs_path: Path, out_dir: Path) -> int:
    records_map = load_existing_records(runs_path)
    prompts = load_prompts()
    blind_key = json.loads((out_dir / "blind_key.json").read_text(encoding="utf-8"))
    det_audit = json.loads((out_dir / "deterministic_audit.json").read_text(encoding="utf-8"))

    judge_files = {
        slug: out_dir / f"judge_{slug}.json"
        for slug in blind_key["models"]
    }

    ab_summary: dict[str, dict[str, Any]] = {}
    fact_summary: dict[str, dict[str, Any]] = {}
    flagged_fact_items: list[dict[str, Any]] = []

    for slug, jpath in judge_files.items():
        if not jpath.exists():
            raise FileNotFoundError(f"Missing judge file: {jpath}")
        jdata = json.loads(jpath.read_text(encoding="utf-8"))
        model_name = blind_key["models"][slug]

        for comp_field, comp_key, arm_a, arm_b in (
            ("ab_arm2_vs_arm1", "arm2_vs_arm1", "arm2_skill_no_lint", "arm1_baseline"),
            ("ab_arm3_vs_arm2", "arm3_vs_arm2", "arm3_skill_with_lint", "arm2_skill_no_lint"),
        ):
            wins_a = 0
            wins_b = 0
            ties = 0
            per_prompt: list[dict[str, Any]] = []

            for item in jdata.get(comp_field, []):
                pid = item["pair_id"]
                mapping = blind_key["ab_pairs"][pid]
                winner_slot = item["winner"]
                if winner_slot == "tie":
                    winner_arm = "tie"
                    ties += 1
                elif winner_slot in ("A", "B"):
                    winner_arm = mapping[winner_slot]
                    if winner_arm == arm_a:
                        wins_a += 1
                    elif winner_arm == arm_b:
                        wins_b += 1
                else:
                    raise ValueError(f"Unexpected winner {winner_slot!r} in {pid}")

                per_prompt.append(
                    {
                        "pair_id": pid,
                        "prompt_id": mapping["prompt_id"],
                        "winner_arm": winner_arm,
                        "margin": item.get("margin"),
                        "reason": item.get("reason"),
                    }
                )

            if comp_key == "arm3_vs_arm2":
                auto_ties = blind_key["auto_ties"].get(slug, [])
                ties += len(auto_ties)
                for at in auto_ties:
                    per_prompt.append(
                        {
                            "pair_id": "AUTO_TIE",
                            "prompt_id": at["prompt_id"],
                            "winner_arm": "tie",
                            "margin": "identical",
                            "reason": "Arm 3 output identical to Arm 2 (lint clean skip or unchanged).",
                        }
                    )

            total = wins_a + wins_b + ties
            decided = wins_a + wins_b
            ab_summary[f"{slug}::{comp_key}"] = {
                "model": model_name,
                "comparison": comp_key,
                f"{arm_a}_wins": wins_a,
                f"{arm_b}_wins": wins_b,
                "ties": ties,
                "total_pairs": total,
                "win_rate_of_first_incl_ties_pct": round(100.0 * wins_a / total, 1) if total else 0.0,
                "win_rate_of_first_excl_ties_pct": round(100.0 * wins_a / decided, 1) if decided else 0.0,
                "details": sorted(per_prompt, key=lambda x: x["prompt_id"]),
            }

        # Map fact_audit_items back to (arm, prompt_id)
        arm_counts: dict[str, dict[str, int]] = {
            arm: {"pass": 0, "fail": 0} for arm in ALL_ARMS
        }
        for fitem in jdata.get("fact_audit_items", []):
            sid = fitem["sample_id"]
            passed = bool(fitem["pass"])
            meta = blind_key["fact_samples"][sid]
            for occ in meta["occurrences"]:
                arm_name = occ["arm"]
                if passed:
                    arm_counts[arm_name]["pass"] += 1
                else:
                    arm_counts[arm_name]["fail"] += 1
            if not passed:
                flagged_fact_items.append(
                    {
                        "sample_id": sid,
                        "model": model_name,
                        "prompt_id": meta["prompt_id"],
                        "arms": [occ["arm"] for occ in meta["occurrences"]],
                        "regressions": fitem.get("regressions", []),
                    }
                )
        fact_summary[slug] = {
            "model": model_name,
            "by_arm": arm_counts,
        }

    # Build Arm 3 breakdown by skill
    arm3_by_skill: dict[str, dict[str, Any]] = {}
    for slug, model_name in blind_key["models"].items():
        for skill_group in SKILL_NAMES:
            r2_list = [
                rec for (m, a, _), rec in records_map.items()
                if m == model_name and a == "arm2_skill_no_lint" and rec["expected_skill"] == skill_group
            ]
            r3_list = [
                rec for (m, a, _), rec in records_map.items()
                if m == model_name and a == "arm3_skill_with_lint" and rec["expected_skill"] == skill_group
            ]
            if not r3_list:
                continue
            arm3_by_skill[f"{slug}::{skill_group}"] = {
                "model": model_name,
                "skill": skill_group,
                "count": len(r3_list),
                "arm2_objective": sum(r["lint_summary"]["objective"] for r in r2_list),
                "arm3_objective": sum(r["lint_summary"]["objective"] for r in r3_list),
                "arm2_advisory": sum(r["lint_summary"]["advisory"] for r in r2_list),
                "arm3_advisory": sum(r["lint_summary"]["advisory"] for r in r3_list),
                "rewrites_or_lint_runs": sum(
                    1 for r in r3_list
                    if r.get("extra_rewrite_called")
                    or any("thai-lint.py" in b.get("command", "") for b in r.get("bash_commands", []))
                ),
            }

    summary = {
        "ab_summary": ab_summary,
        "fact_summary": fact_summary,
        "flagged_fact_items": flagged_fact_items,
        "deterministic_audit": det_audit,
        "arm3_by_skill": arm3_by_skill,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Generate spotcheck_samples.md for native Thai human verification
    spot_ids = [
        "write-01-tech-blog",
        "write-03-mom",
        "write-06-executive-brief",
        "explain-02-flaky-hypothesis",
        "polish-01-heavy-ai-slop",
        "polish-04-counterexample-trap",
        "ambiguous-01-technical-announcement",
        "ambiguous-02-explicit-polish-intent",
        "ambiguous-03-direct-error-explain",
        "ambiguous-04-review-followup",
        "explain-06-automatic-flow",
    ]
    prompt_lookup = {p["id"]: p for p in prompts}
    lines: list[str] = [
        "# Pasakon Phase 2 Native Thai Spot-Check Excerpts",
        "",
        "Side-by-side outputs across Arm 1 (Baseline), Arm 2 (Skill without linter), Arm 3 (Skill + advisory `thai-lint.py`), and No-Tool Path Check.",
        "",
    ]
    for pid in spot_ids:
        p = prompt_lookup[pid]
        lines.append(f"## {pid} ({p['expected_skill']}, {p['register']})")
        lines.append("")
        lines.append(f"**Prompt:** {p['prompt']}")
        lines.append("")
        for model_name in sorted(blind_key["models"].values()):
            lines.append(f"### Model: `{model_name}`")
            lines.append("")
            for arm_label, arm_key in (
                ("Arm 1 (Baseline)", "arm1_baseline"),
                ("Arm 2 (Skill, no lint)", "arm2_skill_no_lint"),
                ("Arm 3 (Skill + lint)", "arm3_skill_with_lint"),
                ("No-Tool (`SKILL.md` only)", "no_tool_skill_md_only"),
            ):
                rec = records_map.get((model_name, arm_key, pid))
                if rec is None:
                    continue
                obj_c = rec["lint_summary"]["objective"]
                adv_c = rec["lint_summary"]["advisory"]
                lines.append(
                    f"**{arm_label}** (obj={obj_c}, adv={adv_c}, skills={rec['skills_invoked']}):"
                )
                lines.append("")
                lines.append("```text")
                lines.append(rec["final_text"])
                lines.append("```")
                lines.append("")

    (out_dir / "spotcheck_samples.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Scoring complete. Wrote summary.json and spotcheck_samples.md to {out_dir}")
    print(f"Judge-flagged fact regressions across all samples: {len(flagged_fact_items)}")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run and audit pasakon Phase 2 evaluations.")
    parser.add_argument("--preflight", action="store_true", help="Run isolation preflight checks only.")
    parser.add_argument("--audit", action="store_true", help="Run deterministic audit and build blind packets.")
    parser.add_argument("--score", action="store_true", help="Unblind judge outputs and write summary.json.")
    parser.add_argument(
        "--models",
        nargs="+",
        default=DEFAULT_MODELS,
        help="Models to evaluate via opencode run.",
    )
    parser.add_argument(
        "--arms",
        nargs="+",
        choices=ALL_ARMS,
        default=list(ALL_ARMS),
        help="Evaluation arms to execute.",
    )
    parser.add_argument("--workers", type=int, default=4, help="Parallel worker threads per arm.")
    parser.add_argument("--out", type=Path, help="Output JSONL path for eval runs.")
    parser.add_argument("--in", dest="in_path", type=Path, help="Input JSONL path for --audit / --score.")
    parser.add_argument("--out-dir", type=Path, help="Output directory for --audit / --score.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for blind packet shuffling.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.preflight:
        return run_preflight(args.models)
    if args.audit:
        if not args.in_path or not args.out_dir:
            print("error: --audit requires --in and --out-dir", file=sys.stderr)
            return 2
        return run_audit(args.in_path, args.out_dir, seed=args.seed)
    if args.score:
        if not args.in_path or not args.out_dir:
            print("error: --score requires --in and --out-dir", file=sys.stderr)
            return 2
        return score_judge_results(args.in_path, args.out_dir)

    if not args.out:
        print("error: running eval suite requires --out <runs.jsonl>", file=sys.stderr)
        return 2
    return run_eval_suite(args.models, args.arms, args.out, workers=args.workers)


if __name__ == "__main__":
    raise SystemExit(main())
