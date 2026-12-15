---
name: mac-appstore-screenshots
description: >-
  用这个 skill：当要为 Mac App Store 制作、改版或本地化商店截图时，包括核对 Apple 接受的 Mac 截图尺寸与数量、
  在 macOS 上截取干净的窗口或菜单栏画面、规划一组截图的顺序和标题文案、用脚本批量合成带背景和标题的多语言截图，
  以及上传 App Store Connect 前逐项检查。
---
# Mac App Store 截图：从截屏到多语言成品

**中文简介**：这个 skill 帮 Mac 独立开发者做出符合 Apple 规格、能讲清楚产品价值的 Mac App Store 截图。内容包括官方尺寸与数量、macOS 截屏方法、Mac 特有的构图、标题文案、多语言版本，以及一个用 Pillow 把原始截图合成为成品的脚本，支持中日韩、阿拉伯文等文字和按语言批量导出。

**English summary**: A practical workflow for Mac App Store screenshots: Apple's accepted Mac sizes and counts, clean capture on macOS, Mac-specific layouts (framed window, menu bar apps, full desktop), headline copy, per-locale variants, and a Pillow script that frames raw captures and batch-exports localized screenshots, with an upload checklist.

适用对象：Mac 应用开发者、独立开发者，以及帮他们准备商店素材的人。只用免费工具（macOS 自带截屏、Python + Pillow）。

## 使用方法 / How to use

**安装 / Install**：把整个 `mac-appstore-screenshots/` 文件夹复制到所用工具的 skills 目录（例如 Cursor、Claude Code、Codex 各自的 skills 文件夹），保持 `SKILL.md` 和 `scripts/` 在同一文件夹里。
Copy the whole `mac-appstore-screenshots/` folder into your tool's skills directory, keeping `SKILL.md` and `scripts/` together.

**触发示例 / Example prompts**
- 「帮我规划 Tuckivo 的 Mac App Store 截图，一共 5 张，给出每张的标题和构图。」
- 「把这几张窗口截图做成 2880×1800 的商店截图，并导出简体中文、英文、日文、德文、阿拉伯文版本。」
- 「检查这个文件夹里的截图能不能上传到 Mac App Store。」
- "Plan 5 Mac App Store screenshots for my menu bar app, with headlines and layouts."
- "Turn these raw window captures into localized 2880x1800 Mac App Store screenshots for zh-Hans, en, ja, de and ar."

**需要提供的输入 / Inputs**
- 应用名称、主要功能、目标用户；已有的原始截图（最好是 Retina 下的窗口截图）。
- 需要的语言列表（用 App Store Connect 的语言代码，如 zh-Hans、en-US、ja、de-DE、ar-SA）。
- 品牌色或想要的风格（浅色 / 深色 / 品牌色）。没有就用默认浅色主题。

**你会得到 / Outputs**
- 一张截图规划表：顺序、每张的卖点、构图、标题和副标题（每种语言一列）。
- 成品图：Apple 接受的尺寸、无透明通道，按 `<语言>/<序号>.png` 存放。
- 检查结果：尺寸、格式、透明通道是否合格，加上传前清单。

## 最快上手 / Quick start

```bash
python3 -m pip install Pillow                      # macOS 上排阿拉伯/希伯来/泰/印地文还要：brew install fribidi
cd mac-appstore-screenshots
python3 scripts/compose_mac_screenshot.py --batch templates/shots.csv --out-dir out/   # 用自带示例图试跑 5 种语言
python3 scripts/compose_mac_screenshot.py --check out/*/*.png                          # 全部 OK 才能上传
```

换成自己的：按第 3 节在每种语言的真实界面下截窗口图，放进 `raw/<locale>/`；按第 5 节写标题；把 `templates/shots.csv` 复制一份改 `input` 和 `headline` 列，再跑上面两条命令。locale 列建议直接写 App Store Connect 的语言代码（`zh-Hans`、`en-US`、`ja`、`de-DE`、`ar-SA`），输出文件夹就和上传时要选的语言一一对应。

## 1. Apple 官方规格（Mac）

来源：App Store Connect Help「Screenshot specifications」。

| 项目 | 要求 |
|---|---|
| 尺寸 | 16:10，四选一：1280 × 800、1440 × 900、2560 × 1600、2880 × 1800 像素 |
| 数量 | 每个设备尺寸至少 1 张，最多 10 张 |
| 格式 | .jpeg、.jpg 或 .png |
| 透明 | 不能带 alpha 通道或透明区域 |
| 是否必需 | Mac 应用必须提供 |

建议：
- **统一用 2880 × 1800**。Retina 截图本身就是 2 倍像素，细节最清楚；小尺寸在大屏上会显得糊。
- 同一组截图、同一种语言里只用一种尺寸，不要混用。
- 窗口截图（Shift-Command-4 + 空格）保存的 PNG 通常带透明的圆角和阴影，尺寸也不是 16:10，**不能直接上传**，要先放到背景上合成（本 skill 的脚本会自动去掉透明通道）。上传前用脚本的 `--check` 确认。

## 2. 审核对截图内容的要求

来自 App Review Guidelines 2.3 和审核参考页「2.3.3」：

- 截图要展示应用**正在使用**的样子，不能只放标题图、登录页或启动画面（2.3.3）。可以加文字和图像叠加。
- 每种设备的一组截图里，**超过一半必须展示应用正在使用**。例如 5 张里至少 3 张、4 张里至少 3 张。其余几张可以用营销图讲主要功能。
- 不要让叠加的文字或图形盖住应用的主要功能；不要只展示硬件或叠加层而没有应用界面。
- 每个新版本更新截图，让它和当前界面一致。
- 不要提交歪曲真实界面的截图或误导性宣传内容。
- 元数据（含截图）要适合所有年龄，符合 4+ 分级标准（2.3.8）。
- 截图里用到的素材你要有使用权；用虚构的账号和数据，不要用真人的资料（2.3.9）。
- 截图等元数据不要写价格，也不要堆砌与内容无关的词（2.3.7）。
- 不要出现其他平台的名称、图标或形象（2.3.10），例如截图里露出 Windows 标志或 Android 手机。
- 截图可以按本地化分别制作，每种本地化同样要满足「多数展示应用正在使用」。

## 3. 在 macOS 上截取素材

以下命令和快捷键只在 macOS 上使用；本 skill 没有在 macOS 上实测这些命令，第一次用时先截一张确认效果。

### 3.1 截屏前把桌面收拾干净
- 隐藏桌面图标和小组件：系统设置 > 桌面与程序坞（Desktop & Dock），在「桌面与台前调度」里关闭「在桌面上」显示项目，在「小组件」里关闭「在桌面上」显示小组件。文件不会被删除。
- 换一张干净的系统壁纸；关掉通知（打开专注模式），退出或隐藏无关应用。
- 菜单栏里与产品无关的第三方图标先隐藏或退出，免得干扰视线。
- 用演示数据：虚构的文件名、人名、邮箱；清掉真实的聊天记录、路径里的用户名、内部网址。

### 3.2 截取方式
| 目的 | 做法 |
|---|---|
| 只截一个窗口 | Shift-Command-4，再按空格，点窗口；或 `screencapture -o -l <窗口ID> win.png` |
| 整个屏幕（含菜单栏、程序坞） | Shift-Command-3，或 `screencapture -x full.png` |
| 菜单栏应用的弹出面板 | 打开面板后 Shift-Command-3 截整屏，或 `screencapture -T 3 -x full.png`（延时 3 秒，留时间打开面板） |
| 选一块区域 | Shift-Command-4 拖选 |

`screencapture` 常用参数：`-x` 不播放声音；`-o` 窗口截图不带阴影；`-l <窗口ID>` 按窗口 ID 截取；`-T <秒>` 延时；`-R x,y,w,h` 截取矩形区域。窗口 ID 可以用下面的 Swift 小脚本列出（macOS 专用，需要安装 Xcode 命令行工具；这段脚本没有在 macOS 上运行过，也可以直接用 Shift-Command-4 + 空格手动截窗口）：

```bash
cat > /tmp/winid.swift <<'EOF'
import CoreGraphics
let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as! [[String: Any]]
for w in list {
    let owner = w[kCGWindowOwnerName as String] as? String ?? ""
    let name = w[kCGWindowName as String] as? String ?? ""
    let id = w[kCGWindowNumber as String] as? Int ?? 0
    let layer = w[kCGWindowLayer as String] as? Int ?? 0
    if layer == 0 { print(id, owner, name) }
}
EOF
swift /tmp/winid.swift
screencapture -o -l <窗口ID> win.png
```

建议窗口截图加 `-o` 去掉系统阴影，合成时由脚本统一加阴影，效果更一致。

### 3.3 Retina 与清晰度
- 在 Retina 屏幕上截图，得到的是 2 倍像素。把窗口调大一些再截，合成时只缩小不放大，文字才清楚。
- 脚本在窗口图被放大时会提示「被放大 … 倍，可能发虚」。
- 截屏工具的「捕捉格式」可选 HDR 或 SDR。商店截图用 SDR，颜色在普通屏幕上更稳定。

### 3.4 深色与浅色模式
- Apple 建议：应用支持深色模式时，至少放一张展示深色模式效果的截图。
- 一组里浅色、深色不要来回跳。常见做法：大部分用浅色，挑一张深色模式作为单独卖点；或者整组统一深色背景。

### 3.5 各语言的界面
每种语言最好用**该语言的真实界面**截图，不要只换标题、界面仍是中文。让已打包的应用临时用某种语言启动（只影响这一次，不改系统设置）：

```bash
open -n -a "应用名" --args -AppleLanguages '(ja)'
open -n -a "应用名" --args -AppleLanguages '(ar)'
```

这个方法在 macOS 27.2.1 上验证过可以切换已打包应用的界面语言（此前在准备 apple-style-promo-video skill 时实测）。截完退出应用即可。阿拉伯文、希伯来文界面会整体镜像，截图前检查布局有没有错位。

## 4. Mac 构图方式

| 构图 | 适合 | 做法 | 脚本参数 |
|---|---|---|---|
| 标题在上 + 窗口居中 | 大多数功能截图，最通用 | 渐变背景，窗口加圆角和阴影 | `--layout top` |
| 窗口在上 + 标题在下 | 想让窗口更大、或标题较长时 | 同上，文字放底部 | `--layout bottom` |
| 整屏铺满 | 需要展示桌面、程序坞、多窗口协作的场景 | 整屏截图等比铺满并居中裁切 | `--layout bleed` |
| 菜单栏应用 | 菜单栏图标 + 弹出面板 | 取整屏顶部一条，贴顶，底边渐隐，下方放标题 | `--layout menubar` |

要点：
- **窗口要够大**：脚本默认窗口最大宽度为画面的 84%，商店页面里的缩略图也要能看清界面；界面字太小时，考虑放大局部或减少窗口里的无关区域。
- **多窗口**：主窗口在前、辅助窗口错开在后，或用整屏构图展示它们的位置关系；不要让窗口互相遮住关键内容。
- **菜单栏应用**：一定要让人看到菜单栏图标和从它展开的面板，否则看不出这是菜单栏应用。面板尽量靠近它的菜单栏图标。
- **局部放大**：界面细节很小时，可以在窗口旁边叠加一块放大的局部（自己用图像工具加），但不要遮住主要界面。
- 一组截图保持同一背景、同一字体、同一标题位置，看起来才像一套。

## 5. 标题文案

- **一张只讲一个好处**，写用户得到什么，而不是功能名称。「三秒找回复制过的内容」比「剪贴板历史」更好。
- **前三张最重要**：没有 App 预览视频时，搜索结果里会显示前 1 到 3 张截图。
  1. 第 1 张：产品最核心的价值，一眼看懂这是什么、能帮我做什么。
  2. 第 2 张：最常用或最有差异的功能。
  3. 第 3 张：第二个重要卖点，或使用场景。
  后面几张依次介绍其他功能、深色模式、隐私或本地处理等。
- 长度：中文标题建议 6–14 个字，英文建议不超过 8 个词；副标题可省。太长脚本会自动缩小字号，缩到最小仍放不下会给出提示。
- 标题和界面不要重复同一句话；界面里已经写清楚的内容，标题讲好处即可。
- 不写价格、「免费」「第一」「最佳」这类无法证实或与截图无关的说法，不提其他平台或其他应用。
- 字体要有商用授权。脚本默认找 Noto Sans CJK、Inter、Rubik、Sarabun、Mukta 等开源字体（SIL Open Font License）。

规划表模板：

| 序号 | 卖点（一个） | 构图 | 界面状态 | 中文标题 | 中文副标题 |
|---|---|---|---|---|---|
| 1 | 核心价值 | top | 主界面，演示数据 | [标题] | [副标题] |
| 2 | 差异功能 | top | 功能操作中 | [标题] | |
| 3 | 第二卖点 | bottom | … | [标题] | |
| 4 | 菜单栏 / 快捷操作 | menubar | 面板展开 | [标题] | |
| 5 | 深色模式或隐私 | top | 深色模式 | [标题] | |

## 6. 多语言版本

- Apple 建议为应用提供的每种语言本地化截图。App Store 元数据支持的语言见「App Store localizations」页面（包括简体中文、繁体中文、日文、阿拉伯文、希伯来文、泰文、印地文等）。
- 新加一种语言时，截图默认沿用主要语言的截图。所以上传后要逐个语言检查，确认没有漏换。
- **改写而不是直译**：按当地用户的说法重写卖点，保留意思，不强求字数一致。
- **长度会变**：德语、俄语等译文常常比英文长；脚本会自动换行（最多 2 行）并缩小字号，但仍然建议人工看一眼是否太小。手动换行可在文案里写 `\n`。
- **字体**：中文用 Noto Sans CJK SC（繁体用 TC），日文用 JP 字形，韩文用 KR 字形；阿拉伯文、希伯来文用同时含拉丁字母的字体（脚本默认 Rubik），否则「PDF」这类英文会变成方框；泰文用 Sarabun；印地文用 Mukta。脚本发现字体缺字时会提示。
- **阿拉伯文、希伯来文**：需要 Pillow 的 raqm 才能正确连写和排序（泰文、印地文的上下标符号也靠它）。pip 装的 Pillow 自带 raqm，但要系统里有 FriBiDi 才能启用：Linux 上一般已有；macOS 上运行 `brew install fribidi`。用 `--list-fonts` 确认 `raqm: True`，否则脚本会给出警告。标题保持居中。
- **泰文、印地文**：上下有叠加符号，行距不要压得太紧；泰文没有空格分词，长句可能不会自动换行，必要时手动加 `\n`。
- 每种语言用对应语言的界面截图（见 3.5），文件按语言分文件夹。
- 日期、数字、单位按当地习惯写；截图里的演示数据也尽量换成当地常见的名字和格式。

## 7. 用脚本合成

脚本：`scripts/compose_mac_screenshot.py`，依赖 Python 3.9+ 和 Pillow（`python3 -m pip install Pillow`）。已在 Linux 上实测；macOS 上用法相同，但没有实测。

单张：

```bash
python3 scripts/compose_mac_screenshot.py \
  --input raw/window.png --locale zh-Hans \
  --headline "三秒找回复制过的内容" --subtitle "文字、图片、文件都在手边" \
  --size 2880x1800 --layout top --theme light \
  --out out/zh-Hans/01.png
```

批量（CSV，UTF-8）：

```bash
python3 scripts/compose_mac_screenshot.py --batch shots.csv --out-dir out/
```

CSV 模板：

```csv
locale,input,headline,subtitle,output,size,layout,theme
zh-Hans,raw/zh-Hans/01.png,三秒找回复制过的内容,文字图片都在手边,01.png,2880x1800,top,light
en-US,raw/en-US/01.png,Find anything you copied in seconds,Text and images within reach,01.png,2880x1800,top,light
ja,raw/ja/01.png,コピーしたものをすぐに見つける,,01.png,2880x1800,top,light
de-DE,raw/de-DE/01.png,Alles Kopierte sofort wiederfinden,,01.png,2880x1800,top,light
ar-SA,raw/ar-SA/01.png,اعثر على كل ما نسخته في ثوانٍ,,01.png,2880x1800,top,light
```

- 必填列：`locale`、`input`、`headline`。可选列：`subtitle`、`output`、`size`、`layout`、`theme`、`bg`、`bg2`、`text_color`、`sub_color`、`font`、`crop`、`window_width`、`radius`、`shadow`、`trim_alpha`、`band`。
- `input` 相对路径先按 CSV 所在文件夹找，找不到再按当前文件夹找。
- 输出到 `<out-dir>/<locale>/<output>`；没写 `output` 时按该语言的顺序自动命名 `01-原文件名.png`。
- 文案里有逗号时用英文双引号包起来。
- 带透明阴影边的窗口截图会自动裁掉透明边（`--no-trim-alpha` 可关闭）；不透明的区域截图会自动加圆角。
- `crop` 格式 `left,top,right,bottom`，用于从整屏截图里裁出窗口。
- 输出为 RGB PNG；输出文件名以 .jpg 结尾时保存为 JPEG。每张生成后自动检查尺寸、格式和透明通道。

没有截图、想先试效果时，`--make-sample raw/window_alpha.png` 会画一张带透明阴影边的假窗口图（仓库里已附一张：`templates/raw/window_alpha.png`）。

检查已有成品：

```bash
python3 scripts/compose_mac_screenshot.py --check out/*/*.png
python3 scripts/compose_mac_screenshot.py --list-fonts
```

在 Mac 上也可以用自带的 `sips` 看尺寸（macOS 专用）：`sips -g pixelWidth -g pixelHeight out/zh-Hans/01.png`。

## 8. 上传前检查清单

- [ ] 每张都是 1280×800、1440×900、2560×1600 或 2880×1800 之一（推荐 2880×1800），同一组尺寸一致。
- [ ] PNG 或 JPEG，没有透明通道（`--check` 全部 OK）。
- [ ] 至少 1 张，最多 10 张。
- [ ] 超过一半的截图展示应用正在使用。
- [ ] 第 1 张讲清核心价值；前 3 张单独拿出来看也能明白产品是做什么的。
- [ ] 每张只讲一个好处，标题在缩略图大小下也能读清。
- [ ] 界面与当前版本一致；没有调试信息、真实个人信息、无关的桌面图标和通知。
- [ ] 应用支持深色模式的话，至少有一张深色模式截图。
- [ ] 没有价格、无法证实的排名说法、其他平台或其他应用的名称或形象。
- [ ] 每种语言都上传了对应语言的截图和界面，没有沿用主要语言的旧图。
- [ ] 阿拉伯文、希伯来文等文字方向正确，没有方框字。
- [ ] 上传位置：App Store Connect > App > 对应平台版本 > App Previews and Screenshots；其他尺寸或语言在右上角切换语言，并点「View All Sizes in Media Manager」。
- [ ] 版本提交审核并获批后，要修改截图需要创建新版本。

## 9. 常见问题

- **上传被拒，提示尺寸不对**：多半是直接上传了窗口截图（带透明边，尺寸不是 16:10）。先用脚本合成。
- **窗口看起来糊**：原图太小被放大。用 Retina 截图，或把窗口调大后重截。
- **标题被截断或太小**：缩短文案，或改用 `bottom` 版式。
- **阿拉伯文显示为分散的字母或顺序反了**：raqm 没启用。macOS 上 `brew install fribidi` 后重跑，`--list-fonts` 应显示 `raqm: True`。
- **中文、繁体显示成方框**：macOS 13 起苹方（PingFang）不在 /System/Library/Fonts 里，脚本会依次找 AssetsV2 里的苹方、~/Library/Fonts 里的 Noto、冬青黑体（Hiragino Sans GB）；都找不到时用 `--font` 指定字体文件。
- **菜单栏版式底边切在奇怪的位置**：用 `band` 调整顶部截图条高度（占画面比例，默认 0.44），或先用 `crop` 裁掉下方无关内容。

## 参考来源

- [App Store Connect Help：Screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/)
- [App Store Connect Help：Upload app previews and screenshots](https://developer.apple.com/help/app-store-connect/manage-app-information/upload-app-previews-and-screenshots/)
- [Apple Developer：Product page（截图数量、搜索结果展示、深色模式、本地化）](https://developer.apple.com/app-store/product-page/)
- [App Review Guidelines（2.3 准确的元数据）](https://developer.apple.com/app-store/review/guidelines/)
- [App Review 参考：2.3.3 Show your app in use with screenshots](https://developer.apple.com/help/app-review/guideline-reference/2-3-3-screenshots)
- [App Store Connect Help：Localize app information](https://developer.apple.com/help/app-store-connect/manage-app-information/localize-app-information/)
- [App Store Connect Help：App Store localizations](https://developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations/)
- [Apple 支持：在 Mac 上截屏或录屏](https://support.apple.com/guide/mac-help/take-a-screenshot-or-screen-recording-mh26782/mac)
- [Apple 支持：更改桌面与程序坞设置（隐藏桌面项目和小组件）](https://support.apple.com/guide/mac-help/change-desktop-dock-settings-mchlp1119/mac)
- [ss64：screencapture 参数说明](https://ss64.com/mac/screencapture.html)
- [SIL Open Font License](https://scripts.sil.org/OFL)
