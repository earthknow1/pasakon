import json
import os
from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
EXPECTED_SKILLS = {
    "pasakon": True,
    "pasakon-write": False,
    "pasakon-explain": False,
    "pasakon-polish": False,
}
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
THAI_CHAR_RE = re.compile(r"[\u0E01-\u0E4E]")
PRIVATE_DATA_PATTERNS = (
    re.compile(r"/(?:Users|home)/[^/\s]+/|[A-Za-z]:\\Users\\", re.IGNORECASE),
    re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", re.IGNORECASE),
    re.compile(r"https?://(?:localhost|127\.0\.0\.1|[^/\s]+\.(?:internal|local))\b", re.IGNORECASE),
)
HOST_PATTERNS = (
    re.compile(r"https?://", re.IGNORECASE),
    re.compile(r"T3\s+Code", re.IGNORECASE),
    re.compile(r"Antigravity", re.IGNORECASE),
    re.compile(r"\bagy\b", re.IGNORECASE),
    re.compile(r"\$visualize", re.IGNORECASE),
)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError("SKILL.md must start with YAML frontmatter '---'")
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise AssertionError("SKILL.md frontmatter missing closing '---'")

    meta: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if not line.strip():
            continue
        if ":" not in line:
            raise AssertionError(f"Malformed frontmatter line: {line!r}")
        key, val = line.split(":", 1)
        val = val.strip()
        if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
            val = val[1:-1]
        meta[key.strip()] = val
    body = "\n".join(lines[end_idx + 1 :])
    return meta, body


class SkillsSpecTests(unittest.TestCase):
    def test_expected_skills_and_frontmatter(self) -> None:
        actual = sorted(p.name for p in SKILLS_DIR.iterdir() if p.is_dir())
        self.assertEqual(actual, sorted(EXPECTED_SKILLS.keys()))

        for skill_name, expected_implicit in EXPECTED_SKILLS.items():
            skill_dir = SKILLS_DIR / skill_name
            skill_md = skill_dir / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"Missing {skill_md}")

            content = skill_md.read_text(encoding="utf-8")
            meta, body = parse_frontmatter(content)

            fields = {"name", "description"}
            if not expected_implicit:
                fields.add("disable-model-invocation")
                self.assertEqual(meta.get("disable-model-invocation"), "true")
            self.assertEqual(set(meta), fields)
            self.assertEqual(meta["name"], skill_name)
            self.assertRegex(meta["name"], r"^[a-z0-9-]+$")
            self.assertLessEqual(len(meta["name"]), 64)
            self.assertTrue(meta["description"])
            self.assertLessEqual(len(meta["description"]), 1024)

            word_count = len(content.split())
            self.assertLessEqual(
                word_count,
                600,
                f"{skill_name}/SKILL.md exceeded 600-word budget ({word_count} words)",
            )

            self.assertRegex(body, THAI_CHAR_RE, f"{skill_name}/SKILL.md missing embedded Thai text")
            self.assertIn("Bad:", body, f"{skill_name}/SKILL.md missing Bad contrast example")
            self.assertTrue(
                "Good:" in body or "Keep:" in body,
                f"{skill_name}/SKILL.md missing Good/Keep contrast example",
            )

            openai_yaml = skill_dir / "agents" / "openai.yaml"
            self.assertTrue(openai_yaml.is_file(), f"Missing {openai_yaml}")
            yaml_text = openai_yaml.read_text(encoding="utf-8")
            expected_str = "true" if expected_implicit else "false"
            self.assertIn(f"allow_implicit_invocation: {expected_str}", yaml_text)
            self.assertIn(f"${skill_name}", yaml_text)

    def test_no_symlinks_and_self_contained_relative_links(self) -> None:
        for path in SKILLS_DIR.rglob("*"):
            if "__pycache__" in path.parts:
                continue
            self.assertFalse(path.is_symlink(), f"Symlink forbidden inside skills/: {path}")

        for skill_name in EXPECTED_SKILLS:
            skill_dir = (SKILLS_DIR / skill_name).resolve()
            for md_file in skill_dir.rglob("*.md"):
                content = md_file.read_text(encoding="utf-8")
                for target in MD_LINK_RE.findall(content):
                    if target.startswith(("http://", "https://", "#")):
                        continue
                    rel_part = target.split("#", 1)[0]
                    resolved = (md_file.parent / rel_part).resolve()
                    self.assertTrue(
                        resolved.is_relative_to(skill_dir),
                        f"Link {target!r} in {md_file} escapes {skill_dir}",
                    )
                    self.assertTrue(
                        resolved.exists(),
                        f"Broken relative link {target!r} in {md_file}",
                    )

    def test_public_files_do_not_leak_private_data(self) -> None:
        private_terms = os.environ.get("PASAKON_PRIVATE_TERMS", "").splitlines()
        portable_files = [
            *SKILLS_DIR.rglob("*"),
            *(REPO_ROOT / "examples").rglob("*.md"),
            *(REPO_ROOT / "web-bundle").rglob("*.md"),
        ]
        # Public docs and evaluation reports intentionally cite tools and URLs.
        docs = [
            *REPO_ROOT.glob("README*.md"),
            REPO_ROOT / "AGENTS.md",
            *(REPO_ROOT / "docs").rglob("*.svg"),
            *(REPO_ROOT / "evals").rglob("*"),
        ]
        for file_path in portable_files + docs:
            if "__pycache__" in file_path.parts or file_path.suffix == ".pyc":
                continue
            if not file_path.is_file():
                continue
            text = file_path.read_text(encoding="utf-8")
            if any(term.strip().casefold() in text.casefold() for term in private_terms if term.strip()):
                self.fail(f"Private term found in {file_path}")
            patterns = PRIVATE_DATA_PATTERNS
            if file_path in portable_files:
                patterns += HOST_PATTERNS
            for pattern in patterns:
                if pattern.search(text):
                    self.fail(f"Check for private data or host-specific instructions in {file_path}")

    def test_no_em_dash_in_thai_prose_markdown_files(self) -> None:
        md_dirs = [
            SKILLS_DIR,
            REPO_ROOT / "web-bundle",
            REPO_ROOT / "examples",
            REPO_ROOT / "evals",
        ]
        md_files = list(REPO_ROOT.glob("README*.md"))
        for directory in md_dirs:
            md_files.extend(directory.rglob("*.md"))

        for md_file in md_files:
            text = md_file.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"Literal em-dash (U+2014) found in {md_file}")

    def test_readme_links_and_translations(self) -> None:
        for name, sibling in [("README.md", "README.en.md"), ("README.en.md", "README.md")]:
            content = (REPO_ROOT / name).read_text(encoding="utf-8")
            links = MD_LINK_RE.findall(content)
            self.assertIn(sibling, links)
            for link in links:
                if not link.startswith(("https://", "#")):
                    self.assertTrue((REPO_ROOT / link.split("#")[0]).exists(), link)

    def test_single_install_has_every_referenced_guide(self) -> None:
        main = SKILLS_DIR / "pasakon"
        links = MD_LINK_RE.findall((main / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("references/voice-setup.md", links)
        self.assertEqual(set(links), {str(f.relative_to(main)) for f in main.glob("references/*.md")})
        for guide in main.rglob("*.md"):
            self.assertNotRegex(guide.read_text(encoding="utf-8"), r"\$pasakon-(write|explain|polish)")

    def test_evals_prompts_json_coverage(self) -> None:
        prompts_path = REPO_ROOT / "evals" / "prompts.json"
        data = json.loads(prompts_path.read_text(encoding="utf-8"))
        prompts = data["prompts"]
        self.assertGreaterEqual(len(prompts), 18)
        self.assertLessEqual(len(prompts), 24)

        skills_covered = {item["expected_skill"] for item in prompts}
        self.assertEqual(skills_covered, set(EXPECTED_SKILLS.keys()))

        ambiguous = [item for item in prompts if item.get("ambiguity") == "ambiguous"]
        self.assertEqual({item["expected_skill"] for item in ambiguous}, {"pasakon"})
        for item in prompts:
            if not EXPECTED_SKILLS[item["expected_skill"]]:
                self.assertIn("$" + item["expected_skill"], item["prompt"])


if __name__ == "__main__":
    unittest.main()
