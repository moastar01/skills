# mac-appstore-screenshots

**中文简介**：这个 skill 帮 Mac 独立开发者做出符合 Apple 规格、能讲清楚产品价值的 Mac App Store 截图。内容包括官方尺寸与数量、macOS 截屏方法、Mac 特有的构图、标题文案、多语言版本，以及一个用 Pillow 把原始截图合成为成品的脚本，支持中日韩、阿拉伯文等文字和按语言批量导出。

**English summary**: A practical workflow for Mac App Store screenshots: Apple's accepted Mac sizes and counts, clean capture on macOS, Mac-specific layouts (framed window, menu bar apps, full desktop), headline copy, per-locale variants, and a Pillow script that frames raw captures and batch-exports localized screenshots, with an upload checklist.

## 使用方法 / How to use

**安装 / Install**：把整个 `mac-appstore-screenshots/` 文件夹复制到所用工具的 skills 目录（例如 Cursor、Claude Code、Codex 各自的 skills 文件夹），保持 `SKILL.md` 和 `scripts/` 在同一文件夹里。
Copy the whole `mac-appstore-screenshots/` folder into your tool's skills directory, keeping `SKILL.md` and `scripts/` together.

**触发示例 / Example prompts**
- 「帮我规划 Tuckivo 的 Mac App Store 截图，一共 5 张，给出每张的标题和构图。」
- 「把这几张窗口截图做成 2880×1800 的商店截图，并导出简体中文、英文、日文、德文、阿拉伯文版本。」
- 「检查这个文件夹里的截图能不能上传到 Mac App Store。」
- "Plan 5 Mac App Store screenshots for my menu bar app, with headlines and layouts."
- "Turn these raw window captures into localized 2880x1800 Mac App Store screenshots for zh-Hans, en, ja, de and ar."

**输入 / Inputs**：应用名称与主要功能、原始截图（最好是 Retina 窗口截图）、语言列表、品牌色或风格。
App name and key features, raw captures (Retina window captures preferred), target locales, brand colors or style.

**输出 / Outputs**：截图规划表（顺序、卖点、构图、各语言标题）、按语言分文件夹的成品图、尺寸/格式/透明通道检查结果和上传前清单。
A screenshot plan (order, benefit, layout, headlines per locale), finished images in per-locale folders, size/format/alpha check results, and an upload checklist.

## 最快上手 / Quick start

```bash
python3 -m pip install Pillow            # macOS 另需 / also on macOS: brew install fribidi
python3 scripts/compose_mac_screenshot.py --batch templates/shots.csv --out-dir out/   # 自带示例图，5 种语言 / sample image, 5 locales
python3 scripts/compose_mac_screenshot.py --check out/*/*.png
```

换成自己的截图：改 `templates/shots.csv` 的 `input` 和 `headline` 列。/ For your own app, edit the `input` and `headline` columns.

## 文件 / Files

| 文件 | 说明 / Description |
|---|---|
| `SKILL.md` | 完整流程、规格、构图、文案、多语言、检查清单 / full workflow |
| `README.md` | 本说明 / this file |
| `scripts/compose_mac_screenshot.py` | 合成与检查脚本（Python 3.9+，Pillow） / compose and check script |
| `templates/shots.csv` | 批量导出的 CSV 模板（zh-Hans、en-US、ja、de-DE、ar-SA） / batch CSV template |
| `templates/raw/window_alpha.png` | 示例窗口截图（假界面，带透明阴影边），用来试跑 / sample window capture for a dry run |

## 运行脚本 / Running the script

```bash
python3 -m pip install Pillow
# macOS：阿拉伯/希伯来/泰/印地文需要 FriBiDi 才能正确排版 / needed for Arabic, Hebrew, Thai, Devanagari shaping
brew install fribidi

# 单张 / single image
python3 scripts/compose_mac_screenshot.py --input raw/window.png --locale zh-Hans \
  --headline "三秒找回复制过的内容" --subtitle "文字、图片、文件都在手边" \
  --size 2880x1800 --layout top --theme light --out out/zh-Hans/01.png

# 批量，多语言（自带示例图，可直接试跑）/ batch, multiple locales (sample image included, runs as-is)
python3 scripts/compose_mac_screenshot.py --batch templates/shots.csv --out-dir out/

# 检查成品 / check finished images
python3 scripts/compose_mac_screenshot.py --check out/*/*.png

# 查看自动选用的字体和 raqm 是否可用 / show chosen fonts and raqm status
python3 scripts/compose_mac_screenshot.py --list-fonts
```

- 输出尺寸只能是 Apple 接受的 Mac 尺寸：1280x800、1440x900、2560x1600、2880x1800（默认 2880x1800）。
- 版式 `--layout`：`top`（标题在上）、`bottom`（标题在下）、`bleed`（整屏铺满）、`menubar`（菜单栏应用）。
- 主题 `--theme`：`light`、`dark`、`blue`、`warm`、`green`；也可用 `--bg`、`--bg2` 自定义渐变色。
- 输出为不带透明通道的 RGB PNG（文件名以 .jpg 结尾时为 JPEG）。
- 生成新的示例图 / make another sample: `python3 scripts/compose_mac_screenshot.py --make-sample raw/window_alpha.png`
- 全部参数见 `python3 scripts/compose_mac_screenshot.py --help`。
