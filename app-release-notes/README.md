# app-release-notes

**中文简介**：把上一个版本到这次发布之间的提交，变成用户看得懂的更新说明，并一次输出多种语言：App Store「此版本的新增内容」、CHANGELOG、Sparkle 更新说明、GitHub Release 正文，以及 X / V2EX / 少数派的更新帖草稿。附带脚本自动按提交类型分组、去掉噪音提交、检查每种语言的字数并导出分语言文件。

**English**: Turn the git commits between two releases into user-facing release notes in many languages at once: App Store "What's New", CHANGELOG, Sparkle update notes, GitHub Release body, and draft update posts for X / V2EX / sspai. The bundled script groups commits by type, drops noise, checks the length of each locale, and exports per-locale files.

## 使用方法 / How to use

把整个 `app-release-notes/` 文件夹复制到所用工具的 skills 目录（例如 `.cursor/skills/` 或 `.claude/skills/`）。

Copy the whole `app-release-notes/` folder into your tool's skills directory (for example `.cursor/skills/` or `.claude/skills/`).

示例提示 / Example prompts:

- 「把 v1.2.0 到 v1.3.0 的提交整理成 zh-Hans、en、ja、de、ar 五种语言的 What's New，并导出 App Store Connect 用的 CSV。」
- "Draft localized release notes from v2.0.0 to HEAD for en, ja and de, and check the 4000-character limit."

输入：仓库路径、起止标签、版本号（和构建号）、语言列表。输出：各语言的发布说明、What's New 纯文本、App Store Connect JSON/CSV、X 草稿、审阅表和检查报告。

Inputs: repo path, start/end tags, version (and build), locale list. Outputs: per-locale release notes, plain-text What's New, App Store Connect JSON/CSV, X drafts, a review sheet and a check report.

## 最快上手 / Quick start

```bash
cd /path/to/your-app-repo
python3 path/to/app-release-notes/scripts/release_notes.py --from v1.2.0 --to v1.3.0 \
  --locales zh-Hans,en,ja,de,ar --app-name 随手兜 --out notes/
# 改好 notes/review.csv 后 / after editing notes/review.csv:
python3 path/to/app-release-notes/scripts/release_notes.py --from v1.2.0 --to v1.3.0 \
  --locales zh-Hans,en,ja,de,ar --translations notes/review.csv --strict --out notes/
```

然后把 `notes/<locale>/whats-new.txt` 逐个语言粘贴到 App Store Connect。中文写的提交会自动归入中文列。
Then paste `notes/<locale>/whats-new.txt` into App Store Connect per locale. Commits written in Chinese are detected and treated as the zh-Hans source.

## 文件 / Files

| 文件 | 说明 / Description |
| --- | --- |
| `SKILL.md` | skill 正文 / main instructions |
| `scripts/release_notes.py` | 从 git 历史生成多语言发布说明 / generate multilingual release notes from git history |
| `templates/review-template.csv` | 审阅与译文表的列格式示例 / column layout for the review & translation sheet |
| `templates/posts.md` | X、V2EX、少数派更新帖和 CHANGELOG 模板 / update post and changelog templates |

## 运行脚本 / Run the script

只需要 Python 3 和 git。/ Requires only Python 3 and git.

```bash
python3 scripts/release_notes.py --repo /path/to/app --from v1.2.0 --to v1.3.0 \
  --version 1.3.0 --locales zh-Hans,en,ja,de,ar --out notes/
# 填写 notes/review.csv 后 / after filling notes/review.csv:
python3 scripts/release_notes.py --repo /path/to/app --from v1.2.0 --to v1.3.0 \
  --version 1.3.0 --locales zh-Hans,en,ja,de,ar --translations notes/review.csv --out notes/ --strict
python3 scripts/release_notes.py --help
```
