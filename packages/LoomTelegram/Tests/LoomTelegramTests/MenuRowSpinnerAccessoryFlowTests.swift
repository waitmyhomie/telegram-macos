import XCTest
import LoomCore
import LoomCompiler
import LoomTelegram

final class MenuRowSpinnerAccessoryFlowTests: XCTestCase {
    private func descendants(_ items: [Value], prelude: String = LoomPrelude.telegram) throws -> [Element] {
        let libraries = LoomTelegramLibraries.registry()
        let document = try Document(data: LoomCompiler.compile("state items = []\nMenu(items: items)", prelude: prelude, libraries: libraries, trust: .app).encoded())
        let runtime = LoomRuntime(document: document, environment: DefaultEnvironment(strings: [:]), initialState: ["items": .list(items)], libraries: libraries, trust: .app)
        runtime.activateSources()
        _ = runtime.flush()
        var result: [Element] = []
        runtime.root.forEachDescendant { result.append($0) }
        return result
    }

    func testSpinnerAccessoryDrawsASpinnerOfTheRequestedSize() throws {
        let spinner: Value = .record(["spinner": .bool(true), "color": .string("#808080ff"), "width": .int(14), "height": .int(14), "gap": .int(0)])
        let spinners = try descendants([.record(["title": .string("Chat"), "full": .bool(true), "accessory": spinner, "extra": .int(9)])]).filter { $0.kind == .spinner }
        XCTAssertEqual(spinners.map { [$0.style.width, $0.style.height] }, [[14, 14]])
    }

    func testOtherAccessoriesAndPlainRowsDrawNoSpinner() throws {
        let nodes = try descendants([.record(["title": .string("Chat"), "full": .bool(true), "accessory": .record(["text": .string("3"), "color": .string("#ffffffff"), "gap": .int(0)]), "extra": .int(9)]),
            .record(["title": .string("Copy"), "full": .bool(true)])])
        XCTAssertEqual(nodes.filter { $0.kind == .spinner }.count, 0)
        XCTAssertTrue(nodes.contains { $0.kind == .text && $0.style.text == "3" })
    }

    func testAPhoneRowKeepsNoPlaceForAnyShortcut() throws {
        let phone = LoomPrelude.telegram.replacingOccurrences(of: "keyLabel(", with: "phoneLabel(") + "\nfunc phoneLabel(text) = contains(text, \"(\") ? \"\" : text\n"
        func drawn(_ key: String, _ prelude: String = LoomPrelude.telegram) throws -> [Element] { try descendants([.record(["title": .string("Copy"), "key": .string(key), "full": .bool(true)])], prelude: prelude) }
        func places(_ row: [Element]) -> [String] { row.map { "\($0.kind) \($0.style.text ?? "") \($0.style.minWidth ?? 0)" } }
        for key in ["⌘C", "⇧⌘↩", "⌃⌥⌫", "⌦", "↩", "→", "F5", "R", "Space"] {
            XCTAssertEqual(places(try drawn(key, phone)), places(try drawn("", phone)), key)
            let row = try drawn(key)
            XCTAssertTrue(row.contains { $0.style.text == LoomKeyNames.label(key) } && row.contains { $0.style.minWidth == 20 }, key)
        }
    }
}
