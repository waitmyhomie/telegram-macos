import Foundation
import LoomCore
import PlatformServices
import XCTest
#if os(macOS)
import Cocoa
@testable import LoomAppKit

typealias WebTestWindow = Window

final class FrontTestWindow: Window {
    private var isKey = false, isMain = false
    override var isVisible: Bool { true }
    override var isKeyWindow: Bool { isKey }
    override var isMainWindow: Bool { isMain }
    func stand(isKey: Bool, isMain: Bool) { (self.isKey, self.isMain) = (isKey, isMain) }
}

extension Window {
    convenience init(testSize size: CGSize) {
        _ = NSApplication.shared
        self.init(contentRect: CGRect(origin: .zero, size: size), styleMask: [.titled], backing: .buffered, defer: true)
        isReleasedWhenClosed = false
    }

    func escape() throws -> KeyHandlerResult {
        let key = try XCTUnwrap(NSEvent.keyEvent(with: .keyDown, location: .zero, modifierFlags: [], timestamp: 0, windowNumber: 0, context: nil, characters: "\u{1b}", charactersIgnoringModifiers: "\u{1b}", isARepeat: false, keyCode: KeyboardKey.Escape.rawValue))
        return routeKeyDown(key, isKeyWindow: { true })
    }

    func press(at point: CGPoint) throws {
        sendEvent(try XCTUnwrap(NSEvent.mouseEvent(with: .leftMouseDown, location: point, modifierFlags: [], timestamp: ProcessInfo.processInfo.systemUptime, windowNumber: windowNumber, context: nil, eventNumber: 0, clickCount: 1, pressure: 1)))
    }
}
#else
import LoomNavigation
import LoomSignalBridge
import LoomUI

typealias WebTestWindow = PortableWindow

final class FrontTestWindow: PortableWindow {
    func stand(isKey: Bool, isMain: Bool) { isKeyWindow = isKey || isMain }
}

private final class WebTestEvent: LoomInputEvent {
    let eventKind: LoomEventKind
    let eventWindow: LoomHostWindow?
    let locationInWindow: CGPoint
    let keyCode: UInt16
    let characters: String?
    let eventPhase: LoomEventPhase = [], eventMomentum: LoomEventPhase = [], eventModifiers: LoomModifierFlags = []
    let rawScrollDelta: (x: Double, y: Double, count: Int) = (0, 0, 0)
    let timestamp = ProcessInfo.processInfo.systemUptime
    let eventNumber = 0, clickCount = 1
    let deltaX: CGFloat = 0, deltaY: CGFloat = 0, scrollingDeltaX: CGFloat = 0, scrollingDeltaY: CGFloat = 0
    let hasPreciseScrollingDeltas = false, isDirectionInvertedFromDevice = false, isARepeat = false
    let magnification: CGFloat = 0, rotation: Float = 0
    var charactersIgnoringModifiers: String? { characters }

    init(_ kind: LoomEventKind, in window: PortableWindow, at point: CGPoint = .zero, key: UInt16 = 0, characters: String? = nil) {
        (eventKind, eventWindow, locationInWindow, keyCode, self.characters) = (kind, window, point, key, characters)
    }
}

extension PortableWindow {
    convenience init(testSize size: CGSize) { self.init(size: size) }

    func escape() throws -> KeyHandlerResult {
        router.key(WebTestEvent(.keyDown, in: self, key: KeyboardKey.Escape.rawValue, characters: "\u{1b}"), isKeyWindow: { true }) ?? .invokeNext
    }

    func press(at point: CGPoint) throws { deliver(WebTestEvent(.primaryDown, in: self, at: point)) }
}
#endif

#if !canImport(ObjectiveC)
func autoreleasepool<Result>(invoking body: () throws -> Result) rethrows -> Result { try body() }
#endif
