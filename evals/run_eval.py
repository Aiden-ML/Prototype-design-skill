#!/usr/bin/env python3
"""L2 (Trigger Routing) & L3 (A/B Blind Rubric) Evaluation Runner.

Zero third-party dependencies (Python 3.10+ stdlib only).
Works with any OpenAI-compatible Chat Completions API (DeepSeek, Qwen/DashScope, OpenAI, OpenRouter, etc.).

Examples:
  # 1. Offline dataset & rubric integrity check (runs in CI, 0 token cost)
  python evals/run_eval.py --skill ai-prototype-studio --mode routing --dry-run

  # 2. Live L2 trigger routing evaluation
  export EVAL_API_BASE="https://api.deepseek.com/v1"
  export EVAL_API_KEY="sk-..."
  export EVAL_MODEL="deepseek-chat"
  python evals/run_eval.py --skill ai-prototype-studio --mode routing

  # 3. Live L3 With-Skill vs Without-Skill A/B blind evaluation
  python evals/run_eval.py --skill ai-prototype-studio --mode ab \
    --task "设计一个面向 AI 评测团队的 Prompt 回归测试与 Bad Case 归因工作台原型"
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_skill_metadata(skill_name: str) -> tuple[str, str]:
    skill_md = ROOT / "skills" / skill_name / "SKILL.md"
    if not skill_md.exists():
        raise FileNotFoundError(f"Skill not found: {skill_md}")
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not m:
        raise ValueError(f"Missing frontmatter in {skill_md}")
    fm = m.group(1)
    desc_lines = []
    capture = False
    for line in fm.splitlines():
        if line.startswith("description:"):
            rest = line.split(":", 1)[1].strip()
            if rest in (">-", ">", "|", "|-"):
                capture = True
                continue
            desc_lines.append(rest.strip('"').strip("'"))
            break
        elif capture:
            if line.startswith("  ") or line.strip() == "":
                desc_lines.append(line.strip())
            else:
                break
    return " ".join(x for x in desc_lines if x), text


def chat_completion(
    api_base: str,
    api_key: str,
    model: str,
    messages: list[dict[str, str]],
    temperature: float = 0.0,
) -> str:
    url = api_base.rstrip("/") + "/chat/completions"
    payload = json.dumps(
        {"model": model, "messages": messages, "temperature": temperature},
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return body["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"API HTTP {exc.code}: {detail}") from exc


def run_routing_eval(skill_name: str, dry_run: bool) -> int:
    cases_path = ROOT / "evals" / skill_name / "routing_cases.json"
    if not cases_path.exists():
        print(f"[FAIL] Routing dataset not found: {cases_path}")
        return 1

    desc, _ = load_skill_metadata(skill_name)
    dataset = json.loads(cases_path.read_text(encoding="utf-8"))
    cases = dataset.get("cases", [])
    pos_cnt = sum(1 for c in cases if c["expected_trigger"])
    neg_cnt = len(cases) - pos_cnt

    print(f"Loaded {len(cases)} routing cases for `{skill_name}` (positive={pos_cnt}, negative={neg_cnt})")
    if dry_run:
        if len(cases) < 10 or pos_cnt == 0 or neg_cnt == 0:
            print("[FAIL] Routing dataset must have >= 10 cases with both positive and negative examples")
            return 1
        print("[PASS] Dry-run validation succeeded. Set EVAL_API_BASE / EVAL_API_KEY / EVAL_MODEL to run live routing eval.")
        return 0

    api_base = os.environ.get("EVAL_API_BASE", "https://api.openai.com/v1")
    api_key = os.environ.get("EVAL_API_KEY", "")
    model = os.environ.get("EVAL_MODEL", "gpt-4o-mini")
    if not api_key:
        print("[FAIL] EVAL_API_KEY environment variable is required for live mode (or pass --dry-run)")
        return 1

    tp = fp = tn = fn = 0
    failures = []
    system_prompt = (
        "You are an Agent Skill Router. Decide whether the following skill should be activated for the user query.\n"
        f"Skill Name: {skill_name}\n"
        f"Skill Description: {desc}\n\n"
        'Respond ONLY with strict JSON: {"trigger": true/false, "reason": "short explanation"}'
    )

    for case in cases:
        raw = chat_completion(
            api_base,
            api_key,
            model,
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": case["query"]},
            ],
            temperature=0.0,
        )
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        pred = False
        if m:
            try:
                pred = bool(json.loads(m.group(0)).get("trigger", False))
            except json.JSONDecodeError:
                pred = '"trigger": true' in raw.lower()
        exp = bool(case["expected_trigger"])
        if exp and pred:
            tp += 1
        elif not exp and not pred:
            tn += 1
        elif not exp and pred:
            fp += 1
            failures.append((case["id"], "FP", case["query"]))
        else:
            fn += 1
            failures.append((case["id"], "FN", case["query"]))

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    accuracy = (tp + tn) / len(cases) if cases else 0.0

    print("\n=== L2 Routing Eval Summary ===")
    print(f"Model: {model}")
    print(f"TP={tp} FP={fp} TN={tn} FN={fn}")
    print(f"Accuracy={accuracy:.1%} | Precision={precision:.1%} | Recall={recall:.1%} | F1={f1:.1%}")
    if failures:
        print("\nMisclassified cases:")
        for cid, kind, q in failures:
            print(f"  - [{kind}] {cid}: {q}")
    return 0 if f1 >= 0.85 else 1


def run_ab_eval(skill_name: str, task: str, dry_run: bool) -> int:
    rubric_path = ROOT / "evals" / skill_name / "rubric.md"
    if not rubric_path.exists():
        print(f"[FAIL] Rubric not found: {rubric_path}")
        return 1

    _, skill_body = load_skill_metadata(skill_name)
    rubric = rubric_path.read_text(encoding="utf-8")

    if dry_run:
        print(f"[PASS] L3 A/B dry-run ready for `{skill_name}` (rubric={len(rubric)} chars, skill={len(skill_body)} chars)")
        print(f"  Sample task: {task}")
        return 0

    api_base = os.environ.get("EVAL_API_BASE", "https://api.openai.com/v1")
    api_key = os.environ.get("EVAL_API_KEY", "")
    model = os.environ.get("EVAL_MODEL", "gpt-4o-mini")
    judge_model = os.environ.get("EVAL_JUDGE_MODEL", model)
    if not api_key:
        print("[FAIL] EVAL_API_KEY environment variable is required for live A/B mode")
        return 1

    print(f"Running Baseline (without skill) on `{model}`...")
    baseline_out = chat_completion(
        api_base,
        api_key,
        model,
        [
            {"role": "system", "content": "你是一名资深 AI 产品经理与前端原型设计师，请完成用户的产品原型设计任务。"},
            {"role": "user", "content": task},
        ],
        temperature=0.3,
    )

    print(f"Running Treatment (with `{skill_name}`) on `{model}`...")
    treatment_out = chat_completion(
        api_base,
        api_key,
        model,
        [
            {"role": "system", "content": f"请严格遵循以下 Skill 规范执行（当前为无人值守评测模式，请一次性输出完整核心产物方案）：\n\n{skill_body}"},
            {"role": "user", "content": task},
        ],
        temperature=0.3,
    )

    # Randomize A/B order to mitigate position bias
    swapped = random.choice([True, False])
    cand_a, cand_b = (treatment_out, baseline_out) if swapped else (baseline_out, treatment_out)
    label_a = "Treatment" if swapped else "Baseline"
    label_b = "Baseline" if swapped else "Treatment"

    print(f"Grading blind A/B outputs with Judge `{judge_model}`...")
    judge_prompt = (
        f"请严格按以下评分卡对两个匿名候选方案打分，并输出 Markdown 对比表格和总分：\n\n"
        f"{rubric}\n\n"
        f"=== 用户原始任务 ===\n{task}\n\n"
        f"=== Candidate A ===\n{cand_a[:12000]}\n\n"
        f"=== Candidate B ===\n{cand_b[:12000]}"
    )
    verdict = chat_completion(
        api_base,
        api_key,
        judge_model,
        [
            {"role": "system", "content": "你是公正严谨的 AI 产品与工程评测专家，请基于证据客观打分。"},
            {"role": "user", "content": judge_prompt},
        ],
        temperature=0.0,
    )

    print("\n=== L3 Blind A/B Judge Report ===")
    print(f"(Unblinded mapping: Candidate A = {label_a}, Candidate B = {label_b})\n")
    print(verdict)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Run L2 routing or L3 A/B evals for repository skills.")
    parser.add_argument("--skill", default="ai-prototype-studio", help="Skill directory name under skills/")
    parser.add_argument("--mode", choices=["routing", "ab"], default="routing", help="Evaluation mode")
    parser.add_argument("--dry-run", action="store_true", help="Validate eval files offline without API calls")
    parser.add_argument(
        "--task",
        default="我想做一个面向 AI 评测团队的 Prompt 回归测试与 Bad Case 归因工作台，帮我完成需求分析、边界梳理、界面架构、视觉规范和可交互原型方案。",
        help="Task prompt for L3 A/B mode",
    )
    args = parser.parse_args()

    if args.mode == "routing":
        return run_routing_eval(args.skill, args.dry_run)
    return run_ab_eval(args.skill, args.task, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
