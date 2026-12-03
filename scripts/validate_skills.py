#!/usr/bin/env python3
"""L1 Static Skill Validator for the repository.

Validates every skill under skills/<skill-name>/SKILL.md:
- YAML frontmatter presence with valid `name` (matching folder name) and non-empty `description`.
- Progressive Disclosure guard: warns if SKILL.md exceeds 300 lines.
- Verifies all relative markdown links (references/, scripts/) resolve to real files.
- Compiles all Python scripts under scripts/ using py_compile.
"""

from __future__ import annotations

import py_compile
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")


def parse_simple_frontmatter(raw_yaml: str) -> dict[str, str]:
    data: dict[str, str] = {}
    lines = raw_yaml.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val in (">-", ">", "|", "|-"):
                buf = []
                i += 1
                while i < len(lines) and (lines[i].startswith("  ") or lines[i].strip() == ""):
                    buf.append(lines[i].strip())
                    i += 1
                data[key] = " ".join(x for x in buf if x)
                continue
            data[key] = val.strip('"').strip("'")
        i += 1
    return data


def validate_skill_dir(skill_dir: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"{skill_dir.name}: Missing SKILL.md"], warnings

    text = skill_md.read_text(encoding="utf-8")
    fm_match = FRONTMATTER_RE.match(text)
    if not fm_match:
        errors.append(f"{skill_dir.name}: Missing YAML frontmatter delimited by ---")
        return errors, warnings

    fm = parse_simple_frontmatter(fm_match.group(1))
    name = fm.get("name", "")
    desc = fm.get("description", "")

    if not name:
        errors.append(f"{skill_dir.name}: Missing frontmatter `name`")
    elif name != skill_dir.name:
        errors.append(f"{skill_dir.name}: Frontmatter `name` ({name}) does not match folder name ({skill_dir.name})")

    if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", name):
        errors.append(f"{skill_dir.name}: Invalid kebab-case skill name: {name}")

    if len(desc) < 40:
        errors.append(f"{skill_dir.name}: Frontmatter `description` is too short ({len(desc)} chars); include purpose + triggers")
    elif len(desc) > 1024:
        warnings.append(f"{skill_dir.name}: Frontmatter `description` is long ({len(desc)} chars); keep concise for context budget")

    line_count = len(text.splitlines())
    if line_count > 300:
        warnings.append(f"{skill_dir.name}: SKILL.md has {line_count} lines (>300); move details into references/")

    # Validate relative markdown links
    for match in MD_LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = (skill_dir / target).resolve()
        if not resolved.exists():
            errors.append(f"{skill_dir.name}: Broken relative link `{target}` in SKILL.md")

    # Syntax-check all python scripts in skill/scripts/
    scripts_dir = skill_dir / "scripts"
    if scripts_dir.exists():
        for py_file in sorted(scripts_dir.glob("*.py")):
            try:
                py_compile.compile(str(py_file), doraise=True)
            except py_compile.PyCompileError as exc:
                errors.append(f"{skill_dir.name}: Python syntax error in {py_file.name}: {exc}")

    return errors, warnings


def main() -> int:
    if not SKILLS_DIR.exists():
        print("[FAIL] skills/ directory not found")
        return 1

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        print("[FAIL] No skill folders found under skills/")
        return 1

    all_errors: list[str] = []
    all_warnings: list[str] = []

    for sd in skill_dirs:
        errs, warns = validate_skill_dir(sd)
        all_errors.extend(errs)
        all_warnings.extend(warns)
        status = "PASS" if not errs else "FAIL"
        print(f"[{status}] Skill `{sd.name}`")

    # Also syntax-check repo-level scripts & eval scripts
    for extra_py in [ROOT / "scripts" / "validate_skills.py", ROOT / "evals" / "run_eval.py"]:
        if extra_py.exists():
            try:
                py_compile.compile(str(extra_py), doraise=True)
            except py_compile.PyCompileError as exc:
                all_errors.append(f"Syntax error in {extra_py.relative_to(ROOT)}: {exc}")

    for w in all_warnings:
        print(f"  [WARN] {w}")
    for e in all_errors:
        print(f"  [ERROR] {e}")

    if all_errors:
        print(f"\nL1 Validation FAILED ({len(all_errors)} error(s))")
        return 1

    print(f"\nL1 Validation PASSED ({len(skill_dirs)} skill(s), {len(all_warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
