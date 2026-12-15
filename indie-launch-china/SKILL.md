---
name: indie-launch-china
description: >-
  用这个 skill：当中文独立开发者要为软件产品（Mac/iOS App、桌面或 Web 工具）做发布计划时，包括 T-14 到 T+30 的时间线，
  V2EX（分享创造等节点与自我推广规则）、少数派（投稿编辑部 / 社区作品 Matrix）、小红书、即刻、B 站、X 和 Product Hunt
  各渠道的发帖格式、多语言填空模板（简体中文、English、日本語、Deutsch、العربية）、容易被封或限流的做法、press kit 清单、
  App Store 允许的发布优惠（Promo Codes、Offer Codes、限时价格）、发布数据跟踪和发布后复盘。
---
# 中文独立开发者的产品发布计划（多渠道、多语言）

**中文简介**：给中文独立开发者的一套可直接执行的软件发布方案：从发布前 14 天到发布后 30 天的日程，V2EX、少数派、小红书、即刻、B 站、X、Product Hunt 各渠道的发帖格式、原创填空模板、最佳实践和违规红线，外加媒体资料包清单、App Store 允许的优惠方式、数据跟踪表和复盘模板。模板提供简体中文、英文、日文、德文、阿拉伯文五种语言，并附带脚本一键生成整套发布工具包。

**English**: A practical launch plan for Chinese-speaking indie developers: a T-14 to T+30 timeline, per-channel playbooks (V2EX, sspai, Xiaohongshu, Jike, Bilibili, X, Product Hunt) with post formats, original fill-in templates, best practices and ban/downrank risks, plus a press-kit checklist, App Store-compliant launch offers, a metrics sheet and a post-launch review. Templates ship in Simplified Chinese, English, Japanese, German and Arabic, and a script generates the whole launch kit at once.

适合：准备首次发布或大版本发布的独立开发者，尤其是同时面向中文社区和海外市场、应用本身支持多种语言的情况。

## 使用方法 / How to use

**安装 / Install**：把整个 `indie-launch-china/` 文件夹复制到所用工具的 skills 目录（例如项目里的 `.cursor/skills/` 或 `.claude/skills/`），具体目录以该工具文档为准。
Copy the whole `indie-launch-china/` folder into your tool's skills directory (for example `.cursor/skills/` or `.claude/skills/`); check your tool's docs for the exact location.

**示例提示 / Example prompts**
- 「用 indie-launch-china 给我的 Mac 应用 Tuckivo 做发布计划，发布日定在 1 月 12 日，要 V2EX、少数派、小红书、即刻和 X 的中文帖子。」
- 「帮我写 Product Hunt 的 tagline、description 和 maker comment，再给一份英文和日文的 X 发布帖。」
- 「发布一周了，根据这些数据帮我做复盘。」
- "Use indie-launch-china to plan the launch of my Mac app for Jan 12 and draft posts for X and Product Hunt in English, Japanese and German."

**需要提供的输入 / Inputs**
- 产品：名称（各语言）、一句话介绍、解决的问题、3 个核心功能、适合谁、和同类产品的区别、平台与系统要求、价格、下载链接。
- 发布日（App 在商店可下载的那天）和要发的渠道。
- 目标语言列表，例如 `zh-Hans,en,ja`。
- 可选：App Store ID、是否订阅制、是否准备发布优惠、已有的用户或关注者规模。

**你会得到 / Outputs**
- 按发布日换算好日期的时间线（`timeline.md` / `timeline.csv`）。
- 每个渠道、每种语言一份帖子草稿（`posts/<locale>/<channel>.md`），需要你用自己的话再改一遍。
- 各渠道的 App Store campaign token（`campaigns.csv`）、数据跟踪表（`metrics.csv`）、press kit 清单、复盘模板，以及长度和缺字段检查报告（`report.json`）。

## 最快上手 / Quick start

```bash
cd indie-launch-china
cp templates/product.example.json product.json        # 改成你的产品：名称、一句话、3 个功能、价格、链接（每种语言一份）
python3 scripts/launch_kit.py --product product.json --launch-date 2027-01-12 \
  --locales zh-Hans,en,ja --campaign-prefix tuckivo --out launch-kit/
```

然后按这个顺序用生成的文件：
1. `launch-kit/timeline.md`：每天要做的事，已换算成具体日期和星期，Product Hunt 上线时间换算成北京时间。
2. `launch-kit/posts/<语言>/<渠道>.md`：帖子草稿。**每一篇都用自己的话重写一遍再发**（V2EX 不接受 AI 生成内容，少数派要求披露 AI 辅助），终端会提示还没替换的 `[价格]` 这类待填项。
3. `launch-kit/campaigns.csv`：各渠道的 App Store campaign token，在 product.json 里填上 `app_store_id` 和 `provider_token` 后会直接生成完整链接。
4. 发布后每天填 `metrics.csv`，T+30 填 `retro.md`。

只想要某一个平台的帖子时，不用跑脚本，直接看第 4–6 节对应渠道的格式和模板。

## 1. 发布前先确认的三件事

1. **产品已经能被陌生人用起来**：用一台没装过的设备、一个新账号，从下载走到核心功能。Product Hunt 官方也建议发布前在干净环境里以新用户身份走一遍主流程。
2. **商店页面准备好**：截图、描述、价格、隐私政策链接；中国大陆区上架的合规问题（如 ICP 备案号）另行检查。
3. **目标可量化**：选 1–2 个指标，例如「发布后 7 天首次下载 ≥ [N]」「收集 [N] 条有效反馈」。Product Hunt 官方同样建议把目标写成可衡量的数字，而不是只盯排名。

## 2. 时间线：T-14 到 T+30

脚本 `scripts/launch_kit.py` 会按发布日算出每一项的具体日期（见第 12 节）。

| 节点 | 阶段 | 要做的事 |
|---|---|---|
| T-14 | 准备 | 定目标和指标；确认版本已提交审核或留足审核时间；整理产品信息表（每种语言一份）；准备 press kit |
| T-14 | 准备 | 如希望被 App Store 编辑推荐：提交 Featuring Nomination。Apple 建议至少提前 3 周，所以最好在 T-21 之前就交；到 T-14 还没交就马上交 |
| T-12 | 准备 | 写各渠道草稿，再用自己的话改写；核对 AI 内容规则（V2EX、少数派，见第 4、5 节） |
| T-10 | 预热 | 少数派注册并实名认证；走「投稿编辑部」的要确认首发条件并预留审阅时间 |
| T-10 | 预热 | X 开始分享开发过程；Product Hunt 完善个人资料，正常参与社区讨论 |
| T-7 | 预热 | 录演示 GIF、B 站视频；做小红书封面和配图；配置发布优惠（第 8 节） |
| T-5 | 预热 | 即刻：在相关圈子参与讨论，分享开发进展 |
| T-3 | 预热 | 小红书发一篇场景/开发故事笔记；Product Hunt 建草稿页并预约（可提前最多 30 天预约） |
| T-1 | 预热 | 检查链接、价格、优惠码；App 上线并有 Analytics 数据后生成各渠道 campaign link |
| T0 | 发布日 | 确认 App 已可下载后发帖；V2EX 分享创造、少数派、即刻、小红书、X、B 站；Product Hunt 在太平洋时间 00:01 上线 |
| T+1 | 跟进 | 回复所有评论，整理 bug 和需求，记录数据 |
| T+3 | 跟进 | 发进展/答疑内容，不原样重复发布日帖子 |
| T+7 | 跟进 | 汇总第一周数据和反馈，排修复优先级；发教程向内容 |
| T+14 | 迭代 | 发布修复版，说明「根据大家的反馈改了什么」 |
| T+21 | 迭代 | 写深度内容（开发复盘、设计取舍），可投少数派 |
| T+30 | 复盘 | 填复盘模板，对比目标，决定下一轮渠道 |

**Product Hunt 时差**：每次发布在太平洋时间 00:01 开始，持续到太平洋时间当天结束。换成北京时间：夏令时（约 3 月中到 11 月初）是 15:01，冬令时是 16:01。脚本会按日期自动换算。

## 3. 所有渠道通用的原则（低风险）

- **一个渠道一种写法**：同一段文字原样贴到所有平台，既不符合各平台习惯，也容易被当作垃圾内容。用第 4–6 节的模板分别改写。
- **先成为社区成员，再发产品**：在你平时就活跃的地方分享；从没发过言的社区不适合直接丢链接（Product Hunt 官方推广建议也这样说）。
- **自己写，说真话**：只用真实截图、真实数字；不夸大、不编用户评价。
- **认真回复评论**：发布当天和之后几天都要在评论区。批评意见先感谢、再解释或记下。
- **绝对不做**：
  - 互赞群、投票群、买赞买评论、刷量；
  - 注册小号或多个账号互相点赞、回复、转发；
  - 批量私信、群发邮件、给陌生人复制粘贴同一段推广；
  - 在别人帖子下无关地贴自己的链接；
  - 用「转发/点赞抽奖」换互动。
- 以上做法在 X、Product Hunt、小红书、B 站的官方规则里都有明确禁止或处罚（见各节）。宁可慢一点，也不要冒险。

## 4. V2EX

### 4.1 节点怎么选（来自 V2EX 官方页面）
| 节点 | 官方说明要点 | 适合发什么 |
|---|---|---|
| 分享创造 `/go/create` | 节点页写着欢迎发布自己的最新作品；节点指南说 V2EX 非常欢迎独立开发者把新作发到这里，可以获得第一批用户和反馈 | **首选**：新产品发布、大版本发布 |
| 推广 `/go/promotions` | 厂商的营销内容应主动发到这里；忽略规则会被管理员移到该节点，多次忽略可能影响账号 | 偏营销、活动、优惠类内容 |
| 分享发现 `/go/share` | 分享看到的好玩的、有信息量的东西 | 不适合发自己的产品推广 |
| macOS `/go/macos`、Apple `/go/apple` | 平台讨论节点 | 不建议把发布帖发到这里；有人提问求推荐时可以正常回答 |
| 沙盒 `/go/sandbox` | 测试发帖效果用，内容不出现在首页（需登录，外部访问会跳转） | 预览排版 |

### 4.2 自我推广相关规则（官方）
- FAQ 表示欢迎创业者发布新作品，但如果注册账号只是为了把自家网站链接一个个搬过来，就不要这样做；「链接搬运」帮助页也明确反对只为贴链接或联盟链接而来的行为。
- About 页规则包括：不全文转载他人文章（原作者转自己的原创除外）、不讨论盗版获取方式、反对「顶」「沙发」等无信息量回复、禁止人身攻击、**请不要把 AI 生成的内容发送到这里**。「好好说话」页也要求不要把 AI 生成的回复当作自己的回复发出。→ 用本 skill 生成的草稿必须由你本人改写成自己的话。
- 经常把主题发到错误节点，可能被降权（FAQ）。
- 主题发布后的可编辑时间：FAQ 写 300 秒内可编辑或移动；虚拟货币帮助页写 10 分钟内、且回复少于 2 条时可编辑；节点帮助页写 10 分钟内可移动。几处说法不一致，**发帖前仔细检查**，之后需要补充就用「附言」（主题创建超过 30 分钟后可用）。
- 回复发布后不能编辑或删除。
- 创建主题至少消耗 20 铜币，内容越长消耗越多；官方不鼓励需要滚好几屏的超长内容。
- 故意发无意义引战内容会被降权，降权后发帖回复消耗更多、主题自动下沉，多次降权会被禁用。

### 4.3 发帖格式
- 标题：一句话说清「做了什么 + 它能干什么」，不用夸张词。
- 正文：起因（你遇到的问题）→ 做了什么 → 3 个左右核心功能 → 平台、价格 → 链接 → 1–2 个具体问题请大家反馈。
- 配图：真实截图或 GIF；V2EX 支持直接贴图床链接显示图片，也可用 Markdown。

### 4.4 模板（简体中文；其他语言见 `templates/post-templates.json`）
```
【标题】做了个 {产品名}：{一句话介绍}

大家好，我是 {你的名字}。

{你遇到的问题，2–3 句}

为了解决这个问题，我做了 {产品名}。它主要做这几件事：
- {功能 1}
- {功能 2}
- {功能 3}

{和同类产品的区别，1 句}

平台与价格：{平台和系统要求}；{价格}。
下载 / 试用：{链接}

想请大家帮我看看：
1. {一个具体问题}
2. 有没有哪里用起来别扭、或者你觉得缺了什么？

我会一直在评论区回复。谢谢。
```

### 4.5 最佳实践
- 写清楚技术选择或设计取舍，V2EX 读者多是开发者，这类内容更容易引出有价值的讨论。
- 如实说明价格和限制（例如「暂不支持同步」），减少事后争议。
- 发布后当天留在评论区回复；之后的更新用附言补充。

### 4.6 容易出问题的做法
- 只贴链接、反复发同一个产品、把产品帖发到不相关的节点。
- 直接发 AI 生成的文字。
- 找朋友在评论区刷「顶」、互相吹捧。
- 回复里嘲讽、反问、引战。

## 5. 少数派（投稿编辑部 / 社区作品 Matrix）

### 5.1 两种提交方式（官方创作手册）
作品写完后，发布时选择：
- **「直接发布」→ 社区作品**：提交后即可通过链接公开访问，显示在作者主页；除非之后被精选或首页推荐，不会出现在其他版面。**不要求首发**，适合短篇、即时分享、准备同步到其他渠道的内容。Matrix 社区页（`sspai.com/matrix`）就是这类社区内容的聚合页，上面常有独立开发者介绍自己作品的文章。
- **「投稿编辑部」→ 投稿作品**：编辑部处理前不公开；原则上要求**首发**于少数派。例外之一：在可公开、免费访问的个人渠道发表不超过一周的作品，仍可视为首发。同一天提交的作品中，编辑部优先审阅投稿作品。

其他要点：
- 新用户属于「新手上路」，需先实名认证；此阶段发布的内容要等编辑部确认才公开；累计 3 篇通过审核后成为正式作者。
- 内容形态以图文为主，传统篇幅多为两千至四千字；一般不登载外部投稿的纯图片、音频、视频内容。
- 少数派允许独立产品的创作者借助平台自我宣传；有参考价值的宣传内容在充分披露的前提下也可能获得展示。
- 宣传内容要在编辑器表单中如实选择利益相关类型，并披露获得的支持。→ 写自己的产品时，在文中说明「作者是该产品的开发者」。
- 使用 AI 辅助创作的作品：实质部分不能完全或主要由 AI 生成；要核查事实、删除虚构或与他人雷同的内容；在显眼位置声明所用 AI 工具、用途和范围，并声明已自主核查。
- 产品已有一定规模和知名度、以品牌名义发布，或内容明显超出个人、非商业创作范畴时，应申请机构账号；为规避规则而以个人名义发布，可能导致发布权限被关停甚至账号被关闭。
- 编辑部可能在处理前通过站内信要求补充信息或修改，注意按时回复。

### 5.2 发帖格式
- 从读者的问题和场景切入，而不是从功能列表切入。
- 结构：问题 → 你的做法和取舍 → 逐个功能配真实截图讲解 → 不适合谁 → 价格和获取方式 → 后续计划。
- 篇幅：社区作品可以短一些；想争取首页展示的投稿，按手册所说写成有一定深度的长文。

### 5.3 模板（简体中文）
```
【标题】{从使用场景出发的标题}

> 利益声明：本文作者是 {产品名} 的开发者。
> （如使用了 AI 辅助：说明所用工具、用途和范围，并声明已自行核查。）

## 我遇到的问题
{问题描述}

## 我是怎么做的
{设计思路、取舍、踩过的坑}

## {产品名} 能帮你做什么
### {功能 1}
{讲解}（配图：真实截图）
### {功能 2}
{讲解}（配图）
### {功能 3}
{讲解}（配图）

## 它不适合谁
{局限}

## 价格与获取方式
{价格}；{平台}。{链接}

## 接下来
{计划}
欢迎在评论区告诉我你的使用场景和意见。
```

### 5.4 最佳实践与红线
- 想投稿并争取首页展示：先确认首发条件，再提交；社区作品可以同步发到其他渠道。
- 写实用内容：读者看完能学会一种做法，而不只是看到广告。
- 红线：不披露自己是开发者、不披露 AI 辅助、内容主要为 AI 生成、为规避规则用个人号发品牌宣传。

## 6. 小红书、即刻、B 站

### 6.1 小红书
**官方社区规范要点**（社区规范页）：
- 不鼓励发布营销或导流信息；导流包括发布个人联系方式（手机号、微信号、邮箱等），以及导流到其他平台的网址链接、二维码、水印等。
- 分享的产品和内容无相关性、没有真实体验、过分参照商家指引或使用过多官方宣传语句，属于不合适的内容；标题党和图文不符也会影响体验。
- 作弊行为包括批量注册、开设多个账号、批量/高频/机器发布笔记、用脚本或人工刷出虚假的粉丝、点赞、收藏、评论。
- 处理措施包括扣除作弊数据、限制展示、禁止展示，以及限制账号功能、禁言、封禁。

**发帖格式**：封面图 + 标题 + 多张配图 + 正文 + 话题标签。封面用真实界面或使用场景，文字短。

**模板（简体中文）**
```
【封面文字】{一句场景化短句}
【标题】{产品做什么 + 适合谁}

{一句痛点}

最近在用我自己做的 {产品名}，{一句话介绍}。

✅ {功能 1}
✅ {功能 2}
✅ {功能 3}

适合：{目标用户}
价格：{价格}

{温和的引导，例如提示可在主页了解，不放站外链接和联系方式}

#{话题 1} #{话题 2} #{话题 3} #独立开发
```

**最佳实践**：用第一人称讲真实使用场景；配图统一风格；评论区有人问怎么下载时，按平台当前规则回复，不主动贴站外链接或联系方式。
**红线**：放网址、二维码、微信号；多个账号互相点赞评论；一天连发多篇相似笔记；照搬官方宣传语。

### 6.2 即刻
**官方用户协议要点**：未经许可不得在即刻发布广告、销售商品等商业行为；不得传播骚扰、广告信息、过度营销信息及垃圾信息；违规会被拒绝发布、删除，直至永久关闭账号。

**发帖格式**：短动态，配截图或 GIF；发到和产品相关的圈子时先看圈子规则。

**模板（简体中文）**
```
{一句痛点}

做了 {产品名}：{一句话介绍}
- {功能 1}
- {功能 2}
- {功能 3}

{价格}，{平台}。
想听听大家的意见：{一个具体问题}
{链接}
```

**最佳实践**：像和朋友聊天一样写；多参与别人的讨论；开发过程、踩坑、数据复盘都适合即刻。
**红线**：连续多天发同一产品的广告式动态；在不相关的圈子和别人动态下贴链接；过度营销。即刻没有公开的、针对独立开发者自我介绍的细则，圈子规则可能不同，发之前先看。

### 6.3 B 站
**官方社区公约要点**（创作中心社区公约）：
- 禁止用自动化系统刷评、向第三方购买虚假数据（粉丝、播放、点赞、硬币、转发、收藏、弹幕、评论等），相关虚假数据会被清除。
- 禁止大批量投稿、用关联小号反复投稿相似内容、机器自动生成并快速发布的内容。
- 含第三方商业推广信息但未做商业声明的，属于不符合推广流程的内容；对诱导用户到第三方平台注册、关注、交易的内容（第三方链接、二维码、账号等）会按程度处理。
- 创作声明：含商品或服务购买推荐或链接分享的内容，需添加「内容含营销信息」；含 AI 生成内容的需添加「含 AI 生成内容」。公约写明主动添加 AI 声明时，该标识只用于提示来源，不影响流量分发。

**发帖格式**：2–4 分钟的真实录屏演示 + 标题 + 简介 + 标签；评论区置顶补充下载方式和常见问题（按平台规则）。

**模板（简体中文）**
```
【视频标题】{产品做什么，面向谁}
【简介】{一句话介绍}。适合 {目标用户}。下载：{链接}
【创作声明】含购买推荐或链接分享时添加相应声明；含 AI 生成内容时添加 AI 声明。

分镜（约 3 分钟）：
00:00 开头：直接演示最有代表性的一个操作（{演示点}）
00:10 问题：{一句痛点}
00:30 演示 1：{功能 1}
01:10 演示 2：{功能 2}
01:50 演示 3：{功能 3}
02:30 价格与适合谁：{价格}；{目标用户}
02:50 结尾：{一个具体问题，邀请评论}
```

**最佳实践**：开头几秒就出现产品画面；录屏用发布语言对应的界面；字幕清楚；可以之后再发教程、对比、开发故事类视频延长热度。
**红线**：刷播放和评论、找小号互动、批量发相似视频、搬运或重复上传同一视频。

## 7. 海外：X 和 Product Hunt

### 7.1 X
**官方规则要点**（真实性政策，原平台操纵和垃圾信息政策）：
- 不允许不真实的账号和行为，包括虚假身份、冒充他人、多账号协同放大内容。
- 不允许批量、大量、未经请求的回复、提及或私信；不允许借热门话题或标签引流；单条或多条帖子里堆砌无关标签。
- 不允许反复发布或私信只有链接、没有说明的内容。
- 不允许买卖账号、互相交换或收买点赞、回复、转发、关注等互动，也不允许短时间内大量关注/取关不相关账号。
- 允许把自己的内容本地化成其他语言后跨账号发布（不同语言的品牌账号属于允许的多账号用途）。
- 处罚包括：反垃圾验证、限制触达（搜索、推荐、时间线中降低可见度）、暂时限制发帖或私信等功能、暂停账号。

**发帖格式**：单条发布帖（配图或 GIF）+ 可选的串帖（thread）展开细节；之后几天发进展和用户反馈。

**模板（English）**
```
{problem_short}

I built {name}: {one_liner}

• {feature_1}
• {feature_2}
• {feature_3}

{link}
```

**串帖模板（English）**
```
1/ {hook}

2/ Why: {problem}

3/ How: {feature_1} (GIF)

4/ {feature_2} (screenshot)

5/ {feature_3} (screenshot)

6/ Price: {price}. It's available now: {link}
Curious to hear: {question}
```

**字数**：普通帖上限 280（加权）。拉丁字母、标点权重 1；中日韩文字和 emoji 权重 2（中文/日文最多 140 字）；每个链接一律计 23。脚本会自动按这个规则检查单条和串帖中的每一条。

**最佳实践**：配一段 10–30 秒的 GIF；第一行说清解决什么问题；回复认真提问的人；不同语言分开写，不逐字翻译。
**红线**：私信群发、蹭无关热门标签、互赞群、小号互动、重复发同一条内容。

### 7.2 Product Hunt
**官方 Launch Guide 要点**：
- 用**个人账号**提交；公司或品牌账号不能提交或评论；账号需验证邮箱。自己提交自己的产品时，你既是 hunter 也是 maker，不需要别人帮你发布。
- 发布免费。每次发布在太平洋时间 00:01 上线；可以预约从明天起最多 30 天内的日期；每人每天最多 hunt 2 个发布。
- 团队会审核每次发布并挑选哪些进入首页榜单；是否 featured 是编辑决定。没被 featured 的发布也会上线，可通过链接访问。
- 适合发布的产品：新的或有重大更新；是产品本身而不是介绍产品的内容；用户能试用；与垃圾信息、虚假账号、买赞无关。
- 表单字段上限：**Name 最多 40 字符**（只写产品名，不加口号和 emoji）；**Tagline 最多 60 字符**（说清产品做什么，不用 “the best”“#1” 这类夸张词）；**Description 最多 500 字符**；**Maker comment 最多 5000 字符**。
- 素材：Logo 必填，建议 240×240px，JPG/PNG/GIF，最大 2MB；至少 1 张图，建议 1270×760px；视频和可交互 demo 可选但推荐。
- Launch tags 必选，最多 3 个；价格可选；可为社区提供 promo code：优惠说明最多 25 字符，码最多 15 字符，可设截止日期。
- 排期前必须完成：名称、tagline、描述、logo、至少一张图、标签、身份（maker 或 hunter）。没完成就先存草稿；已排期的发布会在上线前被审核，不完整的可能被移除。
- **规则**：不要要求别人 upvote；不要办以 upvote 为条件或奖励的抽奖；不要购买 upvote 或评论；不要群发私信、使用爬取的邮件列表或给陌生人复制粘贴消息；不要用虚假或额外账号。可以请大家试用、评论、给反馈、帮忙传播。
- 官方辟谣：每个 upvote 权重并不相同，活跃老用户的权重更高；没拿第一也有价值；不需要名人 hunter；直接链接到产品不会被惩罚。
- 再次发布：每次重大更新都可以再发；距上次发布不到两个月，需要提交 relaunch request；不要换 URL 绕过检查。小修小补或只改价格通常不够，可以在 Forums 发布更新。

**Maker comment 模板（English）**
```
Hi Product Hunt 👋 I'm {maker}, and I built {name}.

Why: {problem}

What it does:
- {feature_1}
- {feature_2}
- {feature_3}

Who it's for: {audience}
What's different: {differentiator}
{offer_line}

I'd love your feedback: {question}
```

**最佳实践**：提前几周在 Product Hunt 正常参与讨论；提前准备好网站、邮件和社交帖；发布当天尽快回复每条评论；发布后继续回复，把反馈变成更新。
**注意**：Product Hunt 上填写的 promo code 如果是 App Store 优惠码，要确认码的类型、有效期和适用地区（见第 8 节）。

## 8. 发布优惠：App Store 允许的方式（官方）

| 方式 | 适用 | 关键规则 |
|---|---|---|
| **Promo Codes**（促销代码） | 向潜在用户或媒体/评论者提供 **App 免费下载** | 可在 App 上架的任何 storefront 兑换；每个码自生成起 **4 周**内有效，只能用一次；**每个版本、每个平台最多申请 100 个**；用促销码下载的用户**不能给 App 评分或评论**；App 在所有 storefront 下架时不能生成或兑换；仅在 Apple Business / School Manager 提供的 App 不能生成。入口：Apps → 选择 App → 侧栏 Promo Codes → 输入数量 → Generate Code |
| **Offer Codes：订阅** | 自动续期订阅的免费或折扣价，限定期限 | 分一次性代码（one-time-use）和自定义代码（custom codes，如自定义名称、可多人使用）；每个 App 每季度最多 100 万个兑换，所有订阅共用；一次性代码自创建起最多 6 个月后过期；自定义代码可不设过期日，可设兑换上限；每位用户每个优惠只能兑换一次；可设置适用人群：新订阅者、现有订阅者、已过期订阅者；优惠创建后不能编辑 |
| **Offer Codes：内购** | 内购（含非续期订阅）的折扣或免费 | 每个 App 同时最多 10 个有效优惠，每季度最多 100 万个码；资格按在本 App 内的购买记录：从未购买、最近 30 天内购买过、30 天前购买过；生成可兑换的码要求 App 为 Ready for Distribution 且内购已获批准；一次性代码每批 500–25,000 个，必须设过期日（最多 6 个月）；自定义代码最长 64 字符、不能含特殊字符，每批兑换上限最多 25,000；创建后最多 1 小时才能兑换 |
| **限时价格** | 付费下载 App 的发布折扣 | 在 Pricing and Availability 的 Price Schedule 中添加价格变更；Temporary Price Change 可设置开始和结束日期，最长一年，可只选部分国家或地区；需要已接受 Paid Apps Agreement 并提交过审核 |

补充：
- 订阅优惠码在 App 内兑换需要 iOS 14 / iPadOS 14 / macOS 15 或更高版本并支持相应 StoreKit 方法（官方订阅页）；内购优惠码在 App 内兑换需要 iOS 16.3、macOS 15.0 或 visionOS 1.0 及以上。通过兑换链接或 App Store 兑换流程则不受此限。文档不同页面写法略有差异，以 App Store Connect 当前页面为准。
- 付费下载 App 本身的折扣用限时价格；Offer Codes 针对的是内购和订阅，不是 App 的售价。
- 可以生成兑换链接直接分享；没装 App 的用户会先被引导下载。
- 发布优惠码时写清：优惠内容、适用地区、截止日期、兑换方法。
- 不要用优惠码或其他好处换好评：App Review Guidelines 写明，如果开发者操纵评论、用付费、奖励、筛选或虚假反馈抬高排名，Apple 会采取措施，甚至可能取消开发者计划资格；而且用促销码下载的用户本来就不能评分或评论。

## 9. 媒体资料包（Press Kit）清单

脚本会生成 `press-kit-checklist.md`。要点：
- 一句话介绍、短介绍、长介绍（每种语言一份）。
- 高清 App 图标 PNG（建议同时准备透明背景版本）；主要功能真实截图；15–60 秒演示视频或 GIF。
- 价格、内购方式、系统要求；App Store 和官网链接。
- 开发者介绍、联系邮箱、开发故事。
- 可公开的事实（上线日期、版本、语言），数字只用真实数据。
- 给媒体的 Promo Codes（如需）。

## 10. 数据跟踪与复盘

### 10.1 跟踪什么
| 层面 | 指标 | 来源 |
|---|---|---|
| 渠道内容 | 浏览/曝光、点赞、评论、收藏/转发 | 各平台后台或帖子页面（手工记录） |
| App Store 获客 | Unique Impressions、Unique Product Page Views、Total Downloads（首次下载和重新下载）、Conversion Rate | App Store Connect Analytics → Acquisition |
| 来源 | App Store search、App Store browse、App referrer、Web referrer 等来源类型 | Analytics → Acquisition → Sources |
| 单个渠道 | 各 campaign link 的产品页浏览、下载、使用、销售 | Analytics → Acquisition → Campaigns |
| 收入 | 销量、收入、优惠码兑换 | Sales and Trends、Analytics |

**Campaign link 要点（官方）**：
- 在 App Store Connect 的 Analytics 标签中生成；campaign 名称即 campaign token，最多 30 个字符，可用字母数字、空格和部分标点，首尾不能是空格。
- 链接形如 `https://apps.apple.com/app/apple-store/id<AppID>?pt=<provider token>&ct=<campaign token>&mt=8`。provider token 在第一次生成 campaign link 时得到，之后所有 campaign 共用。Apple 示例里的 `mt=8` 是媒体类型参数；Mac 应用请照抄 App Store Connect 为你的应用生成的链接里的 `mt` 值（填到 product.json 的 `media_type_token`），不要自己猜。
- App 还没有任何下载数据时无法生成 campaign link，需要在上线并产生下载至少 24 小时后再看。→ 新 App 首发当天可能拿不到分渠道链接，可以先用各平台自己的数据，之后补上。
- 某项指标在所选日期范围内少于 5 时不会显示；campaign 需要至少 5 个不同用户的首次下载才会出现数据。
- 用户点击 campaign link 后 24 小时内首次下载，计为该 campaign 的首次下载；点击过多个链接时，最近一次获得归因。
- 用促销码下载的用户，来源会显示为 Unavailable。

### 10.2 复盘模板
脚本会生成 `retro.md`，内容如下：
```
# 发布复盘（发布日 {日期}）

## 1. 目标与结果
| 指标 | 目标 | 实际 | 差距原因 |

## 2. 各渠道表现
| 渠道 | 语言 | 帖子链接 | 浏览 | 评论 | 产品页浏览 | 首次下载 | 转化率 | 结论（继续/调整/放弃） |

## 3. 用户反馈
- 最常被提到的优点：
- 最常被提到的问题 / bug：
- 被问到但没做的功能：
- 误解：大家以为产品能做什么，但其实不能？

## 4. 做得好的
## 5. 做得不好的 / 违规或被限流的情况
## 6. 下一步（最多 3 件）
```

## 11. 多语言发布

### 11.1 原则
- **改写，不是逐字翻译**：每个市场的读者关心的点不同，先确定这一语言的读者最在意什么，再重写。
- **每种语言单独检查长度**：中文、日文在 X 上每字算 2；德语单词长，同样内容通常更长；阿拉伯文从右向左排版。
- **界面素材跟语言走**：截图、GIF、视频里的界面用对应语言；没有该语言界面时，用英文界面并在文案里说明支持的语言。
- **渠道和语言匹配**：V2EX、少数派、小红书、即刻、B 站以中文用户为主，默认用中文；X 可以按语言分别发；Product Hunt 以英文为主。

### 11.2 各语言注意点
| 语言 | 注意点 |
|---|---|
| 简体中文 | 语气真诚、具体；避免夸张营销词；遵守各中文平台的导流和 AI 内容规则 |
| 繁体中文 | 用当地惯用词（如「軟體」「影片」「資料夾」），不要只做简繁字形转换；脚本没有繁体模板，会先套用简体模板并在报告里提醒人工改写 |
| English | 直接、简短；Product Hunt 的 tagline 写清产品做什么 |
| 日本語 | 语气礼貌；片假名外来语较长，注意 X 字数；日本用户常用的渠道和中文社区不同，发布前先了解目标社区规则 |
| Deutsch | 注意长度，X 单条容易超 280；复合名词不要拆错；根据品牌语气决定用 du 还是 Sie |
| العربية | RTL：链接、英文产品名和数字混排时，发布前在目标平台预览；标点位置可能显示错乱；X 计数按字符权重 1（阿拉伯字母在权重 1 的范围内） |

### 11.3 模板语言
`templates/post-templates.json` 内置 zh-Hans、en、ja、de、ar 五种语言，每种语言包含 v2ex、sspai、xiaohongshu、jike、bilibili、x、x_thread、producthunt 八个模板。Product Hunt 模板的正文内容固定取 `product.json` 里的英文内容（没有英文时用当前语言），字段标签按模板语言显示。

### 11.4 字体与图片文字
做封面图、视频字幕时：中文用思源黑体 / 苹方等 CJK 字体；日文用支持日文字形的字体（如 Noto Sans JP），避免用中文字体显示日文汉字；阿拉伯文需要支持连写和 RTL 的字体与排版引擎；德文注意变音字母（ä、ö、ü、ß）是否正常显示。

## 12. 脚本：一键生成发布工具包

`scripts/launch_kit.py`，只用 Python 3.9+ 标准库。

```bash
# 用示例产品试跑
python3 scripts/launch_kit.py --product templates/product.example.json \
  --locales zh-Hans,en,ja,de,ar --out launch-kit/

# 自己的产品：复制示例，改成你的内容和发布日
cp templates/product.example.json product.json
python3 scripts/launch_kit.py --product product.json --launch-date 2027-01-12 \
  --locales zh-Hans,en,ja --campaign-prefix myapp --out launch-kit/ --strict

# X 加权字数自检
python3 scripts/launch_kit.py --selftest
```

参数：
- `--product`：产品信息 JSON，格式见 `templates/product.example.json`。顶层有 `launch_date`、`maker`、`app_store_id`、`provider_token`（可空）和 `locales`；`locales` 下每种语言一组字段（`name`、`one_liner`、`problem`、`feature_1`…`ph_tagline` 等）。
- `--launch-date`：发布日，默认读 JSON。
- `--locales`：语言列表，默认用 JSON 里的全部语言。
- `--campaign-prefix`：campaign token 前缀；默认用英文产品名。非 ASCII 前缀会被转成 ASCII，转换不了就用 `launch`。
- `--strict`：有缺失字段或超长时返回退出码 1。

输出：`timeline.csv/.md`、`posts/<locale>/<channel>.md`、`campaigns.csv`（填了 App Store ID 和 provider token 时同时给出完整 campaign link）、`metrics.csv`、`press-kit-checklist.md`、`retro.md`、`report.json`。CSV 带 UTF-8 BOM，Excel 打开中文不乱码。

检查规则：X 单条和串帖每条按加权长度检查 280 上限；Product Hunt 检查 Name 40、Tagline 60、Description 500；未填的 `{字段}` 会列在报告里。

注意：生成的帖子只是草稿，发布前必须自己改写，尤其是 V2EX（不接受 AI 生成内容）和少数派（需披露 AI 辅助）。

## 13. 发布前检查清单

- [ ] App 已在目标商店可下载，链接正确
- [ ] 每个渠道的帖子都按该渠道习惯改写过，不是同一段文字复制
- [ ] 草稿已由本人改写；少数派文章已声明开发者身份和 AI 辅助（如有）
- [ ] 小红书内容没有站外链接、二维码、联系方式
- [ ] B 站视频已按要求添加创作声明
- [ ] X 帖子没有超过 280 加权长度，没有堆砌无关标签
- [ ] Product Hunt：个人账号、字段长度、素材、标签、Maker comment 已准备；没有请求 upvote
- [ ] 优惠码类型、数量、有效期、地区已确认
- [ ] 没有任何刷量、小号、群发私信的安排
- [ ] 数据表已建好，campaign token 已规划
- [ ] 多语言：每种语言的文案是改写的，截图界面与语言一致，长度已检查

## 参考来源

- V2EX 分享创造节点：https://www.v2ex.com/go/create
- V2EX 节点指南（分享创造、沙盒、推广）：https://www.v2ex.com/help/node
- V2EX FAQ（推广自己的网站、编辑时间、错误节点降权）：https://www.v2ex.com/faq
- V2EX About（社区规则，含 AI 生成内容）：https://www.v2ex.com/about
- V2EX 链接搬运：https://www.v2ex.com/help/spam
- V2EX 虚拟货币系统（发帖消耗、编辑条件、附言、降权）：https://www.v2ex.com/help/currency
- V2EX 好好说话：https://www.v2ex.com/help/assertive
- V2EX 推广节点：https://www.v2ex.com/go/promotions
- 少数派创作手册 · 提交与审阅流程：https://manual.sspai.com/guides/review-procedure/
- 少数派作品审阅规则（宣传内容、AI 生成内容）：https://manual.sspai.com/rules/rules-of-review/
- 少数派 · 开始在少数派创作：https://manual.sspai.com/guides/what-to-write/
- 少数派 · 用户组别和权益（新手上路、机构账号）：https://manual.sspai.com/guides/types-of-accounts/
- 少数派 Matrix 社区：https://sspai.com/matrix
- 小红书社区规范：https://www.xiaohongshu.com/crown/community/rules
- 即刻用户协议：https://post.okjike.com/jike-agreement/
- bilibili 社区公约：https://member.bilibili.com/studio/convention/?lang=zh-Hans
- Product Hunt Launch Guide：https://help.producthunt.com/en/collections/19793093-launch-guide
- Product Hunt · How Product Hunt works：https://help.producthunt.com/en/articles/17734306-1-how-product-hunt-works
- Product Hunt · What kind of products get featured：https://help.producthunt.com/en/articles/17734341-2-what-kind-of-products-get-featured
- Product Hunt · Set your goals and pick your launch date：https://help.producthunt.com/en/articles/17734355-3-set-your-goals-and-pick-your-launch-date
- Product Hunt · Build your product page：https://help.producthunt.com/en/articles/17834537-4-build-your-product-page
- Product Hunt · How to promote your launch (and what to avoid)：https://help.producthunt.com/en/articles/17734384-5-how-to-promote-your-launch-and-what-to-avoid
- Product Hunt · What to do during and after your launch：https://help.producthunt.com/en/articles/17734397-6-what-to-do-during-and-after-your-launch
- Product Hunt · Relaunch your product：https://help.producthunt.com/en/articles/17734411-7-relaunch-your-product
- Product Hunt · Launch FAQ and myths：https://help.producthunt.com/en/articles/17734646-8-launch-faq-and-myths
- X 真实性政策（存档副本；原站拒绝自动抓取）：https://web.archive.org/web/2026/https://help.x.com/en/rules-and-policies/authenticity
- X 字符计数规则：https://docs.x.com/fundamentals/counting-characters
- App Review Guidelines：https://developer.apple.com/app-store/review/guidelines/
- App Store Connect · Request and manage promo codes：https://developer.apple.com/help/app-store-connect/offer-promo-codes/request-and-manage-promo-codes
- App Store Connect · Set up subscription offer codes：https://developer.apple.com/help/app-store-connect/manage-subscriptions/set-up-subscription-offer-codes
- App Store Connect · Create offer codes for In-App Purchases：https://developer.apple.com/help/app-store-connect/manage-in-app-purchases/create-offer-codes-for-in-app-purchases
- App Store Connect · Schedule price changes for apps：https://developer.apple.com/help/app-store-connect/manage-app-pricing/schedule-price-changes-for-apps
- App Store Connect · Nominate your app for featuring：https://developer.apple.com/help/app-store-connect/manage-featuring-nominations/nominate-your-app-for-featuring
- App Store Connect Analytics · Campaign links：https://developer.apple.com/help/app-store-connect-analytics/acquisition/campaign-links
- App Store Connect Analytics · Acquisition：https://developer.apple.com/help/app-store-connect-analytics/acquisition/acquisition
