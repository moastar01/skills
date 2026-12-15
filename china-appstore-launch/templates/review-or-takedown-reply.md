# 审核意见 / 中国大陆下架或不可用通知：回复模板

使用说明：
- 由开发者本人在 App Store Connect 的 App Review 消息里回复，或通过 Apple 开发者“联系我们”提交；助手只负责起草，不代发。
- 把 <尖括号> 换成真实内容，删掉不适用的段落。
- 只写事实，附上能证明的材料（备案结果截图、证明文件）。不要编造备案号、许可证号或“已获豁免”之类的说法。
- 建议中英双语：中文方便说明国内备案信息，英文方便审核团队阅读。

---

## T1. 因缺少 ICP 备案号在中国大陆不可用（ICP Filing Number Missing）——已完成备案

**中文**
```text
您好：

关于 <App 名称>（Apple ID：<Apple ID>）在中国大陆 App Store 显示“ICP Filing Number Missing”的问题，我们已完成 APP 备案，信息如下：

- APP 备案号：<备案号，逐字照抄，例如 京ICP备XXXXXXXX号-XA>
- 备案登记的 APP 名称：<备案名称>
- App Store Connect 简体中文名称：<zh-Hans 名称>
- 备案主体：<个人姓名 / 公司名称>

我们已在“App 信息”页的中国大陆可用性部分填写上述备案号，并确认简体中文名称与备案登记名称一致。烦请核验。如还需补充材料，请告知。

谢谢！
<开发者名称>
```

**English**
```text
Hello,

Regarding <App Name> (Apple ID: <Apple ID>), which shows "ICP Filing Number Missing" on the App Store in China mainland: we have completed the APP filing. Details:

- APP filing number: <filing number, copied exactly>
- App name registered in the filing: <filed name>
- Simplified Chinese app name in App Store Connect: <zh-Hans name>
- Filing entity: <individual name / company name>

We have entered the filing number in the China mainland section of the App Information page and confirmed that the Simplified Chinese name matches the filed name. Could you please verify it? Let us know if anything else is needed.

Thank you,
<Developer name>
```

---

## T2. 备案号或元数据与备案信息不一致（ICP Filing Number Invalid）——已修正

```text
您好：

关于 <App 名称>（Apple ID：<Apple ID>）显示“ICP Filing Number Invalid”的问题，我们逐项核对了备案信息，发现并修正了以下问题：

- 问题：<例如：简体中文名称写的是“XX - 工具”，备案登记名称是“XX” / 填成了网站备案号 / 备案号中有多余空格>
- 修正：<例如：已把简体中文名称改为“XX” / 已改为 APP 备案号 京ICP备XXXXXXXX号-XA>

修正后的信息：
- APP 备案号：<备案号>
- 简体中文名称：<zh-Hans 名称>

附件为备案系统中该 APP 备案信息的截图。烦请重新核验，谢谢！
<开发者名称>
```

---

## T3. 完全离线的单机应用，咨询是否需要备案号

只在应用确实不联网时使用：没有自有服务器、没有第三方联网 SDK、没有在线内容或接口调用。是否认可、需要哪些材料，以 Apple 的答复为准。

```text
Hello,

<App Name> (Apple ID: <Apple ID>, Team ID: <Team ID>) is currently unavailable on the App Store in China mainland because an ICP filing number is required.

This app works entirely offline:
- It has no server or backend of its own.
- It does not include third-party SDKs that connect to the network.
- It does not download content or call online APIs. <If the app opens a website such as the privacy policy in the browser, describe it.>

Could you please let us know whether this app can be made available in China mainland without an ICP filing number, and what information or documents you need from us?

Thank you,
<Developer name>
```

---

## T4. 游戏缺少审批号（Missing Game registration number）

```text
您好：

关于 <游戏名称>（Apple ID：<Apple ID>）显示“Missing Game registration number”的问题：
- <情况 A：已取得审批号> 审批号：<审批号>。已上传 ISBN 核发单 / 批复文件和最新营业执照<，以及运营方授权协议>。烦请核验。
- <情况 B：尚未取得> 我们正在办理审批手续。在取得审批号并提交证明材料之前，我们已<在“价格与销售范围”中取消中国大陆 / 保持现状>。

谢谢！
<开发者名称>
```

---

## T5. 收到下架或内容相关通知——说明整改

```text
Hello App Review Team,

Thank you for the notice regarding <App Name> (Apple ID: <Apple ID>) on the App Store in China mainland.

Our understanding of the issue:
- <Quote or summarize the notice in one or two sentences.>

What we changed in version <version> (<build>):
1. <Change, and where it is in the app or metadata>
2. <Change>

How to verify:
- <Steps>

Attachments: <screenshots / documents>

Please let us know if anything else is required.

Best regards,
<Name>
```

---

## T6. 不同意结论时的申诉要点（提交给 App Review Board）

Apple 说明，如果认为审核误解了应用的概念和功能，或在审核过程中受到不公平对待，可以向 App Review Board 申诉。每次未通过的提交只能申诉一次；如审核方要求补充信息，先回复再申诉。

```text
App: <App Name> (Apple ID: <Apple ID>), version <version> (<build>)
Submission ID: <ID>

We respectfully request a review of the decision dated <date>.

1. What the app does: <two or three sentences>
2. The reason given: <quote>
3. Why we believe the app complies: <specific facts, e.g. filing number and filed name, documents attached>
4. Attachments: <list>
```
