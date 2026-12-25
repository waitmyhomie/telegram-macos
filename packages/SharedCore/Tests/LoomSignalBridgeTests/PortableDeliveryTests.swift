#if !os(macOS)
import Foundation
import LoomCompiler
import LoomCore
import LoomNavigation
import LoomUI
import PlatformServices
@testable import LoomSignalBridge
import XCTest

final class PortableDeliveryTests: XCTestCase {
    private let returnKey: UInt16 = 36, escapeKey: UInt16 = 53

    private final class TextInput: LoomDocumentTextInput {
        var keys: [UInt16] = [], commands: [String] = []
        var string = ""
        var accessibility: LoomEditorAccessibility { .init(label: nil, placeholder: nil, value: "", selection: selection, selectedText: "", lines: []) }
        var selection = NSRange(location: 0, length: 0)
        var markedRange = NSRange(location: NSNotFound, length: 0)
        func insert(_ text: String, replacing range: NSRange) {}
        func mark(_ text: String, selecting selection: NSRange, replacing range: NSRange) { (string, markedRange) = (text, NSRange(location: text.isEmpty ? NSNotFound : 0, length: text.utf16.count)) }
        func unmark() { markedRange = NSRange(location: NSNotFound, length: 0) }
        func paste(_ text: String) {}
        func select(_ range: NSRange) {}
        func rect(for proposedRange: NSRange) -> (rect: CGRect, range: NSRange)? { nil }
        func index(at point: CGPoint) -> Int { 0 }
        func handleKey(_ event: LoomInputEvent) -> Bool {
            guard event.eventModifiers.isEmpty else { return false }
            keys.append(event.keyCode)
            return true
        }
        func performCommand(_ name: String) -> Bool { commands.append(name); return true }
    }

    private func makeView(in parent: LoomHostView) throws -> LoomView {
        let view = LoomView(document: try LoomCompiler.compile("Rect().frame(width: 100, height: 100)"), frame: CGRect(x: 0, y: 0, width: 100, height: 100), trust: .app)
        parent.addSubview(view)
        return view
    }

    private func makeWindow() -> PortableWindow {
        let window = PortableWindow(size: CGSize(width: 100, height: 100))
        window.makeKeyAndOrderFront(nil)
        return window
    }

    func testAPressAViewHandsOnReachesItsParentOnce() throws {
        let window = makeWindow(), parent = try makeView(in: window.root), child = try makeView(in: parent)
        var offered = 0, received: [LoomEventKind] = []
        parent.onHostPrimaryPointer = { event, _ in received.append(event.eventKind); return true }
        child.onHostPrimaryPointer = { [weak child] event, _ in
            offered += 1
            event.platformEvent.map { child?.parentHost?.deliver($0) }
            return true
        }
        for kind in [LoomEventKind.primaryDown, .primaryDragged, .primaryUp] { _ = window.send(HostEvent(kind, in: window)) }
        XCTAssertEqual(offered, 3)
        XCTAssertEqual(received, [.primaryDown, .primaryDragged, .primaryUp])
    }

    func testAWheelTurnAViewHandsOnReachesItsParentOnce() throws {
        let window = makeWindow(), parent = try makeView(in: window.root), child = try makeView(in: parent)
        var offered = 0, received = 0
        parent.onHostScrollWheel = { _ in received += 1; return true }
        child.onHostScrollWheel = { [weak child] event in
            offered += 1
            event.platformEvent.map { child?.parentHost?.deliver($0) }
            return true
        }
        _ = window.send(HostEvent(.scroll, in: window))
        XCTAssertEqual([offered, received], [1, 1])
    }

    func testAWindowHandlerHandsAPressToAView() throws {
        let window = makeWindow(), view = try makeView(in: window.root)
        var handled = 0, received = 0
        view.onHostPrimaryPointer = { _, _ in received += 1; return true }
        window.set(.mouseDown, with: self, priority: .supreme) { event in
            handled += 1
            view.deliver(event)
            return .invoked
        }
        _ = window.send(HostEvent(.primaryDown, in: window))
        XCTAssertEqual([handled, received], [1, 1])
    }

    func testAKeyIsTypedInTheViewItIsDeliveredTo() throws {
        let window = makeWindow(), view = try makeView(in: window.root), input = TextInput()
        view.documentTextInput = input
        var handled = 0
        window.set(.Return, nil, with: self, priority: .modal) { event in
            handled += 1
            view.deliver(event)
            return .invoked
        }
        _ = window.send(HostEvent(.keyDown, key: returnKey, in: window))
        XCTAssertEqual(handled, 1)
        XCTAssertEqual(input.keys, [returnKey])

        input.mark("ni", selecting: input.selection, replacing: input.selection)
        view.deliver(try XCTUnwrap(HostEvent(.keyDown, key: returnKey, in: window).platformEvent))
        XCTAssertEqual([input.string, "\(input.markedRange.location)"], ["ni", "\(NSNotFound)"])
        input.mark("ni", selecting: input.selection, replacing: input.selection)
        view.deliver(try XCTUnwrap(HostEvent(.keyDown, key: escapeKey, in: window).platformEvent))
        XCTAssertEqual([input.string, "\(input.markedRange.location)"], ["", "\(NSNotFound)"])
        XCTAssertEqual(input.keys, [returnKey])
    }

    func testCopyTakesTheSelectionThatHasTheFocus() throws {
        let window = makeWindow(), view = try makeView(in: window.root), input = TextInput(), board = Platform.current.pasteboard
        view.documentTextInput = input
        var selected: String? = "from a message"
        let selection = Hosts.current.focusAnchor(copied: { selected.map { _ = board.copy($0) } }, resigned: { selected = nil })
        func copy() { _ = window.send(HostEvent(.keyDown, key: 8, characters: "c", modifiers: .command, in: window)) }
        board.copy("before")
        copy()
        XCTAssertEqual(board.string(forType: .string), "before")

        window.makeFirstResponder(selection)
        copy()
        XCTAssertEqual(board.string(forType: .string), "from a message")
        XCTAssertEqual(input.commands, [])

        board.copy("before")
        window.makeFirstResponder(view)
        XCTAssertNil(selected)
        copy()
        XCTAssertEqual(board.string(forType: .string), "before")
        XCTAssertEqual(input.commands, ["copy:"])

        selected = nil
        window.makeFirstResponder(selection)
        copy()
        XCTAssertEqual(board.string(forType: .string), "before")
    }
}
#endif
