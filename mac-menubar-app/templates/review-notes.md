# App Review 备注模板（菜单栏应用）

把下面内容按实际情况填写后，贴到 App Store Connect 的「App 审核信息 › 备注」（Notes）。
审核指南要求新功能和变更要具体描述，所以每一项都写清楚，不要只写“bug fixes”。

---

## English (recommended for the review team)

**App type:** This is a menu bar app. It runs as an agent app (LSUIElement = YES), so it shows no Dock icon. Its only entry point is the icon in the menu bar at the top right of the screen.

**How to find and open it:** After launch, look for the [describe icon, e.g. "tray"] icon in the menu bar. Click it to open the menu.

**How to quit:** Click the menu bar icon, then choose "Quit" at the bottom of the menu (keyboard shortcut ⌘Q while the menu is open). Quit is visible on a normal left click.

**Settings:** Click the menu bar icon, then choose "Settings…" (⌘,).

**If the icon is not visible:** The menu bar may be full or the icon may be hidden behind the camera housing on a MacBook. Opening the app again from Finder / Applications shows the Settings window. [Delete this line if not implemented.]

**Launch at login:** Off by default. It is only enabled when the user turns on "Launch at Login" in the menu or in Settings. [Or: not offered.]

**Permissions:** [List each permission and why, e.g. "The app asks the user to choose a folder with the standard Open panel and stores a security-scoped bookmark so it can read that folder after relaunch." If none: "The app requests no special permissions."]

**Sandbox:** App Sandbox is enabled. Entitlements: [list].

**Demo account / test data:** [If needed.]

**Changes in this version:** [Specific list.]

---

## 中文（给自己核对用）

- 应用类型：菜单栏应用，LSUIElement = YES，没有 Dock 图标，入口是屏幕右上角菜单栏里的图标。
- 如何找到并打开：启动后看菜单栏里的【图标描述】，点击打开菜单。
- 如何退出：点击菜单栏图标，选菜单底部的「退出」（菜单打开时可用 ⌘Q）。左键单击就能看到退出。
- 设置：点击菜单栏图标 →「设置…」（⌘,）。
- 图标看不到时：菜单栏空间不够或被刘海挡住时，从访达/应用程序再次打开本应用会显示设置窗口。【未实现就删掉】
- 登录时启动：默认关闭，只有用户主动打开「登录时启动」才注册。
- 权限：【逐项写用途；没有就写“不申请特殊权限”】
- 沙盒：已开启 App Sandbox，entitlements：【列出】
- 本版改动：【具体列出】
