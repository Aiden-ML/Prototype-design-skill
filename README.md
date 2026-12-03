# Prototype Design Skill (`ai-prototype-studio`)

[![Skill Quality & Eval Gate](https://github.com/Aiden-ML/Prototype-design-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/Aiden-ML/Prototype-design-skill/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-0F766E.svg)](LICENSE)
[![Agent Skills Standard](https://img.shields.io/badge/Agent_Skills-v1.2.0-18181B.svg)](skills/ai-prototype-studio/SKILL.md)

> 面向 **AI 产品设计与应用研发** 的端到端原型设计 Agent Skill：将模糊需求按 **「需求分析与竞品调研 → 功能/非功能与边界 → 信息架构与 AI 专属状态矩阵 → 多方向美学探索与中文增强版 `DESIGN.md` → Google Stitch MCP / 单文件可交互高保真 HTML 双引擎交付 → 确定性脚本验收」** 五阶段工作流落地，并附带 **L1 / L2 / L3 自动化评测闭环**。

遵循 [Agent Skills 开放标准](https://agentskills.io)，原生兼容 **Claude Code / Cursor / Codex / Antigravity / Gemini CLI**。

---

## 核心特性

1. **Research-First & Spec-First 产品方法论**：拒绝“一句话盲画 UI”，先产出竞品对标、P0/P1/P2 功能需求、非功能需求、Non-goals（明确不做清单）与异常边界表，再进入页面与视觉阶段。
2. **AI 产品专属状态矩阵**：强制建模正常态、空态、**AI 流式运行态**、**AI 低置信度溯源与人工复核态（HITL）** 与 **API 限流异常降级态**。
3. **去 AI 塑料感（Anti-Slop）与中文 CJK 增强版 `DESIGN.md`**：从视觉 Token、风格气质与交互动效三维度提供 2～3 套差异化视觉方向并排对比，专门优化中文 CJK 字体栈、行高（`1.65`）、禁用中文负字距与等宽数字（`tabular-nums`）。
4. **Google Stitch + 单文件交互 HTML 双引擎**：
   - **引擎 A（Stitch MCP）**：检测到 Stitch MCP 环境时，按 `DESIGN.md` 与分屏 Prompt 驱动 Google Stitch 生成风格一致的多屏设计稿；
   - **引擎 B（零依赖 HTML 原型）**：无 Stitch MCP 时无缝兜底，同步生成 Stitch 网页版分屏 Prompt 包 + 浏览器双击即可交互演示的单文件高保真 `prototype.html`。
5. **渐进式加载 + 确定性门禁 + Eval 评测闭环**：主 `SKILL.md` 精简编排、重型模板按阶段加载 `references/`；内置 WCAG 2.1 色彩对比度校验脚本、HTML 原型静态审计脚本，以及 24 条路由测试集（L2）和 5 维盲测评分卡（L3）。

---

## 五阶段工作流

```mermaid
flowchart LR
    P1["Phase 1: 需求与竞品调研\n01-discovery-prd.md"] --> G1{"Gate 1\n确认范围与边界"}
    G1 --> P2["Phase 2: 信息架构与状态矩阵\n02-ia-screens.md"]
    P2 --> P3["Phase 3: 风格探索与 DESIGN.md\n03-DESIGN.md + WCAG校验"]
    P3 --> G2{"Gate 2\n选定视觉方向"}
    G2 --> P4A["引擎 A: Google Stitch MCP\n04-stitch-prompts.md"]
    G2 --> P4B["引擎 B: 单文件可交互 HTML\nprototype.html"]
    P4A --> P5["Phase 5: 脚本审计与交付"]
    P4B --> P5
```

---

## 快速安装

### 方式一：通过 Skills CLI / Claude Code Plugin 安装（推荐）
```bash
# Skills CLI（跨 Claude Code / Cursor / Codex / Antigravity）
npx skills add Aiden-ML/Prototype-design-skill

# Claude Code 插件市场（已内置 .claude-plugin/marketplace.json）
/plugin marketplace add Aiden-ML/Prototype-design-skill
/plugin install ai-prototype-studio@aiden-prototype-design-marketplace
```

### 方式二：手动克隆挂载（Claude Code / Cursor / Codex / Antigravity）
```bash
git clone https://github.com/Aiden-ML/Prototype-design-skill.git

# Claude Code（全局安装）
mkdir -p ~/.claude/skills
ln -s "$PWD/Prototype-design-skill/skills/ai-prototype-studio" ~/.claude/skills/ai-prototype-studio

# 或项目级安装
mkdir -p .claude/skills
cp -r Prototype-design-skill/skills/ai-prototype-studio .claude/skills/
```

### （可选）接入 Google Stitch MCP
如需让 Agent 在 Phase 4 直接调用 Google Stitch 生成多屏设计稿，可在 MCP 客户端配置中添加：

```json
{
  "mcpServers": {
    "stitch": {
      "command": "npx",
      "args": ["@_davideast/stitch-mcp", "proxy"]
    }
  }
}
```
> 未配置 Stitch MCP 时，自动生成 `04-stitch-prompts.md`（可直接粘贴至 Google Stitch 网页版）与可交互单文件 `prototype.html`。

---

## 端到端示范案例（零依赖直接体验）

![EvalLens 高保真原型桌面端实机预览](assets/demo-desktop.png)

仓库 [`examples/ai-eval-workbench/`](examples/ai-eval-workbench/) 完整展示了使用本 Skill 产出的 **「EvalLens — 大模型评测与 Bad Case 归因工作台」**（已通过 1440×900 桌面端与 390×844 移动端真机浏览器全交互验收）：

- Phase 1 需求发现与竞品 PRD：[`01-discovery-prd.md`](examples/ai-eval-workbench/01-discovery-prd.md)
- Phase 2 信息架构与 AI 状态矩阵：[`02-ia-screens.md`](examples/ai-eval-workbench/02-ia-screens.md)
- Phase 3 中文增强版设计系统：[`03-DESIGN.md`](examples/ai-eval-workbench/03-DESIGN.md)（实测主文本对比度 **16.83:1**，次文本 **7.34:1**）
- Phase 4A Google Stitch 分屏 Prompt 包：[`04-stitch-prompts.md`](examples/ai-eval-workbench/04-stitch-prompts.md)
- Phase 4B **可交互高保真原型**：[`prototype.html`](examples/ai-eval-workbench/prototype.html)（下载后浏览器直接打开，支持搜索筛选、证据溯源抽屉、人工复核改判与顶栏 5 种业务状态一键切换）

---

## 质量校验与 L1 / L2 / L3 评测

> 📊 查看已完成的真实评测与 `v1.0.0 → v1.2.0` 优化记录（含 24 条路由盲测 100% F1、C 端跨品类 Baseline vs Treatment 对比、真机浏览器双端回归与 9/9 单元测试）：[`evals/BENCHMARK_REPORT.md`](evals/BENCHMARK_REPORT.md)

所有校验与评测脚本均仅使用 **Python 3.10+ 标准库**，零第三方依赖：

```bash
# L1：静态规范、Frontmatter、引用完整性与脚本语法检查
python scripts/validate_skills.py

# 确定性设计系统（WCAG 2.1 / CJK / Anti-Slop）与 HTML 原型静态审计
python skills/ai-prototype-studio/scripts/validate_design_md.py examples/ai-eval-workbench/03-DESIGN.md
python skills/ai-prototype-studio/scripts/audit_prototype_html.py examples/ai-eval-workbench/prototype.html

# L2 / L3 评测资产离线完整性检查（0 Token，GitHub Actions CI 自动执行）
python evals/run_eval.py --skill ai-prototype-studio --mode routing --dry-run
python evals/run_eval.py --skill ai-prototype-studio --mode ab --dry-run

# 运行自动化单元测试套件（覆盖正常态与全部对抗边界用例）
python -m unittest discover -s tests -v
```

### 运行实时 LLM 触发路由（L2）与 A/B 盲测（L3）
兼容任意 OpenAI 格式接口（如 DeepSeek、通义千问 DashScope、OpenAI 等）：

```bash
export EVAL_API_BASE="https://api.deepseek.com/v1"
export EVAL_API_KEY="your-api-key"
export EVAL_MODEL="deepseek-chat"

# L2：24 条正/负/边界混淆中文 Query 的 Precision / Recall / F1
python evals/run_eval.py --skill ai-prototype-studio --mode routing

# L3：With-Skill vs Without-Skill 匿名盲测 5 维评分对比
python evals/run_eval.py --skill ai-prototype-studio --mode ab
```

---

## 目录结构

```text
.
├── .github/workflows/ci.yml              # GitHub Actions 自动质量门禁
├── skills/
│   └── ai-prototype-studio/
│       ├── SKILL.md                      # 核心 5 阶段状态机 + 2 个人工确认闸门
│       ├── references/                   # 按阶段按需加载的 4 份专业参考规范
│       └── scripts/                      # DESIGN.md 校验器 & HTML 原型静态审计器
├── scripts/
│   └── validate_skills.py                # 仓库级 L1 静态校验脚本
├── evals/
│   ├── run_eval.py                       # L2 触发路由 & L3 A/B 盲测评测器
│   └── ai-prototype-studio/              # 24 条路由测试集 + 5 维盲测评分卡
├── examples/
│   └── ai-eval-workbench/                # 完整 5 阶段产出 + 可交互高保真 HTML 示范原型
├── tests/
│   └── test_validators.py                # 自动化单元测试套件
└── LICENSE                               # MIT License
```

---

## 开源协议

本项目采用 [MIT License](LICENSE) 开源。
