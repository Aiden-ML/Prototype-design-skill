# Phase 3 参考：美学探索、Design DNA 与中文增强版 `DESIGN.md`

> 仅在执行 **Phase 3** 时读取。综合吸收 **Design DNA（三维度量化）**、**多方向并排对比** 与 **Google Stitch `DESIGN.md`（CJK 中文排版增强）** 的核心方法论，彻底消除“千篇一律 AI 塑料感”。

---

## 1. 设计原则：用 Design DNA 替代空泛形容词

禁止只写“现代、简约、科技感、高级感”。每个设计方向必须落到三个可度量/可执行的维度：

1. **Design System（可度量 Token）**：精确 Hex 色值（背景 / 表面 / 边框 / 主文字 / 次文字 / 主强调色 / 语义状态色）、中英文字体栈、字阶、间距基准（4px/8px）、圆角策略、阴影层次。
2. **Design Style（质性气质与版式）**：一句话设计北极星、信息密度（高密度专业工具 vs 宽裕呼吸感编辑风）、表面材质（扁平细线 / 纸感暖灰 / 精密仪表盘）、克制策略。
3. **Visual Effects（克制动效与反馈）**：状态切换过渡时长（150ms～220ms `cubic-bezier(0.2, 0, 0, 1)`）、AI 流式指示器样式、Hover/Focus 明确反馈，严格遵守 `prefers-reduced-motion`。

---

## 2. Anti-Slop 红线清单（严禁出现的 AI 塑料感反模式）

在制定方案和生成 `DESIGN.md` 时，**必须显式列入并规避以下反模式**：
- ❌ **无脑紫蓝渐变 + 霓虹发光暗黑风**（除非是明确的游戏/音视频/创意特效类产品）；
- ❌ **把一切都塞进同尺寸圆角大白卡片 + 过重投影**（善用 1px 细分割线、清晰排版层级与留白区分信息）；
- ❌ **工具工作台顶部放无意义的营销标语大 Banner**（挤占首屏核心工作区）；
- ❌ **纯靠颜色区分状态**（必须搭配文字标签、图标或底纹，保证色弱可辨识）；
- ❌ **装饰性假 KPI 或无来源的浮动徽章**（每个指标必须对应真实业务含义与对比基线）；
- ❌ **中文字体照搬英文字距与超紧行高**（中文正文必须遵守下方 CJK 排版规范）。

---

## 3. 中文（CJK）UI 排版增强规范

Google Stitch 原生 `DESIGN.md` 面向拉丁字母，生成中文界面常出现字重发虚、行距挤成一团、中英数字不对齐等问题。中文项目强制采用以下参数：

- **推荐字体栈**：
  - 无衬线 UI 主体：`"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", "Inter", system-ui, sans-serif`
  - 数据/代码/等宽数字：`"JetBrains Mono", "SFMono-Regular", Consolas, monospace` + CSS 强制 `font-variant-numeric: tabular-nums;`（让指标、百分比、耗时上下严格对齐）
- **字阶与行高**：
  - 中文正文不小于 `14px`（高密度表格最小 `13px`，辅助标签最小 `12px`）
  - 中文正文行高 `1.6～1.7`（高于英文的 `1.4～1.5`），标题行高 `1.25～1.35`
  - **禁止中文标题使用负 `letter-spacing`**（英文常用 `-0.03em`，但中文用负字距会导致笔画粘连；中文正文 `0em`，大标题 `0～0.01em`，标签可微调 `0.02em`）
- **中英混排节奏**：按钮/标签保持简短动宾结构（2～6 字），长数字与单位保留清晰视觉间隔。

---

## 4. 常见高水准风格原型库（供 Phase 3 生成 2～3 套差异化对比）

根据产品品类挑出 **2～3 个反差明显** 的方向做并排方案卡：

| 风格原型 | 适用产品 | 色彩基调 | 排版与表面气质 |
| :--- | :--- | :--- | :--- |
| **A. 精密编辑纸感（Editorial Precision）** | AI 评测工作台、研发协同、知识库、专业 B 端 | 暖白底 `#FAF9F6` + 纯白面板 `#FFFFFF` + 炭黑字 `#18181B` + 钴蓝/深青强调 `#1D4ED8` / `#0F766E` | 1px 精致细线边框、极轻投影、等宽数据对齐、高信噪比、克制稳重 |
| **B. 瑞士网格高密度（Swiss Utility）** | 监控面板、数据标注、运营后台、Prompt 实验室 | 冷灰底 `#F4F5F7` + 亮白工作区 `#FFFFFF` + 墨黑 `#111827` + 信号橙/朱红主行动色 `#EA580C` | 强网格对齐、小圆角（`4px～6px`）、结构化表格优先、极致操作效率 |
| **C. 深岩专业终端（Obsidian Studio）** | 开发者 IDE 插件、Agent 链路追踪、代码审查工具 | 深岩灰 `#0F1115` + 层级面 `#161920` + 浅灰字 `#E5E7EB` + 翠绿/琥珀状态色 `#10B981` | 拒绝荧光紫霓虹；用明度阶梯和 `1px rgba(255,255,255,0.08)` 勾勒层次 |
| **D. 温润消费级（Warm Humanist）** | C 端 AI 助手、教育/健康/效率移动端 App | 象牙暖白 `#FDFBF7` + 柔和卡片 `#F5F1E8` + 深褐炭 `#26211D` + 鼠尾草绿/陶土色 `#2E6F5E` | 较大圆角（`12px～16px`）、宽裕呼吸感留白、亲和自然 |

---

## 5. `03-DESIGN.md` 标准模板（兼容 Google Stitch 与本地校验脚本）

> 下方一级/二级章节标题与 `scripts/validate_design_md.py` 校验规则对齐，生成时请保留完整章节结构。

```markdown
# DESIGN.md — <产品名称> 设计系统

## 1. Visual North Star
- **Direction Name**: <风格方向名称>
- **North Star**: <一句话视觉北极星：定义画面第一眼气质、核心主角与克制原则>
- **Target Surface**: <Web Desktop Workbench / Mobile App / Responsive Desktop + Mobile>
- **Direction Comparison（可选，无人值守模式必填）**：简述对比的 2～3 个候选风格方向及最终选定当前方向的业务理由。

## 2. Color Palette
| Semantic Role | Hex | Usage |
| :--- | :--- | :--- |
| Background | `#FAF9F6` | 页面主画布底色 |
| Surface | `#FFFFFF` | 内容面板、抽屉、主表格表面 |
| Surface Subtle | `#F3F2EE` | 次级工具条、表头、选中底色 |
| Border | `#E4E2DC` | 1px 结构分割线与输入框边框 |
| Text Primary | `#18181B` | 标题、正文与核心数值（与 Background 对比度 ≥ 12:1） |
| Text Secondary | `#52525B` | 说明文案、表头、时间戳（对比度 ≥ 5.5:1） |
| Accent Primary | `#0F766E` | 主 CTA 按钮（与 `#FFFFFF` 白字对比度 ≥ 4.5:1）、激活导航与焦点 |
| Accent Soft | `#CCFBF1` | 选中高亮背景、轻量提示底色 |
| Semantic Success | `#15803D` | 通过、已确认、正向提升 |
| Semantic Warning | `#B45309` | AI 低置信度、待人工复核、注意阈值 |
| Semantic Danger | `#B91C1C` | 评测失败、报错、阻断风险 |

## 3. Typography & CJK Rules
- **Sans Font Stack**: `"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", "Inter", system-ui, sans-serif`
- **Mono Font Stack**: `"JetBrains Mono", "SFMono-Regular", Consolas, monospace`
- **Tabular Numerals**: `font-variant-numeric: tabular-nums`（所有指标、评分、百分比、耗时强制开启）
- **Type Scale**:
  - Page Title: Desktop `20px` / Mobile `18px` / weight `600` / line-height `1.3` / letter-spacing `0`
  - Section Title: `15px` / weight `600` / line-height `1.4` / letter-spacing `0`
  - Body: `14px`（移动端输入框 `>= 16px` 防 iOS 缩放）/ weight `400` / line-height `1.65` / letter-spacing `0`
  - Table / Compact: `13px` / weight `400` / line-height `1.5`
  - Caption / Badge: `12px` / weight `500` / line-height `1.4` / letter-spacing `0.02em`
- **CJK Constraints**: 禁用中文负字距；正文行高不低于 `1.6`；状态与指标始终做到“标签+数值”双表达。

## 4. Layout, Spacing & Elevation
- **Base Grid**: `4px` 基准单位（常用间距 `8 / 12 / 16 / 24 / 32px`）
- **Shell Structure**:
  - Desktop (`>= 768px`): <说明导航宽、顶栏高、内容区最大宽或双栏结构>
  - Mobile (`< 768px`): <说明底部导航/抽屉折叠策略、44px 触控热区与安全区预留>
- **Border Radius**: 按钮/输入框 `6px`、面板/抽屉 `10px`、徽标 `9999px`（或小圆角 `4px`）
- **Elevation**: 以 `1px solid var(--border)` 为主分层，仅浮层/抽屉使用轻柔扩散阴影 `0 8px 24px rgba(24, 24, 27, 0.08)`

## 5. Component & AI Interaction Patterns
- **Primary Button**: 实心 Accent Primary，清晰 `:focus-visible` 外描边
- **AI Streaming Indicator**: 轻量脉冲点 + 明确阶段文案 + “停止”操作
- **AI Confidence & Citation**: 高置信（绿标）、待复核（琥珀标+边框高亮），点击展开原文/评判依据
- **Motion**: 统一 `180ms cubic-bezier(0.2, 0, 0, 1)`，支持 `@media (prefers-reduced-motion: reduce)`

## 6. Anti-Slop Rules
- 禁止使用蓝紫霓虹渐变背景或发光卡片边框。
- 禁止在工具型工作台首屏堆砌营销标语大 Hero。
- 禁止使用 `Lorem ipsum` 或无意义占位数据。
- 禁止仅靠红绿色点区分状态，必须附带文字标签或图标。
- 禁止出现无法响应点击的死按钮。
```
