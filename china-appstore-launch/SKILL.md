---
name: china-appstore-launch
description: >-
  用这个 skill：当要把 Mac / iOS 应用上架或继续保留在中国大陆 App Store 时，包括判断是否需要 APP（ICP）备案、
  在 App Store Connect 填写 ICP 备案号并与简体中文名称保持一致、个人或有营业执照的开发者分别要准备什么、
  中国大陆商店的元数据 / 隐私政策 / 支持网址怎么写、关键词与内容合规风险、游戏版号及其他许可、加密合规、
  AI 生成内容与安全评估声明、多语言商店资料在中国大陆商店的显示，以及遇到“ICP Filing Number Missing / Invalid”、
  缺少版号或下架通知时怎么处理，并做上架前检查时。
---

# 中国大陆 App Store 上架合规（ICP 备案、中国区资料、许可与下架处理）

**简介**：这个 skill 帮独立开发者把 Mac / iOS 应用合规地放到中国大陆 App Store：先判断要不要备案，再填对备案号、准备中国区商店资料和中文隐私政策、排查内容与关键词风险、处理版号和 AI 声明，出问题时按状态逐项排查。适合用中国大陆开发者账号（个人或组织）上架的开发者，也适合应用同时发布多种语言商店资料的情况。
**About**: A practical guide for indie developers releasing a Mac/iOS app on the mainland China App Store: decide whether an APP (ICP) filing is needed, enter the filing number correctly and keep it consistent with the Simplified Chinese metadata, prepare China-storefront metadata and a Chinese privacy policy, check content and keyword risks, handle game approval numbers and AI declarations, and troubleshoot "ICP Filing Number Missing / Invalid", missing game approval or takedown notices. Also covers apps that ship store metadata in many languages.

> 本文整理公开的官方规则，方便自查，不构成法律意见。备案、许可和监管口径会变，提交前以 App Store Connect 页面、Apple 邮件和主管部门的最新要求为准。

**与已有资料的关系**：账号类型、卖家显示名、DSA 交易者身份、通用元数据规则等基础内容，见 [moastar01/mac-appstore-review-kit 的 china-mainland.md](https://github.com/moastar01/mac-appstore-review-kit/blob/main/skills/appstore-review/references/china-mainland.md)。本 skill 不重复那些内容，重点讲怎么判断、怎么填、怎么查、出问题怎么处理。

## 使用方法 / How to use

**安装 / Install**
- 把整个 `china-appstore-launch/` 文件夹（含 `scripts/`、`templates/`）复制到所用工具的 skills 目录，例如 `~/.cursor/skills/`、项目里的 `.cursor/skills/`，或其他支持 SKILL.md 的工具对应的 skills 目录。文件夹名保持 `china-appstore-launch`。
- Copy the whole `china-appstore-launch/` folder (including `scripts/` and `templates/`) into your tool's skills directory, e.g. `~/.cursor/skills/` or `.cursor/skills/` in a project. Keep the folder name.

**示例指令 / Example prompts**
- 「我的 Mac 应用要上中国大陆 App Store，帮我判断要不要 ICP 备案，并列出上架前要做的事。」
- 「App Store Connect 显示 ICP Filing Number Invalid，简体中文名叫“夹宝 - 剪贴板”，备案名是“夹宝”，怎么办？」
- 「帮我检查这份多语言商店文案在中国大陆商店有没有风险，并起草中文隐私政策要点。」
- 「收到中国大陆下架通知，帮我起草给审核团队的回复。」
- "Does my offline Mac app need an ICP filing number for the China App Store, and how do I fill it in App Store Connect?"
- "Check my zh-Hans, en, ja, de and ar metadata for China storefront compliance and filing-name consistency."

**需要提供的输入 / Inputs to provide**
- 应用类型（Mac / iOS）、类别（是否游戏）、主要功能，以及是否联网：有没有服务器、账号、在线内容、第三方联网 SDK、AI 功能。
- 开发者身份：个人账号，还是组织账号（有营业执照、D-U-N-S）。
- 备案情况：有没有 APP 备案号、备案登记的名称；或是否认为属于离线单机应用。
- 各语言商店元数据（CSV 或 JSON，格式见 `templates/metadata.sample.csv`），以及 App Store Connect 或邮件里的状态 / 通知原文（如有）。

**你会得到 / Outputs**
- 是否需要备案、需要哪些许可的判断和依据。
- 在 App Store Connect 填写中国大陆合规信息的步骤。
- 各语言商店资料的检查结果（脚本报告）和修改建议。
- 中文隐私政策要点或草稿、上架前检查清单。
- 针对审核意见、备案缺失 / 不一致、缺少版号、下架通知的回复草稿（由你本人发送）。

## 最快上手 / Quick start（10 分钟自查）

1. **判断要不要备案**：看第 1 节判断表。会联网（服务器、账号、云同步、联网 SDK、AI 接口）→ 先办 APP 备案；完全离线 → 先问 Apple（模板 T3），不要编备案号。
2. **对名称**：App Store Connect 里 zh-Hans 的名称要和备案登记的 APP 名称一字不差（第 4 节）。
3. **补 App 合规声明**：General > App Compliance 里两项都要选 Yes/No；**2027-01-31 前**已在中国大陆上架的应用都要完成，否则会被移出中国大陆商店（第 8 节）。
4. **跑脚本**，把各语言商店资料放进 CSV（格式同 `templates/metadata.sample.csv`）：

```bash
python3 scripts/check_china_metadata.py my-metadata.csv --primary zh-Hans \
  --icp-number "鲁ICP备XXXXXXXX号-1A" --filed-name "随手兜" --category productivity
```

   0 个错误再提交；警告（风险词、繁体字、名称后缀等）逐条人工确认。
5. **出了状态问题**（ICP Filing Number Missing / Invalid、缺版号、下架通知）：第 10 节查原因，`templates/review-or-takedown-reply.md` 里有可直接改的回复模板。

---

## 0. 一张图看流程

| 步骤 | 要回答的问题 | 章节 |
| --- | --- | --- |
| 1 | 我的应用在中国大陆需要 APP 备案吗？ | 1 |
| 2 | 我是个人还是组织？能办哪些手续？ | 2 |
| 3 | 备案怎么办、备案号长什么样？ | 3 |
| 4 | 在 App Store Connect 哪里填、怎么核对？ | 4 |
| 5 | 中国大陆商店会显示哪种语言的资料？ | 5 |
| 6 | 中文隐私政策、支持网址怎么准备？ | 6 |
| 7 | 名称、关键词、内容有哪些风险？ | 7 |
| 8 | 游戏版号、出版 / 宗教 / 新闻许可、AI 声明 | 8 |
| 9 | 加密合规 | 9 |
| 10 | 不可用或下架了怎么办？ | 10 |
| 11 | 上架前逐项检查 | 11 |

## 1. 要不要备案：先判断

**法规层面（工信部）**
- 工信部《关于开展移动互联网应用程序备案工作的通知》（工信部信管〔2023〕105 号）规定：在境内从事**互联网信息服务**的 APP 主办者应当履行备案手续，未履行的不得从事 APP 互联网信息服务。
- 该通知发布后才开展业务的 APP，要**先备案再开展业务**。
- 通知没有在正文里单独写“单机应用”。中国互联网协会的常见问题写明：单机不联网的 APP、小程序无需核准。实务上可以这样理解：**完全离线、不提供互联网信息服务的应用不属于备案对象**；但只要应用会联网获取内容、连接服务器、使用需要联网的第三方 SDK，就应按需要备案处理。边界情况（例如只在浏览器里打开隐私政策页面）以接入商、分发平台或 Apple 的答复为准。

**Apple 层面**
- Apple 的说法是：中国法律规定部分应用在中国大陆 App Store 上架需要额外材料；工信部要求**部分应用**具备有效的 ICP 备案号。
- 所以“要不要填”最终体现在 App Store Connect 的中国大陆可用状态上。上架后去 **Pricing and Availability（价格与销售范围）> App Availability > Manage** 看中国大陆那一行：
  - 绿色 **Available**：正常。
  - **ICP Filing Number Missing**：没有提供有效的 ICP 备案号。
  - **ICP Filing Number Invalid**：提供的备案号或元数据与工信部备案的信息不一致，或两者都不一致。
  - **Missing Game registration number**：游戏没有提供国家新闻出版署的审批号和证明材料。

**判断表**

| 应用情况 | 建议 |
| --- | --- |
| 有服务器、账号、云同步、在线内容、联网校验，或接入会联网的第三方 SDK | 先办 APP 备案，拿到备案号再提交中国大陆 |
| 完全离线的单机工具 | 提交前先通过 Apple 开发者“联系我们”说明离线情况，询问在中国大陆是否需要备案号，保留答复；也可以先不勾选中国大陆，确认后再打开。若上架后显示 Missing，同样向 Apple 说明（模板 T3）。不要填别人的或编造的备案号 |
| 游戏 | 除备案外还需要版号（第 8 节）；没有版号就先不勾选中国大陆 |
| 含图书杂志、宗教、新闻内容 | 需要相应许可（第 8 节） |
| 提供 AI 聊天、图像 / 视频生成、换脸换声等 | 需要在“App 合规”里声明并提供备案信息（第 8 节） |

## 2. 个人开发者和有营业执照的开发者

| 事项 | 个人账号 | 组织账号 |
| --- | --- | --- |
| App Store 卖家名 | 个人法定姓名 | 组织法定名称（Apple 不接受 DBA、商号、分支机构） |
| 备案主体 | 可以以个人身份作为 APP 主办者办理（通知提到为“组织或个人”办理备案） | 以公司作为主办者办理 |
| 游戏版号 | 版号申报要求运营机构具备 ICP 许可证、出版单位具备网络游戏出版范围，个人通常无法自行完成（第 8 节） | 通常仍需与有资质的出版、运营单位合作 |
| 中国大陆产品页额外信息 | Apple 页面只写了“位于中国大陆的组织”需展示中文公司名和统一社会信用代码 | 自动显示 D-U-N-S 资料中的中文公司名和统一社会信用代码 |

要点：
- 有营业执照不等于就是组织账号。个体工商户、公司分别怎么注册，见 review-kit 的 china-mainland.md。
- 备案主体和开发者账号主体最好一致，避免备案名称、主体与商店信息不对应。两者不一致时怎么处理，Apple 没有公开说明，提交前先问清楚接入商。
- 组织账号查看中国大陆合规信息：App Store Connect 顶部 **Business（商务）> Agreements（协议）> Compliance（合规）> China Mainland（中国大陆）**。

## 3. 办理 APP 备案

1. 向**住所所在地省级通信管理局**备案。由网络接入服务提供者或 APP 分发平台通过备案系统在线提交，主办者不用去窗口排队。常用做法是通过你网站所用的国内云服务商 / 接入商办理；具体入口和要求以接入商页面为准。
2. 已经做过**网站备案**的，只需补充 APP 信息，不用重复填主体身份信息。
3. 如实填写备案登记表和承诺书。从事新闻、出版、教育、影视、宗教等服务的，还要提交相关主管部门审核同意的文件。
4. 材料齐全准确的，省级通信管理局在 **20 个工作日内**予以备案并发放备案编号，可通过短信、邮件或 beian.miit.gov.cn 查询。
5. **在应用显著位置标明备案编号**，并在编号下方按要求链接备案系统网址，供公众查询核对。常见位置：Mac 应用的“关于”窗口或设置页底部；iOS 应用的设置 / 关于页。
6. APP 信息变更或注销时，向原备案机关办理变更、注销手续。**改应用名之前先想好备案名称**，改名后要同步变更备案。

**备案号格式**
- 网站备案号和 APP 备案号不同：网站常见形式如“京ICP备XXXXXXXX号-1”，APP 常见形式在末尾多一个字母，如“京ICP备XXXXXXXX号-1A”（教育网接入商的 APP 备案常见问题给出了这种对照）。
- 同一个 APP 在不同平台（如 iOS、Android）使用相同名称时只需备案一次；名称不同则分别备案。Mac 版与 iOS 版名称不同的，也要分别确认。
- 填到 App Store Connect 时逐字照抄，包括省份简称、全角字符和后缀。

## 4. 在 App Store Connect 填写 ICP 备案号

Apple 帮助中心的要求：
- ICP 备案号和“App 信息”页上的**元数据要与你在工信部备案的信息一致**。
- 这个一致性针对**简体中文本地化**；没有配置简体中文时，按**主要语言**核对。
- 备案号核验并保存后，会**显示在 App Store 产品页**上。
- “Availability in China mainland”这一项可以随时填写，但会随下一次版本提交一起送审。

操作步骤：
1. App Store Connect > **Apps** > 选择应用 > 侧边栏 **App Information（App 信息）**。
2. 找到 **Availability in China mainland（中国大陆的可用性）**部分，在指定位置填写 ICP 备案信息。
3. 切换到 **zh-Hans（简体中文）**本地化，核对名称是否与备案登记的 APP 名称一致。注意空格、标点、大小写、简繁体和“ - 副标题”式后缀。
4. 保存。如果当前版本不可编辑，就在下一个版本中一起提交。
5. 版本通过后，到 **Pricing and Availability > App Availability > Manage** 查看中国大陆状态，并在产品页确认备案号显示正确。

**名称带后缀怎么办**：“应用名 - 功能描述”是常见写法，但 Apple 只说元数据要与备案信息一致，没有公开说明后缀是否算不一致。最稳妥的做法是让 zh-Hans 名称与备案名称完全相同；如果一定要保留后缀，先确认备案登记的名称是否也包含后缀。

## 5. 中国大陆商店显示哪种语言：多语言应用必看

- Apple 列出的中国大陆商店语言：**默认语言为简体中文，另外支持 English (U.K.)**。
- 用户看到哪种语言，受当地 App Store 语言、设备语言设置、你添加的语言和主要语言影响。所以中国大陆用户**也可能看到 English (U.K.) 的资料**。
- 新增一种语言时，截图和属性默认沿用主要语言，但**描述和关键词不会**沿用，需要分别填写。
- App Store Connect 的语言属于商店元数据，和 Xcode 里给应用本身加的语言不是一回事，两边要分别检查。

**多语言做法**

| 事项 | 做法 |
| --- | --- |
| zh-Hans 必备 | 面向中国大陆就提供 zh-Hans，并让它的名称与备案名称一致 |
| en-GB | 中国大陆也支持 English (U.K.)。检查 en-GB（没有 en-GB 时检查其他英文）的描述、截图文字，不要出现在中国大陆有风险的说法 |
| 不要逐字翻译 | 各语言按当地用户习惯改写（transcreation）。例如中文副标题强调“随手找回”，英文可以写成动作导向的短句，而不是照搬语序 |
| 长度限制按语言算 | 名称 2–30 个字符、副标题最多 30 个字符、推广文本最多 170 个字符、描述和“新功能”最多 4000 个字符；关键词总共最多 **100 字节**（UTF-8），每个关键词要多于两个字符。汉字在 UTF-8 中通常占 3 字节，阿拉伯文、德文变音字母通常占 2 字节，所以中文关键词大约只能放 30 个汉字，阿拉伯文大约 50 个字母 |
| 繁体与简体分开 | zh-Hans 里混入繁体字会显得不专业；zh-Hant 面向香港、澳门、台湾商店，不适用中国大陆备案规则 |
| RTL 语言 | 阿拉伯语、希伯来语商店文字由 App Store 处理显示方向，但要避免手工插入方向控制字符；截图上的阿拉伯文要确认字母连写和方向正确 |
| 泰语、印地语截图 | 截图文字使用支持该文字的字体（如 Noto Sans Thai、Noto Sans Devanagari），行高留足，避免上下符号被裁切 |
| 链接按语言 | 隐私政策链接和支持网址都可以按语言填写；zh-Hans 指向中文页面 |
| 批量检查 | 把所有语言放进一个 CSV / JSON，用 `scripts/check_china_metadata.py` 一次检查 |

## 6. 隐私政策与支持网址（中国大陆商店）

**Apple 的要求**
- 隐私政策链接：iOS 和 macOS 应用都需要；可以按应用支持的所有语言分别填写。
- 审核指南 5.1.1(i)：所有应用都要在 App Store Connect 元数据和**应用内容易访问的位置**提供隐私政策链接。隐私政策要说明收集哪些数据、如何收集、如何使用；确认共享数据的第三方提供同等保护；说明保留 / 删除政策，以及用户如何撤回同意或请求删除数据。
- 支持网址：必须是完整网址，并且要能找到真实的联系方式（法定地址、电子邮箱或电话），以便用户就应用问题、反馈和功能建议联系你。

**中国法规的额外要求**
- 《个人信息保护法》第 17 条：处理个人信息前，要以显著方式、清晰易懂的语言告知处理者名称和联系方式，处理目的、方式、信息种类、保存期限，以及个人行使权利的方式和程序等。
- 《网络数据安全管理条例》（2025 年 1 月 1 日起施行）第 21 条：个人信息处理规则应集中公开展示、易于访问、置于醒目位置；内容包括处理敏感个人信息的必要性及对个人权益的影响、保存期限和到期后的处理方式、查阅复制转移更正删除、注销账号、撤回同意的方法和途径等；收集和向其他方提供个人信息的情况应以清单等形式列明；处理不满 14 周岁未成年人信息的，还要制定专门规则。
- 《App 违法违规收集使用个人信息行为认定方法》列出的常见问题：
  - App 内没有隐私政策，或首次运行时没有用弹窗等明显方式提示阅读；
  - 进入主界面后要点击**多于 4 次**才能看到隐私政策；
  - 隐私政策**未提供简体中文版**；
  - 同意前就开始收集信息，或默认勾选同意；
  - 没有提供撤回同意的途径；
  - 没有提供有效的更正、删除个人信息及注销账号功能；
  - 没有公布个人信息安全投诉、举报渠道。人工处理的承诺时限不超过 15 个工作日。

**落地做法**
1. 在官网放一个简体中文隐私政策页面，内容按 `templates/privacy-policy-china-keypoints.md` 写。
2. App Store Connect 中把 **zh-Hans** 的 Privacy Policy URL 指向该中文页面；其他语言指向对应语言页面。
3. 应用内在“设置”或“关于”里放隐私政策入口，首次启动弹窗提示。
4. 支持网址的 zh-Hans 版本放中文联系方式（邮箱即可），并确认中国大陆网络可以正常打开（例如不要依赖在中国大陆访问不稳定的托管服务）。
5. 核对 App Store Connect 的 **App Privacy（隐私标签）**与隐私政策、实际代码一致。

## 7. 内容与关键词合规风险

审核指南第 5 条开头要求：应用必须遵守所有上架地区的法律要求。下面按风险类型整理，命中不等于一定被拒，但都值得上架前处理。

| 风险 | 说明 | 处理 |
| --- | --- | --- |
| 名称与备案名称不一致 | 触发 “ICP Filing Number Invalid”，应用在中国大陆不可用 | zh-Hans 名称与备案名称完全一致 |
| 价格词 | 审核指南 2.3.7：名称、副标题、截图、预览等元数据不应包含价格信息；不要用商标、热门应用名或无关词堆砌关键词 | 删掉“免费”“限免”“打折”等 |
| 其他平台名称 | 审核指南 2.3.10：不要包含其他移动平台或替代应用市场的名称、图标或图像 | 删掉“安卓”“Android”“鸿蒙”等 |
| 绝对化用语 | 《广告法》第九条禁止广告使用“国家级”“最高级”“最佳”等用语 | 改成可验证的具体描述 |
| VPN / 代理 | 在中国大陆经营 VPN 类业务涉及电信业务许可，个人开发者通常不具备 | 没有资质就不要在中国大陆提供相关功能，元数据里也不要宣传 |
| 境外 AI 服务品牌 | 中国大陆对生成式 AI、深度合成服务有备案和声明要求 | 先确认合规，再决定是否在中国大陆上架相关功能 |
| 博彩、违规用途 | 博彩受严格管制；“破解”等词暗示侵权用途 | 不要出现 |
| 用户生成内容、社交、直播 | 可能涉及安全评估等要求（第 8 节） | 逐项确认 |

脚本 `scripts/check_china_metadata.py` 会对这些词做启发式提示，结果需要人工判断。可以用 `--extra-risk 文件` 加入自己的风险词。

**截图和描述**：中国大陆用户看到的是 zh-Hans 截图。截图里的示例内容同样要检查：不要用真实个人信息，不要出现其他平台标志，不要放价格促销字样。

## 8. 版号、其他许可与 AI 声明

**游戏版号**
- Apple：在中国大陆 App Store 提供游戏，须取得国家新闻出版署的**审批号**；帮助核验时上传游戏的 **ISBN 核发单或批复文件**和**最新营业执照**，还可以附上与运营方匹配的授权协议。
- 缺少时，中国大陆状态显示 **Missing Game registration number**。
- 国家新闻出版署公布的审批条件（出版国产网络游戏作品）：
  - 出版单位须为具有网络游戏出版范围的网络出版服务单位；
  - 游戏著作权人须为中国公民或内资企业；
  - 游戏运营机构须具有《电信与信息服务业务经营许可证》（ICP 证）；
  - 申报材料按游戏类别区分，其中“网络下载的单机游戏”也列在申报范围内；
  - 审批时限为自受理申请之日起 80 个工作日。
- 境外著作权人授权的互联网游戏，另有审批事项，要求在国家版权局办理著作权合同登记等。
- 结论：对个人开发者来说，版号通常需要与有资质的出版单位、运营机构合作。**没有版号的游戏不要勾选中国大陆**；如果一个工具类应用带有明显的游戏玩法，先确认它会不会被归为游戏。某个具体应用是否算“游戏”，以主管部门和 Apple 的判断为准。

**其他内容许可（Apple 列出）**

| 内容 | 需要的许可 | 核验材料示例 |
| --- | --- | --- |
| 图书、杂志 | 国家新闻出版署的网络出版许可 | 许可证、授权方出具的授权书、营业执照、ICP 许可证等 |
| 宗教 | 国家宗教事务局的互联网宗教信息服务许可 | 许可证、授权书、营业执照、ICP 许可证等 |
| 新闻 | 国家互联网信息办公室的互联网新闻信息服务许可 | 许可证、授权书、营业执照、ICP 许可证等 |

**AI 生成内容与安全评估声明**
- 在中国大陆 App Store 上架的应用，都要完成这两项声明：提供相关功能选 **Yes**；不提供，或在中国大陆停用 / 按地区屏蔽的，选 **No**。
- **AI 生成或合成内容**：提供 AI 聊天机器人、图像或视频生成、换声换脸等服务的，要提供已批准的大模型或算法**备案号和备案名称**；AI 功能使用他人技术的，还要上传技术方出具的授权或使用协议。
- **安全评估**：包含传播 AI 生成或合成内容、提供端到端加密即时通信等功能的，要提交全国互联网安全管理服务平台上显示“通过”的截图（须显示应用名称和提供方名称），以及带应用名称、提供方名称和公章的安全评估报告。
- 操作位置：应用页面侧边栏 **General（综合）> App Compliance（App 合规）**，需要账户持有人或管理员角色。
- 状态：**Missing Info（缺少信息）/ Pending Verification（待验证）/ Verification Failed（验证失败）/ Active（有效）**。
- 如果版本已通过审核但合规声明没有通过验证，应用会在其他已选地区发布，但**不会在中国大陆上架**。更新声明后，会在下一次提交版本审核时一并审核。
- **截止日期：到 2027 年 1 月 31 日，中国大陆现有应用都必须完成并通过这些合规声明，才能继续在中国大陆 App Store 上架。** 已经在中国大陆上架的应用要尽快检查。

## 9. 加密合规

- Apple 的出口合规针对的是美国出口管理规定，以及在法国上架时的法国规定：
  - 只用 Apple 操作系统内的加密：App Store Connect 不需要提交文件。
  - 使用非系统自带的行业标准算法：在法国上架时才需要上传法国加密声明。
  - 使用未经国际标准组织认可的专有算法：需要 CCATS；在法国上架时还需要法国声明。
- 在 Info.plist 设置 `ITSAppUsesNonExemptEncryption`：应用（包括第三方库）不使用加密或只用豁免加密时设为 `NO`，否则设为 `YES`。不写这个键的话，每次上传新版本都要回答出口合规问题。
- 中国方面：《商用密码管理条例》（2023 年修订）规定，涉及国家安全、社会公共利益且具有加密保护功能的商用密码列入进口许可清单，相关出口管制列入出口管制清单；**大众消费类产品所采用的商用密码不实行进口许可和出口管制制度**。Apple 的中国大陆合规页面也没有要求普通应用提交中国加密文件。
- 实务建议：普通面向消费者的工具类应用，按 Apple 的出口合规问题如实回答即可。如果你的应用属于专门的加密通信、加密存储产品，或面向政企客户，先向专业人士确认。端到端加密即时通信还涉及第 8 节的安全评估声明。

## 10. 不可用、被拒或收到下架通知时

**第一步：确认状态**
1. **Pricing and Availability > App Availability > Manage**，查看中国大陆那一行的状态。红色表示不可用，黄色表示需要你处理或正在处理中。
2. 查看 App Review 消息和邮件，记下原文、日期和应用版本。
3. 如果只有中国大陆不可用、其他地区正常，多半是中国大陆合规信息的问题。

**第二步：按状态处理**

| 状态 / 情况 | 可能原因 | 处理 |
| --- | --- | --- |
| ICP Filing Number Missing | 没填备案号；应用需要备案但还没办 | 已备案：填入 APP 备案号并核对名称；未备案：先办理；完全离线：向 Apple 说明并询问（T3） |
| ICP Filing Number Invalid | 备案号抄错、填成网站备案号、名称与备案名称不一致、备案信息已变更 | 在备案系统核对编号和名称，修正后重新提交；必要时办理备案变更（T2） |
| Missing Game registration number | 游戏没有审批号或证明材料 | 取得版号并上传材料；没有版号就取消中国大陆（T4） |
| App Compliance 为 Missing Info / Verification Failed | AI 或安全评估声明不全或未通过 | 在“App 合规”补齐材料并保存，随下一次版本提交审核 |
| 内容相关的拒审或下架通知 | 元数据、功能或内容不符合当地法律或审核指南 | 读清原因，整改后回复（T5）；认为被误解的，可以申诉 |

**沟通渠道**
- 被拒后可在 App Store Connect 的 App Review 部分回复，并可附截图和支持文件。如果是元数据问题，修正后可以重新提交同一个构建版本。
- 认为审核误解了应用的概念和功能，或受到不公平对待，可以向 **App Review Board** 申诉。每次未通过的提交只能申诉一次；审核方要求补充信息时，先回复再申诉。
- 回复模板见 `templates/review-or-takedown-reply.md`。

**不要做的事**
- 不要借用他人的备案号、版号或许可证。
- 不要把功能伪装成别的类别来规避版号或许可要求。
- 不要在没有确认的情况下声称“已获豁免”。

## 11. 上架前检查清单

完整可勾选版本见 `templates/china-prelaunch-checklist.md`。核心项：

- [ ] 已判断是否需要备案；需要的已拿到 **APP 备案号**
- [ ] 应用内显著位置标明备案编号，并链接备案系统网址
- [ ] App Store Connect 中国大陆部分已填备案号
- [ ] zh-Hans 名称与备案登记名称一致
- [ ] “App 合规”两项声明已填，状态不是 Missing Info / Verification Failed
- [ ] 游戏 / 图书 / 宗教 / 新闻：已准备相应许可，或未勾选中国大陆
- [ ] zh-Hans 隐私政策链接是简体中文页面，应用内易于访问，首次启动有提示
- [ ] 支持网址有有效联系方式
- [ ] 运行检查脚本，0 个错误，警告已逐条确认
- [ ] 加密合规键设置正确
- [ ] 上线后查看中国大陆状态为 Available，产品页备案号显示正确

## 12. 脚本：check_china_metadata.py

```bash
cd china-appstore-launch
python3 scripts/check_china_metadata.py templates/metadata.sample.csv --primary zh-Hans \
  --icp-number "京ICP备12345678号-2A" --filed-name "示例架" --category productivity
python3 scripts/check_china_metadata.py my-metadata.json --filed-name "夹宝" --json
python3 scripts/check_china_metadata.py my-metadata.csv --strict      # 有警告也返回 1
python3 scripts/check_china_metadata.py my-metadata.csv --offline-claim # 声明为离线单机应用
```

- 输入：CSV（第一行表头，一行一个语言）或 JSON（数组、`{"locales": [...]}`、按 locale 为键的对象），与同仓库 app-store-localization 的元数据格式兼容。
- 检查内容：
  - 各语言字段长度和关键词字节数；
  - URL 格式；
  - 风险词（价格词、其他平台名、VPN、境外 AI 品牌、绝对化用语等）；
  - 备案号格式、是否像网站备案号；
  - zh-Hans 名称与 `--filed-name` 是否一致、是否带后缀；
  - zh-Hans 中疑似繁体字（内置约 2500 个只在繁体里出现的常用字，例如把「剪贴板」写成「剪貼板」会被标出）；
  - 是否缺少 zh-Hans；
  - 游戏等类别提醒；
  - 不同语言描述完全相同（可能忘了翻译）；
  - RTL 文本中的方向控制字符。
- 支持中文、英文、日文、德文、阿拉伯文等任意 Unicode 文本。
- 退出码：0 = 无错误；1 = 有错误（`--strict` 时警告也算）；2 = 文件读不了或格式不对。
- 只依赖 Python 3 标准库，macOS、Linux、Windows 都能运行。

## 参考来源

以下链接均在 2026-12-15 访问并返回 200。

- Apple, App and compliance information（中国大陆可用性、ICP 备案号、版号、各类许可、AI 与安全评估）：https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-compliance-information/
- Apple, View China mainland compliance information（组织信息展示、AI 声明、安全评估、2027-01-31 截止日期）：https://developer.apple.com/help/app-store-connect/manage-compliance-information/view-china-mainland-compliance-information
- Apple, App and submission statuses（ICP Filing Number Missing / Invalid、Missing Game registration number）：https://developer.apple.com/help/app-store-connect/reference/app-information/app-and-submission-statuses/
- Apple, Required, localizable, and editable properties：https://developer.apple.com/help/app-store-connect/reference/app-information/required-localizable-and-editable-properties/
- Apple, Platform version information（推广文本、描述、关键词、支持网址等）：https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information/
- Apple, App information（名称、副标题、隐私政策链接）：https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/
- Apple, App Store localizations（中国大陆默认简体中文，另支持 English (U.K.)）：https://developer.apple.com/help/app-store-connect/reference/app-information/app-store-localizations/
- Apple, Localize app information：https://developer.apple.com/help/app-store-connect/manage-app-information/localize-app-information/
- Apple, Manage app privacy：https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy/
- Apple, App Review Guidelines（1.5、2.3.7、2.3.10、5、5.1.1）：https://developer.apple.com/app-store/review/guidelines/
- Apple, Reply to App Review messages：https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/reply-to-app-review-messages/
- Apple, App Review（申诉）：https://developer.apple.com/distribute/app-review/
- Apple, Manage availability for your app on the App Store：https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/manage-availability-for-your-app-on-the-app-store/
- Apple, Overview of export compliance：https://developer.apple.com/help/app-store-connect/manage-app-information/overview-of-export-compliance/
- Apple, Export compliance documentation for encryption：https://developer.apple.com/help/app-store-connect/reference/app-information/export-compliance-documentation-for-encryption/
- Apple, ITSAppUsesNonExemptEncryption：https://developer.apple.com/documentation/bundleresources/information-property-list/itsappusesnonexemptencryption
- Apple, 计划注册（个人 / 组织、卖家名）：https://developer.apple.com/programs/enroll/
- 工信部《关于开展移动互联网应用程序备案工作的通知》（工信部信管〔2023〕105 号）：https://www.gov.cn/zhengce/zhengceku/202308/content_6897341.htm
- 工信部，上述通知原文页：https://www.miit.gov.cn/zwgk/zcwj/wjfb/tz/art/2023/art_920db564162e4312916a01bed6540ad8.html
- 工信部，《通知》解读：https://www.miit.gov.cn/zwgk/zcjd/art/2023/art_39b4f1acc36745b98478e0ec3e07128d.html
- 中国互联网协会，什么情况下 APP、小程序不需要核准：https://www.isc.org.cn/article/17570944022605824.html
- APP 备案常见问题（网站备案号与 APP 备案号对照）：https://icp.nic.edu.cn/APP%E5%B8%B8%E8%A7%81%E9%97%AE%E9%A2%98.htm
- 国家新闻出版署，网络出版服务审批事项：https://www.nppa.gov.cn/bsfw/xksx/cbfxl/wlcbfwspsx/
- 国家新闻出版署，出版国产网络游戏作品审批：https://www.nppa.gov.cn/bsfw/xksx/cbfxl/wlcbfwspsx/202210/t20221013_600725.html
- 国家新闻出版署，出版境外著作权人授权的互联网游戏作品审批：https://www.nppa.gov.cn/bsfw/xksx/cbfxl/wlcbfwspsx/202210/t20221013_600723.html
- 《中华人民共和国个人信息保护法》：https://www.xinhuanet.com/2021-08/20/c_1127781552.htm
- 《网络数据安全管理条例》：https://www.gov.cn/zhengce/zhengceku/202409/content_6977767.htm
- 《App 违法违规收集使用个人信息行为认定方法》：https://www.cac.gov.cn/2019-12/27/c_1578986455686625.htm
- 《商用密码管理条例》（2023 年修订）：https://www.gov.cn/zhengce/zhengceku/202305/content_6875928.htm
- 《中华人民共和国广告法》：https://www.gov.cn/guoqing/2021-10/29/content_5647620.htm
