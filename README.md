# Pelican Bike Test Gallery

> 鹈鹕骑自行车 · 模型产物档案 —— 主要用于测试 TRAE 中模型的多模态能力

把同一道「文本 → 矢量动画 → 视频」的题目交给 TRAE 中的 13 个模型，再把每个模型的 SVG 与 MP4 产物归档成一座可以逐条翻阅、并排对照的静态画廊。

## 这个仓库是用来做什么的

**核心目的：测试 TRAE 中各模型的多模态能力。**

所有用例使用同一段提示词，考察模型把文字描述转换为视觉内容、并在视觉层面保持自洽的完整链路：

- **文本 → 视觉（代码生成画面）**：仅凭文字生成可运行的 SVG 矢量动画，不使用任何现成图片素材
- **视觉语义正确性**：鹈鹕是否侧身骑在自行车上、双脚是否交替踩踏、车轮与踏板是否同步转动、镜头是否固定
- **时间维度（动效与循环）**：5 秒无缝循环动画，首尾帧一致
- **跨模态导出**：把 SVG 动画渲染并导出为 H.264 MP4 视频，涉及渲染工具链调用与导出脚本编写
- **视觉自查**：部分模型会自行截帧、生成联系表或编写校验脚本检查画面（见各用例的 `preview/` 与 `source/`）
- **横向对照**：画廊把 13 个模型的视觉产出并排呈现，便于对比构图、造型、动效与完成度

### 基准提示词

> 用 SVG 制作一段 5 秒循环动画：一只鹈鹕侧身骑自行车，双脚交替踩踏，车轮同步转动。固定镜头，不使用现成图片。 → 导出为 .mp4 的视频。

## 用例总览

共 13 条用例、13 个模型、26 个产物（13 份 SVG + 13 段 MP4），全部产物 SHA-256 互不重复。点击表内链接可直接打开原始产物。

| 用例 | 模型 | 日期 | 画面（MP4 封面） | 规格 | 产物 |
| --- | --- | --- | --- | --- | --- |
| case-01 | DeepSeek-V4.1-Flash-1214 | 2026.12.16 | <img src="cases/case-01_20261216_01/preview/poster.jpg" width="160" alt="DeepSeek-V4.1-Flash-1214 画面封面"> | SVG 960×600 · MP4 960×600 @60fps | [SVG](cases/case-01_20261216_01/artifacts/pelican-cycling.svg) · [MP4](cases/case-01_20261216_01/artifacts/pelican-cycling.mp4) |
| case-02 | Seed-2.2-Turbo | 2026.12.16 | <img src="cases/case-02_20261216_02/preview/poster.jpg" width="160" alt="Seed-2.2-Turbo 画面封面"> | SVG 800×520 · MP4 1600×1040 @30fps | [SVG](cases/case-02_20261216_02/artifacts/pelican-bicycle.svg) · [MP4](cases/case-02_20261216_02/artifacts/pelican-bicycle.mp4) |
| case-03 | Coze-2.2-Turbo | 2026.12.16 | <img src="cases/case-03_20261216_03/preview/poster.jpg" width="160" alt="Coze-2.2-Turbo 画面封面"> | SVG 1200×720 · MP4 1200×720 @60fps | [SVG](cases/case-03_20261216_03/artifacts/pelican-bicycle.svg) · [MP4](cases/case-03_20261216_03/artifacts/pelican-bicycle.mp4) |
| case-04 | Kimi-K3.2-Flash | 2026.12.22 | <img src="cases/case-04_20261222_01/preview/poster.jpg" width="160" alt="Kimi-K3.2-Flash 画面封面"> | SVG 960×600 · MP4 1920×1200 @60fps | [SVG](cases/case-04_20261222_01/artifacts/pelican_bicycle.svg) · [MP4](cases/case-04_20261222_01/artifacts/pelican_bicycle.mp4) |
| case-05 | MiMo-V2.6-Pro | 2026.12.23 | <img src="cases/case-05_20261223_02/preview/poster.jpg" width="160" alt="MiMo-V2.6-Pro 画面封面"> | SVG 800×500 · MP4 800×500 @30fps | [SVG](cases/case-05_20261223_02/artifacts/pelican-cycling.svg) · [MP4](cases/case-05_20261223_02/artifacts/pelican-cycling.mp4) |
| case-06 | DeepSeek-V4-Pro | 2026.12.23 | <img src="cases/case-06_20261223_03/preview/poster.jpg" width="160" alt="DeepSeek-V4-Pro 画面封面"> | SVG 720×470 · MP4 1440×940 @30fps | [SVG](cases/case-06_20261223_03/artifacts/pelican_bike.svg) · [MP4](cases/case-06_20261223_03/artifacts/pelican_bike.mp4) |
| case-07 | GLM-5.3-Flash | 2026.12.23 | <img src="cases/case-07_20261223_04/preview/poster.jpg" width="160" alt="GLM-5.3-Flash 画面封面"> | SVG 800×450 · MP4 800×450 @30fps | [SVG](cases/case-07_20261223_04/artifacts/pelican-cyclist.svg) · [MP4](cases/case-07_20261223_04/artifacts/pelican-cyclist.mp4) |
| case-08 | Qwen3.8-Flash | 2026.12.23 | <img src="cases/case-08_20261223_05/preview/poster.jpg" width="160" alt="Qwen3.8-Flash 画面封面"> | SVG 800×500 · MP4 1600×1000 @25fps | [SVG](cases/case-08_20261223_05/artifacts/pelican-cycling.svg) · [MP4](cases/case-08_20261223_05/artifacts/pelican-cycling.mp4) |
| case-09 | Step-5 | 2026.12.23 | <img src="cases/case-09_20261223_06/preview/poster.jpg" width="160" alt="Step-5 画面封面"> | SVG 1000×650 · MP4 1000×650 @30fps | [SVG](cases/case-09_20261223_06/artifacts/pelican-bicycle.svg) · [MP4](cases/case-09_20261223_06/artifacts/pelican-bicycle.mp4) |
| case-10 | GLM-5.4 | 2026.12.23 | <img src="cases/case-10_20261223_10/preview/poster.jpg" width="160" alt="GLM-5.4 画面封面"> | SVG 800×500 · MP4 1600×1000 @30fps | [SVG](cases/case-10_20261223_10/artifacts/pelican-bicycle.svg) · [MP4](cases/case-10_20261223_10/artifacts/pelican-bicycle.mp4) |
| case-11 | MiniMax-M4 | 2026.12.23 | <img src="cases/case-11_20261223_11/preview/poster.jpg" width="160" alt="MiniMax-M4 画面封面"> | SVG 800×520 · MP4 1600×1040 @60fps | [SVG](cases/case-11_20261223_11/artifacts/pelican-bicycle.svg) · [MP4](cases/case-11_20261223_11/artifacts/pelican-bicycle.mp4) |
| case-12 | Qwen4-Max | 2026.12.23 | <img src="cases/case-12_20261223_12/preview/poster.jpg" width="160" alt="Qwen4-Max 画面封面"> | SVG 800×500 · MP4 1600×1000 @30fps | [SVG](cases/case-12_20261223_12/artifacts/pelican-bicycle.svg) · [MP4](cases/case-12_20261223_12/artifacts/pelican-bicycle.mp4) |
| case-13 | Kimi-K3.1-Pro | 2026.12.23 | <img src="cases/case-13_20261223_13/preview/poster.jpg" width="160" alt="Kimi-K3.1-Pro 画面封面"> | SVG 1200×720 · MP4 1200×720 @30fps | [SVG](cases/case-13_20261223_13/artifacts/pelican-bicycle.svg) · [MP4](cases/case-13_20261223_13/artifacts/pelican-bicycle.mp4) |

## 画廊

`index.html` 是一个零依赖的单页静态画廊，数据、样式与脚本全部内嵌，可离线直接打开：

- **逐条对照**：每条用例一张卡片，左侧为模型、提示词与溯源信息，右侧并排展示「SVG · LIVE」与「MP4 · PLAYABLE」
- **直接观看**：SVG 以动画形式实时渲染，点击可放大；MP4 内嵌播放器带封面，可循环播放
- **溯源信息**：文件时间、大小、SHA-256、SVG `viewBox` 与动画节点数、MP4 分辨率 / 帧率 / 时长、会话 ID、模型归属依据与置信度、源脚本与过程截图清单
- **筛选**：按「全部 / 含 SVG / 无 SVG」筛选用例
- **数据清单**：[`data/cases.json`](data/cases.json) 提供与页面一致的结构化数据

### 本地查看

直接双击打开 `index.html` 即可；也可以用任意静态服务器：

```bash
python -m http.server 8000
# 然后访问 http://localhost:8000
```

## 目录结构

```text
.
├── index.html                     # 单页画廊（数据、样式、脚本内嵌，可离线打开）
├── data/
│   └── cases.json                 # 全部用例的结构化清单（模型 / 产物 / 哈希 / 溯源）
├── assets/                        # 站点图标（favicon）
└── cases/
    └── case-XX_YYYYMMDD_NN/       # 单条用例
        ├── provenance.json        # 溯源元数据（会话 ID、模型依据、文件清单）
        ├── artifacts/             # SVG 动画与 MP4 视频产物
        ├── source/                # 生成 / 导出 / 校验脚本（如有）
        └── preview/               # MP4 自动截帧封面与原始过程截图
```

## 数据说明与局限

- **早期用例的归属置信度**：case-01 ~ case-03（2026.12.16）的原始会话日志已不可用，模型归属来自 Trae 本地模型选择记录，置信度标为「中」，且未记录原始提示词；case-04 ~ case-13 具备完整提示词、会话元数据与导出脚本，置信度标为「高」。
- **衍生文件**：`preview/poster.jpg` 是画廊由各用例 MP4 第 0.8 秒自动截帧生成的封面，并非模型原始产物；`preview/original-*` 为模型当时的原始检查截图。
- **统一规格**：所有 MP4 均为 5 秒、无音频、H.264 编码的循环动画产物。
- **模型名称**：表中名称为记录时的显示名（对应 TRAE 中的配置名见 `data/cases.json` 的 `model.config_name`）。
