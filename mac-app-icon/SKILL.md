---
name: mac-app-icon
description: >-
  用这个 skill：当要为 macOS 应用设计、导出、校验或更换应用图标时，包括选择 Icon Composer 分层 .icon 格式还是传统
  AppIcon.appiconset、生成 16 到 1024 的全部尺寸和 Contents.json、打包 .icns、制作菜单栏模板图标和文档图标、排查图标导致的上架校验或审核问题，
  以及多语言发布时图标不放文字、检查文化敏感符号、本地化图标旁显示的应用名称（InfoPlist.strings / InfoPlist.xcstrings）时。
---
# macOS 应用图标：设计、导出、校验与多语言

**中文简介**：这个 skill 帮独立开发者把 macOS 应用图标从设计稿做成可以上架的资源：判断该用 Icon Composer 的分层 .icon 文件还是传统 AppIcon.appiconset，一键生成全部尺寸并校验，处理菜单栏模板图标和文档图标，排查图标相关的上传校验与审核问题。它也覆盖多语言发布：图标里不放文字、检查文化敏感符号、检查各语言下图标旁边显示的应用名称。

**English summary**: Design, export, validate and ship macOS app icons: choose between Icon Composer layered .icon files and the classic AppIcon.appiconset, generate and validate every size from 16 to 1024 px, build .icns files, make menu bar template icons and document icons, and troubleshoot icon-related upload or review issues. For multilingual apps it covers keeping icons text-free, checking culturally sensitive symbols, and verifying the localized app name shown next to the icon.

适用对象：做 Mac App Store 或官网分发 Mac 应用的独立开发者，以及帮他们处理图标的 AI 编程助手。

## 使用方法 / How to use

**安装 / Install**

把整个 mac-app-icon 文件夹复制到所用工具的 skills 目录，例如：
- Claude Code：~/.claude/skills/mac-app-icon/
- Codex：~/.codex/skills/mac-app-icon/
- Cursor：项目里的 .cursor/skills/mac-app-icon/

Copy the whole mac-app-icon folder into your tool's skills directory (examples above). Python 脚本需要 Python 3.9+ 和 Pillow：python3 -m pip install Pillow。

**触发示例 / Example prompts**

- 「帮我把这张 1024 的图标导出成 macOS 的 AppIcon.appiconset，并检查有没有问题」
- 「我的 Mac 应用要支持 macOS 26/27 的新图标，该用 Icon Composer 还是 appiconset？」
- 「做一个菜单栏图标，要求深色浅色菜单栏都正常」
- 「上传构建时提示大图标有 alpha 通道，怎么修？」
- 「应用要上架中文、英文、日文、德文、阿拉伯文，检查一下各语言的应用名称和图标」
- "Generate a macOS app icon set from icon_1024.png and validate it."
- "Make a menu bar template icon imageset from this black PNG."
- "Check the localized display names for zh-Hans, en, ja, de and ar."

**需要提供的输入 / Inputs**

- 一张 1024×1024 PNG 源图（满幅方形、不预先裁圆角），或已有的 .appiconset / .icon 文件。
- 目标：App Store 上架还是官网分发；最低支持的 macOS 版本；是否用 Xcode 26/27。
- 菜单栏图标：一张黑色图形、透明背景的 @2x PNG（默认高 36 px）。
- 多语言：项目中的 *.lproj/InfoPlist.strings 目录或 InfoPlist.xcstrings，以及要支持的语言列表。

**会得到 / Outputs**

- 选择图标格式的建议和操作步骤。
- AppIcon.appiconset（10 张 PNG + Contents.json）或 .iconset / .icns，以及校验报告（尺寸、正方形、PNG 格式、1024 的 alpha）。
- 菜单栏模板 imageset、各语言名称检查报告。
- 上架前检查清单。

## 最快上手 / Quick start

最常见的情况是「手里有一张 1024 设计稿，要放进 Xcode 并顺利上传」：

```bash
python3 -m pip install Pillow
python3 scripts/generate_appiconset.py icon_1024.png -o MyApp/Assets.xcassets/AppIcon.appiconset --preview preview.png
python3 scripts/validate_appiconset.py MyApp/Assets.xcassets/AppIcon.appiconset --alpha error   # 必须「通过」
python3 scripts/check_localized_names.py MyApp --locales zh-Hans,en,ja,de,ar                    # 各语言图标下的名字
```

- 源图带透明（例如圆角已裁好）时，第二行加 `--flatten '#FFFFFF'`（换成你的底色）。
- 想要 macOS 26 起的 Liquid Glass 分层效果，改走第 3 节 Icon Composer，不用上面的 appiconset。
- 官网分发要 .icns：`python3 scripts/pack_icns.py --from-png icon_1024.png -o AppIcon.icns`（任何系统都能跑），或在 Mac 上用 `scripts/make_icns.sh`。
- 菜单栏图标：`python3 scripts/make_menubar_template.py menubar_36.png -o MyApp/Assets.xcassets`，源图只能是黑色 + 透明。

## 1. 先决定交付格式

| 情况 | 建议 |
|---|---|
| 用当前 Xcode（26/27）开发，希望图标有 Liquid Glass 分层效果，并能控制 default / dark / mono 外观 | 用 **Icon Composer** 做分层 .icon 文件，直接加入 Xcode 工程 |
| 想保留旧版扁平图标的样子，或工程暂时不改 | 继续用 **Assets.xcassets 里的 AppIcon.appiconset**（macOS 需要逐个尺寸提供图片） |
| 官网分发、脚本打包、或需要单独的 .icns 文件 | 用 appiconset 或 .iconset 生成 .icns |

关键事实（来自 Apple 文档）：
- HIG 说明：iOS、iPadOS、macOS、watchOS 的图标可以用两种格式之一：非分层位图（如 PNG），或分层的 Icon Composer 文件。提供位图时，系统会尝试把前景和背景分离成两层；只有分层文件才能精确控制哪些元素获得 Liquid Glass 效果。Apple 建议用 Icon Composer 格式以获得更多控制。
- Xcode 文档说明：把 Icon Composer 文件加入工程后，它会取代原先表示应用图标的 AppIcon 资源目录；对于不支持新外观的旧系统，Xcode 会在构建时从 .icon 文件生成外观相近的图标。如果希望旧系统继续显示原来的图标，就继续用资源目录。
- Xcode 文档说明：**macOS 需要为每个尺寸提供图片**（资源目录里选 All Sizes），这和 iOS 可以用一张 1024 自动生成不同。
- .icon 文件其实是一个目录包，加入工程后，在 target 的 General ▸ App Icons and Launch Screen ▸ App Icon 中填写不带 .icon 后缀的名字。

## 2. 现行 HIG 对 macOS 图标的要求

- **形状**：iOS、iPadOS、macOS 的图标是方形，系统负责裁出圆角。要提供方形、**没有预先裁切**的图层；预先裁好圆角会影响高光效果，并让边缘出现锯齿。
- **尺寸**：布局尺寸 1024×1024 px；系统会自动缩小生成设置、通知等位置用的小图。
- **外观**：default、dark、clear light、clear dark、tinted light、tinted dark。没有提供的外观由系统自动生成。各外观下保持核心图形一致，不要换元素。
- **居中**：主体内容居中，避免系统调整圆角或裁切时被切掉。摆放位置参考 Apple Design Resources 里图标制作模板的网格。
- **分层设计**：前景层边缘清晰，不要软边、羽化边；可以让前景层有不同透明度来增加层次。背景用纯色或渐变即可，Icon Composer 支持这两种背景；如果导入背景层，必须满幅且不透明。
- **不要自己加效果**：高光、层间投影、斜面、模糊、发光交给系统，自己加的效果是静态的，还会和系统效果冲突。
- **简洁**：形状越少越好；细节太多在小尺寸和系统光影下会显得杂乱。
- **少用文字**：图标里的文字不支持辅助功能和本地化，通常太小看不清。品牌首字母这类助记符可以，但不要放“Watch”“Play”“New”之类的词。
- **图形而非照片**：不要直接复制界面控件或截图；不要使用 Apple 硬件产品的仿制品。
- **色彩空间**：sRGB、Gray Gamma 2.2、Display P3。
- HIG 在 2026-10-28 新增了“图标格式选项”的说明，2026-06-08 调整了 Liquid Glass 的说明。规则可能继续变化，以 Apple 页面为准。

### 新旧网格与安全区

- 现行 HIG 没有给出“主体占画布百分之多少”的数字，只要求使用 Apple 模板里的网格、保持居中。**请下载 Apple 官方模板对照，不要凭记忆画网格。**
- 旧版 macOS（Big Sur 风格）图标常见做法是：1024 画布中，圆角方形主体约 824×824，四周留透明边距。这个数值来自旧模板和社区资料，本次没有在 Apple 当前页面上找到原文，所以只作为兼容参考。
- 实际问题：如果把满幅方形 PNG 直接放进 appiconset，旧版 macOS 上图标可能显得比旁边的系统图标大（有开发者报告过类似情况）。处理办法：
  1. 优先用 .icon 文件，让 Xcode 为旧系统生成图标；
  2. 或者在旧系统（虚拟机）上实际查看效果；
  3. 如果必须用位图并且旧系统显示过大，可用 generate_appiconset.py --style legacy-inset 生成带透明边距的旧网格版本，但要知道它带透明像素，并且在新系统上的效果也要检查。
- 社区资料提到，较新的 Xcode 不再支持“新系统显示 .icon、旧系统显示旧 appiconset”这种分开设置（Apple 曾回复这是 by design）。不要依赖这种做法。

## 3. 用 Icon Composer 做分层图标

1. 在设计工具里按 1024×1024 画布分层绘制（Mac 与 iPhone、iPad 相同画布）。按从后到前分层，颜色、文字等需要分别调整的元素分开；SVG 不保留字体，文字先转轮廓。
2. 导出前去掉模糊、阴影、高光、透明度设置，去掉背景色和渐变（背景在 Icon Composer 里设置）。不要导出画布遮罩。优先导出 SVG，SVG 不支持的效果用 PNG。
3. 打开 Icon Composer：Xcode ▸ Open Developer Tool ▸ Icon Composer，或从 developer.apple.com/icon-composer 下载。该页面写明需要 macOS Tahoe 26.4 或更高版本。
4. 把图层拖进左侧边栏，整理到**最多四个组**；组就是系统渲染时的层。
5. 在画布下方选择平台（iOS / macOS）和外观（Default / Dark / Mono），Mono 下可以预览 clear 和 tinted。工具栏可打开网格、切换预览尺寸，并对比不同设计世代的渲染（例如 macOS 26 与 27）。
6. 在 Style 检查器中调整背景填充、Liquid Glass（Specular、Blur、Refraction、Translucency、Shadow）。注意：在 27 之前的系统上，Specular 选 Inside 或 Outside 都会显示为开启，Refraction 没有可见效果。
7. Xcode 27 自带 Icon Composer 2.0，支持更锐利的渲染模式（折射、外侧高光、更深的阴影）。两种设计世代都好看后再加入工程。
8. 用 File ▸ Save 保存为 .icon，拖入 Xcode 工程，确认 target 的 App Icon 名称与文件名（不含后缀）一致。
9. Icon Composer 也可以导出压平的图片，用于官网、宣传等场景。

## 4. 传统 AppIcon.appiconset

macOS 的 appiconset 需要 10 张图：

| 槽位 size（点） | scale | 像素 | 文件名 |
|---|---|---|---|
| 16x16 | 1x | 16×16 | icon_16x16.png |
| 16x16 | 2x | 32×32 | icon_16x16@2x.png |
| 32x32 | 1x | 32×32 | icon_32x32.png |
| 32x32 | 2x | 64×64 | icon_32x32@2x.png |
| 128x128 | 1x | 128×128 | icon_128x128.png |
| 128x128 | 2x | 256×256 | icon_128x128@2x.png |
| 256x256 | 1x | 256×256 | icon_256x256.png |
| 256x256 | 2x | 512×512 | icon_256x256@2x.png |
| 512x512 | 1x | 512×512 | icon_512x512.png |
| 512x512 | 2x | 1024×1024 | icon_512x512@2x.png |

- 没有单独的 1024x1024 槽位，1024 像素图就是 512x512@2x。macOS 的 App Store 图标放在 “App Store - 2x” 图槽，也就是这一张。
- 同样像素数的两张图（如 16x16@2x 与 32x32@1x）在屏幕上的显示尺寸不同，必要时可以分别微调细节。小尺寸可以减少细节、加粗线条。
- Contents.json 示例（idiom 为 mac）：

~~~json
{
  "images" : [
    { "filename" : "icon_16x16.png", "idiom" : "mac", "scale" : "1x", "size" : "16x16" },
    { "filename" : "icon_16x16@2x.png", "idiom" : "mac", "scale" : "2x", "size" : "16x16" },
    { "filename" : "icon_32x32.png", "idiom" : "mac", "scale" : "1x", "size" : "32x32" },
    { "filename" : "icon_32x32@2x.png", "idiom" : "mac", "scale" : "2x", "size" : "32x32" },
    { "filename" : "icon_128x128.png", "idiom" : "mac", "scale" : "1x", "size" : "128x128" },
    { "filename" : "icon_128x128@2x.png", "idiom" : "mac", "scale" : "2x", "size" : "128x128" },
    { "filename" : "icon_256x256.png", "idiom" : "mac", "scale" : "1x", "size" : "256x256" },
    { "filename" : "icon_256x256@2x.png", "idiom" : "mac", "scale" : "2x", "size" : "256x256" },
    { "filename" : "icon_512x512.png", "idiom" : "mac", "scale" : "1x", "size" : "512x512" },
    { "filename" : "icon_512x512@2x.png", "idiom" : "mac", "scale" : "2x", "size" : "512x512" }
  ],
  "info" : { "author" : "xcode", "version" : 1 }
}
~~~

- Info.plist 中，CFBundleIconName（macOS 10.13 起）指向资源目录里的图标资源名；没有它时使用 CFBundleIconFile。Xcode 一般会自动处理，手动改名后要检查。

### .icns（官网分发或脚本打包）

- .iconset 文件夹里放同样命名的 10 张 PNG，文件名必须以 icon_ 开头，图片必须是正方形且像素与文件名一致。
- macOS 上：`iconutil -c icns AppIcon.iconset -o AppIcon.icns`；反向导出用 `iconutil -c iconset AppIcon.icns`。

## 5. 菜单栏模板图标

- 菜单栏附加项（menu bar extra）的图标建议用符号或简洁的界面图标。界面图标和 SF Symbols 都用**黑色和透明**定义形状，系统会给黑色部分着色，使它在深色、浅色菜单栏以及被选中时都正常显示。
- AppKit：模板图只能由黑色和透明组成，可以用 alpha 调整黑色部分的不透明度。代码里设置 image.isTemplate = true，或在资源目录 Attributes 中把 Render As 设为 Template Image。
- 资源目录写法：imageset 的 properties 中设置 "template-rendering-intent": "template"。如果没有这个字段，文件名以 Template 结尾的图片也会被当作模板。
- 尺寸：HIG 写明菜单栏高度为 24 pt（运行时可用 `NSStatusBar.system.thickness` 读取实际值）。Apple 没有在当前文档中规定菜单栏图标的固定尺寸，常用做法是 1x 高 16–18 点（@2x 为 32–36 px），四周留少量空隙。make_menubar_template.py 默认按 18 点处理，可用 --height 修改。
- 优先考虑 SF Symbols：矢量、自动适配深浅色，并且有多种语言和文字系统的本地化变体。
- SwiftUI 的 MenuBarExtra 可以直接用 systemImage；用自定义图片时用 MenuBarExtra(_:image:content:)，标题会作为辅助功能标签。只在菜单栏显示的应用通常设置 LSUIElement = true。
- 矢量自定义界面图标用 PDF 或 SVG，系统会自动适配高分辨率。

## 6. 文档图标

- 如果应用支持自定义文档类型但没有提供文档图标，macOS 会把应用图标和扩展名合成到文档图标上。
- 自定义文档图标可以由背景填充、中心图和文字任意组合，系统负责叠放、定位、裁切，并加上折角。
- 背景图尺寸：512@1x / 1024@2x、256@1x / 512@2x、128@1x / 256@2x、32@1x / 64@2x、16@1x / 32@2x。
- 中心图是整个画布的一半大小，可提供 256@1x / 512@2x、128@1x / 256@2x、32@1x / 64@2x、16@1x / 32@2x。留出约 10% 的边距，图形约占画布 80%。
- 背景右上角不要放重要内容，那里会被白色折角盖住。小尺寸要减少细节。
- 默认在底部显示扩展名，可以换成更短、更易懂的词；系统会自动把文字全部大写。
- 在 Info.plist 的 CFBundleDocumentTypes 中用 CFBundleTypeIconFile 指定文档图标文件。

## 7. 多语言发布时的图标

### 7.1 图标本身不放文字
- 图标里的文字不会随语言变化，也影响辅助功能。多语言应用尤其应该用图形表达。
- 如果一定要有字符（例如品牌首字母），确认它在各语言用户看来没有歧义。

### 7.2 文化敏感和方向性符号
- 手势、动物、颜色、宗教或文化符号在不同地区含义可能不同。HIG 提醒颜色常有地域性含义（例如白色在一些地方与丧事相关），要确认目标地区的理解一致。
- 界面图标中如果出现文字或字符，需要为相应语言提供本地化版本；表示阅读方向的图标要准备 RTL 版本。
- 不要镜像照片、插画和一般图形，镜像可能改变含义。应用图标通常保持固定方向。
- 资源目录的图片可以设置 language-direction（left-to-right / right-to-left），用于需要随书写方向镜像的界面图片；也可以为图片资源添加本地化版本。资源目录可本地化的类型包括图片集、符号集等，**应用图标集不在其中**，所以不要指望按语言切换应用图标。

### 7.3 图标旁边显示的名称
- 访达、程序坞、启动台、菜单栏的应用菜单、关于窗口等位置会在图标旁或附近显示应用名称。名称按语言本地化：
  - InfoPlist.strings：在每个 `<语言>.lproj/InfoPlist.strings` 中写 `"CFBundleDisplayName" = "本地化名称";`，例如 `zh-Hans.lproj` 写 `"CFBundleDisplayName" = "随手兜";`，`en.lproj` 写 `"CFBundleDisplayName" = "Tuckivo";`。
  - 或使用 InfoPlist.xcstrings 字符串目录，在 Xcode 中为 CFBundleDisplayName 添加各语言。
- CFBundleName 是较短的名称，文档写明最多 15 个字符；没有设置 CFBundleDisplayName 时系统可能显示它。长名称在空间有限的地方可能被截断，建议为每种语言准备简短名称。
- 名称翻译要符合当地习惯，而不是逐字翻译；品牌名可以保留原文，也可以使用当地通行写法，保持各语言一致。
- 阿拉伯文、希伯来文名称与拉丁字母或数字混排时，显示顺序可能出乎意料，要在对应语言的系统里实际查看。
- 上架后如果要更换图标，需要提交新版本（App Store Connect 帮助说明）。App Store 产品页上的名称和图标也要保持一致，避免让用户混淆（审核指南 2.3.8）。
- 用 `scripts/check_localized_names.py` 批量检查各语言名称是否缺失、为空、过长（显示名按显示宽度、CFBundleName 按 15 个字符），以及翻译状态不是 translated 的条目。

## 8. 图标相关的上传校验与审核问题

| 问题 | 说明与处理 |
|---|---|
| 1024 大图标含 alpha 通道 | 上传时可能报 “Invalid large app icon … can't be transparent or contain an alpha channel”。处理：把透明区域合成到不透明背景上，并去掉 alpha 通道（generate_appiconset.py --flatten '#RRGGBB'）。注意：即使所有像素都不透明，只要文件带 alpha 通道也可能被判定不合格，所以要输出 RGB PNG。本次没有找到 Apple 当前页面上关于这条规则的原文，以上来自开发者公开报告的报错信息，请以上传结果为准。旧版 macOS 风格图标四周有透明边距，和这条要求有冲突，遇到时优先改用 .icon 文件。 |
| 缺少 512pt@2x 图标 | 有开发者报告上传时报 ITMS-90236：资源目录中缺少 512x512@2x 图标。确保 1024 图放进了 App Store 对应的槽位。 |
| 预先裁圆角或带透明圆角 | 与现行 HIG 冲突，边缘可能出现锯齿。提供方形满幅图。 |
| 图标里有其他平台的名称、图标或图像 | 审核指南 2.3.10。 |
| 使用他人的图标、品牌或产品名 | 审核指南 4.1(c)，以及 2.3.9（确保拥有素材权利）。 |
| 图标与名称、截图不一致 | 审核指南 2.3.8，大小图标、备用图标等都应相似。 |
| 图标含“For Kids”等面向儿童的字样但应用不在儿童分类 | 审核指南相关条款。 |
| 图标内容不适合 4+ | 审核指南 2.3.8 要求图标、截图、预览符合 4+。 |
| 图标中仿制 Apple 硬件 | HIG 明确不要这样做。 |
| actool 警告 “Failed to generate flattened icon stack…” | Xcode 26 发行说明称这是错误的警告，可以忽略。 |
| 旧系统上看不到图标 | Xcode 26 发行说明曾记录：加入 macOS target 的 Icon Composer 图标在旧版 macOS 的访达、Spotlight、程序坞中不显示（已修复）。升级 Xcode 后在旧系统上复查。 |

## 9. 脚本

所有脚本位于 scripts/。Python 脚本跨平台，需要 Pillow（check_localized_names.py 只用标准库）。

| 脚本 | 作用 |
|---|---|
| generate_appiconset.py | 从 1024 PNG 生成 AppIcon.appiconset（含 Contents.json）或 .iconset |
| validate_appiconset.py | 校验尺寸、正方形、PNG 格式、Contents.json 槽位、1024 的 alpha |
| make_icns.sh | **仅 macOS**：用 sips + iconutil 生成 .icns |
| pack_icns.py | 跨平台 .icns 打包器，Linux 上替代 make_icns.sh |
| make_menubar_template.py | 从黑色透明 PNG 生成菜单栏模板 imageset（1x/2x） |
| check_localized_names.py | 检查各语言 InfoPlist.strings / InfoPlist.xcstrings 中的应用名称 |

~~~bash
# 1) 生成（源图是 RGB 时输出保持 RGB，不带 alpha）
python3 scripts/generate_appiconset.py icon_1024.png -o Assets.xcassets/AppIcon.appiconset --preview preview.png

# 源图带透明时，合成到背景色并去掉 alpha
python3 scripts/generate_appiconset.py icon_1024.png -o AppIcon.appiconset --flatten '#FFFFFF'

# 旧版 macOS 网格（824/1024，带透明边距），仅在确认需要时使用
python3 scripts/generate_appiconset.py icon_1024.png -o AppIcon.appiconset --style legacy-inset

# 小尺寸手工优化后覆盖自动缩放结果
python3 scripts/generate_appiconset.py icon_1024.png -o AppIcon.appiconset --overrides small_overrides/

# 2) 校验（--alpha error 把 1024 带 alpha 当作错误）
python3 scripts/validate_appiconset.py Assets.xcassets/AppIcon.appiconset --alpha error

# 3) .icns
./scripts/make_icns.sh icon_1024.png AppIcon.icns                    # macOS
./scripts/make_icns.sh --from-iconset AppIcon.appiconset AppIcon.icns # macOS
python3 scripts/pack_icns.py --from-png icon_1024.png -o AppIcon.icns # Linux / 跨平台
python3 scripts/pack_icns.py --from-iconset AppIcon.appiconset -o AppIcon.icns

# 4) 菜单栏模板图标（@2x 源图，默认高 36px）
python3 scripts/make_menubar_template.py menubar_36.png --name MenuBarIcon -o Assets.xcassets

# 5) 各语言名称
python3 scripts/check_localized_names.py MyApp/ --locales zh-Hans,en,ja,de,ar
python3 scripts/check_localized_names.py MyApp/InfoPlist.xcstrings --locales zh-Hans,en,ja,de,ar
~~~

说明：
- 自动缩放使用 Lanczos。16、32 像素的小图如果发虚，建议手工绘制小尺寸版本，再用 --overrides 放入。
- generate_appiconset.py 会保留源图的 ICC 色彩配置。
- pack_icns.py 把 PNG 数据写入 icns 容器，包含全部 10 个尺寸；它生成的文件已在 Linux 上用 Pillow 读回验证，但没有在 macOS 上验证。
- make_icns.sh 没有在 macOS 上实测。

## 10. 上架前检查清单

- [ ] 源图 1024×1024，方形满幅，没有预先裁圆角，没有自己加的高光、投影。
- [ ] 主体居中，对照 Apple 官方模板网格检查边距。
- [ ] 图标里没有文字，或只有必要的品牌助记符。
- [ ] 缩小到 16、32 像素仍然能认出。
- [ ] 在 Icon Composer 中检查 default、dark、mono（clear / tinted）外观，以及新旧设计世代。
- [ ] 如果支持旧版 macOS，在旧系统上检查图标大小是否与其他应用一致。
- [ ] appiconset 有全部 10 个尺寸，Contents.json 的 idiom 为 mac，1024 图在 512x512@2x 槽位。
- [ ] 1024 图不含 alpha 通道（validate_appiconset.py --alpha error 通过）。
- [ ] 菜单栏图标是黑色 + 透明的模板图，深色、浅色菜单栏和选中状态都检查过。
- [ ] 文档图标（如有）在 16 px 下仍可辨认，右上角没有重要内容。
- [ ] 没有他人品牌、其他平台图标、Apple 硬件仿制品，内容符合 4+。
- [ ] 各语言的 CFBundleDisplayName 都已填写，名称简短，RTL 语言显示正常。
- [ ] 更换图标时已创建并提交新版本。

## 参考来源

- HIG App icons: https://developer.apple.com/design/human-interface-guidelines/app-icons
- HIG Icons（含 macOS 文档图标）: https://developer.apple.com/design/human-interface-guidelines/icons
- HIG The menu bar: https://developer.apple.com/design/human-interface-guidelines/the-menu-bar
- HIG Right to left: https://developer.apple.com/design/human-interface-guidelines/right-to-left
- HIG Inclusion: https://developer.apple.com/design/human-interface-guidelines/inclusion
- HIG SF Symbols: https://developer.apple.com/design/human-interface-guidelines/sf-symbols
- Icon Composer: https://developer.apple.com/icon-composer/
- Apple Design Resources: https://developer.apple.com/design/resources/
- Creating your app icon using Icon Composer: https://developer.apple.com/documentation/xcode/creating-your-app-icon-using-icon-composer
- Configuring your app icon using an asset catalog: https://developer.apple.com/documentation/xcode/configuring-your-app-icon
- Xcode 26 Release Notes: https://developer.apple.com/documentation/xcode-release-notes/xcode-26-release-notes
- Xcode 27 Release Notes: https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes
- Adopting Liquid Glass: https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass
- NSImage.isTemplate: https://developer.apple.com/documentation/appkit/nsimage/istemplate
- NSStatusBar.thickness: https://developer.apple.com/documentation/appkit/nsstatusbar/thickness
- MenuBarExtra: https://developer.apple.com/documentation/swiftui/menubarextra
- CFBundleName: https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundlename
- CFBundleIconName: https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleiconname
- Localizing assets in a catalog: https://developer.apple.com/documentation/xcode/localizing-assets-in-a-catalog
- App Store Connect Help, Add an app icon: https://developer.apple.com/help/app-store-connect/manage-app-information/add-an-app-icon
- App Review Guidelines: https://developer.apple.com/app-store/review/guidelines/
- High Resolution Guidelines for OS X（iconset 命名与 iconutil，存档）: https://developer.apple.com/library/archive/documentation/GraphicsAnimation/Conceptual/HighResolutionOSX/Optimizing/Optimizing.html
- Asset Catalog Format Reference, App Icon（存档）: https://developer.apple.com/library/archive/documentation/Xcode/Reference/xcode_ref-Asset_Catalog_Format/AppIconType.html
- Asset Catalog Format Reference, Image Set（存档）: https://developer.apple.com/library/archive/documentation/Xcode/Reference/xcode_ref-Asset_Catalog_Format/ImageSetType.html
- Internationalization and Localization Guide, Localizing Your App（InfoPlist.strings，存档）: https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPInternational/LocalizingYourApp/LocalizingYourApp.html
- Information Property List Key Reference（存档）: https://developer.apple.com/library/archive/documentation/General/Reference/InfoPlistKeyReference/Articles/CoreFoundationKeys.html
