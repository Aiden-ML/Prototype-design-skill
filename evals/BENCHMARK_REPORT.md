# `ai-prototype-studio` 评测与迭代优化报告（v1.0.0 → v1.1.0）

本报告记录对 `ai-prototype-studio` 执行 **L2 触发路由盲测 + L3 跨品类端到端 A/B 压测 + 确定性脚本对抗测试** 后发现的真实缺陷，以及针对性升级至 `v1.1.0` 后的复测结果。

---

## 1. L2 触发路由盲测结果

- **测试方式**：使用独立隔离上下文的路由评估 Agent，仅提供 `SKILL.md` Frontmatter 的 `name` 与 `description`（隐藏标准答案与分类标签），对测试集逐条做二分类触发判断。
- **v1.0.0 实测数据（20 条：10 正例 + 6 常规负例 + 4 难负例）**：
  - `TP = 10` | `TN = 10` | `FP = 0` | `FN = 0`
  - **Accuracy = 100.0% | Precision = 100.0% | Recall = 100.0% | F1 = 100.0%**
- **v1.1.0 强化**：为防止模型在更微妙的边界场景误触发，在 `SKILL.md` 的 `description` 中进一步明确排除「只读 UI 评审不画原型」「将已定稿原型写入生产业务代码」，并将 `evals/ai-prototype-studio/routing_cases.json` 扩充至 **24 条**（新增 4 条高混淆难负例 `hard-neg-05` ~ `hard-neg-08`）。

---

## 2. L3 跨品类端到端对比压测（Baseline vs Treatment）

- **压测任务**（刻意选择与仓库内置 B 端样例完全不同的 **C 端/响应式** 场景，检验泛化能力）：  
  *「面向求职者的《AI 模拟面试与逐题复盘助手》（支持手机端与桌面端响应式），支持上传 JD/简历、多轮追问式模拟面试、逐题评分、薄弱点归因与可改写参考话术。」*
- **对比结果**：

| 评估维度 | Baseline（未挂载 Skill 裸模型） | Treatment（挂载 `ai-prototype-studio`） |
| :--- | :--- | :--- |
| 交付产物完整性 | 仅 `plan.md` + `prototype.html` | 完整 5 阶段：`01-discovery-prd.md`、`02-ia-screens.md`、`03-DESIGN.md`、`04-stitch-prompts.md`、`prototype.html` |
| 竞品调研与边界 | 无真实竞品拆解，无独立 Non-goals 边界 | 拆解 3 个真实竞品（Final Round AI / 牛客 AI / OfferGoose），明确 Non-goals 与防作弊边界 |
| 设计系统与对比度 | 未输出 `DESIGN.md`，无对比度量化验证 | 输出中文增强版 `03-DESIGN.md`，WCAG 2.1 对比度 **16.0:1 / 7.19:1 / 16.97:1** 自动通过 |
| Google Stitch 衔接 | 无 | 输出覆盖 Desktop (`1440×900`) + Mobile (`390×844`) 双视口分屏 Prompt 包 |
| HTML 静态审计（v1.1.0 严格版） | 2 项无障碍警告（缺 `prefers-reduced-motion` 与 `Escape` 键关闭），ARIA/Role 标注 **5 处** | **0 报错、0 警告**，26/26 按钮真实接线，ARIA/Role 标注 **23 处**（提升 4.6x） |

---

## 3. 压测暴露的真实问题与 v1.1.0 定向优化

通过 Treatment 组自省诊断与脚本对抗用例（故意注入加粗角色名、低对比度、无绑定死按钮、重复 `id`、外部 CSS CDN），共定位并修复 **8 项实质缺陷**：

| 模块 | v1.0.0 暴露的真实问题 | v1.1.0 优化方案 | 复测状态 |
| :--- | :--- | :--- | :---: |
| `SKILL.md` | Gate 2 缺少“无人值守/全自动模式”免暂停条款，与 Gate 1 不一致；视觉对比卡落盘位置未约定 | 补齐 Gate 2 无人值守条款，约定写入 `03-DESIGN.md` 第 1 节；允许纯 HTML 场景按需跳过 `04-stitch-prompts.md` | ✅ 已修复 |
| `references/02` & `03` & `04` | 示例过度偏向 B 端表格工作台，缺少移动端响应式交互硬规范 | 新增移动端硬约束：窄屏侧栏转底部导航/抽屉、最小 `44px` 触控热区、移动端输入框字号 `>= 16px` 防 iOS 缩放、安全区预留与双栏 Diff 窄屏堆叠 | ✅ 已修复 |
| `validate_design_md.py` | 1) Markdown 加粗色名（`**Background**`）导致误报；2) 漏检主按钮色与白字对比度；3) 未真正解析中文正文 `line-height` 与负字距；4) Anti-Slop 仅数列表行数 | 1) 兼容表格加粗与列表格式；2) 新增 `Accent Primary vs #FFFFFF` 对比度门禁；3) 在 Typography 节内真实解析 `line-height >= 1.55` 并拦截负 `letter-spacing`；4) 要求每条 Anti-Slop 规则 `>= 8` 字符 | ✅ 对抗复测通过 |
| `audit_prototype_html.py` | 1) 仅凭 `type="button"` 判为“已接线”，漏检死按钮；2) 漏检重复 `id` 与外部 CSS CDN；3) 仅有 `prefers-reduced-motion` 也能混过 `@media` 响应式检查；4) 注释文本可能误触发状态检测 | 1) 严格核验 `onclick`/`submit`/`form`/`data-*` 或内联 JS `id` 引用；2) 拦截重复 `id`、外部 `<link rel="stylesheet">` 与 `@import`；3) 强制校验 `max-width`/`min-width` 宽度断点；4) 剔除 HTML 注释后再扫描状态覆盖 | ✅ 对抗复测通过 |

---

## 4. v1.2.0 最终交付验收汇总（全量 PASS）

- **L2 扩充全量盲测（24 条：10 正例 + 6 常规负例 + 8 难负例）**：**24/24（Accuracy / Precision / Recall / F1 均为 100.0%，0 误触、0 漏触）**。
- **真机浏览器桌面端（1440×900）+ 移动端（390×844）全交互 QA 验收**：
  - 首轮实测抓出 6 处移动端与空态细节瑕疵（移动端输入字号 `<16px`、触控高度 `<44px`、KPI 卡片折行贴边、横向导航角标粘连、窄屏表格摘要过窄、首次空态未清空副文案）；
  - 全部修复后二次回归复测 **PASS**：控制台 **0 报错**、桌面与移动端 **0 页面级水平溢出**、全部触控按钮与输入框实测高度 `44px`、输入字号 `16px`、5 态切换/抽屉人工复核改判/表单校验/`Escape` 快捷键全部实机验证通过。
- **自动化测试与 CI 门禁**：
  - `python scripts/validate_skills.py` → **PASS**（0 error, 0 warning）
  - `validate_design_md.py examples/ai-eval-workbench/03-DESIGN.md` → **PASS**（Primary `16.83:1` / Secondary `7.34:1` / Accent vs White `5.47:1`）
  - `audit_prototype_html.py examples/ai-eval-workbench/prototype.html` → **PASS**（`26/26` wired buttons, `38` ARIA/Role, `0` dead links, `0` duplicate IDs）
  - `python -m unittest discover -s tests -v` → **9/9 tests OK**
  - `evals/run_eval.py --mode routing/ab --dry-run` → **PASS**（24 条路由集 + 5 维盲测评分卡就绪）
