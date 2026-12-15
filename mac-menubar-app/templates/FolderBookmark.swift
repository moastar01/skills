//
//  FolderBookmark.swift — 在沙盒中记住用户选过的文件夹（security-scoped bookmark）
//  需要 entitlements：com.apple.security.files.user-selected.read-write（或 read-only）
//                  + com.apple.security.files.bookmarks.app-scope
//
import Foundation

enum FolderBookmark {
    private static let key = "savedFolderBookmark"

    /// 在用户通过 NSOpenPanel / fileImporter 选中 url 之后调用
    static func save(_ url: URL) throws {
        let data = try url.bookmarkData(options: [.withSecurityScope],
                                        includingResourceValuesForKeys: nil,
                                        relativeTo: nil)
        UserDefaults.standard.set(data, forKey: key)
    }

    /// 取出保存的文件夹并开始访问。返回的 URL 用完后必须调用 endAccess(_:)
    static func resolveAndStartAccess() throws -> URL? {
        guard let data = UserDefaults.standard.data(forKey: key) else { return nil }
        var isStale = false
        let url = try URL(resolvingBookmarkData: data,
                          options: [.withSecurityScope],
                          relativeTo: nil,
                          bookmarkDataIsStale: &isStale)
        guard url.startAccessingSecurityScopedResource() else { return nil }
        if isStale {
            // 文件被移动或系统升级后 bookmark 可能过期：趁现在有权限，重新生成
            try? save(url)
        }
        return url
    }

    static func endAccess(_ url: URL) {
        url.stopAccessingSecurityScopedResource()
    }

    static func clear() {
        UserDefaults.standard.removeObject(forKey: key)
    }
}

// 用法示例：
// if let folder = try FolderBookmark.resolveAndStartAccess() {
//     defer { FolderBookmark.endAccess(folder) }
//     let files = try FileManager.default.contentsOfDirectory(at: folder, includingPropertiesForKeys: nil)
// }
