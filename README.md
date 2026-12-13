# skills

个人整理的 AI Agent skill 合集（Cursor、Claude Code、Codex 等支持 SKILL.md 的工具可用）。每个子文件夹是一个 skill，入口文件是 `SKILL.md`。

A personal collection of AI agent skills for tools that support the SKILL.md format (Cursor, Claude Code, Codex, etc.). Each subfolder is one skill, and its entry file is `SKILL.md`.

## 包含的 skill / Included skills

| Skill | 说明 / Description |
| --- | --- |
| [`apple-style-promo-video`](apple-style-promo-video/SKILL.md) | Apple 风格高级产品宣传片的制作方法，支持多国语言 / 本地化版本。<br>How to make Apple-style premium product promo videos, with support for multilingual / localized versions. |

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
