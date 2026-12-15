//
//  StatusItemApp.swift — AppKit NSStatusItem 菜单栏应用骨架（AppKit 生命周期写法）
//  工程设置：删掉 Main storyboard / SwiftUI App 入口；Info.plist 设 LSUIElement = YES；
//  把本文件和 LaunchAtLogin.swift、FolderBookmark.swift 加入 target。
//  最低系统：本文件本身可用于 macOS 11+（激活窗口处已做版本判断）；LaunchAtLogin.swift 用到 SMAppService，需要 macOS 13+。
//  要支持 12 及更早系统，就去掉登录项那一项，或改用旧的登录项方案。
//
import AppKit
import ServiceManagement

@main
@MainActor   // AppDelegate 是 @MainActor，入口也放在主线程隔离里，Swift 6 严格并发下才能编译
enum Main {
    static func main() {
        let app = NSApplication.shared
        let delegate = AppDelegate()
        app.delegate = delegate
        // LSUIElement 已经让应用成为 accessory；这里再设一次，保证运行时行为一致
        app.setActivationPolicy(.accessory)
        app.run()
    }
}

@MainActor
final class AppDelegate: NSObject, NSApplicationDelegate, NSMenuDelegate {
    // 必须持有 statusItem，否则它会被释放并从菜单栏消失
    private var statusItem: NSStatusItem!
    private var settingsWindow: NSWindow?
    private let menu = NSMenu()

    func applicationDidFinishLaunching(_ notification: Notification) {
        statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.variableLength)
        // 固定的自动保存名：系统据此记住用户是否移除过这个图标
        statusItem.autosaveName = "MainStatusItem"

        if let button = statusItem.button {
            let image = NSImage(systemSymbolName: "tray.full", accessibilityDescription: appDisplayName)
            image?.isTemplate = true          // 模板图：自动适配浅色/深色菜单栏和选中状态
            button.image = image
            button.imagePosition = .imageLeading
            button.toolTip = appDisplayName
        }
        // 直接挂菜单：左键点击就弹出菜单，退出项始终可见
        menu.delegate = self
        statusItem.menu = menu
    }

    // 用户在应用已运行时再次打开它（例如在 Finder 里双击），显示设置窗口，作为菜单栏图标之外的入口
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        showSettings()
        return false
    }

    // 每次打开菜单前重建，保证文字跟随当前状态和语言
    func menuNeedsUpdate(_ menu: NSMenu) {
        menu.removeAllItems()

        let settings = NSMenuItem(title: String(localized: "menu.settings", defaultValue: "Settings…"),
                                  action: #selector(showSettings), keyEquivalent: ",")
        settings.target = self
        menu.addItem(settings)

        let login = NSMenuItem(title: String(localized: "menu.launchAtLogin", defaultValue: "Launch at Login"),
                               action: #selector(toggleLaunchAtLogin), keyEquivalent: "")
        login.target = self
        login.state = LaunchAtLogin.isEnabled ? .on : .off
        menu.addItem(login)

        menu.addItem(.separator())

        // 局部变量和 action 方法用不同的名字，读代码时不会把 #selector 指向的对象看错
        let quitItem = NSMenuItem(title: String(localized: "menu.quit", defaultValue: "Quit"),
                                  action: #selector(quitApp), keyEquivalent: "q")
        quitItem.target = self
        menu.addItem(quitItem)
    }

    @objc func showSettings() {
        if settingsWindow == nil {
            let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 420, height: 260),
                                  styleMask: [.titled, .closable, .miniaturizable],
                                  backing: .buffered, defer: false)
            window.title = String(localized: "menu.settings", defaultValue: "Settings…")
            window.isReleasedWhenClosed = false
            window.center()
            settingsWindow = window
        }
        if #available(macOS 14, *) {
            NSApp.activate()
        } else {
            NSApp.activate(ignoringOtherApps: true)
        }
        settingsWindow?.makeKeyAndOrderFront(nil)
    }

    @objc func toggleLaunchAtLogin() {
        LaunchAtLogin.set(!LaunchAtLogin.isEnabled)
    }

    @objc func quitApp() {
        NSApp.terminate(nil)
    }

    private var appDisplayName: String {
        Bundle.main.object(forInfoDictionaryKey: "CFBundleDisplayName") as? String
            ?? Bundle.main.object(forInfoDictionaryKey: "CFBundleName") as? String
            ?? ProcessInfo.processInfo.processName
    }
}
