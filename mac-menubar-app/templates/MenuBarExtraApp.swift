//
//  MenuBarExtraApp.swift — SwiftUI 纯菜单栏应用骨架（macOS 14+，用到 openSettings 和双参数 onChange）
//  配套设置：Info.plist 加 LSUIElement = YES（见 Info-LSUIElement.plist）；
//  最低系统为 macOS 13 时不能用 openSettings（需要 14），可参考 StatusItemApp.swift 的做法，用 AppKit 自己管理设置窗口。
//  两个骨架二选一：本文件和 StatusItemApp.swift 都有 @main，不能放进同一个 target。
//
import SwiftUI
import AppKit
import ServiceManagement

@main
struct MenuBarApp: App {
    @NSApplicationDelegateAdaptor(ReopenDelegate.self) private var reopenDelegate

    // 用户可以在设置里隐藏菜单栏图标；隐藏后如果没有别的入口，纯菜单栏应用会被系统结束（见 SKILL.md）
    @AppStorage("showMenuBarIcon") private var showMenuBarIcon = true

    var body: some Scene {
        MenuBarExtra("AppName", systemImage: "tray.full", isInserted: $showMenuBarIcon) {
            MenuContent()
        }
        // .menu（默认）：下拉菜单；.window：弹出一个类似 popover 的窗口，可放开关、列表等控件
        .menuBarExtraStyle(.menu)

        Settings {
            SettingsView()
        }
    }
}

/// 图标被挤掉、被刘海挡住或被用户隐藏时的备用入口：应用已在运行时再次打开它（例如在访达里双击），
/// 就把设置窗口带到前面。
/// 注意：这里通过窗口标识符里是否含 "Settings" 来找 SwiftUI 的设置窗口，这一点没有在 macOS 上验证过。
/// 如果找不到，请在调试时打印 NSApp.windows 的 identifier 和 title，换成实际的判断条件；
/// 更稳妥的做法是像 StatusItemApp.swift 那样用自己创建的 NSWindow 作为设置窗口。
@MainActor
final class ReopenDelegate: NSObject, NSApplicationDelegate {
    func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool {
        sender.activate()
        if let settings = sender.windows.first(where: { $0.identifier?.rawValue.contains("Settings") == true }) {
            settings.makeKeyAndOrderFront(nil)
        }
        return false
    }
}

struct MenuContent: View {
    @Environment(\.openSettings) private var openSettings
    @State private var launchAtLogin = LaunchAtLogin.isEnabled

    var body: some View {
        Text("status.tooltip \(itemCount)")
        Divider()

        // 纯菜单栏应用没有 App 菜单，所以“设置…”要放进这个菜单
        Button("menu.settings") {
            // 先激活应用，否则设置窗口可能出现在其他应用后面
            NSApp.activate()
            openSettings()
        }
        .keyboardShortcut(",")

        Toggle("menu.launchAtLogin", isOn: $launchAtLogin)
            .onChange(of: launchAtLogin) { _, newValue in
                LaunchAtLogin.set(newValue)
                launchAtLogin = LaunchAtLogin.isEnabled
            }

        Divider()

        // 退出必须在左键菜单里直接可见，不要只放在右键或二级菜单里
        Button("menu.quit") {
            NSApp.terminate(nil)
        }
        .keyboardShortcut("q")
    }

    private var itemCount: Int { 12 }
}

struct SettingsView: View {
    @AppStorage("showMenuBarIcon") private var showMenuBarIcon = true
    @State private var folderName: String?

    var body: some View {
        Form {
            Toggle("menu.launchAtLogin", isOn: Binding(
                get: { LaunchAtLogin.isEnabled },
                set: { LaunchAtLogin.set($0) }
            ))
            Toggle("settings.showMenuBarIcon", isOn: $showMenuBarIcon)

            LabeledContent("settings.folder") {
                HStack {
                    Text(folderName ?? "—")
                    Button("settings.chooseFolder") { chooseFolder() }
                }
            }
        }
        .formStyle(.grouped)
        .frame(width: 420)
        .padding()
    }

    private func chooseFolder() {
        let panel = NSOpenPanel()
        panel.canChooseDirectories = true
        panel.canChooseFiles = false
        panel.allowsMultipleSelection = false
        guard panel.runModal() == .OK, let url = panel.url else { return }
        do {
            try FolderBookmark.save(url)
            folderName = url.lastPathComponent
        } catch {
            NSAlert(error: error).runModal()
        }
    }
}
