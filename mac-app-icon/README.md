# mac-app-icon

**中文简介**：这个 skill 帮独立开发者把 macOS 应用图标从设计稿做成可以上架的资源：判断该用 Icon Composer 的分层 .icon 文件还是传统 AppIcon.appiconset，一键生成全部尺寸并校验，处理菜单栏模板图标和文档图标，排查图标相关的上传校验与审核问题。它也覆盖多语言发布：图标里不放文字、检查文化敏感符号、检查各语言下图标旁边显示的应用名称。

**English summary**: Design, export, validate and ship macOS app icons: choose between Icon Composer layered .icon files and the classic AppIcon.appiconset, generate and validate every size from 16 to 1024 px, build .icns files, make menu bar template icons and document icons, and troubleshoot icon-related upload or review issues. For multilingual apps it covers keeping icons text-free, checking culturally sensitive symbols, and verifying the localized app name shown next to the icon.

## 使用方法 / How to use

**安装 / Install**：把整个 mac-app-icon 文件夹复制到所用工具的 skills 目录，例如 ~/.claude/skills/、~/.codex/skills/ 或项目的 .cursor/skills/。
Copy the whole mac-app-icon folder into your tool's skills directory, e.g. ~/.claude/skills/, ~/.codex/skills/ or the project's .cursor/skills/.

依赖 / Requirements：Python 3.9+，Pillow（python3 -m pip install Pillow）。check_localized_names.py 只用标准库。make_icns.sh 仅限 macOS。

**示例提示 / Example prompts**
- 「帮我把这张 1024 的图标导出成 macOS 的 AppIcon.appiconset，并检查有没有问题」
- 「我的 Mac 应用要支持新系统的分层图标，该用 Icon Composer 还是 appiconset？」
- 「上传构建时提示大图标有 alpha 通道，怎么修？」
- 「应用要支持中文、英文、日文、德文、阿拉伯文，检查各语言的应用名称」
- "Generate a macOS app icon set from icon_1024.png and validate it."
- "Make a menu bar template icon imageset from this black PNG."

**输入 / Inputs**：1024×1024 PNG 源图或已有图标资源；上架方式与最低 macOS 版本；菜单栏图标的黑色透明 @2x PNG；各语言的 InfoPlist.strings 目录或 InfoPlist.xcstrings。

**输出 / Outputs**：格式选择建议、AppIcon.appiconset / .iconset / .icns、校验报告、菜单栏模板 imageset、各语言名称检查报告、上架前检查清单。

## 最快上手 / Quick start

```bash
python3 -m pip install Pillow
python3 scripts/generate_appiconset.py icon_1024.png -o MyApp/Assets.xcassets/AppIcon.appiconset --preview preview.png
python3 scripts/validate_appiconset.py MyApp/Assets.xcassets/AppIcon.appiconset --alpha error
python3 scripts/check_localized_names.py MyApp --locales zh-Hans,en,ja,de,ar
```

源图带透明时加 `--flatten '#FFFFFF'`。/ Add `--flatten '#FFFFFF'` if the source has transparency.

## 文件 / Files

| 文件 | 说明 |
|---|---|
| SKILL.md | skill 正文（中文） |
| scripts/generate_appiconset.py | 从 1024 PNG 生成 AppIcon.appiconset 或 .iconset |
| scripts/validate_appiconset.py | 校验尺寸、正方形、PNG 格式、Contents.json、1024 的 alpha |
| scripts/make_icns.sh | 仅 macOS：sips + iconutil 生成 .icns |
| scripts/pack_icns.py | 跨平台 .icns 打包器（Linux 可用） |
| scripts/make_menubar_template.py | 生成菜单栏模板 imageset（1x/2x） |
| scripts/check_localized_names.py | 检查各语言应用名称 |

## 运行脚本 / Running the scripts

~~~bash
python3 -m pip install Pillow

# 生成并校验 appiconset
python3 scripts/generate_appiconset.py icon_1024.png -o Assets.xcassets/AppIcon.appiconset --preview preview.png
python3 scripts/generate_appiconset.py icon_1024.png -o AppIcon.appiconset --flatten '#FFFFFF'   # 去掉透明
python3 scripts/generate_appiconset.py icon_1024.png -o AppIcon.appiconset --style legacy-inset  # 旧版网格
python3 scripts/validate_appiconset.py Assets.xcassets/AppIcon.appiconset --alpha error

# 生成 .iconset（给 iconutil 用）
python3 scripts/generate_appiconset.py icon_1024.png -o AppIcon.iconset

# .icns
./scripts/make_icns.sh icon_1024.png AppIcon.icns                       # 仅 macOS
./scripts/make_icns.sh --from-iconset AppIcon.iconset AppIcon.icns      # 仅 macOS
python3 scripts/pack_icns.py --from-png icon_1024.png -o AppIcon.icns   # 跨平台
python3 scripts/pack_icns.py --from-iconset AppIcon.iconset -o AppIcon.icns

# 菜单栏模板图标
python3 scripts/make_menubar_template.py menubar_36.png --name MenuBarIcon -o Assets.xcassets

# 各语言名称（支持 zh-Hans、en、ja、de、ar 等，UTF-8 / UTF-16）
python3 scripts/check_localized_names.py path/to/MyApp --locales zh-Hans,en,ja,de,ar
python3 scripts/check_localized_names.py path/to/InfoPlist.xcstrings --locales zh-Hans,en,ja,de,ar
~~~

每个脚本都可以加 --help 查看全部参数。

## 测试情况 / Testing

Python 脚本和 pack_icns.py 已在 Linux 上用测试图和 zh-Hans、en、ja、de、ar 的名称文件运行并检查输出。make_icns.sh 仅做了语法检查，没有在 macOS 上运行。
