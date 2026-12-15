---
name: app-release-notes
description: >-
  用这个 skill：当要把两个版本之间的 git 提交整理成面向用户的多语言发布说明时，包括 App Store「此版本的新增内容」（What's New）、
  官网或仓库 CHANGELOG、Sparkle appcast 更新说明、GitHub Releases，以及 X、V2EX、少数派的更新帖；也适用于核对
  CFBundleShortVersionString 与 CFBundleVersion、检查各语言字数是否超过 4000 字符、导出 App Store Connect 用的分语言 JSON/CSV。
---
# 从 git 历史生成多语言发布说明

**中文简介**：把上一个版本到这次发布之间的提交，变成用户看得懂的更新说明，并一次输出多种语言：App Store「此版本的新增内容」、CHANGELOG、Sparkle 更新说明、GitHub Release 正文，以及 X / V2EX / 少数派的更新帖草稿。附带脚本自动按提交类型分组、去掉噪音提交、检查每种语言的字数并导出分语言文件。

**English**: Turn the git commits between two releases into user-facing release notes in many languages at once: App Store "What's New", CHANGELOG, Sparkle update notes, GitHub Release body, and draft update posts for X / V2EX / sspai. The bundled script groups commits by type, drops noise, checks the length of each locale, and exports per-locale files.

适合：独立开发者和小团队，尤其是同时上架 Mac App Store 和官网分发（Sparkle）、并且应用支持多种语言的情况。

## 使用方法 / How to use

**安装 / Install**：把整个 `app-release-notes/` 文件夹复制到所用工具的 skills 目录（例如项目里的 `.cursor/skills/` 或 `.claude/skills/`），具体目录以该工具文档为准。
Copy the whole `app-release-notes/` folder into your tool's skills directory (for example `.cursor/skills/` or `.claude/skills/`); check your tool's docs for the exact location.

**示例提示 / Example prompts**
- 「用 app-release-notes，把 v1.2.0 到 v1.3.0 的提交整理成 zh-Hans、en、ja、de、ar 五种语言的 What's New，并导出 App Store Connect 用的 CSV。」
- 「这次更新要发 X 和 V2EX，帮我根据发布说明写更新帖。」
- "Use app-release-notes to draft localized release notes from v2.0.0 to HEAD for en, ja and de, and check the 4000-character limit."

**需要提供的输入 / Inputs**
- 仓库路径，上一个发布标签和下一个发布标签（或 HEAD）。
- 对外版本号（`CFBundleShortVersionString`）和构建号（`CFBundleVersion`，官网 Sparkle 版需要）。
- 目标语言列表，例如 `zh-Hans,en,ja,de,ar`。
- 可选：应用名（各语言）、发布链接、已写好的译文表。

**你会得到 / Outputs**
- 每种语言一份 `release-notes.md`（CHANGELOG / GitHub）、`whats-new.txt`（App Store 纯文本）、`release-notes.html`（Sparkle）、`appstoreconnect.json/.csv`、`x-post-draft.txt`。
- `review.csv`（逐条审阅与补译文用）、`report.json`（字数、缺译文、丢弃的提交）、可选的 `sparkle-item.xml` 片段。
- 各渠道的更新帖草稿（见第 7 节模板），由 agent 按模板改写。

## 最快上手 / Quick start（5 分钟）

在应用仓库根目录运行（把 skill 放在别处时，改成脚本的实际路径）：

```bash
python3 path/to/app-release-notes/scripts/release_notes.py --from v1.2.0 --to v1.3.0 \
  --locales zh-Hans,en,ja,de,ar --app-name 随手兜 --out notes/
```

1. 看终端摘要：丢了哪些提交、哪些是「非约定式提交」、各语言缺几条译文。
2. 打开 `notes/review.csv`，把每行改成用户视角的句子，补齐各语言列（让 agent 按第 3、6 节改写即可）。
3. 加上 `--translations notes/review.csv --strict` 再跑一次；退出码为 0 就说明没有缺译文、没有超长。
4. 把 `notes/<locale>/whats-new.txt` 逐个语言粘贴到 App Store Connect「此版本的新增内容」；官网版用 `release-notes.html` 和 `sparkle-item.xml`。

提交信息用中文写也可以：描述里有汉字的提交会自动当作中文原文（填进 zh-Hans / zh-CN 列），有假名的当作日文，其余按 `--source-locale`（默认 en）处理。

## 1. 流程总览

1. **定版本号**：确认这次的 `CFBundleShortVersionString` 和 `CFBundleVersion`（第 2 节）。
2. **跑脚本出草稿**：`git log 上个标签..本次标签`，分组、去噪，生成各语言草稿和 `review.csv`（第 8 节）。
3. **人工改写成用户视角**：把开发者语言改成用户能感知的好处（第 3 节），删掉用户不关心的条目。
4. **按语言改写**：不是逐字翻译，按各语言习惯重写，注意长度（第 6 节）。把结果填回 `review.csv`，再跑一次脚本。
5. **检查**：每种语言 ≤ 4000 字符、没有 `[TODO xx]`、没有内部术语、审核规则 2.3.12（第 4 节）。
6. **分发到各渠道**：App Store Connect、CHANGELOG、Sparkle、GitHub Releases、社交平台（第 5、7 节）。

## 2. 版本号：CFBundleShortVersionString 与 CFBundleVersion

| 键 | 含义（Apple 文档） | 格式 | 用户看得到吗 |
| --- | --- | --- | --- |
| `CFBundleShortVersionString` | 用户可见的版本号，系统到处用它标识 bundle 版本；App Store 产品页显示的「版本号」 | 必须是三段、用句点分隔的整数，如 `10.14.1`，只能含数字和句点 | 是 |
| `CFBundleVersion` | 构建版本，标识 bundle 的一次迭代；App Store 要求提供 | 一到三段句点分隔的整数，如 `10.14.1`；更多段会被系统忽略；`10.5` 视为 `10.5.0` | 一般不直接展示 |

要点：
- 发布说明标题里写的版本号用 `CFBundleShortVersionString`（如 `1.3.0`），不要写构建号。
- App Store Connect 里每次上传构建前要递增 build string（构建号）；新建版本时填一个递增的 App Store 版本号。
- macOS 应用在分发构建前要递增构建号（Apple 对 `CFBundleVersion` 的说明）。
- 官网分发用 Sparkle 时，Sparkle 用 `CFBundleVersion` 比较新旧；如果构建号是内部数字（如 `1248`），在 appcast 里把 `sparkle:version` 设为构建号，`sparkle:shortVersionString` 设为用户看到的 `1.5.1`。
- 标签命名建议和版本号一致（`v1.3.0`），脚本默认把 `--to` 去掉开头的 `v` 当作版本号，也可以用 `--version` 指定。

## 3. 从 Conventional Commits 到用户收益

Conventional Commits 的格式是 `<type>[可选 scope]: <描述>`，`feat` 表示新功能，`fix` 表示修复缺陷，类型后加 `!` 或正文里写 `BREAKING CHANGE:` 表示破坏性变更；其他类型（如 `chore`）规范不作强制规定。脚本按下面的规则处理：

| 提交类型 | 默认处理 | 归入分组 |
| --- | --- | --- |
| `feat` / `feature` / `新增` / `功能` | 保留 | 新功能 |
| `fix` / `hotfix` / `修复` / `修正` | 保留 | 问题修复 |
| `perf` / `优化` / `改进` | 保留 | 体验优化 |
| 任意类型带 `!`，或正文含 `BREAKING CHANGE:` | 保留 | 重要变更 |
| `revert`，以及 git 自动生成的 `Revert "..."` | 保留 | 其他更新 |
| `chore` `ci` `build` `test` `docs` `style` `refactor` `release`，以及合并提交 | 丢弃 | — |
| 不符合约定格式的提交 | 保留并提示 | 其他更新（需人工判断） |

可以用 `--config` 调整：`keep_types` 让某类噪音也保留（例如用户可见的 `refactor`），`drop_types` 丢弃更多类型，`exclude_hashes` 去掉个别提交。

**在提交里直接写用户可见的句子（推荐）**：在提交正文末尾加 trailer，脚本会直接采用，省掉一轮补译文：

```text
feat(export): add batch PDF export

User-Note-zh-Hans: 新增批量导出：一次选中多个文件，一键导出为 PDF
User-Note-en: Batch export: select several files and export them to PDF in one go
User-Note-ja: 複数のファイルをまとめて PDF に書き出せるようになりました
```

- `User-Note-<locale>:` 指定某种语言的句子；`User-Note:` 是所有语言共用的兜底句子。
- `Release-Notes: skip` 表示这条提交不写进发布说明，适合用户看不到的内部修复。
- `--translations` 表里填了内容时，以表里的为准；表里留空的格子才会用 trailer。
- 描述末尾的 PR 编号（如 `(#42)`）会被自动去掉。

**改写规则（脚本只出草稿，这一步必须人工或由 agent 完成）**
- 写用户能感知的变化，不写实现：「把存储层拆成两个模块」→ 不写；「资料库很大时，面板打开得更快」→ 写。
- 一条只说一件事，先说结果再说条件。
- 去掉内部名词：类名、接口名、PR 编号、issue 链接、依赖库名。
- 修复类写成「修复了……的问题」，让用户知道原来哪里不对。
- 破坏性变更要告诉用户需要做什么（重新设置快捷键、文件格式变化等）。
- 多条相似修复合并成一条「修复了若干界面显示问题」，但审核规则要求较重要的变化必须列出（见第 4 节）。
- 不夸大、不写「史上最强」之类无法验证的说法。

**中英文写法差异**
- 中文：常用「新增 / 优化 / 修复」开头的短句，一条一行，不用句号结尾也可以；避免「我们很高兴地宣布」这类套话；中英混排时英文、数字两侧留一个空格（如「导出为 PDF」）。
- 英文：用动词开头的祈使或陈述句，句子式大小写（Sentence case），如 “Export several files to PDF at once”、“Fixed a crash when dragging files from Finder”；不用提交信息里的小写动词原样照搬。
- 两种语言内容要一致：同一版本各语言列出的变化应当相同，只是表达方式不同。

## 4. App Store「此版本的新增内容」（What's New）

- App Store Connect 帮助页写明：What's New in this Version 用来描述这个版本的变化，例如新功能、界面改进或问题修复，**最多 4000 字符**，首个版本没有这个字段，之后的版本必填，并且**可以本地化**。
- Apple 对描述字段的要求是纯文本、按需换行、不支持 HTML；What's New 的说明里没有单独写格式，稳妥做法是同样按纯文本准备，不用 Markdown 的 `#`、`**`、链接语法。脚本输出的 `whats-new.txt` 用分组标题加「•」列表，不含 Markdown 标记。
- App Review 指南 2.3.12：应用必须在「What's New」里清楚描述新功能和产品变化；简单的问题修复、安全更新和性能改进可以用笼统描述，但更重要的变化必须写出来。
- 字数按字符计，不是字节。中文、日文一个字算一个字符，但 UTF-8 下占 3 字节，所以脚本同时给出字符数和字节数，判断是否超长以字符数为准。
- 已上架的版本，What's New 不能脱离新版本单独修改：属性表里它标为可本地化，但没有标为「可随时编辑」，改动要随下一次版本提交。想在不发版的情况下告诉用户近况，可以用「Promotional Text」（最多 170 字符，不需要提交新版本）。
- 每种语言单独填写；每个已本地化的语言都填上对应语言的 What's New，不要让某个语言显示另一种语言的更新说明。
- 导出：每种语言的 `appstoreconnect.json` 和 `appstoreconnect.csv`，以及汇总的 `appstoreconnect-all.csv`（列：`locale,version,whatsNew`），方便逐个语言粘贴或交给自动化工具。

## 5. 其他发布渠道

### 5.1 CHANGELOG（官网 / 仓库）
- Keep a Changelog 的常见分组是 Added、Changed、Deprecated、Removed、Fixed、Security，并建议遵循语义化版本。面向用户的说明不必照搬这些英文分类，但**按版本倒序、每个版本带日期**的结构值得保留。
- 建议格式：

```markdown
## [1.3.0] - 2026-12-15
### 新功能
- ……
### 问题修复
- ……
```

- 多语言：每个语言一个文件，如 `CHANGELOG.zh-Hans.md`、`CHANGELOG.en.md`、`CHANGELOG.ja.md`，或者在官网按语言路径放置。脚本输出的 `<locale>/release-notes.md` 可以直接作为该版本的一段插入。

### 5.2 Sparkle appcast（官网分发的 Mac 应用）
- Sparkle 文档：可以用 `generate_appcast` 自动生成 appcast；如果更新目录里有和压缩包同名的 `.html`，会作为 `releaseNotesLink`；Sparkle 2.9 起在 macOS 12 及以上支持用 `.md` 文件提供基本的 Markdown 更新说明。
- 分语言更新说明：给 `sparkle:releaseNotesLink` 加 `xml:lang`，例如 `xml:lang="en"`、`xml:lang="de"` 各一条；`<description>` 也可以加这个属性。（Sparkle 文档原文说的是 two-letter country code，实际示例用的是语言代码；`zh-Hans` 这类带文字系统的标签是否都能正确匹配，建议在 Mac 上切换系统语言实测。）
- 脚本在给出 `--notes-base-url` 时生成 `sparkle-item.xml` 片段，每种语言一条 `releaseNotesLink`，指向 `<locale>/release-notes.html`；下载地址、`length` 和 `sparkle:edSignature` 要用 `sign_update` 或 `generate_appcast` 生成后补上。脚本不做签名。
- 如果启用了 `SURequireSignedFeed`，更新说明文件也要签名，改动后要重新生成签名。
- 只有官网分发版需要 Sparkle；Mac App Store 版由 App Store 更新，不需要 appcast。

### 5.3 GitHub Releases
- `gh release create` 支持 `--notes-file` 指定说明文件、`--generate-notes` 自动生成、`--notes-from-tag` 使用附注标签内容。
- GitHub 自动生成的发布说明可以在 `.github/release.yml` 里按 PR 标签分类或排除作者，但它面向开发者（按 PR 列出），不适合直接给最终用户看。
- 推荐：用脚本生成的 `en/release-notes.md`（或中英双语拼接）作为 `--notes-file`：

```bash
gh release create v1.3.0 --title "v1.3.0" --notes-file notes/en/release-notes.md path/to/App.dmg
```

## 6. 多语言：按语言改写，而不是逐字翻译

- **先定母版**：先把源语言（通常是英文或中文）改写成用户视角的定稿，再按语言改写。
- **改写而不是直译**：同一功能在不同语言里的说法要符合当地习惯，例如英文 "shelf" 在中文里可能叫「文件架」「暂存架」，以应用界面里的实际译名为准，保持术语一致。
- **长度差异**：德语等语言通常比英文长，中文、日文更短但单字信息量大。What's New 的 4000 字符上限一般够用，但社交平台的短帖长度差别很大。
- **标题**：脚本内置 zh-Hans、zh-Hant、en、ja、ko、de、fr、es、ar、he、th、hi 的分组标题；其他语言回退到英文标题，可用 `--config` 的 `headings` 覆盖。
- **RTL（阿拉伯语、希伯来语）**：脚本在 RTL 语言的每一行前加 U+200F（RIGHT-TO-LEFT MARK），避免以「•」或数字开头的行显示方向错乱；HTML 版本加 `dir="rtl"`。粘贴到 App Store Connect 后在预览里确认方向。
- **字体**：纯文本发布说明不涉及字体；如果把更新说明做成图片或视频，中日韩用 Noto Sans CJK，阿拉伯语用 Noto Sans Arabic，泰语可用 Noto Sans Thai 或 Sarabun，具体见同仓库 `apple-style-promo-video` 的多语言章节。
- **应用名**：不同语言的 App Store 名称可能不同，用 `--app-names names.json` 给 X 草稿指定各语言应用名。
- **缺译文**：某语言没有译文时，脚本写入 `[TODO <locale>] 原文` 并计入报告；`--strict` 下有缺失或超长会以非 0 退出，可放进 CI。

## 7. 把一次发布变成各渠道的更新帖

原则：每个平台写适合它的版本，不把同一段文字原样发到所有地方；不刷屏、不重复群发、不诱导互动。

### 7.1 X
- X 帖子上限 280，按加权计算：拉丁字母、标点等计 1，中日韩字符和 emoji 计 2，每个链接按 23 计。脚本的 `x-post-draft.txt` 给出近似加权数，发布前以 X 编辑器的计数为准。
- 模板（按自己的语气改写）：

```text
{应用名} {版本} 更新
- {最重要的新功能，用户收益}
- {第二点}
- {第三点}
{链接}
```

- 配一张新功能截图或短录屏，比纯文字更容易被看懂。

### 7.2 V2EX
- 发在和应用相关的节点，遵守节点说明和社区规则；更新帖重点写「这次改了什么、为什么这样改」，并欢迎真实反馈。
- 模板：

```markdown
{应用名} {版本} 更新了

这次主要改了：
1. {新功能}：{解决什么问题}
2. {改进}：{前后差别}
3. {修复}：{原来的问题}

{如果有破坏性变更，说明用户需要做什么}

下载 / 更新：{链接}
欢迎告诉我哪里还不好用。
```

### 7.3 少数派
- 适合写成一篇短的更新介绍或使用场景文章，而不是只贴更新列表；投稿和审核要求以少数派当前的投稿说明为准。
- 模板：标题「{应用名} {版本}：{一句话说明最大变化}」；正文依次写：这次更新解决的场景 → 新功能怎么用（配图）→ 其他改进与修复 → 获取方式。

### 7.4 CHANGELOG 条目
- 用 `<locale>/release-notes.md`，在标题下补上发布日期，插入到对应语言 CHANGELOG 的顶部。

## 8. 脚本：scripts/release_notes.py

只用 Python 3 标准库和系统 `git`，不调用任何付费 API，可在 macOS 和 Linux 上运行。

```bash
# 第一次：生成草稿和 review.csv
python3 scripts/release_notes.py --repo /path/to/app --from v1.2.0 --to v1.3.0 \
  --version 1.3.0 --build 58 --locales zh-Hans,en,ja,de,ar \
  --app-name Tuckivo --url https://example.com/app \
  --notes-base-url https://example.com/app/notes/1.3.0 --out notes/

# 在 notes/review.csv 里改写成用户视角，并补齐各语言（也可以另存为译文表）
# 第二次：带译文重新生成，并在有缺失或超长时报错
python3 scripts/release_notes.py --repo /path/to/app --from v1.2.0 --to v1.3.0 \
  --version 1.3.0 --locales zh-Hans,en,ja,de,ar \
  --translations notes/review.csv --out notes/ --strict
```

参数：

| 参数 | 说明 |
| --- | --- |
| `--repo` | git 仓库路径，默认当前目录 |
| `--from` / `--to` | 上一个发布标签（不含）和本次发布标签或提交（默认 HEAD）；省略 `--from` 表示从最早的提交开始 |
| `--version` | 对外版本号，默认取 `--to` 去掉开头的 `v` |
| `--build` | 构建号，写进 Sparkle 片段的 `sparkle:version` |
| `--locales` | 逗号分隔的语言列表 |
| `--source-locale` | 提交信息默认所用语言，默认 `en`；该语言缺译文时直接用提交描述。描述含汉字的提交自动归为 zh-Hans（或列表里的其他 zh 语言），含假名的归为 ja |
| `--translations` | 译文表 CSV（列 `hash,<locale>,...`）或 JSON（`{hash: {locale: 文本}}`）；`review.csv` 填好后可直接作为译文表 |
| `--config` | JSON：`headings`、`keep_types`、`drop_types`、`exclude_hashes` |
| `--app-name` / `--app-names` | 应用名，或各语言应用名 JSON |
| `--url` | 更新帖里的链接 |
| `--notes-base-url` | 生成 Sparkle 片段时各语言更新说明的基础 URL |
| `--limit` | What's New 字符上限，默认 4000 |
| `--strict` | 有超长或缺译文时以非 0 退出 |

输出目录结构：

```text
notes/
  review.csv                 # hash, group, type, scope, source, 各语言
  report.json                # 每种语言的字符数、字节数、是否超长、缺译条目、X 草稿加权数；丢弃的提交
  appstoreconnect-all.csv    # locale, version, whatsNew
  sparkle-item.xml           # 可选
  zh-Hans/  en/  ja/  de/  ar/
    release-notes.md
    whats-new.txt
    release-notes.html
    appstoreconnect.json
    appstoreconnect.csv
    x-post-draft.txt
```

已验证（Linux，临时 git 仓库，17 条提交，含合并提交和 trailer）：正确丢弃 chore、ci、test、docs、refactor、合并提交，以及带 `Release-Notes: skip` 的提交；`feat!` 归入重要变更；描述末尾的 `(#42)` 被去掉；提交正文里的 `User-Note-zh-Hans/en/ja/de/ar/zh-Hant` 被直接采用，并预填进 `review.csv`；zh-Hans、en、ja、de、ar 以及 zh-CN、zh-TW、th、hi、ko、fr 都生成了本地化标题的文件；把填好的 `review.csv` 作为 `--translations` 重新运行后，补上的译文出现在各语言输出里；把上限临时调到 300 时标记「超长」，并在 `--strict` 下以 1 退出；给错标签时 git 报错并以非 0 退出；中文提交描述自动进 zh-Hans 列而不是 en 列；范围内没有可用提交时给出警告（`--strict` 下退出码 1）；`--translations`/`--config` 文件不存在或 JSON 写错时给出明确报错（退出码 2）；Sparkle 片段（带和不带 `--notes-base-url`）都能被 XML 解析器解析。

## 9. 发布前检查清单

- [ ] 标题里的版本号等于 `CFBundleShortVersionString`，构建号已递增。
- [ ] 每条都是用户视角，没有类名、PR 编号、依赖名。
- [ ] 重要变化都写出来了（审核指南 2.3.12）。
- [ ] 破坏性变更说明了用户需要做什么。
- [ ] 每种语言 ≤ 4000 字符，没有 `[TODO xx]`（看 `report.json`）。
- [ ] 术语与应用界面内的译名一致。
- [ ] What's New 是纯文本，没有 Markdown 标记。
- [ ] RTL 语言在 App Store Connect 里显示方向正确。
- [ ] Sparkle：各语言 releaseNotesLink 可访问；需要签名的已重新签名。
- [ ] 各平台更新帖分别改写，X 帖不超过 280 加权字符。

## 参考来源

- Apple：CFBundleShortVersionString — https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring
- Apple：CFBundleVersion — https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion
- App Store Connect 帮助：Platform version information（What's New 4000 字符、可本地化） — https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information
- App Store Connect 帮助：Create a new version — https://developer.apple.com/help/app-store-connect/update-your-app/create-a-new-version
- App Review 指南 2.3.12 — https://developer.apple.com/app-store/review/guidelines/
- Sparkle 文档 — https://sparkle-project.org/documentation/
- Sparkle：Publishing an update（版本号、分语言 releaseNotesLink） — https://sparkle-project.org/documentation/publishing/
- Conventional Commits 1.0.0 — https://www.conventionalcommits.org/en/v1.0.0/
- Keep a Changelog 1.1.0 — https://keepachangelog.com/en/1.1.0/
- GitHub Docs：Automatically generated release notes — https://docs.github.com/en/repositories/releasing-projects-on-github/automatically-generated-release-notes
- GitHub CLI：gh release create — https://cli.github.com/manual/gh_release_create
- X：Counting characters — https://docs.x.com/fundamentals/counting-characters
