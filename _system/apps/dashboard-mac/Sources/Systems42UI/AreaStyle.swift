import AppKit
import SwiftUI
import Systems42Kit

/// How an area looks in the sidebar. The area names are the only fixed names (CON-006).
extension Area {
    var label: String {
        switch self {
        case .requirements: "Requirements"
        case .architecture: "Architecture"
        case .commons: "Commons"
        }
    }

    /// The systems42.org palette, as in the web dashboard's style sheet (#232): req green, arc blue,
    /// fuse teal for commons. Each colour has a light and a dark value and follows the appearance.
    var color: Color {
        switch self {
        case .requirements: Self.dynamic(light: 0x0F7F66, dark: 0x92E7CC)
        case .architecture: Self.dynamic(light: 0x1667C4, dark: 0x97C4FF)
        case .commons: Self.dynamic(light: 0x007B8F, dark: 0x7ED6EA)
        }
    }

    private static func dynamic(light: UInt32, dark: UInt32) -> Color {
        Color(nsColor: NSColor(name: nil) { appearance in
            let value = appearance.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua ? dark : light
            return NSColor(srgbRed: CGFloat((value >> 16) & 0xFF) / 255, green: CGFloat((value >> 8) & 0xFF) / 255,
                           blue: CGFloat(value & 0xFF) / 255, alpha: 1)
        })
    }
}
