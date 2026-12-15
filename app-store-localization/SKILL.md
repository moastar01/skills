---
name: app-store-localization
description: >-
  用这个 skill：当要把 Mac / iOS 应用及其 App Store 商店页本地化成多种语言时，包括选语言、用 Xcode String Catalog
  （.xcstrings）和 XLIFF/.xcloc 翻译应用内字符串、处理复数、用 -AppleLanguages 逐语言测试、按语言撰写商店元数据
  （名称、副标题、关键词、推广文本、描述、新功能）并检查字段上限、为每种语言制定关键词、准备分语言截图和预览视频，
  以及做本地化 QA（截断、RTL、日期数字格式、字体）时。
---

# App Store 多语言本地化一条龙（应用内 + 商店页 + 截图 + 预览视频）

**简介**：这个 skill 把一个 Mac / iOS 应用的本地化从头做到尾：选语言 → 翻译应用内字符串 → 按语言写商店元数据并校验上限 → 分语言关键词 → 分语言截图和预览视频 → 上线前 QA。适合独立开发者和小团队，尤其是以中文为源语言、想把应用推向多个 App Store 地区的开发者。
**About**: An end-to-end workflow for localizing a Mac/iOS app and its App Store presence: choose languages, translate in-app strings with String Catalogs, write and validate per-locale store metadata, plan per-locale keywords, prepare localized screenshots and preview videos, and run a pre-release QA pass. Built for indie developers and small teams, especially those writing in Chinese first and expanding to many storefronts.

## 使用方法 / How to use

**安装 / Install**
- 把整个 `app-store-localization/` 文件夹（含 `scripts/`、`templates/`）复制到所用工具的 skills 目录，例如 `~/.cursor/skills/`、项目里的 `.cursor/skills/`，或其他支持 SKILL.md 的工具对应的 skills 目录。文件夹名保持 `app-store-localization`。
- Copy the whole `app-store-localization/` folder (including `scripts/` and `templates/`) into your tool's skills directory, e.g. `~/.cursor/skills/` or `.cursor/skills/` in a project. Keep the folder name.

**示例指令 / Example prompts**
- 「把我的 Mac 应用本地化成英语、日语、德语和阿拉伯语，应用内字符串和商店页都要，最后给我一份 QA 清单。」
- 「帮我给 Tuckivo 写日语和繁体中文的 App Store 名称、副标题、关键词和描述，并检查字数。」
- 「检查一下 metadata.csv 里各语言的商店文案有没有超限。」
- "Localize my Mac app into Japanese, German and Arabic, including App Store metadata, and validate the character and byte limits."
- "Write per-locale App Store keywords for zh-Hant and ko, and check them with the validator."

**需要提供的输入 / Inputs to provide**
- 应用是做什么的、主要功能、源语言（例如简体中文）和现有商店文案。
- 目标语言或目标地区；没有指定时按第 2 节的方法推荐。
- Xcode 工程路径（要处理应用内字符串时），或导出的 `.xcstrings` / `.xcloc`。
- 已有的元数据文件（CSV 或 JSON，一行/一项一个语言），用于校验。

**你会得到 / Outputs**
- 语言选择建议（带 App Store Connect 短代码）和理由。
- 应用内字符串的翻译方案，或可直接导入 Xcode 的译文文件。
- 每种语言的商店元数据（名称、副标题、关键词、推广文本、描述、新功能），附字符数 / 字节数。
- 校验脚本的结果：哪些语言超限、哪些关键词重复或过短。
- 分语言截图和预览视频的制作清单，以及上线前 QA 清单。

## 最快上手 / Quick start

最常见的用法是「给已有应用补几种语言的商店页」，三步：

1. 复制 `templates/metadata.template.csv`，第一行填源语言（如 zh-Hans）的现有文案，其余行留空；locale 列只能写第 2.1 节的短代码（`en-US` 而不是 `en`，`zh-Hant` 而不是 `zh-TW`）。
2. 让 agent 按第 4.3 节和第 5 节逐语言改写名称、副标题、关键词和描述（关键词每种语言重新想，不逐个翻译）。
3. 校验到 0 错误再粘贴进 App Store Connect：

```bash
python3 scripts/check_metadata.py my-metadata.csv --primary zh-Hans
```

只做应用内字符串时，直接看第 3 节；上线前过一遍第 9 节清单。

---

## 0. 全流程总览

| 步骤 | 做什么 | 产出 | 对应章节 |
| --- | --- | --- | --- |
| 1 | 选语言 | 目标语言清单 + ASC 短代码 | 2 |
| 2 | 应用内国际化检查 | 可本地化的代码和布局 | 3.1 |
| 3 | 应用内字符串翻译 | 译好的 String Catalog | 3.2–3.4 |
| 4 | 应用内逐语言测试 | 每种语言的截图 / 问题列表 | 3.5 |
| 5 | 商店元数据按语言撰写 | metadata.csv / metadata.json | 4 |
| 6 | 关键词按语言重写 | 每种语言 ≤100 字节的关键词 | 5 |
| 7 | 元数据校验 | 脚本报告，0 错误 | 6 |
| 8 | 分语言截图、预览视频 | 每种语言的商店素材 | 7 |
| 9 | 填入 App Store Connect | 各语言页面 | 8 |
| 10 | 上线前 QA | 勾完的清单 | 9 |

原则：**应用内语言和商店页语言是两套东西**。Apple 明确说明，App Store Connect 里的语言属于元数据，和在 Xcode 里给二进制加语言不是一回事。商店页做了日语，不代表应用本身有日语界面；反过来也一样。两边的语言清单要分别确认，并尽量一致，否则用户看到日语商店页、下载后却是英文界面。

## 1. 先准备

- 确认源语言：用你写得最好的语言当源语言，不必默认英文。
- 建一张**术语表**（一行一个术语，一列一种语言）：应用名、核心功能名、按钮名、菜单名。应用内、商店描述、截图标题、预览视频字幕都用同一套译法。
- 收集 Apple 在各语言里的系统用语（菜单名、按钮名、系统设置项）。应用里提到系统功能时，用系统和用户看到的同一个词，不要自创译法。

## 2. 选语言

### 2.1 App Store Connect 支持的 50 种元数据语言和短代码

| 语言 | 短代码 | 语言 | 短代码 | 语言 | 短代码 |
| --- | --- | --- | --- | --- | --- |
| Arabic | `ar-SA` | Greek | `el` | Portuguese (Portugal) | `pt-PT` |
| Bengali | `bn-BD` | Gujarati | `gu-IN` | Punjabi | `pa-IN` |
| Catalan | `ca` | Hebrew | `he` | Romanian | `ro` |
| Chinese (Simplified) | `zh-Hans` | Hindi | `hi` | Russian | `ru` |
| Chinese (Traditional) | `zh-Hant` | Hungarian | `hu` | Slovak | `sk` |
| Croatian | `hr` | Indonesian | `id` | Slovenian | `sl-SI` |
| Czech | `cs` | Italian | `it` | Spanish (Mexico) | `es-MX` |
| Danish | `da` | Japanese | `ja` | Spanish (Spain) | `es-ES` |
| Dutch | `nl-NL` | Kannada | `kn-IN` | Swedish | `sv` |
| English (Australia) | `en-AU` | Korean | `ko` | Tamil | `ta-IN` |
| English (Canada) | `en-CA` | Malay | `ms` | Telugu | `te-IN` |
| English (U.K.) | `en-GB` | Malayalam | `ml-IN` | Thai | `th` |
| English (U.S.) | `en-US` | Marathi | `mr-IN` | Turkish | `tr` |
| Finnish | `fi` | Norwegian | `no` | Ukrainian | `uk` |
| French | `fr-FR` | Odia | `or-IN` | Urdu | `ur-PK` |
| French (Canada) | `fr-CA` | Polish | `pl` | Vietnamese | `vi` |
| German | `de-DE` | Portuguese (Brazil) | `pt-BR` |  |  |

注意：`zh-TW`、`en`、`de`、`pt` 这类写法**不是**商店元数据的短代码，要写 `zh-Hant`、`en-US`、`de-DE`、`pt-BR`/`pt-PT`。Xcode 工程里添加语言时用的语言 ID（如 German (de)、Japanese (ja)）和启动参数 `-AppleLanguages '(de)'` 用的是语言 ID，和商店短代码不完全一样（例如商店写 `de-DE`，Xcode 写 `de`），两者不要混用。

### 2.2 各语言在哪些地区是默认语言

Apple 为每个国家或地区列出「默认语言」和「其他支持的语言」。用户看到哪种语言，受当地 App Store 语言、设备语言设置、你添加的语言和主语言共同影响。几个常见地区（摘自官方表）：

| 地区 | 默认语言 | 其他支持的语言 |
| --- | --- | --- |
| 中国大陆 | Chinese (Simplified) | English (U.K.) |
| 台湾、香港、澳门 | Chinese (Traditional) | English (U.K.) |
| 日本 | Japanese | English (US) |
| 韩国 | Korean | English (U.K.) |
| 美国 | English (US) | Arabic, Chinese (Simplified), Chinese (Traditional), French, Korean, Portuguese (Brazil), Russian, Spanish (Mexico), Vietnamese |
| 英国 | English (U.K.) | — |
| 德国、奥地利 | German | English (U.K.) |
| 法国 | French | English (U.K.) |
| 巴西 | Portuguese (Brazil) | English (U.K.) |
| 西班牙 | Spanish (Spain) | Catalan, English (U.K.) |
| 墨西哥及多数拉美地区 | Spanish (Mexico) | English (U.K.) |
| 沙特阿拉伯、阿联酋 | English (U.K.) | Arabic |
| 泰国、越南、土耳其、以色列、波兰 | English (U.K.) | Thai / Vietnamese / Turkish / Hebrew / Polish |

由此得出几条实用结论：
- 很多地区的默认语言是 **English (U.K.)**，所以英语元数据（至少一种英语）要写好，它是大量地区的兜底。
- 美国商店还支持简体中文、繁体中文、韩语、越南语等作为附加语言，所以中文元数据不只服务中国大陆和台湾。
- 阿拉伯语在沙特、阿联酋等地是附加语言，默认语言仍是英语；做阿拉伯语版时，英语版同时也会被一部分当地用户看到。

### 2.3 选语言的步骤

1. 看 App Store Connect 的「App 分析」或销售数据：按地区看展示、下载和收入，找出已有用户但还没本地化的地区。没有数据时，按同类应用常见市场和你能维护的语言数量来定。
2. 优先做：**应用已有用户的地区** → **默认语言不是英语、且市场较大的地区**（日本、韩国、德国、法国、巴西等）→ 其他。
3. 同一语言有地区变体时分开考虑：zh-Hans / zh-Hant、pt-BR / pt-PT、es-ES / es-MX、fr-FR / fr-CA、en-US / en-GB。用词、拼写和搜索习惯都可能不同。
4. 只加你能长期维护的语言：每次更新的「新功能」、截图和关键词都要跟着更新，否则新语言页面会停留在旧内容。
5. 预算紧时的顺序建议：先把源语言 + 英语做好 → 再加 1–2 个数据最好的语言 → 用机器翻译或 AI 起草、由母语者或懂该语言的人校对，不要直接上线未校对的机翻。

### 2.4 主语言（Primary Language）

- 主语言是某个地区没有匹配的本地化时显示的元数据语言，可以随时更改。
- 改主语言有条件：该语言必须已添加到以前的版本并经审核通过；该语言在所有支持平台上的截图必须已获审核通过，且尺寸要与当前主语言一致；如果这个语言的截图之前是从别的语言缩放得来的，要先手动上传与当前主语言尺寸一致的新截图并提交审核，下一次更新时才能改主语言。有自定义产品页时，每个自定义产品页也要有该语言的截图。
- 所以：一开始就把主语言选成你打算长期作为兜底的语言。

## 3. 应用内字符串（Xcode String Catalog）

### 3.1 国际化检查（翻译前）

- 面向用户的文字要走可本地化 API。SwiftUI 视图里的大多数字符串会自动被识别；普通 Swift 代码里生成的文字要用 `String(localized: "...")`，否则不会进入 String Catalog。
- 不要用字符串拼接组装句子（例如 `"已删除 " + n + " 个文件"`），改用带占位符的完整句子，让译者能调整语序。
- 日期、数字、货币、百分比用 Foundation 的格式化 API（如 `date.formatted()`、`.formatted(.number)`），不要自己拼格式。不同地区的小数点、千位分隔符、日期顺序、百分号位置都不同。
- 布局给译文变长留空间：W3C 引用 IBM 的数据，英文原文在 10 个字符以内时，译成欧洲语言平均可能膨胀到 200–300%；超过 70 个字符时约 130%。按钮、工具栏、菜单项这类短文字最容易被截断。
- 找出漏掉的字符串：Product → Scheme → Edit Scheme → Run → Options，勾选 **Show non-localized strings**，运行后未本地化的字符串会以全大写显示。
- 翻译前先用伪语言检查布局：同一处 App Language 菜单底部有伪语言，包括 Double-Length（字符串长度翻倍）、Right-to-Left、Bounded String（给字符串加边界，找出可能被截断的地方）、Tall（需要更多垂直空间的语言）、Accented、Emotional 等。

### 3.2 建立和填充 String Catalog

1. File → New → File from Template，筛选 `string`，选 **String Catalog**，默认名 `Localizable`，得到 `Localizable.xcstrings`。
2. Product → Build。Xcode 会从代码里提取可本地化字符串并自动加入目录；以后每次构建都会同步代码中的改动。
3. 在目录编辑器底部点 **+** 添加语言，可以只选语言（如 French (fr)），也可以选语言加地区（如 Portuguese (Brazil) (pt-BR)）。也可以在项目编辑器的 Info → Localizations 里添加或删除。
4. 给字符串写注释（comment），说明出现的位置和含义；也可以右键某个 key 选 **Generate Comment** 自动生成，或在 Xcode → Settings → Editing 打开自动生成注释。
5. 直接在目录里填译文，或用下面的导出 / 导入流程交给翻译。
6. 状态：新字符串标为 New；填了译文后变为已翻译（绿色对勾）；语言旁显示翻译百分比，全部翻译完变成绿色对勾。Xcode 里的 agent 生成的译文会被标为 `machine_translated` 状态，导出到 XLIFF 时对应 `leveraged-mt`，这类译文要人工复核后再改成已确认。

### 3.3 复数和设备变体

- 字符串里有插值（如 `Text("\(count) items")`）时，在目录里右键该 key → **Vary by Plural**。Xcode 会为该语言加入所需的复数形式，并预填原字符串。
- 之后添加其他语言时，Xcode 会自动加入该语言的复数形式：例如英语是 One 和 Other，俄语是 One、Few、Many 和 Other。各语言的复数规则不同，每种形式都要单独填写。
- 在源语言上添加复数会影响所有语言；在某个非源语言上添加，只影响那个语言。
- 同一句话在不同设备上需要不同说法或长度时，右键 key → **Vary by Device**，为指定设备填写单独文本。
- 中文、日文通常不区分单复数，但仍要确认数字和量词的写法自然。

### 3.4 导出 / 导入 XLIFF 与 .xcloc

**导出**
- Xcode：选中项目 → Product → **Export Localizations** → 选择保存位置和语言 → Export。
- 命令行（macOS）：
  ```bash
  xcodebuild -exportLocalizations -project <项目名>.xcodeproj -localizationPath ./loc-export -exportLanguage ja -exportLanguage de
  # 附带本地化测试时生成的截图：再加 -includeScreenshots
  ```
- 要让导出包含全部可本地化文字，打开构建设置 **Use Compiler to Extract Swift Strings**（只影响 Swift 字符串）。
- 导出结果是每种语言一个 **Xcode Localization Catalog**，文件夹后缀 `.xcloc`，名称带语言 ID，如 `ja.xcloc`。里面有 XLIFF 格式的字符串文件、供译者参考的 Source Contents，以及可放截图等资料的 Notes 文件夹。Xcode 会为每种导出语言在 XLIFF 里加入对应的复数变体。

**翻译 XLIFF**
- 找 `<trans-unit>`，在其中加入 `<target>` 写译文：
  ```xml
  <trans-unit id="Hello, world!" xml:space="preserve">
      <source>Hello, world!</source>
      <target>（目标语言译文）</target>
      <note>A friendly greeting.</note>
  </trans-unit>
  ```
- 保留所有占位符（`%@`、`%lld`、`%1$@` 等），数量和类型要与原文一致；语序变化时用带编号的占位符。
- 用代码指定了 tableName 的字符串会分到单独的 `<file>`，文件名为 `<表名>.strings`。
- 应用名等 Info.plist 里的可显示文字也会出现在导出文件中，一起翻译。

**导入**
- Xcode：Product → **Import Localizations** → 选择 `.xcloc` → 在对比界面检查改动 → Import。
- 命令行（macOS）：
  ```bash
  xcodebuild -importLocalizations -project <项目名>.xcodeproj -localizationPath ./loc-export/ja.xcloc
  ```
- 导入后回到 String Catalog 检查，再逐语言运行测试。

**给译者提供上下文的截图**：在测试计划里为每种语言加一个配置，设置 Application Language / Region，并把 UI Testing 下的 Localization Screenshots 设为 On；或者在 Test scheme 的 Options 里选语言并勾选 “Gather screenshots for localization”。运行测试后会生成截图，导出时勾选 “Include screenshots” 即可放进 Notes 文件夹。

### 3.5 逐语言运行测试

- **Xcode 运行**：Product → Scheme → Edit Scheme → Run → Options，在 **App Language** 选语言，在 **App Region** 选地区。选 System Language / System Region 则跟随设备。改模拟器或真机的语言与地区设置会影响整个系统，不只是你的应用。
- **启动参数**：Apple 文档给出的写法是在 scheme 的 Arguments 里加 `-AppleLanguages "(de)"`（德语）和 `-AppleLocale "fr_FR"`（地区）。
- **已打包的 Mac 应用**（在终端里临时切换，只影响这一次启动）：
  ```bash
  open -n -a "应用名.app" --args -AppleLanguages '(ja)' -AppleLocale 'ja_JP'
  open -n -a "应用名.app" --args -AppleLanguages '(ar)'
  ```
  同仓库的 apple-style-promo-video skill 记录过：在 macOS 27.2.1 上用 `open -n -a <应用> --args -AppleLanguages '(de)'` 启动计算器，菜单变成了德语。这不是官方文档写明的用法，启动后先看一眼菜单确认生效。
- **只改某个应用的语言**：苹果菜单 → 系统设置 → 通用 → 语言与地区 → 「应用程序」，点「+」选择应用和语言。应用如果开着，可能要退出重开。
- 不要用 `defaults write <bundle-id> AppleLanguages` 来切换：同仓库 skill 记录过，对沙盒应用会写入失败。
- 每种语言至少走一遍：首次启动、主窗口、设置、菜单栏 / 菜单、通知、购买页、错误提示、空状态。

### 3.6 应用内文字的翻译原则（每种语言都适用）

- 传达同样的意思和语气，句子可以重写，不逐字翻译。
- 按钮用该语言里习惯的动词形式，长度要放得进按钮。
- 占位符、快捷键符号（⌘⇧⌥）、文件扩展名、品牌名不翻译。
- 区分地区用词：简体 / 繁体（如「视频 / 影片」「软件 / 軟體」）、pt-BR / pt-PT、es-ES / es-MX。
- 机器翻译或 AI 翻译只当草稿。

## 4. 商店元数据（按语言）

### 4.1 字段和上限

| 字段（App Store Connect 名称） | 上限 | 必填 | 可本地化 | 所在位置 |
| --- | --- | --- | --- | --- |
| Name（名称） | 至少 2 个字符，最多 30 个字符 | 是 | 是 | App 信息（各平台共用） |
| Subtitle（副标题） | 最多 30 个字符 | 否 | 是 | App 信息（各平台共用） |
| Privacy Policy URL | — | iOS 和 macOS 必填 | 是 | App 隐私 |
| Promotional Text（推广文本） | 最多 170 个字符 | 否 | 是 | 平台版本信息 |
| Description（描述） | 最多 4000 个字符，纯文本，可用换行，不支持 HTML | 是 | 是 | 平台版本信息 |
| Keywords（关键词） | 总共最多 **100 字节**；每个关键词要多于两个字符 | 是 | 是 | 平台版本信息 |
| What's New in this Version（新功能） | 最多 4000 个字符 | 首次发布没有，之后的更新必填 | 是 | 平台版本信息 |
| Support URL | 必须是完整 URL，含协议 | 是 | 是 | 平台版本信息 |
| Marketing URL | 完整 URL，含协议 | 否 | 是 | 平台版本信息 |
| Screenshots（截图） | 见第 7 节 | 是 | 是 | 平台版本信息 |
| App Preview（预览视频） | 每种本地化、每个设备尺寸最多 3 条 | 否 | 是 | 平台版本信息 |
| 内购 Display Name | 至少 2 个字符，最多 30 个字符 | 至少一种语言 | 是 | 内购 |
| 内购 Description | 最多 45 个字符 | 至少一种语言 | 是 | 内购 |

补充说明：
- **字符还是字节**：名称、副标题、推广文本、描述、新功能按「字符」计；关键词官方写的是「字节」。Apple 的产品页指南里写的是关键词「100 characters」，但 App Store Connect 帮助页写的是「100 bytes」。按更严格的字节算最安全：一个汉字或日文假名在 UTF-8 里通常占 3 字节，所以中日文关键词大约只能放 33 个字左右（含逗号）。
- Apple 没有说明 emoji、组合字符按几个「字符」计。本 skill 的脚本按用户看到的字符（字素簇）计数，并在两者不同时同时显示码位数；接近上限时以 App Store Connect 输入框的实际提示为准。
- 推广文本显示在描述上方，可以随时更新，不必提交新版本。产品页指南说明推广文本不影响搜索。
- 新增一种语言时，截图和各项属性默认沿用主语言，**描述和关键词除外**，这两项要单独填写。
- 只有在应用状态可编辑时才能管理语言。

### 4.2 审核相关的元数据规则

- 2.3.7：名称要独特；关键词要准确描述应用；不要在元数据里堆砌商标词、热门应用名、价格或其他无关词语来操纵搜索。应用名最多 30 个字符。名称、副标题、截图、预览里不应出现价格，或与该字段类型不符的词语或描述。副标题不能包含不当内容、提及其他应用或做出无法验证的产品声明。
- 2.3.8：元数据要适合所有年龄；「For Kids」「For Children」这类词只留给儿童类别。
- 2.3.10：不要在元数据里出现其他移动平台或第三方应用市场的名称、图标或图像。
- 以上规则对每种语言都适用，翻译时不要把源语言里没有的促销词、竞品名加进去。
- 中国大陆：Apple 说明，简体中文本地化的 ICP 备案号和元数据需要与工信部备案信息一致；没有配置简体中文时，则要与主语言一致。大陆区的具体要求如果同仓库有 china-appstore-launch skill，可以参考它。

### 4.3 每种语言的写法

1. **名称**：品牌名可以保留原文，也可以在后面加当地语言的功能词，但总数不超过 30 个字符。如果应用在某个语言有正式的本地化名称，应用内显示名（Info.plist 的显示名）、截图和视频结尾卡都用同一个名字。
2. **副标题**：一句话说清用途，30 个字符以内。德语、俄语等容易变长，先写短版本。
3. **推广文本**：写当期信息（新功能、活动），每种语言单独改写。
4. **描述**：开头几行最重要，用户不展开就能看到。按当地习惯组织结构；不要为了搜索往描述里塞关键词；不要写具体价格，因为各地区价格不同。
5. **新功能**：每次更新都要翻译到所有已添加的语言。
6. **链接**：支持页、营销页、隐私政策如果有多语言版本，各语言填对应语言的链接。

**元数据表模板**（`templates/metadata.template.csv`，一行一个语言；`templates/metadata.sample.json` 是填好的示例）：

```csv
locale,name,subtitle,keywords,promotional_text,description,whats_new,support_url,marketing_url,privacy_policy_url
zh-Hans,,,,,,,,,
en-US,,,,,,,,,
ja,,,,,,,,,
de-DE,,,,,,,,,
ar-SA,,,,,,,,,
```

CSV 用 UTF-8 保存；描述里有换行、关键词里有逗号，所以这些单元格要用英文双引号包起来（表格软件导出 CSV 时会自动处理）。

## 5. 按语言制定关键词（改写，不是逐字翻译）

1. 先列出源语言用户会搜的词：功能词、使用场景、同义说法、常见错别字或别称（例如中文里「剪贴板 / 剪切板 / 粘贴板」）。
2. 对每种语言，**重新想当地用户会怎么搜**，而不是把源语言关键词逐个翻译。同一个功能在不同语言里常用的叫法可能完全不同。
3. 应用可以通过应用名和公司名被搜到，所以 Apple 建议不要在关键词里重复这些名称。把省下的字节留给新词。副标题是否参与搜索，官方页面没有说明；脚本会把与副标题重复的关键词标为提示，由你决定是否保留。
4. Apple 产品页指南建议避免：已收录词的复数形式、类别名或「app」一词、重复的词、以及 # 或 @ 之类的特殊字符（除非是品牌的一部分）。
5. 不能使用：未经授权的商标词、名人名字、与应用无关的词、竞品应用名、不当或冒犯性词语。
6. 用英文逗号分隔，逗号后不加空格；空格也占字节。短语内部可以有空格。
7. 每个关键词要多于两个字符。中文、日文的两字词（如「截图」「履歴」）不满足这一条，改成更长的说法或组合（如「截图标注」）。
8. 字节预算：拉丁字母 1 字节/字母；带音符的字母（ü、é）2 字节；汉字、假名、韩文通常 3 字节；阿拉伯文、希伯来文、西里尔字母、泰文、天城文通常 2 字节。写完用第 6 节脚本按 UTF-8 字节核对。
9. 英语区之间也可以有差别：en-US 和 en-GB 的拼写和叫法不同时，分别填写。
10. 关键词使用不当是 App Store 拒审的常见原因之一（Apple 产品页指南）；不要用违规词冲排名。

## 6. 用脚本校验元数据

脚本：`scripts/check_metadata.py`（Python 3.8+，只用标准库，macOS / Linux / Windows 都能运行）。

```bash
python3 scripts/check_metadata.py templates/metadata.sample.json
python3 scripts/check_metadata.py templates/metadata.sample.csv --strict
python3 scripts/check_metadata.py metadata.csv --primary zh-Hans     # 检查其他语言是否和源语言一字不差
python3 scripts/check_metadata.py metadata.json --json               # 机器可读输出
```

- 输入：CSV（表头 + 一行一个语言）或 JSON（数组、`{"locales": [...]}`，或以 locale 为键的对象）。字段名大小写、空格、下划线不敏感，也认中文表头（名称、副标题、关键词、描述等）。
- 检查内容：
  - locale 是否是 App Store Connect 的 50 个短代码之一（`zh-TW`、`en` 等会提示应改成什么），是否重复；
  - 名称 2–30 字符、副标题 ≤30、推广文本 ≤170、描述 ≤4000、新功能 ≤4000；
  - 关键词总 UTF-8 字节数 ≤100、每个关键词多于两个字符、重复词、中文逗号或顿号、逗号后空格、空关键词、与名称或副标题重复、英语单复数；
  - 描述里的 HTML、链接是否带协议、疑似占位符（TODO、`{{}}` 等）、首尾空白、乱码替换符、双向控制符；
  - 名称和副标题里疑似价格或促销用语；加 `--primary` 时，检查其他语言的描述或副标题是否与源语言完全相同。
- 输出：每种语言各字段的字符数 / 字节数汇总表，然后按 ERROR / WARN / INFO 列出问题。
- 退出码：0 = 没有错误；1 = 有错误（`--strict` 时有警告也返回 1）；2 = 文件读不了或格式不对。
- 脚本只管格式和长度，**不判断翻译质量**，也不知道某个词是不是商标。

## 7. 分语言截图和预览视频

### 7.1 截图

- 每种设备尺寸至少 1 张、最多 10 张截图，格式 .jpeg / .jpg / .png，不能带 alpha 通道或透明度。
- Mac 截图：16:10，可选 1280×800、1440×900、2560×1600、2880×1800，Mac 应用必须提供。
- iPhone：至少提供一组 iPhone with Dynamic Island (medium display) 的截图；应用支持 iPad 时，至少提供一组 iPad 13 英寸截图。
- 审核指南 2.3.3：截图要展示应用在使用中的样子，不能只是标题图、登录页或启动页；可以加文字或图像叠层。
- **每种语言用该语言下的真实界面截图**，不要拿中文或英文截图用修图改字。切换语言的方法见 3.5。
- 截图上的标题文字按该语言改写，长度会变：标题区按最长的语言设计，或各语言单独调字号。
- 字体：简体用 Noto Sans SC / 思源黑体，繁体用 Noto Sans TC（香港用 Noto Sans HK），日文用 Noto Sans JP，韩文用 Noto Sans KR；阿拉伯文用 Noto Sans Arabic；不要用简体字体排日文或繁体。Noto Sans Hebrew 和 Noto Sans Thai 不含拉丁字母，和拉丁字母品牌名放在一起时会显示方框，可改用 Heebo 或 Sarabun 等同时覆盖的字体（同仓库 apple-style-promo-video skill 第 11.3 节有实测记录）。
- 上传其他语言的截图：在版本页右上角的语言菜单里选择该语言，再上传。
- 新增一种语言时，它的截图默认沿用主语言的截图。商店截图里出现别的语言的界面，会让当地用户困惑，所以每种语言最好单独上传。

### 7.2 预览视频

- 官方规格：每个支持的设备尺寸和每种语言最多 3 条；时长 15–30 秒；文件最大 500 MB；macOS 预览只接受横屏。某个语言没有预览时，会显示次优可用语言的预览。
- 审核指南 2.3.4：预览只能使用应用本身的屏幕录制画面，可以加旁白、视频或文字叠层。各语言版本的叠层文字用该语言。
- 分语言制作流程（定源语言、文案表、改写、各文字系统字体、配音字幕、各语言界面录屏、按语言批量渲染）见同仓库的 [apple-style-promo-video](../apple-style-promo-video/SKILL.md) 第 11 节。

## 8. 填入 App Store Connect

1. 添加语言：进入应用，在右上角点主语言打开语言菜单，在 Not Localized 里把指针移到目标语言上，点出现的 **+**。填好该平台的描述、关键词等，点 Save。
2. 各平台共用的信息（名称、隐私政策 URL 等）：点 App information，在右上角语言菜单里添加语言，填写后 Save。
3. 名称、副标题属于 App 信息；描述、关键词、推广文本、新功能、截图、预览属于平台版本信息。
4. 截图和预览：版本页 → App Previews and Screenshots，先在右上角切换语言再上传。
5. 内购和订阅的显示名称、描述也可以按语言填写；修改本地化信息需要审核，审核期间商店仍显示原文字。
6. 也可以用 App Store Connect API 批量管理各语言元数据，语言用 2.1 节的短代码。
7. 删除某个语言后，原来显示该语言的地区会改为显示主语言。

## 9. 本地化 QA 清单

**应用内**
- [ ] 每种语言的 String Catalog 翻译百分比为 100%，没有遗留 New 状态的字符串；机翻状态的条目已人工复核。
- [ ] 没有未本地化的字符串（Show non-localized strings 检查）。
- [ ] 占位符数量、类型、顺序正确，没有出现 `%@` 原样显示。
- [ ] 复数：0、1、2、5、21 等数字下显示正确形式。
- [ ] 截断：按钮、菜单、工具栏、设置项、标签页在最长语言下不被截断或重叠；用 Double-Length 和 Bounded String 伪语言检查过。
- [ ] 日期、时间、数字、货币、文件大小、百分比按地区格式显示（切换 App Region 检查，例如 en-US 与 de-DE、fr-FR）。
- [ ] RTL（阿拉伯语、希伯来语、乌尔都语）：布局镜像；返回按钮指向右侧；进度条、滑块方向翻转；段落按自身语言对齐；数字本身的位数顺序不变；照片和 Logo 没有被错误镜像；阿拉伯文与全大写拉丁文并排时大小看起来协调。
- [ ] 字体：泰文上下方的元音和声调符号、天城文上下方的符号没有被裁掉；行高足够；中日韩字形正确（没有用简体字形显示日文）。
- [ ] 应用名在系统中的显示（程序坞、菜单栏、关于窗口）与该语言的商店名称一致或符合预期。
- [ ] 权限说明文字（如访问文件夹、辅助功能的用途说明）已翻译。

**商店页（每种语言）**
- [ ] 脚本校验 0 错误；警告都已确认。
- [ ] 名称、副标题在 30 字符以内，并且在商店页面实际显示时没有被截断。
- [ ] 关键词 ≤100 字节，与应用名、公司名不重复，没有商标词和竞品名。
- [ ] 描述是纯文本，开头几行能独立说明用途，没有价格。
- [ ] 新功能已翻译到所有语言。
- [ ] 截图和预览视频是该语言的真实界面，标题文字没有截断、没有方框字。
- [ ] 内购显示名称（≤30）和描述（≤45）已按语言填写。
- [ ] 术语在应用内、商店页、截图、视频中一致。
- [ ] 每种语言至少由一位懂该语言的人通读过。

## 10. 常见坑

- 把 `zh-TW` 当成商店语言代码：商店用 `zh-Hant`。
- 按「字符」估算中日文关键词：官方限制是 100 字节，一个汉字通常 3 字节。
- 中文两字关键词：每个关键词要多于两个字符。
- 新增语言后以为描述和关键词会自动沿用主语言：这两项不会，需要单独填写。
- 商店页本地化了，应用内没本地化（或反过来）。
- 用 `+` 拼接句子，导致译者无法调整语序。
- 关键词里用中文逗号「，」，或逗号后加空格。
- 导出 CSV 时关键词里的逗号没加引号，导致列错位（脚本会报「列数多于表头」）。

## 参考来源

- [App Store Connect 帮助：App Store localizations（50 种语言、各地区默认语言）](https://developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations)
- [App Store Connect API：Managing metadata with locale shortcodes（短代码）](https://developer.apple.com/documentation/appstoreconnectapi/managing-metadata-in-your-app-by-using-locale-shortcodes)
- [App Store Connect 帮助：Platform version information（推广文本、描述、关键词、新功能、预览等）](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information)
- [App Store Connect 帮助：App and compliance information（名称、副标题、主语言、中国大陆）](https://developer.apple.com/help/app-store-connect/reference/app-information/app-information)
- [App Store Connect 帮助：Required, localizable, and editable properties](https://developer.apple.com/help/app-store-connect/reference/app-information/required-localizable-and-editable-properties)
- [App Store Connect 帮助：Localize app information](https://developer.apple.com/help/app-store-connect/manage-app-information/localize-app-information)
- [App Store Connect 帮助：In-App Purchase information](https://developer.apple.com/help/app-store-connect/reference/in-app-purchases-and-subscriptions/in-app-purchase-information)
- [App Store Connect 帮助：Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications)
- [App Store Connect 帮助：App preview specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/app-preview-specifications)
- [App Store Connect 帮助：Upload app previews and screenshots](https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots)
- [Apple：Product page（关键词写法、推广文本、本地化建议）](https://developer.apple.com/app-store/product-page/)
- [Apple：App Review Guidelines（2.3.3、2.3.4、2.3.7、2.3.8、2.3.10）](https://developer.apple.com/app-store/review/guidelines/)
- [Apple：Localization（App Store 覆盖 175 个地区、50 种语言）](https://developer.apple.com/localization/)
- [Xcode：Localizing and varying text with a string catalog](https://developer.apple.com/documentation/xcode/localizing-and-varying-text-with-a-string-catalog)
- [Xcode：Exporting localizations](https://developer.apple.com/documentation/xcode/exporting-localizations)
- [Xcode：Importing localizations](https://developer.apple.com/documentation/xcode/importing-localizations)
- [Xcode：Editing XLIFF and string catalog files](https://developer.apple.com/documentation/xcode/editing-xliff-and-string-catalog-files)
- [Xcode：Creating screenshots of your app for localizers](https://developer.apple.com/documentation/xcode/creating-screenshots-of-your-app-for-localizers)
- [Xcode：Preparing your interface for localization（伪语言、未本地化字符串）](https://developer.apple.com/documentation/xcode/preparing-your-interface-for-localization)
- [Xcode：Testing localizations when running your app](https://developer.apple.com/documentation/xcode/testing-localizations-when-running-your-app)
- [Xcode：Localizing your app using agents](https://developer.apple.com/documentation/xcode/localizing-your-app-using-agents)
- [Xcode：Preparing dates, numbers with formatters](https://developer.apple.com/documentation/xcode/preparing-dates-numbers-with-formatters)
- [Apple Developer Library：Testing Your Internationalized App（-AppleLanguages 启动参数）](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPInternational/TestingYourInternationalApp/TestingYourInternationalApp.html)
- [Apple 支持：Change the language your Mac uses](https://support.apple.com/guide/mac-help/change-the-system-language-mh26684/mac)
- [HIG：Right to left](https://developer.apple.com/design/human-interface-guidelines/right-to-left)
- [W3C：Text size in translation](https://www.w3.org/International/articles/article-text-size)
