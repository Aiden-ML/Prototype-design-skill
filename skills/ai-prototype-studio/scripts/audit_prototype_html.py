#!/usr/bin/env python3
"""Deterministic static auditor for self-contained high-fidelity HTML prototypes (v1.1.0).

Checks:
1. Valid HTML5 shell (DOCTYPE, viewport meta, non-empty title).
2. Self-contained guarantee: zero external CDN <script>, <link rel="stylesheet">, or @import URLs.
3. Inline CSS design tokens (:root custom properties), real viewport width @media breakpoint, and prefers-reduced-motion.
4. Semantic landmarks (header/main), keyboard Escape handler, ARIA/role annotations, zero duplicate id attributes.
5. Zero placeholder slop (Lorem ipsum, TODO, FIXME, 测试数据1, placeholder.com).
6. Real dead-button & dead-link detection (buttons without submit/form/onclick/data-* or JS id reference fail).
7. Multi-state & AI state coverage cues (HTML comments stripped before scanning).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

SLOP_PATTERNS = [
    (r"\blorem\s+ipsum\b", "Contains Lorem ipsum placeholder text"),
    (r"\bTODO\b|\bFIXME\b", "Contains unfinished TODO/FIXME marker"),
    (r"测试数据\s*[0-9一二三]", "Contains generic placeholder Chinese copy (测试数据1/2/3)"),
    (r"via\.placeholder\.com", "Contains external placeholder.com image dependency"),
]


class PrototypeHTMLInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tags: set[str] = set()
        self.has_viewport = False
        self.has_title = False
        self.in_title = False
        self.in_script = False
        self.title_text = ""
        self.script_chunks: list[str] = []
        self.dead_links = 0
        self.buttons: list[dict[str, str]] = []
        self.aria_count = 0
        self.all_ids: list[str] = []
        self.external_assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        self.tags.add(tag)
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if attr_map.get("id"):
            self.all_ids.append(attr_map["id"])

        for k in attr_map:
            if k.startswith("aria-") or k == "role":
                self.aria_count += 1

        if tag == "meta" and attr_map.get("name", "").lower() == "viewport":
            self.has_viewport = True
        elif tag == "title":
            self.in_title = True
        elif tag == "script":
            self.in_script = True
            src = attr_map.get("src", "")
            if src.startswith(("http://", "https://", "//")):
                self.external_assets.append(src)
        elif tag == "link":
            href = attr_map.get("href", "")
            rel = attr_map.get("rel", "").lower()
            if "stylesheet" in rel and href.startswith(("http://", "https://", "//")):
                self.external_assets.append(href)
        elif tag == "a":
            href = attr_map.get("href", "").strip()
            has_handler = any(k == "onclick" or k.startswith("data-") for k in attr_map) or bool(attr_map.get("id"))
            if href in ("", "#") and not has_handler:
                self.dead_links += 1
        elif tag == "button":
            self.buttons.append(attr_map)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self.in_title = False
        elif tag == "script":
            self.in_script = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text += data.strip()
            if self.title_text:
                self.has_title = True
        elif self.in_script:
            self.script_chunks.append(data)


def audit_html(path: Path) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    if not path.exists():
        return {"passed": False, "errors": [f"File not found: {path}"], "warnings": [], "metrics": {}}

    raw = path.read_text(encoding="utf-8")
    inspector = PrototypeHTMLInspector()
    inspector.feed(raw)
    script_body = "\n".join(inspector.script_chunks)

    # Strip HTML comments before semantic content checks
    uncommented = re.sub(r"<!--.*?-->", "", raw, flags=re.DOTALL)

    # 1. HTML5 basics
    if "<!doctype html>" not in raw[:200].lower():
        errors.append("Missing <!DOCTYPE html> declaration")
    if not inspector.has_viewport:
        errors.append('Missing responsive <meta name="viewport" ...> tag')
    if not inspector.has_title:
        errors.append("Missing non-empty <title> element")

    # 2. Self-contained & design tokens
    import_urls = re.findall(r'@import\s+(?:url\()?["\']?(https?://[^"\')\s]+)', uncommented, re.IGNORECASE)
    external_assets = inspector.external_assets + import_urls
    if external_assets:
        errors.append(f"Prototype must be self-contained without external CDN CSS/JS: {external_assets}")
    if ":root" not in uncommented or "--" not in uncommented:
        errors.append("Missing CSS custom properties (:root tokens) mapped from DESIGN.md")
    if "prefers-reduced-motion" not in uncommented:
        warnings.append("Missing @media (prefers-reduced-motion: reduce) accessibility rule")
    if not re.search(r"@media[^{]*(?:max-width|min-width)\s*:", uncommented, re.IGNORECASE):
        errors.append("Missing responsive viewport width @media breakpoint (e.g., max-width: 768px)")

    # 3. Semantic landmarks, duplicate IDs & keyboard accessibility
    missing_landmarks = [t for t in ("header", "main") if t not in inspector.tags]
    if missing_landmarks:
        errors.append(f"Missing core semantic HTML landmarks: {', '.join(missing_landmarks)}")

    dup_ids = [k for k, v in Counter(inspector.all_ids).items() if v > 1]
    if dup_ids:
        errors.append(f"Duplicate HTML id attribute(s) detected: {', '.join(dup_ids)}")

    if inspector.aria_count < 3:
        warnings.append(f"Low accessibility annotation count (aria-*/role found: {inspector.aria_count})")
    if "Escape" not in script_body:
        warnings.append("No Escape key handler detected in inline <script> for closing drawers/dialogs")

    # 4. Anti-slop text scan
    for pattern, msg in SLOP_PATTERNS:
        if re.search(pattern, uncommented, re.IGNORECASE):
            errors.append(f"Slop check failed: {msg}")

    # 5. Dead links & real dead-button hygiene
    if inspector.dead_links > 0:
        errors.append(f"Detected {inspector.dead_links} dead <a> link(s) with empty or '#' href and no handler")

    buttons_total = len(inspector.buttons)
    dead_buttons = 0
    for btn in inspector.buttons:
        btn_type = btn.get("type", "").lower()
        btn_id = btn.get("id", "")
        has_data_attr = any(k.startswith("data-") for k in btn)
        id_referenced_in_js = bool(btn_id and re.search(rf"['\"#]{re.escape(btn_id)}['\"]", script_body))
        is_wired = (
            "onclick" in btn
            or btn_type == "submit"
            or "form" in btn
            or has_data_attr
            or id_referenced_in_js
        )
        if not is_wired:
            dead_buttons += 1

    buttons_wired = buttons_total - dead_buttons
    if buttons_total == 0:
        errors.append("Prototype contains zero <button> interactive controls")
    elif dead_buttons > 0:
        errors.append(
            f"Detected {dead_buttons} unwired/dead <button> control(s) (no onclick, submit/form, data-* hook, or JS id binding)"
        )

    # 6. Multi-state & AI state coverage cues (comment-stripped)
    state_cues = {
        "empty_state": bool(re.search(r"空态|暂无|empty", uncommented, re.IGNORECASE)),
        "loading_or_streaming": bool(re.search(r"流式|加载中|生成中|streaming|loading", uncommented, re.IGNORECASE)),
        "error_state": bool(re.search(r"异常|报错|限流|重试|error", uncommented, re.IGNORECASE)),
        "ai_review_or_citation": bool(re.search(r"置信度|复核|溯源|依据|人工确认|证据", uncommented)),
    }
    missing_states = [k for k, ok in state_cues.items() if not ok]
    if missing_states:
        warnings.append(f"Some prototype state cues were not detected: {', '.join(missing_states)}")

    metrics = {
        "title": inspector.title_text,
        "buttons_total": buttons_total,
        "buttons_wired": buttons_wired,
        "dead_buttons": dead_buttons,
        "dead_links": inspector.dead_links,
        "duplicate_ids": dup_ids,
        "aria_attributes": inspector.aria_count,
        "state_cues": state_cues,
        "file_size_kb": round(path.stat().st_size / 1024, 1),
    }

    return {
        "passed": len(errors) == 0,
        "file": str(path),
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a self-contained HTML prototype artifact.")
    parser.add_argument("path", type=Path, help="Path to prototype.html")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args()

    result = audit_html(args.path)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[{status}] HTML Prototype audit: {args.path}")
        print(
            f"  Buttons: {result['metrics'].get('buttons_wired', 0)}/{result['metrics'].get('buttons_total', 0)} wired | "
            f"ARIA/Role: {result['metrics'].get('aria_attributes', 0)} | "
            f"Size: {result['metrics'].get('file_size_kb', 0)} KB"
        )
        for w in result["warnings"]:
            print(f"  [WARN] {w}")
        for e in result["errors"]:
            print(f"  [ERROR] {e}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
