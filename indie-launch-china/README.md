# indie-launch-china

**中文简介**：给中文独立开发者的一套可直接执行的软件发布方案：从发布前 14 天到发布后 30 天的日程，V2EX、少数派、小红书、即刻、B 站、X、Product Hunt 各渠道的发帖格式、原创填空模板、最佳实践和违规红线，外加媒体资料包清单、App Store 允许的优惠方式、数据跟踪表和复盘模板。模板提供简体中文、英文、日文、德文、阿拉伯文五种语言，并附带脚本一键生成整套发布工具包。

**English**: A practical launch plan for Chinese-speaking indie developers: a T-14 to T+30 timeline, per-channel playbooks (V2EX, sspai, Xiaohongshu, Jike, Bilibili, X, Product Hunt) with post formats, original fill-in templates, best practices and ban/downrank risks, plus a press-kit checklist, App Store-compliant launch offers, a metrics sheet and a post-launch review. Templates ship in Simplified Chinese, English, Japanese, German and Arabic, and a script generates the whole launch kit at once.

## 使用方法 / How to use

把整个 `indie-launch-china/` 文件夹复制到所用工具的 skills 目录（例如 `.cursor/skills/` 或 `.claude/skills/`）。

Copy the whole `indie-launch-china/` folder into your tool's skills directory (for example `.cursor/skills/` or `.claude/skills/`).

示例提示 / Example prompts:

- 「用 indie-launch-china 给我的 Mac 应用做发布计划，发布日定在 1 月 12 日，要 V2EX、少数派、小红书、即刻和 X 的中文帖子。」
- 「帮我写 Product Hunt 的 tagline、description 和 maker comment，再给一份英文和日文的 X 发布帖。」
- "Use indie-launch-china to plan the launch of my Mac app for Jan 12 and draft posts for X and Product Hunt in English, Japanese and German."

输入：产品信息（各语言的名称、一句话介绍、问题、功能、目标用户、区别、平台、价格、链接）、发布日、渠道、语言列表。
输出：带日期的时间线、各渠道各语言的帖子草稿、campaign token、数据跟踪表、press kit 清单、复盘模板和检查报告。

Inputs: product info per language (name, one-liner, problem, features, audience, differentiator, platforms, price, links), launch date, channels, locale list.
Outputs: a dated timeline, per-channel per-locale post drafts, campaign tokens, a metrics sheet, a press-kit checklist, a review template and a check report.

## 最快上手 / Quick start

```bash
cp templates/product.example.json product.json      # 填你的产品信息（每种语言一份）/ fill in your product per locale
python3 scripts/launch_kit.py --product product.json --launch-date 2027-01-12 --locales zh-Hans,en,ja --out launch-kit/
```

先看 `launch-kit/timeline.md`（每天做什么），再把 `launch-kit/posts/<语言>/<渠道>.md` 逐篇用自己的话改写后发出；终端会列出还没替换的 `[价格]` 等待填项。
Start with `launch-kit/timeline.md`, then rewrite each draft in `launch-kit/posts/<locale>/<channel>.md` in your own words before posting; the script lists any leftover placeholders such as `[price]`.

## 文件 / Files

| 文件 | 说明 / Description |
| --- | --- |
| `SKILL.md` | skill 正文 / main instructions |
| `scripts/launch_kit.py` | 生成多语言发布工具包 / generate the multilingual launch kit |
| `templates/post-templates.json` | 5 种语言 × 8 个渠道模板 / templates in 5 languages × 8 channels |
| `templates/product.example.json` | 产品信息表示例（5 种语言）/ example product info in 5 languages |

## 运行脚本 / Run the script

只需要 Python 3.9+。/ Requires only Python 3.9+.

```bash
cd indie-launch-china
python3 scripts/launch_kit.py --product templates/product.example.json \
  --locales zh-Hans,en,ja,de,ar --out launch-kit/ --strict

# 自己的产品 / your own product
cp templates/product.example.json product.json   # 修改内容 / edit it
python3 scripts/launch_kit.py --product product.json --launch-date 2027-01-12 \
  --locales zh-Hans,en,ja --campaign-prefix myapp --out launch-kit/

python3 scripts/launch_kit.py --selftest   # X 加权字数自检 / X weighted-length self-test
python3 scripts/launch_kit.py --help
```
