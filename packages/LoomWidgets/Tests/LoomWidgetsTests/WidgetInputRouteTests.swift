#if !os(macOS)
import Foundation
import LoomCompiler
import LoomCore
import LoomNavigation
import LoomSignalBridge
import LoomUI
import PlatformServices
import XCTest
@testable import LoomWidgets

final class WidgetInputRouteTests: XCTestCase {
    private final class Measurer: TextMeasurer {
        func measureText(_ element: Element, maxWidth: CGFloat) -> CGSize { .zero }
        func imageSize(_ element: Element) -> CGSize { .zero }
    }

    private final class Surface: LoomViewSurface {
        let session: LoomLayoutSession
        var inputCaptureHint: String?
        var holdsPointer = false, showsInputCaptureHint = false
        var gestures: [LoomEventKind] = []

        init(_ request: LoomViewSurfaceRequest) {
            session = LoomLayoutSession(document: request.document, state: request.state, measurer: Measurer(), environment: request.environment,
                                        libraries: request.context.libraries, trust: request.trust)
        }

        func wear(_ theme: LoomTheme) {}
        func showInputCaptureHint() { showsInputCaptureHint = inputCaptureHint != nil }
        func hideInputCaptureHint() { showsInputCaptureHint = false }
        func releasePointerLock() { holdsPointer = false }
        func capturesGesture(_ kind: LoomEventKind, at point: CGPoint) -> Bool { [.scroll, .magnify].contains(kind) && point.y < 80 }
        func deliverGesture(_ event: LoomInputEvent, at point: CGPoint) { gestures.append(event.eventKind) }
    }

    private final class Input: LoomInputEvent {
        let eventKind: LoomEventKind
        let eventWindow: LoomHostWindow?
        var locationInWindow = CGPoint(x: 180, y: 84)
        var eventPhase: LoomEventPhase = [], eventMomentum: LoomEventPhase = []
        var eventModifiers: LoomModifierFlags = []
        var keyCode: UInt16 = 0
        var charactersIgnoringModifiers: String?
        let rawScrollDelta: (x: Double, y: Double, count: Int) = (0, 0, 0)
        let timestamp: TimeInterval = 0, eventNumber = 0, clickCount = 0, rotation: Float = 0, isARepeat = false
        let deltaX: CGFloat = 0, deltaY: CGFloat = 0, scrollingDeltaX: CGFloat = 0, scrollingDeltaY: CGFloat = -2, magnification: CGFloat = 0.1
        let hasPreciseScrollingDeltas = true, isDirectionInvertedFromDevice = false
        var characters: String? { charactersIgnoringModifiers }

        init(_ kind: LoomEventKind, in window: LoomViewWindow) { (eventKind, eventWindow) = (kind, window) }
    }

    private let window = PortableWindow(size: CGSize(width: 360, height: 220))
    private let host = LoomWidgetHostView()
    private var draft: LoomView!
    private var view: LoomView!
    private var surface: Surface!

    override func setUpWithError() throws {
        try super.setUpWithError()
        LoomView.makeSurface = { [unowned self] in
            let made = Surface($0)
            surface = made
            return made
        }
        addTeardownBlock { LoomView.makeSurface = nil }
        Hosts.current.routeFocusedEvents { LoomWidgetHostView.router(for: $0)?.route ?? { _ in false } }
        draft = LoomView(document: try LoomCompiler.compile("Rect()"), context: LoomUIContext(theme: .light, localize: { $0 }), frame: CGRect(x: 0, y: 0, width: 360, height: 40), trust: .app)
        window.root.addSubview(draft)
        let document = try LoomCompiler.compile("""
        state keys = ""
        state held = 0
        on key(code) { keys = keys + code + ","; held += 1 }
        on keyUp(code) { held -= 1 }
        Rect().frame(width: 360, height: 160)
        """, trust: .untrusted)
        view = LoomWidgetSession(document: document, state: [:], theme: .light, locale: "en", canRequest: false, ask: { _ in }, request: { _, _ in }).makeView(width: 360)
        view.frame = CGRect(x: 0, y: 44, width: 360, height: 160)
        window.root.addSubview(view)
        host.captureHint = "Press Esc to exit"
        host.returnToInput = { [window, draft] in window.makeFirstResponder(draft) }
        host.display(view)
        host.setPlayable(true)
        view.updateNow()
        window.makeFirstResponder(view)
    }

    private func offer(_ kind: LoomEventKind, _ change: (Input) -> Void = { _ in }) -> Bool {
        let event = Input(kind, in: window)
        change(event)
        return LoomPortableInput.shared.offer(event)
    }

    private func key(_ code: UInt16, _ text: String, down: Bool = true, _ modifiers: LoomModifierFlags = []) -> Bool {
        offer(down ? .keyDown : .keyUp) { ($0.keyCode, $0.charactersIgnoringModifiers, $0.eventModifiers) = (code, text, modifiers) }
    }

    private func gesture(_ kind: LoomEventKind, _ y: CGFloat, _ phase: LoomEventPhase, momentum: LoomEventPhase = []) -> Bool {
        offer(kind) { ($0.locationInWindow, $0.eventPhase, $0.eventMomentum) = (CGPoint(x: 180, y: 44 + y), phase, momentum) }
    }

    func testOneEscapeLetsGoOfTheKeysAndTheMouseAndReturnsToTheDraft() {
        surface.holdsPointer = true
        XCTAssertTrue(surface.showsInputCaptureHint)
        XCTAssertTrue(key(0, "a"))
        XCTAssertTrue(key(1, "s"))
        XCTAssertTrue(key(1, "s", down: false))
        XCTAssertEqual(view.runtime.value(of: "held"), .int(1))
        XCTAssertFalse(key(0, "a", .command))

        XCTAssertTrue(key(53, "\u{1b}"))
        XCTAssertEqual(view.runtime.value(of: "keys"), .string("a,s,escape,"))
        XCTAssertEqual(view.runtime.value(of: "held"), .int(0))
        XCTAssertFalse(surface.holdsPointer)
        XCTAssertFalse(surface.showsInputCaptureHint)
        XCTAssertTrue(window.firstResponder === draft)
        XCTAssertFalse(key(0, "a"))
        XCTAssertEqual(view.runtime.value(of: "keys"), .string("a,s,escape,"))
    }

    func testAWidgetThatLeavesTheViewportLetsGoOfItsKeys() {
        XCTAssertTrue(view.playbackActive)
        XCTAssertTrue(key(0, "a"))
        host.setInViewport(false)
        XCTAssertEqual(view.runtime.value(of: "held"), .int(0))
        XCTAssertFalse(view.playbackActive)
        XCTAssertFalse(window.firstResponder === view)
        XCTAssertFalse(key(0, "a"))
        host.setInViewport(true)
        XCTAssertTrue(view.playbackActive)
    }

    func testARightClickFreesTheMouseAndAClickElsewhereEndsTheGame() {
        surface.holdsPointer = true
        XCTAssertFalse(offer(.secondaryDown))
        XCTAssertFalse(surface.holdsPointer)
        XCTAssertTrue(window.firstResponder === view)
        XCTAssertFalse(offer(.primaryDown) { $0.locationInWindow = CGPoint(x: 180, y: 20) })
        XCTAssertFalse(window.firstResponder === view)
    }

    func testAGestureStaysWhereItBegan() {
        for kind in [LoomEventKind.scroll, .magnify] {
            surface.gestures = []
            XCTAssertTrue(gesture(kind, 40, .began))
            XCTAssertTrue(gesture(kind, 120, .changed))
            XCTAssertTrue(gesture(kind, 120, .ended))
            XCTAssertEqual(surface.gestures, [kind, kind, kind])
            XCTAssertFalse(gesture(kind, 120, .began))
            XCTAssertFalse(gesture(kind, 40, .changed))
            XCTAssertEqual(surface.gestures.count, 3)
        }
        XCTAssertTrue(gesture(.scroll, 40, .began))
        XCTAssertTrue(gesture(.scroll, 120, [], momentum: .changed))
        XCTAssertTrue(gesture(.scroll, 40, []))
        XCTAssertFalse(gesture(.scroll, 120, []))
    }

    func testAnUnfocusedWidgetTakesNothing() {
        window.makeFirstResponder(draft)
        XCTAssertFalse(key(0, "a"))
        XCTAssertFalse(gesture(.scroll, 40, []))
        XCTAssertFalse(gesture(.magnify, 40, .began))
        XCTAssertEqual(view.runtime.value(of: "keys"), .string(""))
        XCTAssertEqual(surface.gestures, [])
    }
}
#endif
