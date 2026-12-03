# DESIGN.md — EvalLens 大模型评测工作台设计系统

## 1. Visual North Star
- **Direction Name**: Editorial Precision（精密编辑纸感工作台）
- **North Star**: 像一份精密校准的中文评测实验报告——以暖白纸感画布与 1px 结构细线承载高密度数据，把唯一视觉焦点留给“退化差异与人工复核裁决”，克制冷静、零装饰噪音。
- **Target Surface**: Web Desktop Workbench (1440px primary, responsive down to 768px)

## 2. Color Palette
| Semantic Role | Hex | Usage |
| :--- | :--- | :--- |
| Background | `#FAF9F6` | 页面主画布暖白底色，长时间排查 Bad Case 不刺眼 |
| Surface | `#FFFFFF` | 指标条、主数据表、右侧复核抽屉与弹窗表面 |
| Surface Subtle | `#F3F2EE` | 左侧导航栏、表头、筛选胶囊底色与对比块背景 |
| Border | `#E4E2DC` | 1px 结构分割线、表格行分隔与输入框描边 |
| Text Primary | `#18181B` | 标题、样本正文、核心数值（与 Background 对比度 ≥ 16:1） |
| Text Secondary | `#52525B` | 表头、辅助说明、时间戳、次级标签（对比度 ≥ 7.3:1） |
| Accent Primary | `#0F766E` | 主行动按钮、当前导航激活态、焦点描边与进度条 |
| Accent Soft | `#CCFBF1` | 选中行底色、轻提示与主动筛选激活底色 |
| Semantic Success | `#15803D` | 评测通过、正向提升、已人工确认 |
| Semantic Warning | `#B45309` | AI 低置信度（<75%）、待人工复核警示 |
| Semantic Danger | `#B91C1C` | 严重退化、幻觉阻断、API 限流报错 |

## 3. Typography & CJK Rules
- **Sans Font Stack**: `"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", "Inter", system-ui, sans-serif`
- **Mono Font Stack**: `"JetBrains Mono", "SFMono-Regular", Consolas, monospace`
- **Tabular Numerals**: `font-variant-numeric: tabular-nums`（强制用于通过率、得分、置信度、Token 成本与样本 ID 对齐）
- **Type Scale**:
  - Page Title: `19px` / weight `600` / line-height `1.3` / letter-spacing `0`
  - KPI Value: `24px` / weight `600` / line-height `1.2` / `tabular-nums`
  - Section Title: `15px` / weight `600` / line-height `1.4` / letter-spacing `0`
  - Body: `14px` / weight `400` / line-height `1.65` / letter-spacing `0`
  - Table Cell: `13px` / weight `400` / line-height `1.55`
  - Badge / Caption: `12px` / weight `500` / line-height `1.4` / letter-spacing `0.02em`
- **CJK Constraints**: 严禁对中文正文或标题使用负 `letter-spacing`；中文段落行高固定 `1.65`，确保长段 Judge 评判依据易读不粘连。

## 4. Layout, Spacing & Elevation
- **Base Grid**: `4px` 基准单位（模块内边距 `16px / 20px`，区块间距 `16px / 24px`）
- **Shell Structure**: 顶栏 `56px` + 左侧导航 `220px`（窄屏折叠为顶部横排导航）+ 主画布自适应最大宽 `1280px` + 右侧滑出抽屉 `480px`
- **Border Radius**: 按钮/输入框 `6px`、面板与表格容器 `10px`、状态徽标 `9999px`
- **Elevation**: 静态面板完全依靠 `1px solid #E4E2DC` 分层（无冗余投影）；仅右侧滑出抽屉与 Toast 使用轻投影 `0 12px 32px rgba(24, 24, 27, 0.10)`

## 5. Component & AI Interaction Patterns
- **Primary Button**: 实心 `#0F766E` 配纯白字，Hover `#115E59`，`:focus-visible` `2px` 清晰外描边
- **AI Low-Confidence Highlight**: 置信度 < 75% 的样本行带 `3px solid #B45309` 左引导条与文字徽标“待人工复核”
- **AI Streaming Progress**: 顶置轻量运行态面板，展示阶段步骤（生成回答 → Judge 打分 → 归因聚类）、实时进度条与“停止评测”按钮
- **Motion**: 所有抽屉与状态切换统一 `180ms cubic-bezier(0.2, 0, 0, 1)`，严格响应 `@media (prefers-reduced-motion: reduce)`

## 6. Anti-Slop Rules
- 禁止使用蓝紫霓虹渐变背景、发光边框或暗黑科技风装饰特效。
- 禁止在工作台首屏堆砌营销标语大 Hero Banner，首屏第一眼即呈现核心 KPI 与 Bad Case 列表。
- 禁止使用 `Lorem ipsum`、“测试数据1”等无意义占位文案，所有样本必须为真实中文评测语料。
- 禁止仅靠红绿圆点表达评测结果，必须同步提供中文语义标签与数值对比。
- 禁止存在点击无反应的死按钮，所有超出原型范围的后端能力须展示清晰边界说明提示。
