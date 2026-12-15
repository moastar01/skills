# mac-menubar-app

**中文简介**：这个 skill 帮独立开发者从零做出一个能上 Mac App Store 的菜单栏应用：选对技术方案、写好骨架代码、处理好沙盒权限和登录项、避开菜单栏被挤掉或被刘海挡住的问题、准备审核备注，并支持多国语言本地化。
适合做剪贴板、文件架、快捷工具等常驻菜单栏的 Mac 应用的开发者。

**English**: A practical guide to building and shipping a macOS menu bar (status item) app for the Mac App Store: choosing SwiftUI MenuBarExtra vs AppKit NSStatusItem, LSUIElement agent apps, launch at login with SMAppService, sandbox-safe permissions, crowded or notched menu bars, App Review notes, and localizing the app into many languages.
For indie developers building clipboard, file-shelf or utility apps that live in the menu bar.

## 使用方法 / How to use

**安装 / Install**：把整个 `mac-menubar-app/` 文件夹复制到所用工具的 skills 目录（例如 Claude Code 的 `~/.claude/skills/`，或 Cursor 的项目 skills 目录），保持 `SKILL.md`、`scripts/`、`templates/` 的相对位置不变。
Copy the whole `mac-menubar-app/` folder into your tool's skills directory (for example `~/.claude/skills/` for Claude Code, or your Cursor project's skills directory), keeping `SKILL.md`, `scripts/` and `templates/` together.

**示例提问 / Example prompts**
- 「帮我把随手兜改成纯菜单栏应用，用 SwiftUI，要能打开设置窗口，并支持中英日德阿五种语言。」
- 「我的菜单栏应用被拒了，审核说找不到退出方式，帮我检查并写审核备注。」
- 「菜单栏应用要记住用户选的文件夹，沙盒下怎么做？」
- "Build a menu bar app skeleton with NSStatusItem and launch at login."
- "Check my Localizable.xcstrings for missing translations and menu bar text that is too wide in German."

**输入 / Inputs**：应用形态（纯菜单栏或普通应用加菜单栏图标）、最低 macOS 版本、需要的能力（登录项、全局快捷键、剪贴板、文件访问、联网）、目标语言列表、是否上架 Mac App Store。
App type, minimum macOS version, required capabilities (login item, global hotkey, clipboard, file access, network), target languages, and whether it ships on the Mac App Store.

**输出 / Outputs**：选型建议、Swift 骨架、Info.plist / entitlements / 多语言字符串 / 审核备注模板、多语言检查报告、按语言测试的启动命令、上架前检查清单。
A recommendation, Swift skeletons, templates (Info.plist, entitlements, localized strings, review notes), a localization check report, per-language test commands, and a pre-submission checklist.

## 文件 / Files

| 文件 | 说明 |
|---|---|
| `SKILL.md` | 完整指南（中文） |
| `templates/MenuBarExtraApp.swift` | SwiftUI MenuBarExtra 骨架（macOS 14+） |
| `templates/StatusItemApp.swift` | AppKit NSStatusItem 骨架 |
| `templates/LaunchAtLogin.swift` | SMAppService 登录时启动（macOS 13+） |
| `templates/FolderBookmark.swift` | 沙盒中保存/恢复用户选择的文件夹 |
| `templates/Info-LSUIElement.plist` | LSUIElement 片段 |
| `templates/App.entitlements` | 沙盒 entitlements 模板 |
| `templates/Localizable.xcstrings` | 多语言字符串样例（en、zh-Hans、ja、de、ar） |
| `templates/review-notes.md` | 审核备注模板（中英） |
| `scripts/check_localizations.py` | 多语言检查（macOS / Linux，Python 3 标准库） |
| `scripts/localization_test_commands.sh` | 生成按语言启动应用的测试命令（启动仅 macOS） |

最快上手见 SKILL.md 的「最快上手 / Quick start」：新建 SwiftUI 应用 → 换成 `MenuBarExtraApp.swift` → 设 LSUIElement 和沙盒 → 加入 `Localizable.xcstrings` → 跑检查脚本。
Quick start: see the "Quick start" section in SKILL.md (new SwiftUI app → drop in `MenuBarExtraApp.swift` → set LSUIElement and sandbox → add `Localizable.xcstrings` → run the checker).

两个 Swift 骨架都带 `@main`，同一个 target 里只放其中一个。Swift 模板只在 Linux 上做了语法解析，没有编译，也没有在 macOS 上运行，使用前请在 Xcode 中编译。
The two Swift skeletons both declare `@main`; put only one in a target. They were syntax-parsed on Linux but not compiled or run on macOS; build them in Xcode before use.

## 运行脚本 / Running the scripts

```bash
# 检查 String Catalog：缺失翻译、空翻译、占位符、状态栏文字宽度
python3 scripts/check_localizations.py templates/Localizable.xcstrings --langs zh-Hans,en,ja,de,ar --menubar-keys status.count

# 检查 .strings 文件（语言取自 <lang>.lproj 目录名）；--json 输出机器可读结果
python3 scripts/check_localizations.py path/to/*.lproj/Localizable.strings --menubar-keys status.label

# 生成按语言测试命令（任意系统都能打印；--run 只在 macOS 上逐个启动）
bash scripts/localization_test_commands.sh "MyApp" zh-Hans en ja de ar
```

退出码 / Exit codes（check_localizations.py）：0 = 通过，1 = 有错误，2 = 文件不存在或无法解析。
