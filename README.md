# youtube-link-to-cards

将 YouTube 视频链接拆解为 6–10 张小红书 3:4 竖屏可视化卡片（`1080×1440 px`）、一篇 600–800 字第一人称中文总结，以及可浏览预览页和下载包的 Agent Skill。

## 目录结构

```text
youtube-link-to-cards/
├── SKILL.md                  # Skill 核心指令与两阶段工作流
├── agents/
│   └── openai.yaml           # Skill 展示名与默认提示词配置
├── scripts/
│   └── package_cards.py      # 卡片预览页生成与 ZIP 打包脚本（纯标准库）
└── tests/
    └── test_package_cards.py # 打包脚本单元测试
```

## 工作流程

1. **阶段一（结构确认）**：解析 YouTube URL、提取标题/封面/字幕，输出 6–10 张卡片的文字结构草案与总结方向，等待用户明确确认。
2. **阶段二（生成交付）**：按确认结构生成 `01-cover.png`、`02-card.png` … 卡片图片与 `summary.md` / `structure.md`，并调用打包脚本输出预览页与 `.zip` 下载包。

> 说明：本 Skill 本身不绑定固定插件，YouTube 字幕提取与图片生成依赖宿主 Agent 当前环境中可用的工具。

## 打包脚本用法

```bash
python3 scripts/package_cards.py \
  --input-dir /path/to/cards \
  --output /path/to/cards.zip
```

- 默认仅在 `--input-dir` 中不存在 `index.html` 时生成轻量预览页，不会覆写已有的自定义 `index.html`。
- 如需强制用默认模板覆写 `index.html`，可附加 `--overwrite-preview`。
- 打包内容包括按编号排序的卡片图片（`01-*.png` 等），以及目录中已存在的 `index.html`、`summary.md`、`structure.md`。

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```
