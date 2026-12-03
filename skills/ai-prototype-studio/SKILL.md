---
name: ai-prototype-studio
description: >-
  端到端 AI 产品需求分析与高保真原型设计 Skill：按「需求分析与竞品调研 → 功能/非功能需求与边界 → 信息架构、页面内容与 AI 专属状态矩阵 → 视觉风格探索与中文增强版 DESIGN.md → Google Stitch MCP / 单文件可交互高保真 HTML 双引擎交付 → 脚本自动验收」五阶段工作流执行。当用户需要从 0 到 1 设计产品原型（Web 桌面端或移动端响应式）、写 PRD 并出界面方案、做竞品拆解与页面信息架构、制定 DESIGN.md 设计系统、或调用 Google Stitch / 生成高保真可交互 HTML 原型时触发。不用于纯后端接口开发、无 UI 变化的重构、仅评审现有页面但不重画原型、将已定稿原型写入生产业务代码，或改法已完全明确的零碎小改动（如改文案、改单个按钮颜色）。
metadata:
  version: "1.2.0"
  author: "Aiden-ML"
  compatibility: "Agent Skills open standard (Claude Code, Cursor, Codex, Antigravity, Gemini CLI). Optional Stitch MCP for cloud screen generation; Python 3.10+ stdlib for local validation scripts."
---

# AI Prototype Studio（需求到高保真原型工作流）

将模糊的产品想法转化为**边界清晰、状态完备、去 AI 塑料感（Anti-Slop）、可交付 Google Stitch 或浏览器直接交互**的高保真产品原型。

核心原则：**先定业务边界再定页面，先定信息架构再定美学风格，先过确定性脚本校验再交付。**

> **渐进式加载约束（Progressive Disclosure）**：不要一次性预读所有 `references/` 文件。严格按当前所在阶段，仅读取对应参考文档，保持上下文精炼。

---

## 决策优先级与模式路由

当用户指令与既有资料冲突时，按以下权威顺序决策：
1. 用户明确指定的功能范围、品牌色、参考图或布局约束；
2. 当前项目已存在的 `DESIGN.md`、PRD 或组件库规范；
3. 目标产品的用户场景、信息密度与任务类型（工具/工作台类首屏直出核心工作区，不放空洞营销 Hero）；
4. 本 Skill 内置方法论与默认美学判断。

### 入口快速分流

| 用户当前状态 | 起始阶段 | 说明 |
| :--- | :---: | :--- |
| 只有一个产品想法 / 一句话需求 | **Phase 1** | 完整走完 5 阶段 + 2 个人工确认闸门 |
| 已有明确 PRD 与边界文档 | **Phase 2** | 核对缺失的非功能需求与边界后，直接进入信息架构 |
| 已有页面清单与需求，只要定风格/出原型 | **Phase 3** | 先做 2～3 方向风格对比并落盘 `03-DESIGN.md`，再进 Phase 4 |
| 已有 `DESIGN.md` 与页面结构，只要出 Stitch / HTML 原型 | **Phase 4** | 直接读取规范生成原型并执行 Phase 5 验收 |
| 只是改文案、调单个间距或修某个按钮颜色 | **不启用本 Skill** | 直接修改交付，不走重型流程 |

---

## 工作区产物约定

在开始前确定输出目录（默认 `./prototype-workspace/<project-slug>/`，若用户指定目录则遵守用户指定）：

- `01-discovery-prd.md` — 需求分析、竞品拆解、功能/非功能需求、Non-goals 与边界异常
- `02-ia-screens.md` — 页面清单、单页内容规格、Mermaid 跳转流与 5 态/AI 状态矩阵
- `03-DESIGN.md` — 选定风格后的中文增强版设计系统（兼容 Google Stitch 与 CSS Token）
- `04-stitch-prompts.md` — 分屏结构化 Google Stitch 提示词包（始终生成，方便导入 Stitch）
- `prototype.html` — 单文件高保真可交互 HTML 原型（或 Stitch MCP 导出的多屏代码）

---

## 五阶段执行流水线

### Phase 1：需求挖掘、竞品调研与边界定义

1. 读取 [references/01-research-and-prd.md](references/01-research-and-prd.md)。
2. 若核心信息缺失（目标用户、核心场景、交付终端 Web/Mobile、是否含 AI 能力）且无法合理推断，集中提 **3～5 个高信息量问题**，不逐条挤牙膏。
3. 执行竞品调研（环境可联网时检索 2～3 个真实代表竞品；离线时基于已知行业标杆并在文档中注明“离线分析”），拆解其核心流程、亮点与可差异化切入点。
4. 产出 `01-discovery-prd.md`，必须包含：
   - 产品目标与核心用户任务（JTBD）
   - 竞品对标矩阵（至少 2 个竞品）
   - 功能需求（按 P0/P1/P2 分级）
   - 非功能需求（性能/响应时延、安全权限、可用性、AI 幻觉与成本约束）
   - **明确边界（Non-goals & 异常边界清单）**

> **🚦 人工确认闸门 1（Gate 1）**：展示 `01-discovery-prd.md` 摘要（核心用户、P0 范围、明确不做的内容），**暂停并等待用户确认**后再进入 Phase 2。若用户明确要求“一口气全自动产出”，记录关键假设并继续。

---

### Phase 2：信息架构、界面清单与状态矩阵

1. 读取 [references/02-ia-and-ai-states.md](references/02-ia-and-ai-states.md)。
2. 根据已确认的 P0 范围，规划最小可验证的页面集合（建议 3～5 个核心界面，宁精勿滥）。
3. 产出 `02-ia-screens.md`，必须包含：
   - **站点地图与 Mermaid 主流程跳转图**
   - **逐页内容规格表**（每个界面的主任务、首屏关键区域、数据字段、主/次 CTA 动作、真实数据样例）
   - **状态矩阵**：除常规状态（正常 / 空态 / 加载 / 报错 / 禁用）外，凡涉及 AI 能力必须覆盖 **AI 专属状态**（流式生成态、引用溯源/置信度态、人工复核接管态、限流/超时降级态）。
   - 明确声明“哪些动作属于真实后端系统边界，在原型中以状态提示说明而不伪造成功”。

---

### Phase 3：视觉风格探索、美学学习与 `DESIGN.md` 固化

1. 读取 [references/03-aesthetics-and-design-md.md](references/03-aesthetics-and-design-md.md)。
2. 若用户提供了参考截图或 URL，先按 **Design DNA 三维度**（Design System 量化 Token / Design Style 质性气质 / Visual Effects 动效层次）拆解提取；未提供参考时，从参考库中匹配 **2～3 套反差明显的设计方向**（避免同质化蓝紫渐变 AI 味）。
3. 向用户呈递 **视觉方向对比卡**（包含一句设计北极星、主色/背景/强调色、字体策略、布局密度、适用理由与 Anti-Slop 规避项）。

> **🚦 人工确认闸门 2（Gate 2）**：**暂停并让用户选定 1 个视觉方向**（或指定融合微调）。用户未确认前，不直接生成最终高保真界面。若用户明确要求“一口气全自动产出”或处于无人值守模式，则在 `03-DESIGN.md` 第 1 节记录 2～3 套候选方向对比与最终选型理由后继续。

4. 用户确认方向后，落盘中文增强版 `03-DESIGN.md`（兼顾 Google Stitch 英文语义规范与中文 CJK 字体栈、字重、行高与标点排版规则，并覆盖桌面/移动双端断点要求）。
5. **自动脚本校验**：运行本 Skill 目录下的校验脚本检查 `03-DESIGN.md` 完整性与对比度合规性：
   ```bash
   python <skill-dir>/scripts/validate_design_md.py <workspace>/03-DESIGN.md
   ```
   若报错，先修复 `03-DESIGN.md` 直至通过，再进入 Phase 4。

---

### Phase 4：双引擎高保真原型交付（Google Stitch + 可交互 HTML）

1. 读取 [references/04-stitch-and-html-engine.md](references/04-stitch-and-html-engine.md)。
2. 除非用户明确声明“只要单文件 HTML，不需要 Stitch Prompt”，否则先生成 `04-stitch-prompts.md`：将 `02-ia-screens.md` 的页面结构与 `03-DESIGN.md` 的核心视觉 Token 编排成可直接投喂 Google Stitch 的分屏 Prompt（响应式产品须覆盖 Desktop 与 Mobile 双视口）。
3. **自动探测交付引擎**：
   - **引擎 A — Google Stitch MCP（优先）**：若当前宿主已连接 `stitch` MCP 工具（如 `generate_screen` / `get_screen_code` / `get_screen_image`），按 `03-DESIGN.md` + `04-stitch-prompts.md` 分屏生成高保真设计稿，并拉回 HTML 与截图保存至工作区。
   - **引擎 B — 单文件可交互高保真 HTML（默认兜底 / 可并行产出）**：若未配置 Stitch MCP，或用户需要“零依赖浏览器直接交互演示”，严格依据 `03-DESIGN.md` 的 CSS 变量生成单文件 `prototype.html`：
     - 真实中文业务数据，严禁 `Lorem ipsum`、`测试数据1`、`TODO` 等偷懒占位；
     - 建模范围内的导航、筛选、抽屉/弹窗、表单校验与**状态切换预览栏（正常/空态/加载/AI 低置信度/报错）**必须全部可点击生效；
     - 无死按钮（超出原型边界的动作弹出清晰边界提示）；
     - 兼容桌面端与移动端响应布局，支持键盘 `Tab`/`Enter`/`Escape` 与 `prefers-reduced-motion`。

---

### Phase 5：确定性验收与交付说明

1. 若产出了 `prototype.html`，运行自动审计脚本：
   ```bash
   python <skill-dir>/scripts/audit_prototype_html.py <workspace>/prototype.html
   ```
2. 逐项核对 PRD 覆盖度与视觉反模式：
   - 所有 P0 功能与边界异常在原型中是否可感知或可切换？
   - 是否存在未定义的颜色/硬编码低对比度文字、死按钮或水平溢出？
3. **诚实声明能力边界**：
   - 若当前环境无法在真实浏览器中截图目检，必须明确写出“已完成代码与脚本静态审计，尚未进行真机浏览器视觉截图验收”，绝不谎称已完成视觉验收。
4. 交付汇总：列出所有生成文件路径、选定的视觉方向、已实现的交互状态、明确留给后端的边界，并给出最多 3 条推荐下一步（如“导入 Stitch 微调视觉”“扩展移动端视图”“跑 L3 A/B 评测”）。
