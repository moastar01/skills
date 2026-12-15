# app-store-localization

**简介**：这个 skill 把一个 Mac / iOS 应用的本地化从头做到尾：选语言 → 翻译应用内字符串 → 按语言写商店元数据并校验上限 → 分语言关键词 → 分语言截图和预览视频 → 上线前 QA。适合独立开发者和小团队，尤其是以中文为源语言、想把应用推向多个 App Store 地区的开发者。

**About**: An end-to-end workflow for localizing a Mac/iOS app and its App Store presence: choose languages, translate in-app strings with String Catalogs, write and validate per-locale store metadata, plan per-locale keywords, prepare localized screenshots and preview videos, and run a pre-release QA pass. Built for indie developers and small teams, especially those writing in Chinese first and expanding to many storefronts.

## 使用方法 / How to use

**安装 / Install**
- 把整个 `app-store-localization/` 文件夹复制到所用工具的 skills 目录，例如 `~/.cursor/skills/`、项目里的 `.cursor/skills/`，或其他支持 SKILL.md 的工具对应的 skills 目录。
- Copy the whole `app-store-localization/` folder into your tool's skills directory, e.g. `~/.cursor/skills/` or `.cursor/skills/` in a project.

**示例指令 / Example prompts**
- 「把我的 Mac 应用本地化成英语、日语、德语和阿拉伯语，应用内字符串和商店页都要，最后给我一份 QA 清单。」
- 「帮我写日语和繁体中文的 App Store 名称、副标题、关键词和描述，并检查字数。」
- 「检查一下 metadata.csv 里各语言的商店文案有没有超限。」
- "Localize my Mac app into Japanese, German and Arabic, including App Store metadata, and validate the character and byte limits."
- "Write per-locale App Store keywords for zh-Hant and ko, and check them with the validator."

**输入 / Inputs**：应用介绍和源语言、目标语言或地区、Xcode 工程或导出的 `.xcstrings` / `.xcloc`、需要校验的元数据文件（CSV 或 JSON）。
**Inputs**: app description and source language, target languages or regions, the Xcode project or exported `.xcstrings` / `.xcloc`, and a metadata file (CSV or JSON) to validate.

**输出 / Outputs**：语言选择建议、应用内翻译方案、各语言商店元数据（附字符数 / 字节数）、校验报告、分语言截图与预览视频清单、QA 清单。
**Outputs**: language recommendations, in-app translation plan, per-locale store metadata with character/byte counts, a validation report, localized screenshot and preview checklists, and a QA checklist.

## 最快上手 / Quick start

1. 复制 `templates/metadata.template.csv`，填源语言那一行；locale 用 App Store Connect 短代码（`en-US`、`zh-Hant`、`de-DE`、`ar-SA`…）。/ Copy the template and fill your source-language row; use ASC shortcodes for locales.
2. 让 agent 逐语言改写其余各行（关键词按当地搜索习惯重写）。/ Have the agent transcreate the other rows (rethink keywords per locale).
3. `python3 scripts/check_metadata.py my-metadata.csv --primary zh-Hans`，到 0 错误后粘贴进 App Store Connect。/ Validate until 0 errors, then paste into App Store Connect.

## 文件 / Files

| 文件 | 说明 / Description |
| --- | --- |
| `SKILL.md` | skill 正文（中文）/ main instructions (Chinese) |
| `scripts/check_metadata.py` | 校验各语言商店元数据的脚本 / metadata validator |
| `templates/metadata.template.csv` | 空白元数据表，一行一个语言 / blank metadata sheet, one row per locale |
| `templates/metadata.sample.csv` | 填好的示例（zh-Hans、en-US、ja、de-DE、ar-SA）/ filled sample |
| `templates/metadata.sample.json` | 同上，JSON 格式 / same sample in JSON |

## 运行脚本 / Running the script

需要 Python 3.8 或更高版本，只用标准库。macOS、Linux、Windows 都能运行。
Requires Python 3.8+ and only the standard library. Runs on macOS, Linux and Windows.

```bash
cd app-store-localization
python3 scripts/check_metadata.py templates/metadata.sample.json
python3 scripts/check_metadata.py templates/metadata.sample.csv --strict
python3 scripts/check_metadata.py my-metadata.csv --primary zh-Hans
python3 scripts/check_metadata.py my-metadata.json --json
```

- 检查：locale 短代码、名称 2–30 字符、副标题 ≤30、推广文本 ≤170、描述和新功能 ≤4000、关键词 ≤100 字节（UTF-8）且每个关键词多于两个字符，以及重复词、中文逗号、HTML、链接格式、占位符等。
- Checks: locale shortcodes, name 2–30 chars, subtitle ≤30, promotional text ≤170, description and What's New ≤4000, keywords ≤100 UTF-8 bytes with each keyword longer than two characters, plus duplicates, full-width commas, HTML, URL format, leftover placeholders, etc.
- 退出码 / Exit code：0 = 没有错误 / no errors；1 = 有错误（`--strict` 时警告也算）/ errors found (warnings too with `--strict`)；2 = 文件读不了或格式不对 / unreadable or malformed file.
- 示例文件的预期结果：0 个错误、0 个警告（只有关键词接近 100 字节的提示）。
- Expected result for the samples: 0 errors, 0 warnings (only info notes that some keyword lists are close to 100 bytes).

分语言预览视频的制作见同仓库的 [apple-style-promo-video](../apple-style-promo-video/SKILL.md) 第 11 节。
For localized preview videos, see section 11 of [apple-style-promo-video](../apple-style-promo-video/SKILL.md) in this repo.
