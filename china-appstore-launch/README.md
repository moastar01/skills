# china-appstore-launch

**简介**：这个 skill 帮独立开发者把 Mac / iOS 应用合规地放到中国大陆 App Store：先判断要不要备案，再填对备案号、准备中国区商店资料和中文隐私政策、排查内容与关键词风险、处理版号和 AI 声明，出问题时按状态逐项排查。适合用中国大陆开发者账号（个人或组织）上架的开发者，也适合应用同时发布多种语言商店资料的情况。

**About**: A practical guide for indie developers releasing a Mac/iOS app on the mainland China App Store: decide whether an APP (ICP) filing is needed, enter the filing number correctly and keep it consistent with the Simplified Chinese metadata, prepare China-storefront metadata and a Chinese privacy policy, check content and keyword risks, handle game approval numbers and AI declarations, and troubleshoot "ICP Filing Number Missing / Invalid", missing game approval or takedown notices. Also covers apps that ship store metadata in many languages.

## 使用方法 / How to use

**安装 / Install**
- 把整个 `china-appstore-launch/` 文件夹（含 `scripts/`、`templates/`）复制到所用工具的 skills 目录，例如 `~/.cursor/skills/`、项目里的 `.cursor/skills/`，或其他支持 SKILL.md 的工具对应的 skills 目录。
- Copy the whole `china-appstore-launch/` folder (including `scripts/` and `templates/`) into your tool's skills directory, e.g. `~/.cursor/skills/` or `.cursor/skills/` in a project.

**示例指令 / Example prompts**
- 「我的 Mac 应用要上中国大陆 App Store，帮我判断要不要 ICP 备案，并列出上架前要做的事。」
- 「App Store Connect 显示 ICP Filing Number Invalid，简体中文名叫“夹宝 - 剪贴板”，备案名是“夹宝”，怎么办？」
- 「帮我检查这份多语言商店文案在中国大陆商店有没有风险，并起草中文隐私政策要点。」
- 「收到中国大陆下架通知，帮我起草给审核团队的回复。」
- "Does my offline Mac app need an ICP filing number for the China App Store, and how do I fill it in App Store Connect?"
- "Check my zh-Hans, en, ja, de and ar metadata for China storefront compliance and filing-name consistency."

**输入 / Inputs**：应用类型、类别、是否联网（服务器、账号、在线内容、第三方 SDK、AI 功能）；个人还是组织账号；备案号和备案登记名称；各语言商店元数据（CSV / JSON）；App Store Connect 状态或通知原文（如有）。

**Inputs**: platform and category, whether the app connects to the network (servers, accounts, online content, third-party SDKs, AI features); individual or organization account; filing number and filed name; per-locale store metadata (CSV/JSON); App Store Connect status or notice text if any.

**输出 / Outputs**：备案与许可判断、App Store Connect 填写步骤、元数据检查报告和修改建议、中文隐私政策要点或草稿、上架前检查清单、审核 / 下架回复草稿（由开发者本人发送）。

**Outputs**: filing and licence assessment, steps for App Store Connect, metadata check report with fixes, Chinese privacy policy key points or draft, pre-launch checklist, and draft replies to review or takedown notices (sent by the developer).

## 最快上手 / Quick start

1. 会联网就先办 APP 备案；完全离线先问 Apple，不要编备案号。/ Online features → get an APP (ICP) filing first; fully offline → ask Apple, never invent a number.
2. zh-Hans 名称与备案名称一字不差。/ The zh-Hans app name must match the filed name exactly.
3. 2027-01-31 前完成 App Compliance（AI 生成内容 + 安全评估）两项声明。/ Complete both App Compliance declarations by 2027-01-31.
4. 检查各语言资料 / Check your metadata:

```bash
python3 scripts/check_china_metadata.py my-metadata.csv --primary zh-Hans \
  --icp-number "鲁ICP备XXXXXXXX号-1A" --filed-name "随手兜" --category productivity
```

## 文件 / Files

| 文件 | 说明 / Description |
| --- | --- |
| `SKILL.md` | skill 正文（中文）/ main instructions (Chinese) |
| `scripts/check_china_metadata.py` | 多语言元数据 + 中国大陆备案一致性检查 / multilingual metadata and China filing consistency checker |
| `templates/metadata.template.csv` | 空白元数据表 / blank metadata sheet |
| `templates/metadata.sample.csv` | 示例：zh-Hans、en-US、ja、de-DE、ar-SA / sample with five locales |
| `templates/metadata.sample.json` | 同上，JSON 格式 / same sample as JSON |
| `templates/privacy-policy-china-keypoints.md` | 中国大陆隐私政策要点清单、中文骨架、多语言版本做法 / China privacy policy checklist, Chinese outline, multilingual notes |
| `templates/review-or-takedown-reply.md` | 备案缺失 / 不一致、离线应用咨询、缺少版号、下架整改、申诉的中英回复模板 / reply templates |
| `templates/china-prelaunch-checklist.md` | 上架前检查清单 / pre-launch checklist |

## 运行脚本 / Running the script

需要 Python 3.8 或更高版本，只用标准库，macOS、Linux、Windows 都能运行。
Requires Python 3.8+ and only the standard library; runs on macOS, Linux and Windows.

```bash
cd china-appstore-launch
python3 scripts/check_china_metadata.py templates/metadata.sample.csv --primary zh-Hans \
  --icp-number "京ICP备12345678号-2A" --filed-name "示例架" --category productivity
python3 scripts/check_china_metadata.py templates/metadata.sample.json --filed-name "示例架"
python3 scripts/check_china_metadata.py my-metadata.csv --filed-name "夹宝" --strict
python3 scripts/check_china_metadata.py my-metadata.json --json
python3 scripts/check_china_metadata.py my-metadata.csv --offline-claim
python3 scripts/check_china_metadata.py my-metadata.csv --extra-risk my-risk-words.txt
```

- 退出码 / Exit code：0 = 没有错误 / no errors；1 = 有错误（`--strict` 时警告也算）/ errors found (warnings too with `--strict`)；2 = 文件读不了或格式不对 / unreadable or malformed file.
- 示例文件的预期结果：0 个错误、0 个警告、1 条提示（名称与备案名称一致）。
- Expected result for the samples: 0 errors, 0 warnings, 1 info note (name matches the filed name).
- 风险词检查是启发式的，需要人工判断。/ Risk-word checks are heuristic and need human judgement.

相关资料 / Related: [mac-appstore-review-kit 的 china-mainland.md](https://github.com/moastar01/mac-appstore-review-kit/blob/main/skills/appstore-review/references/china-mainland.md)、同仓库的 [app-store-localization](../app-store-localization/SKILL.md)。
