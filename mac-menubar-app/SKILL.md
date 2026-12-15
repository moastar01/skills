---
name: mac-menubar-app
description: >-
  用这个 skill：当要开发、改造或上架一个 macOS 菜单栏（状态栏）应用，需要在 SwiftUI MenuBarExtra 和 AppKit NSStatusItem
  之间做选择、配置 LSUIElement 纯菜单栏应用并从中打开窗口和设置、用 SMAppService 做登录时启动、处理 Mac App Store 沙盒下的
  权限（辅助功能、全局快捷键、剪贴板、security-scoped bookmark 文件访问）、应对菜单栏空间不足和刘海遮挡、准备菜单栏应用的
  审核备注，或要把菜单栏应用本地化成多国语言（String Catalog、德语/CJK 长文本、RTL、用 -AppleLanguages 测试）时。
---
# macOS 菜单栏应用：开发与上架 Mac App Store

**中文简介**：这个 skill 帮独立开发者从零做出一个能上 Mac App Store 的菜单栏应用：选对技术方案、写好骨架代码、处理好沙盒权限和登录项、避开菜单栏被挤掉或被刘海挡住的问题、准备审核备注，并支持多国语言本地化。
适合做剪贴板、文件架、快捷工具等常驻菜单栏的 Mac 应用的开发者。

**English**: A practical guide to building and shipping a macOS menu bar (status item) app for the Mac App Store: choosing SwiftUI MenuBarExtra vs AppKit NSStatusItem, LSUIElement agent apps, launch at login with SMAppService, sandbox-safe permissions, crowded or notched menu bars, App Review notes, and localizing the app into many languages.
For indie developers building clipboard, file-shelf or utility apps that live in the menu bar.

## 使用方法 / How to use

**安装**：把整个 `mac-menubar-app/` 文件夹复制到所用工具的 skills 目录（例如 Claude Code 的 `~/.claude/skills/`，或 Cursor 的项目 skills 目录），保持 `SKILL.md`、`scripts/`、`templates/` 的相对位置不变。

**示例提问 / Example prompts**
- 「帮我把随手兜改成纯菜单栏应用，用 SwiftUI，要能打开设置窗口，并支持中英日德阿五种语言。」
- 「我的菜单栏应用被拒了，审核说找不到退出方式，帮我检查并写审核备注。」
- 「菜单栏应用要记住用户选的文件夹，沙盒下怎么做？」
- "Build a menu bar app skeleton with NSStatusItem and launch at login."
- "Check my Localizable.xcstrings for missing translations and menu bar text that is too wide in German."

**需要提供的输入**
- 应用类型：纯菜单栏应用，还是普通应用外加一个菜单栏图标。
- 最低支持的 macOS 版本（MenuBarExtra 需要 13，SettingsLink / openSettings 需要 14，SMAppService 需要 13）。
- 需要的能力：登录时启动、全局快捷键、读剪贴板、访问用户文件、联网等。
- 目标语言列表（例如 zh-Hans、en、ja、de、ar），以及是否已有 `.xcstrings` 或 `.strings` 文件。
- 是否上架 Mac App Store（决定是否必须沙盒）。

**你会得到**
- 选型建议和可直接改用的 Swift 骨架（`templates/`）。
- Info.plist 片段、entitlements 模板、多语言字符串样例、审核备注模板。
- 多语言检查报告（缺失翻译、占位符错误、状态栏文字过宽）和按语言测试的启动命令。
- 上架前检查清单。

## 最快上手 / Quick start（新建一个纯菜单栏应用）

1. Xcode 新建 macOS App（SwiftUI），最低系统设为 macOS 14。
2. 用 `templates/MenuBarExtraApp.swift` 替换自动生成的 `<名字>App.swift`，再把 `LaunchAtLogin.swift`、`FolderBookmark.swift` 拖进同一个 target；删掉自动生成的 `ContentView` 窗口场景。
3. Info.plist 加 `Application is agent (UIElement) = YES`（即 `LSUIElement`，见 `templates/Info-LSUIElement.plist`）；Signing & Capabilities 里打开 App Sandbox，按 `templates/App.entitlements` 只勾用到的权限。
4. 把 `templates/Localizable.xcstrings` 加进工程（已有 en、zh-Hans、ja、de、ar），编译运行，菜单栏出现图标、左键菜单里有「设置…」和「退出」即成功。
5. 加语言或改文案后跑 `python3 scripts/check_localizations.py MyApp/Localizable.xcstrings --langs zh-Hans,en,ja,de,ar`，再用 `bash scripts/localization_test_commands.sh "MyApp" zh-Hans en ja de ar` 打印的命令逐个语言打开看一遍。
6. 提交审核前填好 `templates/review-notes.md`，过一遍第 9 节清单。

要区分左右键、在图标旁显示动态文字，或已有 AppKit 代码时，第 2 步改用 `templates/StatusItemApp.swift`（两个骨架二选一）。

---

## 1. 先确定形态

| 形态 | 特征 | 适用 |
|---|---|---|
| 纯菜单栏应用 | `LSUIElement = YES`，没有 Dock 图标，也没有 App 菜单 | 剪贴板、文件架、开关类小工具 |
| 普通应用 + 菜单栏图标 | 有 Dock 图标和完整菜单，另外放一个状态栏图标做快捷入口 | 主界面是窗口的应用 |

要点：
- `LSUIElement` 的官方说明是：表示应用是在后台运行、不出现在 Dock 中的 agent 应用。它对应运行时的 activation policy `.accessory`（应用不出现在 Dock、没有菜单栏，但可以被代码激活，或在用户点击它的窗口时被激活）。
- 不要用 `LSBackgroundOnly`：那是“只在后台运行”的应用，不适合需要界面的工具。
- 纯菜单栏应用没有 App 菜单，所以「设置…」「退出」必须放进状态栏菜单里（见第 3、8 节）。

## 2. SwiftUI MenuBarExtra 还是 AppKit NSStatusItem

| | SwiftUI `MenuBarExtra` | AppKit `NSStatusItem` |
|---|---|---|
| 最低系统 | macOS 13 | 早期版本就有 |
| 写法 | 在 `App` 里声明一个 Scene，内容直接用 SwiftUI 视图 | 在 AppDelegate 里创建并**自己持有**，配置 `button` 和 `menu` |
| 样式 | `.menu`（下拉菜单）或 `.window`（类似 popover 的窗口，可放开关、列表） | 挂 `NSMenu`，或自己弹 `NSPopover` / 窗口 |
| 左右键区分、自定义点击行为 | 基本不能控制 | 可以：给 button 设 target/action，判断事件类型 |
| 显示/隐藏图标 | `isInserted` 绑定 | `isVisible` |
| 适合 | 新项目、界面以 SwiftUI 为主、只需要标准菜单或面板 | 需要精细控制、兼容旧系统、已有 AppKit 代码、要在状态栏显示动态文字或图标 |

建议：新项目优先 `MenuBarExtra`；需要区分左右键、在图标旁显示动态内容、或要兼容 macOS 12 及更早版本时用 `NSStatusItem`（`templates/StatusItemApp.swift` 本身支持 macOS 11+，但配套的 `LaunchAtLogin.swift` 需要 13+）。

HIG 的建议：点击菜单栏附加项时优先显示**菜单**而不是 popover，除非功能复杂到菜单放不下。所以默认用 `.menu`，内容确实需要控件时才用 `.window`。

注意：
- Apple 文档写明：只显示在菜单栏的应用，如果用户把这个附加项从菜单栏移除，应用会被自动结束。如果提供“隐藏菜单栏图标”的设置，要同时提供别的入口（见第 3 节）。
- `NSStatusBar.system.statusItem(withLength:)` 返回的对象不会被 status bar 持有，必须保存到属性里，否则会被释放、从菜单栏消失。
- 长度用 `NSStatusItem.variableLength`（随内容宽度变化）或 `NSStatusItem.squareLength`（等于菜单栏厚度的正方形）。
- 多个状态栏图标时，给每个设置 `autosaveName`；系统会根据它记住并恢复图标是否被用户移除。
- `isVisible` 在“因为菜单栏空间不足而暂时被隐藏”时仍然返回 true，不能用它判断图标是否真的看得见。
- 图标用模板图（template image）：只含黑色和透明，系统会按浅色/深色菜单栏和选中状态自动着色。SF Symbols 用 `NSImage(systemSymbolName:accessibilityDescription:)` 并设 `isTemplate = true`。菜单栏高度是 24 pt，图标要比它小一圈。

模板：
- `templates/MenuBarExtraApp.swift`：SwiftUI 骨架，含设置、登录时启动开关、可见的退出项。
- `templates/StatusItemApp.swift`：AppKit 骨架，含模板图标、每次打开前重建的菜单、再次打开应用时显示设置。

## 3. 纯菜单栏应用里打开窗口和设置

纯菜单栏应用没有 Dock 图标和 App 菜单，常见问题是“窗口打开了但在别的应用后面”或“找不到设置”。

1. **声明 Settings 场景**：SwiftUI 的 `Settings { ... }`。
2. **从菜单里打开设置**：macOS 14+ 可以用 `SettingsLink`，或读取 `@Environment(\.openSettings)` 后调用 `openSettings()`。在按钮动作里先调用 `NSApp.activate()`（macOS 14+）再打开，窗口才会到前面。
3. **打开普通窗口**：声明 `Window("标题", id: "main")`，用 `@Environment(\.openWindow)` 调 `openWindow(id: "main")`；窗口已打开时会把它带到前面。
4. **AppKit 写法**：自己创建 `NSWindow`，设 `isReleasedWhenClosed = false`，显示前 `NSApp.activate()`，再 `makeKeyAndOrderFront(nil)`。
5. **备用入口**：实现 `applicationShouldHandleReopen(_:hasVisibleWindows:)`，用户在应用已运行时再次打开它（例如在访达里双击）就显示设置或主窗口。AppKit 骨架直接这样做；SwiftUI 骨架通过 @NSApplicationDelegateAdaptor 接入，但其中查找 SwiftUI 设置窗口的方式未在 macOS 上验证，见模板注释。这样即使图标被挤掉、被刘海挡住或被用户隐藏，也还有办法进入应用。
6. **临时显示 Dock 图标**：确实需要时可以用 `NSApp.setActivationPolicy(.regular)` 切换，用完切回 `.accessory`。审核指南 2.4.5(iii) 说应用不应自动把自己的图标加到 Dock，所以不要在启动时自动这么做。

## 4. 登录时启动：SMAppService（macOS 13+）

当前推荐 API 是 ServiceManagement 框架的 `SMAppService`（macOS 13 起）。旧的 `SMLoginItemSetEnabled` 已被它取代。

```swift
import ServiceManagement

// 注册主应用为登录项
try SMAppService.mainApp.register()
// 取消
try SMAppService.mainApp.unregister()
// 当前状态
let status = SMAppService.mainApp.status   // .notRegistered / .enabled / .requiresApproval / .notFound
```

- `mainApp`：把主应用本身设为登录项。另有 `loginItem(identifier:)`、`agent(plistName:)`、`daemon(plistName:)` 用于辅助程序。
- 对主应用，`register()` 之后应用会在**之后的登录**时启动。
- `register()` 在已注册时返回 `kSMErrorAlreadyRegistered`；用户未批准时返回 `kSMErrorLaunchDeniedByUser`。
- `.requiresApproval`：已注册，但需要用户在系统设置里操作；用户在系统设置里撤销同意时也会是这个状态。此时用 `SMAppService.openSystemSettingsLoginItems()` 打开「登录项」设置页。
- 界面上的开关要以 `status == .enabled` 为准，不要只记自己存的布尔值，因为用户可能在系统设置里改过。
- **必须由用户选择**：审核指南 2.4.5(iii) 规定，Mac App Store 应用不得在未经同意的情况下在启动或登录时自动运行。默认关闭，只在用户打开开关时注册。

模板：`templates/LaunchAtLogin.swift`。

## 5. 沙盒与权限

Mac App Store 应用必须开启 App Sandbox（`com.apple.security.app-sandbox`）。只申请真正用到的权限。模板：`templates/App.entitlements`。

| 需求 | 沙盒做法 | entitlements |
|---|---|---|
| 读写用户选择的文件 | `NSOpenPanel` / `NSSavePanel`，SwiftUI 用 `fileImporter` / `fileExporter`，或拖放 | `com.apple.security.files.user-selected.read-only` 或 `...read-write` |
| 下次启动后继续访问用户选过的文件/文件夹 | security-scoped bookmark | 上面一项 + `com.apple.security.files.bookmarks.app-scope` |
| 联网 | URLSession 等 | `com.apple.security.network.client`（需要接受连接再加 `network.server`） |
| 给别的应用发 Apple Events | 需要用户授权 | `com.apple.security.automation.apple-events` |

### 5.1 文件访问：security-scoped bookmark
- 创建：`url.bookmarkData(options: [.withSecurityScope], ...)`；只需要以后读取时可以加 `.securityScopeAllowOnlyReadAccess`。`.withSecurityScope` 用于采用 App Sandbox 的应用。
- 解析自己保存的 security-scoped bookmark 后，系统**不会**自动把文件加入沙盒，必须先调用 `startAccessingSecurityScopedResource()`，用完调用 `stopAccessingSecurityScopedResource()`，两者要配对。不释放会泄漏内核资源，泄漏过多时应用在重新启动前无法再添加文件访问。
- bookmark 可能过期（`bookmarkDataIsStale == true`），这时在仍有访问权限时重新生成并保存。
- 模板：`templates/FolderBookmark.swift`。

### 5.2 辅助功能（Accessibility）
- 控制或读取其他应用界面要用辅助功能 API（如 `AXUIElement`），并先用 `AXIsProcessTrusted()` / `AXIsProcessTrustedWithOptions(_:)` 检查当前进程是否是受信任的辅助功能客户端。
- 沙盒应用**无法获得**辅助功能授权：开发者报告，开启沙盒后 `AXIsProcessTrustedWithOptions` 直接返回 false，不弹授权框，应用也不会出现在系统设置的辅助功能列表里。Apple 的沙盒文档没有列出任何可以开放辅助功能控制的 entitlement。因此依赖辅助功能的功能（窗口管理、模拟粘贴、读取其他应用内容等）不要放进 Mac App Store 版本，或改成不需要该权限的设计。这一点来自开发者实测而非 Apple 明文条款，提交前请在沙盒构建上自己验证。

### 5.3 全局快捷键
- 全局监听键盘事件不可靠：`NSEvent.addGlobalMonitorForEvents` 的文档说明，键盘类事件只有在启用了辅助功能或应用被信任为辅助功能访问时才能监听，而沙盒应用拿不到这个授权（见 5.2）。
- Carbon 的 `RegisterEventHotKey` 是很多 Mac App Store 菜单栏应用使用的全局快捷键做法，不需要辅助功能权限；但它是旧 API，Apple 现在的在线文档里没有对应页面，本 skill 没有实测它在当前系统沙盒中的表现。使用前在沙盒构建上验证，并始终提供菜单点击作为替代入口。
- 应用内快捷键用 SwiftUI 的 `.keyboardShortcut` 或 `NSMenuItem.keyEquivalent`，只在应用处于前台或菜单打开时有效。

### 5.4 剪贴板
- 读写用 `NSPasteboard.general`；用 `changeCount` 判断剪贴板是否变化，剪贴板历史类应用通常定时比较它。
- macOS 15.4 起 `NSPasteboard` 有 `accessBehavior`：用户可以在系统设置里按应用设置剪贴板访问行为。取值包括 `.default`（通用剪贴板默认在程序化访问时询问）、`.ask`、`.alwaysAllow`、`.alwaysDeny`。用户主动粘贴的操作不受影响。
- 只想知道剪贴板里是什么类型的内容时，用 `detectedPatterns(for:)`（macOS 15.4+），它不读取内容，也不会通知用户。
- 剪贴板历史属于记录用户活动：审核指南 2.5.14 要求记录用户活动前取得明确同意，所以首次启动时说明会保存剪贴板历史，并提供关闭和清空的选项。

### 5.5 排查沙盒问题
在 Xcode 运行应用并复现问题，看调试输出；或在「控制台」里搜索包含 "Sandbox" 的拒绝记录。Apple 给出的处理方向有三种：补充对应 entitlement、拆出辅助工具、或去掉不必要的访问。

## 6. 菜单栏空间不足与刘海

- HIG：菜单栏空间紧张时，系统优先显示菜单和必要的附加项；附加项太多时，系统可能隐藏一部分，以免挤占应用菜单。`MenuBarExtra` 的 `isInserted` 参数说明也写到：插入的项目是否可见，取决于当前有多少项目。
- HIG 还建议：不要依赖菜单栏附加项一定存在，并考虑用其他方式提供功能。
- 带刘海的 MacBook：如果应用的菜单栏项或窗口被摄像头区域挡住，Apple 支持页面给出的用户侧办法是退出应用，在访达「应用程序」中选中它，按 Command-I，勾选「Scale to fit below built-in camera」（缩放以适合内建摄像头下方区域）。开发者更新应用以适配这块区域后，这个选项不再出现。
- 应用侧的应对：
  1. 状态栏只放图标，最多加一个很短的数字；不要放应用名或长文字（德语等语言会更长，见第 7 节）。
  2. 提供备用入口：再次打开应用时显示设置或主窗口（第 3 节第 5 条）。
  3. 如果允许隐藏图标，要提示用户如何找回。
  4. 在 13/14 寸带刘海的 MacBook 上，打开多个菜单栏图标和应用菜单，实际看图标是否被挤掉或挡住。

## 7. 多语言本地化

### 7.1 String Catalog
1. Xcode：File → New → File from Template，选 String Catalog，默认文件名 `Localizable.xcstrings`。
2. 编译一次，Xcode 会从代码里的可本地化 API 自动提取字符串。
3. 在项目编辑器 Project → Info → Localizations 添加语言；在 String Catalog 里为每种语言填写译文。
4. SwiftUI 里字符串字面量（`LocalizedStringKey`）会自动查表；传入 `String` 变量则不会本地化。代码里生成的字符串用 `String(localized:defaultValue:)`。给字符串加 comment，说明它出现在哪里。
5. 应用名本地化：用 `InfoPlist.strings`，为各语言填写 `CFBundleDisplayName` / `CFBundleName`。
6. 样例：`templates/Localizable.xcstrings`（源语言 en，含 zh-Hans、ja、de、ar，带注释）。

### 7.2 翻译原则
- 用意译而不是逐字翻译：菜单项用各语言系统菜单的惯用说法（例如退出：简体中文「退出」、日本語「終了」、Deutsch「Beenden」），让用户一眼认出。
- 保留占位符和省略号的含义：「设置…」的省略号表示会打开窗口，各语言保持一致。
- 阿拉伯语等语言的数字写法可能不同，但数字本身的位数顺序不变。

### 7.3 状态栏宽度与长文本
- 状态栏图标旁的文字在德语里常常明显变长，日文片假名也会变长。**状态栏只放图标或数字**，说明文字放到 tooltip 和菜单里。
- 菜单项变长时菜单会变宽，一般不会截断，但 window 样式的面板要给文字留出换行空间，不要写死宽度后截字。
- 泰语、天城文（印地语）有上下叠加的符号，行高要留够，避免在固定高度的按钮里被裁切。
- 用 `scripts/check_localizations.py` 估算各语言状态栏文字宽度，并标出比源语言长很多的译文。宽度按 Unicode 东亚宽度估算（全角记 2），只是粗略值，最终以真机为准。

### 7.4 RTL（阿拉伯语、希伯来语等）
- 系统控件和标准布局默认会自动镜像；自定义布局时，leading/trailing 会随方向变化，left/right 不会。
- 表示文字方向、前进/后退的图标需要镜像；logo、通用符号（如对勾）和写实物体不要镜像。
- 菜单栏本身的左右位置由系统决定，应用只需要保证自己的菜单、面板和设置窗口在 RTL 下正确镜像。

### 7.5 按语言测试
- Xcode 运行：Product → Scheme → Edit Scheme → Run → Options，选择 App Language 和 App Region。伪语言也在这里选：Double Length Pseudolanguage 检查长文本，Right to Left Pseudolanguage 检查镜像。
- 已打包的应用，在终端用启动参数：
  ```bash
  open -n -a "MyApp" --args -AppleLanguages "(de)"
  open -n -a "MyApp" --args -AppleLanguages "(ar)" -NSForceRightToLeftWritingDirection YES -AppleTextDirection YES
  open -n -a "MyApp" --args -NSDoubleLocalizedStrings YES
  ```
  `-AppleLanguages` 这种 `open --args` 用法在 macOS 27.2.1 上对已打包应用实测有效（在本仓库另一个 skill 的验证中完成），只影响本次启动。
- 也可以只改某个应用的语言：系统设置 → 通用 → 语言与地区 → 应用程序。
- 每个语言都检查：状态栏图标和文字、菜单项、tooltip、设置窗口、登录项提示、退出项是否可见。
- 批量生成命令：`scripts/localization_test_commands.sh "MyApp" zh-Hans en ja de ar`。

## 8. 审核要点（菜单栏应用）

以下依据 App Review Guidelines（页面标注 Last Updated: October 16, 2026）。

- **2.4.5 Mac App Store 附加要求**：
  - (i) 必须正确沙盒化，并遵守 macOS 文件系统文档。
  - (ii) 必须用 Xcode 提供的技术打包提交，必须是自包含的单一应用安装包，不能把代码或资源安装到共享位置。
  - (iii) 未经同意不得在启动或登录时自动运行，也不得在用户退出应用后继续运行进程；不应自动把图标加到 Dock 或在桌面留下快捷方式。→ 登录时启动默认关闭。
  - (iv) 不得下载或安装独立应用、内核扩展或额外代码来增加功能。
  - (v) 不得请求 root 权限或使用 setuid。
  - (vi) 不得在启动时显示许可协议界面、要求许可密钥或自行实现防拷贝。
- **退出方式**：审核指南正文里**没有**专门针对菜单栏应用“必须提供可见退出方式”的条款。但这是实际审核中出现过的问题：有开发者公开报告，其一款菜单栏应用因为只有右键点击才能打开菜单并退出，被以“让用户困惑”为由拒绝。稳妥做法：左键点击图标就弹出菜单，菜单底部直接显示「退出」，不要藏在右键、二级菜单或需要按住修饰键的位置。
- **2.4.4**：不要建议或要求用户重启设备，或修改与应用核心功能无关的系统设置。引导用户去开权限时，只针对本应用需要的权限。
- **2.5.1**：只能使用公开 API。
- **2.5.14**：记录用户活动（包括剪贴板）前要取得明确同意。
- **审核备注**：写清楚这是菜单栏应用、图标长什么样、在哪里、怎么打开菜单、怎么退出、怎么打开设置、登录项是否默认关闭、申请了哪些权限。模板：`templates/review-notes.md`（中英双语）。
- **截图**：菜单栏应用的界面主要在菜单栏下方，截图里要能看到菜单栏图标和打开的菜单或面板，让审核和用户明白怎么使用。

## 9. 上架前检查清单

**形态与入口**
- [ ] 确定是纯菜单栏应用（`LSUIElement = YES`）还是普通应用加菜单栏图标
- [ ] 左键点击图标即出现菜单，菜单里有「设置…」和「退出」
- [ ] 从菜单打开设置/窗口后，窗口出现在最前面
- [ ] 再次打开应用时有备用入口（图标被隐藏或遮挡时仍能进入）
- [ ] 状态栏图标是模板图，浅色、深色菜单栏和选中状态下都清楚

**登录项**
- [ ] 使用 `SMAppService.mainApp`，默认关闭，由用户打开
- [ ] 开关状态读取 `status`，`.requiresApproval` 时引导到登录项设置

**沙盒**
- [ ] 已开启 App Sandbox，entitlements 只包含用到的项
- [ ] 文件访问通过用户选择 + security-scoped bookmark，start/stop 配对
- [ ] 不依赖辅助功能权限；全局快捷键在沙盒构建上实测可用，并有菜单替代
- [ ] 剪贴板历史首次使用时征得同意，可关闭、可清空

**菜单栏空间**
- [ ] 在带刘海的 MacBook 和菜单栏图标很多的情况下检查过
- [ ] 状态栏不放长文字

**多语言**
- [ ] String Catalog 中所有目标语言都已翻译，`check_localizations.py` 无错误
- [ ] 应用名已按需本地化（InfoPlist.strings）
- [ ] 用 `-AppleLanguages` 逐个语言启动检查，德语长文本、CJK、RTL 都看过
- [ ] RTL 下菜单、面板、设置窗口布局正确

**审核**
- [ ] 审核备注写明如何找到图标、打开菜单、退出和设置
- [ ] 没有未经同意的登录启动、Dock 图标或后台残留进程

## 10. 文件说明

| 文件 | 用途 | 运行环境 |
|---|---|---|
| `templates/MenuBarExtraApp.swift` | SwiftUI 菜单栏应用骨架 | macOS 14+，Xcode |
| `templates/StatusItemApp.swift` | AppKit NSStatusItem 骨架 | macOS 11+（配登录项需 13+），Xcode |
| `templates/LaunchAtLogin.swift` | SMAppService 登录时启动 | macOS 13+ |
| `templates/FolderBookmark.swift` | security-scoped bookmark 保存/恢复文件夹 | macOS，沙盒 |
| `templates/Info-LSUIElement.plist` | LSUIElement 片段 | — |
| `templates/App.entitlements` | 沙盒 entitlements 模板 | — |
| `templates/Localizable.xcstrings` | 多语言字符串样例（en、zh-Hans、ja、de、ar） | Xcode |
| `templates/review-notes.md` | 审核备注模板（中英） | — |
| `scripts/check_localizations.py` | 检查多语言缺失、占位符、状态栏文字宽度 | macOS / Linux，Python 3 |
| `scripts/localization_test_commands.sh` | 生成按语言启动应用的测试命令 | 打印命令可在任意系统；启动应用仅 macOS |

```bash
python3 scripts/check_localizations.py path/to/Localizable.xcstrings --langs zh-Hans,en,ja,de,ar --menubar-keys status.count
python3 scripts/check_localizations.py path/to/*.lproj/Localizable.strings --menubar-keys status.label
bash scripts/localization_test_commands.sh "MyApp" zh-Hans en ja de ar
```

两个骨架都带 @main，同一个 target 里只能放其中一个。

验证情况：两个脚本已在 Linux 上用 zh-Hans、en、ja、de、ar（以及 he、th、hi）测试数据运行；Swift 模板在 Linux 上用 swiftc -parse 通过了语法解析（复审时补了 `@MainActor` 入口和 macOS 14 以下的激活写法），但 Linux 没有 AppKit、SwiftUI、ServiceManagement，也没有 security-scoped bookmark API，因此**没有编译，也没有在 macOS 上运行**，使用前请在 Xcode 中编译。

## 参考来源

- [SwiftUI MenuBarExtra](https://developer.apple.com/documentation/swiftui/menubarextra)
- [SwiftUI MenuBarExtraStyle](https://developer.apple.com/documentation/swiftui/menubarextrastyle)
- [AppKit NSStatusItem](https://developer.apple.com/documentation/appkit/nsstatusitem)
- [NSStatusItem.isVisible](https://developer.apple.com/documentation/appkit/nsstatusitem/isvisible)
- [NSStatusItem.autosaveName](https://developer.apple.com/documentation/appkit/nsstatusitem/autosavename-swift.property)
- [NSStatusBar.statusItem(withLength:)](https://developer.apple.com/documentation/appkit/nsstatusbar/statusitem(withlength:))
- [NSImage.isTemplate](https://developer.apple.com/documentation/appkit/nsimage/istemplate)
- [Info.plist LSUIElement](https://developer.apple.com/documentation/bundleresources/information-property-list/lsuielement)
- [NSApplication.ActivationPolicy.accessory](https://developer.apple.com/documentation/appkit/nsapplication/activationpolicy-swift.enum/accessory)
- [applicationShouldHandleReopen(_:hasVisibleWindows:)](https://developer.apple.com/documentation/appkit/nsapplicationdelegate/applicationshouldhandlereopen(_:hasvisiblewindows:))
- [SwiftUI Settings](https://developer.apple.com/documentation/swiftui/settings)
- [SwiftUI SettingsLink](https://developer.apple.com/documentation/swiftui/settingslink)
- [SwiftUI OpenSettingsAction](https://developer.apple.com/documentation/swiftui/opensettingsaction)
- [SwiftUI Window](https://developer.apple.com/documentation/swiftui/window)
- [NSApplication.activate()](https://developer.apple.com/documentation/appkit/nsapplication/activate())
- [SMAppService](https://developer.apple.com/documentation/servicemanagement/smappservice)
- [SMAppService.mainApp](https://developer.apple.com/documentation/servicemanagement/smappservice/mainapp)
- [SMAppService.register()](https://developer.apple.com/documentation/servicemanagement/smappservice/register())
- [SMAppService.Status.requiresApproval](https://developer.apple.com/documentation/servicemanagement/smappservice/status-swift.enum/requiresapproval)
- [App Sandbox](https://developer.apple.com/documentation/security/app-sandbox)
- [Accessing files from the macOS App Sandbox](https://developer.apple.com/documentation/security/accessing-files-from-the-macos-app-sandbox)
- [Discovering and diagnosing App Sandbox violations](https://developer.apple.com/documentation/security/discovering-and-diagnosing-app-sandbox-violations)
- [URL.startAccessingSecurityScopedResource()](https://developer.apple.com/documentation/foundation/url/startaccessingsecurityscopedresource())
- [NSURL.BookmarkCreationOptions.withSecurityScope](https://developer.apple.com/documentation/foundation/nsurl/bookmarkcreationoptions/withsecurityscope)
- [Entitlement Key Reference（bookmarks.app-scope）](https://developer.apple.com/library/archive/documentation/Miscellaneous/Reference/EntitlementKeyReference/Chapters/EnablingAppSandbox.html)
- [AXIsProcessTrusted()](https://developer.apple.com/documentation/applicationservices/1460720-axisprocesstrusted)
- [NSEvent.addGlobalMonitorForEvents(matching:handler:)](https://developer.apple.com/documentation/appkit/nsevent/addglobalmonitorforevents(matching:handler:))
- [NSPasteboard](https://developer.apple.com/documentation/appkit/nspasteboard)
- [NSPasteboard.AccessBehavior](https://developer.apple.com/documentation/appkit/nspasteboard/accessbehavior-swift.enum)
- [NSPasteboard.detectedPatterns(for:)](https://developer.apple.com/documentation/appkit/nspasteboard/detectedpatterns(for:))
- [HIG: The menu bar](https://developer.apple.com/design/human-interface-guidelines/the-menu-bar)
- [HIG: Right to left](https://developer.apple.com/design/human-interface-guidelines/right-to-left)
- [Apple Support: 摄像头区域与菜单栏项](https://support.apple.com/en-us/102125)
- [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)
- [Xcode: Localizing and varying text with a string catalog](https://developer.apple.com/documentation/xcode/localizing-and-varying-text-with-a-string-catalog)
- [Xcode: Preparing your app's text for translation](https://developer.apple.com/documentation/xcode/preparing-your-apps-text-for-translation)
- [SwiftUI: Preparing views for localization](https://developer.apple.com/documentation/swiftui/preparing-views-for-localization)
- [SwiftUI LocalizedStringKey](https://developer.apple.com/documentation/swiftui/localizedstringkey)
- [Xcode: Adding support for languages and regions](https://developer.apple.com/documentation/xcode/adding-support-for-languages-and-regions)
- [Xcode: Testing localizations when running your app](https://developer.apple.com/documentation/xcode/testing-localizations-when-running-your-app)
- [Testing Your Internationalized App（启动参数、伪本地化、RTL）](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPInternational/TestingYourInternationalApp/TestingYourInternationalApp.html)
- [Localizing Property List Values（InfoPlist.strings）](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPInternational/LocalizingYourApp/LocalizingYourApp.html)
