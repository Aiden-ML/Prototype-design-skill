# Google Stitch 分屏结构化提示词包 — EvalLens

> 本文件可直接复制粘贴到 **Google Stitch 网页版**，或配合 `stitch-mcp` 在已连接 Stitch 的 Agent 宿主中自动生成风格一致的多屏高保真设计稿。

---

## Global Design System Header（粘贴至项目全局风格或每条 Prompt 顶部）

```text
Design System: Editorial Precision — a calm, high-signal Chinese AI evaluation workbench inspired by Swiss typography and precision lab reports.
Colors: Warm paper canvas background #FAF9F6, pure white panels #FFFFFF, subtle surface #F3F2EE, crisp 1px hairline borders #E4E2DC, primary charcoal ink #18181B, secondary muted slate #52525B, primary deep teal accent #0F766E, soft teal highlight #CCFBF1, semantic success #15803D, warning amber #B45309, danger crimson #B91C1C.
Typography: PingFang SC / Noto Sans SC / Inter for clean Chinese UI (body 14px, line-height 1.65, zero negative letter-spacing on Chinese text); JetBrains Mono with tabular-nums for all scores, percentages, latencies, and case IDs.
Layout & Craft: Flat 1px hairline borders instead of heavy drop shadows, 6px button radius, 10px container radius, compact 56px top bar, workspace-first above the fold.
Strict Anti-Slop Rules: NO purple/blue neon gradients, NO dark glowing cards, NO marketing hero banner, NO Lorem ipsum, NO color-only status dots without Chinese text labels.
```

---

## Screen 1 (S1): 评测对比与 Bad Case 工作台（Desktop 1440×900）

```text
[Use Global Design System Header above]

Create Screen S1: Desktop web workbench (1440x900) for "EvalLens 大模型评测与 Bad Case 归因工作台".
Layout:
- Left compact sidebar (220px wide, #F3F2EE background, 1px right border #E4E2DC): Brand mark "EvalLens", nav items "评测与归因" (active in #CCFBF1 with #0F766E text), "评测集与版本", "评分 Rubric".
- Top compact header (56px height, #FFFFFF): Experiment comparison pill "v2.4-rag-rerank vs v2.3-baseline · CN-Finance-RAG-50", secondary button "推送 CI 门禁", primary teal button "新建评测任务".
- Main workspace on #FAF9F6 canvas:
  1. 4-column KPI summary strip (#FFFFFF cards, 1px #E4E2DC border, tabular-nums):
     - "综合通过率": "86.0%" with "+6.0% vs 基线" in #15803D
     - "严重退化 Bad Case": "4 条" with "-3 条"
     - "AI 低置信度待复核": "3 条" highlighted in #B45309 amber badge
     - "单次平均成本": "¥0.018" with "-21% Token"
  2. Filter toolbar: Search input "搜索样本 ID 或用户提问…", pill filters ("全部", "待人工复核 (3)", "检索召回缺失", "幻觉编造", "格式违规").
  3. High-density data table (#FFFFFF, crisp horizontal hairlines) with columns: 样本 ID, 用户提问摘要, 归因类别, 得分对比 (Baseline → Treatment), Judge 置信度, 复核状态, 操作 ("溯源复核").
     - Highlight low-confidence rows (<75%) with a 3px left amber accent border (#B45309) and clear amber pill "待人工复核".
     - Use realistic Chinese financial/enterprise RAG evaluation queries (e.g., "2025年报中研发费用资本化比例变化", "企业差旅报销超标审批流条件").
```

---

## Screen 2 (S2): 样本证据溯源与人工复核抽屉（Desktop Overlay 480px Right Drawer）

```text
[Use Global Design System Header above]

Create Screen S2: Right slide-over inspection drawer (480px wide, #FFFFFF surface, subtle elevation shadow) overlaying the dimmed S1 Bad Case table.
Contents top-to-bottom:
- Drawer header: Sample ID "CASE-019", amber badge "AI 置信度 64% · 待人工复核", close button.
- Section 1 "用户提问与检索证据": User query in subtle box (#F3F2EE) + collapsible cited document snippet with source tag.
- Section 2 "版本回答对比": Two stacked or side-by-side clean comparison blocks — "基线 v2.3 (得分 4.2)" vs "实验组 v2.4 (得分 2.5 · 退化)".
- Section 3 "LLM-as-a-Judge 判分依据": Structured bullet points explaining why factual grounding score dropped and why judge confidence is 64%.
- Section 4 "人工复核裁决 (Human-in-the-Loop)" pinned cleanly at bottom: Segmented control ("判定通过" / "确认退化"), root-cause dropdown ("幻觉编造 / 检索召回缺失 / 指令遗漏 / Judge 误判"), compact review note textarea, primary teal button "保存人工裁决".
```

---

## Screen 3 (S3): AI 流式运行态与限流降级态（State Variants）

```text
[Use Global Design System Header above]

Create two explicit state banners/cards for the EvalLens workspace:
1. Streaming Evaluation Banner: Clean white panel with 1px teal border (#0F766E), 3-step horizontal progress ("1. 批量生成回答 ✓ → 2. LLM-as-a-Judge 盲测打分 (32/50) → 3. 归因聚类"), tabular-nums progress bar, live streaming log line, and secondary "停止评测" button.
2. API Rate-Limit Degraded Banner: Clean white panel with 1px crimson border (#B91C1C), calm Chinese explanation "外部 Judge 接口触发限流 (HTTP 429)，已完成 32/50 条样本结果已自动保留", and two clear recovery actions: "仅重试剩余 18 条" (primary) and "切换备用 Judge 模型" (secondary).
```
