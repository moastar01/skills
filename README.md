# skills

个人整理的 AI Agent skill 合集（Cursor、Claude Code、Codex 等支持 SKILL.md 的工具可用）。每个子文件夹是一个 skill，入口文件是 `SKILL.md`，多数 skill 附带 `README.md`（中英双语简介与用法）、`scripts/` 和 `templates/`。

A personal collection of AI agent skills for tools that support the SKILL.md format (Cursor, Claude Code, Codex, etc.). Each subfolder is one skill, and its entry file is `SKILL.md`; most skills also include a `README.md` (bilingual intro and usage), `scripts/` and `templates/`.

**所有 skill 都支持多语言工作**：输出内容（文案、商店资料、截图、发布说明、图标旁的应用名等）都说明了如何按语言处理，附带的脚本也支持多种语言和非拉丁文字。

**Every skill supports multilingual work**: outputs such as copy, store metadata, screenshots, release notes and app names next to icons explain how to handle each locale, and the bundled scripts handle multiple locales and non-Latin scripts.

**怎么开始**：打开对应 skill 的 `SKILL.md` 或 `README.md`，开头的「最快上手 / Quick start」（`apple-style-promo-video` 按其第 1 节流程开始）给出最常用的几步和可直接运行的命令；附带脚本都支持 `--help`。

**Getting started**: each skill's `SKILL.md` / `README.md` opens with a "Quick start" section (for `apple-style-promo-video`, start from its section 1 workflow) with the most common steps and runnable commands; every bundled script supports `--help`.

## 包含的 skill / Included skills

| Skill | 说明 / Description |
| --- | --- |
| [`apple-style-promo-video`](apple-style-promo-video/SKILL.md) | Apple 风格高级产品宣传片的制作方法，支持多国语言 / 本地化版本。<br>How to make Apple-style premium product promo videos, with support for multilingual / localized versions. |
| [`app-release-notes`](app-release-notes/SKILL.md) | 把两个版本之间的 git 提交整理成面向用户的多语言发布说明：App Store「此版本的新增内容」、CHANGELOG、Sparkle、GitHub Releases 和更新帖，附生成与字数检查脚本。<br>Turn git commits between two releases into user-facing, multilingual release notes for App Store "What's New", CHANGELOG, Sparkle, GitHub Releases and update posts, with a generator and length checker. |
| [`app-store-localization`](app-store-localization/SKILL.md) | Mac / iOS 应用与 App Store 商店页的多语言本地化一条龙：选语言、String Catalog 与 XLIFF、复数、逐语言测试、分语言元数据与关键词、截图与预览、QA，附元数据校验脚本。<br>End-to-end localization of Mac / iOS apps and their App Store pages: choosing locales, String Catalogs and XLIFF, plurals, per-locale testing, metadata and keywords, screenshots and previews, QA, plus a metadata validator. |
| [`mac-appstore-screenshots`](mac-appstore-screenshots/SKILL.md) | Mac App Store 截图：Apple 接受的尺寸与数量、干净截屏、构图与标题文案、多语言版本和上传前检查，附批量合成脚本。<br>Mac App Store screenshots: accepted sizes and counts, clean captures, layouts and headline copy, per-locale variants and a pre-upload checklist, with a batch composition script. |
| [`mac-app-icon`](mac-app-icon/SKILL.md) | macOS 应用图标：Icon Composer 分层图标与传统 appiconset、各尺寸导出与校验、.icns、菜单栏模板图标、图标相关的审核问题，以及多语言下的图标文字与本地化应用名。<br>macOS app icons: Icon Composer layered icons and classic appiconsets, exporting and validating all sizes, .icns, menu bar template icons, icon-related review issues, and text-free icons plus localized app names for multilingual releases. |
| [`mac-menubar-app`](mac-menubar-app/SKILL.md) | macOS 菜单栏应用开发：MenuBarExtra 与 NSStatusItem、LSUIElement、登录项、沙盒权限、刘海遮挡、审核备注和多语言适配，附代码模板。<br>Building macOS menu bar apps: MenuBarExtra vs NSStatusItem, LSUIElement, login items, sandbox permissions, notch overlap, review notes and localization, with code templates. |
| [`china-appstore-launch`](china-appstore-launch/SKILL.md) | 中国大陆 App Store 上架合规：APP（ICP）备案号、开发者类型、中国区元数据、隐私与支持网址、内容与许可风险、拒审或下架处理，附检查脚本和中英文模板。<br>Mainland China App Store launch compliance: APP (ICP) filing number, developer type, China storefront metadata, privacy and support URLs, content and licence risks, handling rejections or takedowns, with a checker script and Chinese/English templates. |
| [`indie-launch-china`](indie-launch-china/SKILL.md) | 独立开发者发布计划：T-14 到 T+30 时间线，V2EX、少数派、小红书、即刻、B 站、X、Product Hunt 的做法与风险，press kit、优惠码、数据与复盘，附多语言模板。<br>Indie launch plan: a T-14 to T+30 timeline, tactics and risks for V2EX, sspai, Xiaohongshu, Jike, Bilibili, X and Product Hunt, press kit, offer codes, metrics and retrospective, with multilingual templates. |

## 安装 / How to install

把需要的 skill 文件夹整个复制到所用工具的 skills 目录，例如：

Copy the whole folder of the skill you want into the skills directory of your tool, for example:

```bash
git clone https://github.com/moastar01/skills.git
# Cursor / Claude Code 项目级 skills 目录示例（按你使用的工具调整）
# Example project-level skills directories (adjust for your tool)
mkdir -p .cursor/skills .claude/skills
cp -R skills/apple-style-promo-video .claude/skills/
```

不同工具读取 skills 的目录可能不同，请以该工具的文档为准。

Different tools may read skills from different directories; check your tool's documentation.
