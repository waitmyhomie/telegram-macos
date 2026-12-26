import XCTest
import LoomCore
import LoomTelegram

final class BrowserToolbarTests: XCTestCase {
    func testToolbarDrawsThemeImagesWithoutHostedMedia() throws {
        let libraries = LoomTelegramLibraries.registry()
        let file = featureLoomFile("WebAppUI/Sources/WebAppUI/Loom/webapp.browser.loom")
        let document = try compileFeatureLoom(file, libraries: libraries)
        let runtime = LoomRuntime(document: document, libraries: libraries, trust: .app)
        for fullscreen in [false, true] {
            for back in [false, true] {
                let tab: Value = ["id": "site", "selected": true, "isBackButton": .bool(back), "origin": ["kind": "site"]]
                runtime.set("data", ["fullscreen": .bool(fullscreen), "tabs": .list([tab])])
                _ = runtime.flush()
                let tint = fullscreen ? "white" : "text"
                var images: [String] = []
                runtime.root.forEachDescendant { if $0.kind == .image { images.append($0.style.image) } }
                XCTAssertTrue(images.contains("theme:Icon_\(back ? "ChatNavigationBack" : "Pip_Close"):\(tint)"))
                XCTAssertTrue(images.contains("theme:Icon_ChatActions:\(tint)"))
            }
        }
    }
}
