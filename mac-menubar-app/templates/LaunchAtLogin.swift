//
//  LaunchAtLogin.swift — 用 SMAppService 注册“登录时启动”（macOS 13+）
//
import Foundation
import ServiceManagement

enum LaunchAtLogin {
    /// 只有状态为 enabled 才算真正开启；requiresApproval 表示已注册，但还需要用户在系统设置里允许
    static var isEnabled: Bool {
        SMAppService.mainApp.status == .enabled
    }

    static var needsApproval: Bool {
        SMAppService.mainApp.status == .requiresApproval
    }

    /// 由用户主动打开开关时调用，不要在首次启动时自动调用（审核指南 2.4.5(iii) 要求经用户同意）
    static func set(_ enabled: Bool) {
        do {
            if enabled {
                if SMAppService.mainApp.status != .enabled {
                    try SMAppService.mainApp.register()
                }
            } else {
                if SMAppService.mainApp.status != .notRegistered {
                    try SMAppService.mainApp.unregister()
                }
            }
        } catch {
            NSLog("LaunchAtLogin error: \(error.localizedDescription)")
        }
        // 只有用户想开启、但系统要求先批准时，才打开登录项设置
        if enabled && needsApproval {
            // 引导用户到 系统设置 › 通用 › 登录项
            SMAppService.openSystemSettingsLoginItems()
        }
    }
}
