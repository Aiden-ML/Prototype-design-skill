#!/usr/bin/env python3
"""Automated unit test suite for ai-prototype-studio validators and repo checks.

Run with:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VAL_DESIGN = ROOT / "skills" / "ai-prototype-studio" / "scripts" / "validate_design_md.py"
AUD_HTML = ROOT / "skills" / "ai-prototype-studio" / "scripts" / "audit_prototype_html.py"
VAL_SKILLS = ROOT / "scripts" / "validate_skills.py"
RUN_EVAL = ROOT / "evals" / "run_eval.py"


def run_py(script: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(ROOT),
    )


VALID_DESIGN_MD = """# DESIGN.md — Test Product

## 1. Visual North Star
- **Direction Name**: Editorial Precision
- **North Star**: Clean, calm Chinese AI workbench.

## 2. Color Palette
| Semantic Role | Hex | Usage |
| :--- | :--- | :--- |
| **Background** | `#FAF9F6` | Page background |
| **Surface** | `#FFFFFF` | Panel surface |
| **Text Primary** | `#18181B` | Primary ink |
| **Text Secondary** | `#52525B` | Secondary slate |
| **Accent Primary** | `#0F766E` | Primary CTA |

## 3. Typography & CJK Rules
- Sans Font Stack: "PingFang SC", "Noto Sans SC", sans-serif
- Tabular Numerals: `font-variant-numeric: tabular-nums`
- Body: `14px` / line-height `1.65` / letter-spacing `0`

## 4. Layout, Spacing & Elevation
- Base Grid: 4px

## 5. Component & AI Interaction Patterns
- AI Streaming & HITL confirmation

## 6. Anti-Slop Rules
- 禁止使用蓝紫霓虹渐变背景或发光卡片边框。
- 禁止在工作台首屏堆砌空洞营销标语大 Banner。
- 禁止仅靠红绿圆点表达状态，必须搭配中文文字标签。
"""

VALID_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Test Prototype</title>
  <style>
    :root { --bg: #FAF9F6; --text: #18181B; }
    @media (max-width: 768px) { body { font-size: 16px; } }
    @media (prefers-reduced-motion: reduce) { * { transition: none; } }
  </style>
</head>
<body>
  <header aria-label="顶栏">
    <button type="button" id="btnAction" aria-pressed="false">执行</button>
    <button type="button" data-state="empty">空态</button>
  </header>
  <main role="main">
    <p>状态覆盖：暂无数据空态 / 流式生成中 / 限流异常重试 / AI 置信度人工复核</p>
  </main>
  <script>
    document.getElementById("btnAction").addEventListener("click", () => {});
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") {} });
  </script>
</body>
</html>
"""


class TestDesignMdValidator(unittest.TestCase):
    def test_valid_bold_roles_and_wcag_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "03-DESIGN.md"
            p.write_text(VALID_DESIGN_MD, encoding="utf-8")
            proc = run_py(VAL_DESIGN, str(p), "--json")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            res = json.loads(proc.stdout)
            self.assertTrue(res["passed"])
            self.assertGreaterEqual(res["checks"]["wcag_contrast"]["accent_primary_vs_white"], 4.5)
            self.assertEqual(res["checks"]["body_line_height"], 1.65)

    def test_low_text_contrast_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "03-DESIGN.md"
            p.write_text(VALID_DESIGN_MD.replace("#52525B", "#CCCCCC"), encoding="utf-8")
            proc = run_py(VAL_DESIGN, str(p), "--json")
            self.assertEqual(proc.returncode, 1)
            res = json.loads(proc.stdout)
            self.assertTrue(any("Text Secondary" in e for e in res["errors"]))

    def test_unreadable_accent_vs_white_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "03-DESIGN.md"
            p.write_text(VALID_DESIGN_MD.replace("#0F766E", "#FDE047"), encoding="utf-8")
            proc = run_py(VAL_DESIGN, str(p), "--json")
            self.assertEqual(proc.returncode, 1)
            res = json.loads(proc.stdout)
            self.assertTrue(any("Accent Primary" in e for e in res["errors"]))

    def test_tight_cjk_line_height_and_negative_tracking_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "03-DESIGN.md"
            bad = VALID_DESIGN_MD.replace("line-height `1.65` / letter-spacing `0`", "line-height `1.2` / letter-spacing `-0.03em`")
            p.write_text(bad, encoding="utf-8")
            proc = run_py(VAL_DESIGN, str(p), "--json")
            self.assertEqual(proc.returncode, 1)
            res = json.loads(proc.stdout)
            self.assertTrue(any("line-height" in e for e in res["errors"]))
            self.assertTrue(any("Negative letter-spacing" in e for e in res["errors"]))

    def test_short_lazy_anti_slop_rules_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "03-DESIGN.md"
            bad = VALID_DESIGN_MD.split("## 6. Anti-Slop Rules")[0] + "## 6. Anti-Slop Rules\n- R1\n- R2\n- R3\n"
            p.write_text(bad, encoding="utf-8")
            proc = run_py(VAL_DESIGN, str(p), "--json")
            self.assertEqual(proc.returncode, 1)


class TestHtmlPrototypeAuditor(unittest.TestCase):
    def test_valid_html_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "prototype.html"
            p.write_text(VALID_HTML, encoding="utf-8")
            proc = run_py(AUD_HTML, str(p), "--json")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            res = json.loads(proc.stdout)
            self.assertTrue(res["passed"])
            self.assertEqual(res["metrics"]["dead_buttons"], 0)

    def test_catches_dead_button_duplicate_id_and_external_cdn(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.html"
            bad = (
                VALID_HTML.replace(
                    "<style>",
                    '<link rel="stylesheet" href="https://cdn.example.com/app.css"><style>',
                )
                .replace(
                    '<button type="button" data-state="empty">空态</button>',
                    '<button type="button" id="btnAction">重复ID</button><button type="button">死按钮</button>',
                )
            )
            p.write_text(bad, encoding="utf-8")
            proc = run_py(AUD_HTML, str(p), "--json")
            self.assertEqual(proc.returncode, 1)
            res = json.loads(proc.stdout)
            joined = " ".join(res["errors"])
            self.assertIn("external CDN", joined)
            self.assertIn("Duplicate HTML id", joined)
            self.assertIn("unwired/dead <button>", joined)

    def test_missing_width_media_query_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "no_responsive.html"
            bad = VALID_HTML.replace("@media (max-width: 768px) { body { font-size: 16px; } }", "")
            p.write_text(bad, encoding="utf-8")
            proc = run_py(AUD_HTML, str(p), "--json")
            self.assertEqual(proc.returncode, 1)
            res = json.loads(proc.stdout)
            self.assertTrue(any("max-width" in e for e in res["errors"]))


class TestRepoEndToEndChecks(unittest.TestCase):
    def test_repo_l1_and_examples_and_eval_dry_runs(self) -> None:
        self.assertEqual(run_py(VAL_SKILLS).returncode, 0)
        self.assertEqual(
            run_py(VAL_DESIGN, "examples/ai-eval-workbench/03-DESIGN.md").returncode, 0
        )
        self.assertEqual(
            run_py(AUD_HTML, "examples/ai-eval-workbench/prototype.html").returncode, 0
        )
        self.assertEqual(
            run_py(RUN_EVAL, "--skill", "ai-prototype-studio", "--mode", "routing", "--dry-run").returncode,
            0,
        )
        self.assertEqual(
            run_py(RUN_EVAL, "--skill", "ai-prototype-studio", "--mode", "ab", "--dry-run").returncode,
            0,
        )


if __name__ == "__main__":
    unittest.main()
