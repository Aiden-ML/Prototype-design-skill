#!/usr/bin/env python3
"""Deterministic validator for Chinese-enhanced Google Stitch DESIGN.md files (v1.1.0).

Checks:
1. Required 6 structural sections.
2. Valid hex tokens for core semantic color roles (supports Markdown tables, bold labels, and bullet lists).
3. WCAG 2.1 contrast ratio:
   - Text Primary / Text Secondary vs Background >= 4.5:1 (error)
   - Text Primary vs Surface >= 4.5:1 (error)
   - Accent Primary vs White (#FFFFFF) >= 4.5:1 (warning if <4.5:1, error if <3.0:1)
4. Section-scoped CJK typography rules (CJK font family, body line-height >= 1.55, tabular-nums, no negative Chinese letter-spacing).
5. Anti-Slop section has at least 3 substantive prohibitions (>= 8 chars each).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = [
    ("visual north star", r"^##\s+\d*\.?\s*.*Visual North Star"),
    ("color palette", r"^##\s+\d*\.?\s*.*Color Palette"),
    ("typography & cjk rules", r"^##\s+\d*\.?\s*.*Typography"),
    ("layout, spacing & elevation", r"^##\s+\d*\.?\s*.*Layout"),
    ("component & ai interaction patterns", r"^##\s+\d*\.?\s*.*Component"),
    ("anti-slop rules", r"^##\s+\d*\.?\s*.*Anti-Slop"),
]

HEX_RE = re.compile(r"#([0-9A-Fa-f]{6})\b")


def _relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]

    def _linear(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(hex1: str, hex2: str) -> float:
    l1 = _relative_luminance(hex1)
    l2 = _relative_luminance(hex2)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def extract_section(content: str, heading_pattern: str) -> str:
    m = re.search(heading_pattern + r".*$", content, re.IGNORECASE | re.MULTILINE)
    if not m:
        return ""
    tail = content[m.end() :]
    next_h2 = re.search(r"^##\s+", tail, re.MULTILINE)
    return tail[: next_h2.start()] if next_h2 else tail


def extract_role_hex(section: str, role_name: str) -> str | None:
    """Match role in Markdown table cells (plain or bold) or bullet key-value lines."""
    escaped = re.escape(role_name)
    table_pat = re.compile(rf"\|\s*(?:\*\*|`)?{escaped}(?:\*\*|`)?\s*\|", re.IGNORECASE)
    bullet_pat = re.compile(rf"^\s*[-*]\s*(?:\*\*|`)?{escaped}(?:\*\*|`)?\s*[:：]", re.IGNORECASE)

    for line in section.splitlines():
        if table_pat.search(line) or bullet_pat.search(line):
            m = HEX_RE.search(line)
            if m:
                return f"#{m.group(1).upper()}"
    return None


def validate_design_md(path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    checks: dict[str, object] = {}

    if not path.exists():
        return {"passed": False, "errors": [f"File not found: {path}"], "warnings": [], "checks": {}}

    content = path.read_text(encoding="utf-8")

    # 1. Section completeness
    missing_sections = []
    for label, pattern in REQUIRED_SECTIONS:
        if not re.search(pattern, content, re.IGNORECASE | re.MULTILINE):
            missing_sections.append(label)
    if missing_sections:
        errors.append(f"Missing required sections: {', '.join(missing_sections)}")
    checks["sections_present"] = len(REQUIRED_SECTIONS) - len(missing_sections)

    # 2. Core semantic hex colors (scoped to Color Palette section when present)
    palette_section = extract_section(content, r"^##\s+\d*\.?\s*.*Color Palette") or content
    roles = {
        "background": extract_role_hex(palette_section, "Background"),
        "surface": extract_role_hex(palette_section, "Surface"),
        "text_primary": extract_role_hex(palette_section, "Text Primary"),
        "text_secondary": extract_role_hex(palette_section, "Text Secondary"),
        "accent_primary": extract_role_hex(palette_section, "Accent Primary"),
    }
    checks["palette"] = roles
    for role_name, hex_val in roles.items():
        if not hex_val:
            errors.append(f"Missing valid #RRGGBB hex value for semantic role: {role_name}")

    # 3. WCAG 2.1 contrast checks
    contrasts: dict[str, float] = {}
    bg = roles["background"]
    if bg and roles["text_primary"]:
        ratio = round(contrast_ratio(bg, roles["text_primary"]), 2)
        contrasts["text_primary_vs_background"] = ratio
        if ratio < 4.5:
            errors.append(f"Text Primary ({roles['text_primary']}) vs Background ({bg}) contrast {ratio}:1 < 4.5:1 (WCAG AA)")
    if bg and roles["text_secondary"]:
        ratio = round(contrast_ratio(bg, roles["text_secondary"]), 2)
        contrasts["text_secondary_vs_background"] = ratio
        if ratio < 4.5:
            errors.append(f"Text Secondary ({roles['text_secondary']}) vs Background ({bg}) contrast {ratio}:1 < 4.5:1 (WCAG AA)")
    if roles["surface"] and roles["text_primary"]:
        ratio = round(contrast_ratio(roles["surface"], roles["text_primary"]), 2)
        contrasts["text_primary_vs_surface"] = ratio
        if ratio < 4.5:
            errors.append(f"Text Primary ({roles['text_primary']}) vs Surface ({roles['surface']}) contrast {ratio}:1 < 4.5:1 (WCAG AA)")
    if roles["accent_primary"]:
        ratio = round(contrast_ratio(roles["accent_primary"], "#FFFFFF"), 2)
        contrasts["accent_primary_vs_white"] = ratio
        if ratio < 3.0:
            errors.append(f"Accent Primary ({roles['accent_primary']}) vs #FFFFFF contrast {ratio}:1 < 3.0:1 (unreadable white button text)")
        elif ratio < 4.5:
            warnings.append(f"Accent Primary ({roles['accent_primary']}) vs #FFFFFF contrast {ratio}:1 < 4.5:1 (prefer darker accent for normal-size white button labels)")
    checks["wcag_contrast"] = contrasts

    # 4. Section-scoped CJK typography checks
    typo_section = extract_section(content, r"^##\s+\d*\.?\s*.*Typography") or content
    cjk_fonts = ("PingFang SC", "Noto Sans SC", "Microsoft YaHei", "Hiragino Sans GB", "Source Han Sans")
    if not any(font in typo_section for font in cjk_fonts):
        errors.append("Typography section must declare at least one CJK font (e.g., PingFang SC, Noto Sans SC, Microsoft YaHei)")
    if "tabular-nums" not in typo_section:
        warnings.append("Recommended: specify `tabular-nums` in Typography section for numeric KPI alignment")

    # Parse Body line-height if specified
    body_line = next((ln for ln in typo_section.splitlines() if re.search(r"\bBody\b|正文", ln, re.IGNORECASE)), "")
    lh_match = re.search(r"line-height\s*[:：]?\s*`?([0-9]+(?:\.[0-9]+)?)`?", body_line, re.IGNORECASE)
    if lh_match:
        body_lh = float(lh_match.group(1))
        checks["body_line_height"] = body_lh
        if body_lh < 1.55:
            errors.append(f"Chinese Body line-height ({body_lh}) is too tight; must be >= 1.55 (recommended 1.6-1.7)")

    # Flag negative letter-spacing prescribed in type scale
    for ln in typo_section.splitlines():
        if re.search(r"letter-spacing\s*[:：]?\s*`?-[0-9.]+", ln, re.IGNORECASE) and not re.search(r"禁|不要|avoid|no\s+negative", ln, re.IGNORECASE):
            errors.append(f"Negative letter-spacing detected in Typography spec (hurts CJK readability): {ln.strip()}")

    # 5. Anti-Slop substantive bullets check
    anti_slop_body = extract_section(content, r"^##\s+\d*\.?\s*.*Anti-Slop")
    if anti_slop_body:
        bullets = [
            re.sub(r"^\s*[-*]\s+", "", ln).strip()
            for ln in anti_slop_body.splitlines()
            if re.match(r"^\s*[-*]\s+", ln)
        ]
        substantive = [b for b in bullets if len(b) >= 8]
        checks["anti_slop_rules_count"] = len(substantive)
        if len(substantive) < 3:
            errors.append(f"Anti-Slop section must have at least 3 substantive rules (>= 8 chars each; found {len(substantive)})")

    return {
        "passed": len(errors) == 0,
        "file": str(path),
        "errors": errors,
        "warnings": warnings,
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Chinese-enhanced DESIGN.md file.")
    parser.add_argument("path", type=Path, help="Path to 03-DESIGN.md or DESIGN.md")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args()

    result = validate_design_md(args.path)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] DESIGN.md validation: {args.path}")
        if result["checks"].get("wcag_contrast"):
            print("  WCAG Contrast:", result["checks"]["wcag_contrast"])
        for w in result["warnings"]:
            print(f"  [WARN] {w}")
        for e in result["errors"]:
            print(f"  [ERROR] {e}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
