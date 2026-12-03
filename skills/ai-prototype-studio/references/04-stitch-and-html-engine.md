# Phase 4 & 5 参考：Google Stitch 与单文件高保真 HTML 双引擎交付规范

> 仅在执行 **Phase 4 / Phase 5** 时读取。确保同一套 `02-ia-screens.md` + `03-DESIGN.md` 既能无缝驱动 **Google Stitch MCP / Stitch 网页版**，也能零依赖产出**浏览器双击即交互的高保真 HTML 原型**。

---

## 1. 始终先生成：`04-stitch-prompts.md`（Google Stitch 分屏提示词包）

无论当前环境是否已配置 Stitch MCP，都先生成 `04-stitch-prompts.md`，结构如下：

1. **Global Design System Header（直接映射 `03-DESIGN.md`）**：
   - 将色板 Hex、字体规则、圆角、边框与 Anti-Slop 约束压缩为可直接粘贴到 Stitch 项目设置或每条 Prompt 顶部的英文/双语视觉指令块（Stitch 对英文设计系统术语 + 中文真实界面文案混写效果最佳）。
2. **Per-Screen Prompts（按 S1 / S2 / S3 分屏）**：
   - 每屏独立一段结构化 Prompt：
     - `Screen Role & Viewport`（桌面 1440×900 或移动 390×844）
     - `Layout & Information Hierarchy`（精确到区域占比与首屏元素）
     - `Exact Chinese Copy & Realistic Data`（给出真实中文标题、指标、表头和 3～4 行样例内容）
     - `Explicit States to Depict`（明确主视图状态 + AI 置信度/溯源细节）
     - `Do Not Include`（显式写入 Anti-Slop 禁止项）

---

## 2. 引擎 A：Google Stitch MCP 自动化接入指南

当检测到当前宿主已挂载 `stitch` MCP 服务器（例如通过 `@_davideast/stitch-mcp proxy` 或官方 Stitch MCP）时：

1. 先检查项目列表或创建新 Stitch Project；
2. 将 `03-DESIGN.md` 摘要注入风格上下文，按 `04-stitch-prompts.md` 逐屏调用生成工具；
3. 生成后优先校验风格一致性（主色、背景色、字体层级、导航位置在多屏之间是否统一）；
4. 调用 `get_screen_code` / `get_screen_image` 拉回各屏 HTML 与截图，存入 `<workspace>/stitch-exports/`；
5. 若只需快速预览，提示用户可用 `npx @_davideast/stitch-mcp serve -p <project-id>` 本地预览。

**MCP 客户端参考配置（可在交付文档中供用户按需开启）**：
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

---

## 3. 引擎 B：单文件高保真可交互 HTML 原型规范（Fallback / 面试演示首选）

当未接入 Stitch MCP，或用户希望交付**零环境依赖、双击浏览器即可点击演示**的高保真原型时，生成单个自包含文件 `<workspace>/prototype.html`：

### 硬性工程契约
1. **零外部运行时依赖**：所有 CSS 与原生 Vanilla JS 内联在单个 `.html` 文件中；不依赖构建工具、本地后端、登录态或不可达的外部 CDN JS（系统 CJK 字体栈即可优雅降级）。
2. **100% 映射 `03-DESIGN.md` Token**：在 `:root { ... }` 中完整声明 `03-DESIGN.md` 的颜色、字体、圆角、阴影变量，禁止在正文中随意硬编码偏离规范的颜色。
3. **内置「原型状态与视口演示条」（Prototype Control Bar）**：
   - 在顶部或左下角提供一个克制、可折叠的演示切换栏，允许评审者/面试官一键切换并检验全部已建模状态：
     - `正常态` / `空态` / `AI 流式运行态` / `AI 低置信度复核态` / `异常报错态`
   - 切换状态时页面真实重绘对应 UI，而不只是弹出一段文字。
4. **核心交互必须真正可操作**：
   - 导航/标签页切换、搜索与筛选联动、点击列表行展开右侧详情/溯源抽屉、人工复核修改结论并即时更新状态与指标计数、新建任务抽屉含表单校验与提交反馈；
   - 超出原型边界的按钮（如“导出到生产 CI”、“对接企业微信告警”）点击时显示清晰的**系统边界说明 Toast**，严禁空点击或 `href="#"` 死链。
5. **无障碍与响应式**：
   - 语义化标签（`<header>`, `<nav>`, `<main>`, `<aside>`, `<button>`, `<dialog>` 或 `role="dialog"`）；
   - 抽屉/弹窗支持 `Escape` 关闭并恢复焦点；
   - 支持 `@media (prefers-reduced-motion: reduce)`；
   - 必须编写明确的窄屏宽度断点（如 `@media (max-width: 768px)` 或 `max-width: 960px`），桌面（1440px）与移动端（390px）均无横向页面溢出；移动端表单输入框字号 `>= 16px`、触控按钮 `>= 44px`。
   - 严禁重复 `id` 属性或外部 CDN CSS/JS 链接（`<link href="https://...">` / `<script src="https://...">`）。

---

## 4. Phase 5 自动验收与人工核查清单

生成完成后必须执行：
1. 运行 `python <skill-dir>/scripts/validate_design_md.py <workspace>/03-DESIGN.md`；
2. 运行 `python <skill-dir>/scripts/audit_prototype_html.py <workspace>/prototype.html`；
3. 若本机安装了 Node.js，建议抽取内联 `<script>` 执行 `node --check` 确认零 JS 语法错误；
4. 对照 `01-discovery-prd.md` 检查每个 P0 需求与边界异常是否已落实；
5. 若本地有浏览器能力，截图核对桌面端与移动端视觉层级；若无浏览器能力，**诚实声明“未进行真机视觉截图验证”**。
