#if !os(macOS)
import Foundation
import LoomCore
import LoomNavigation
import LoomUI
import PlatformServices
@testable import LoomSignalBridge
import XCTest

final class PortableNoticeTests: XCTestCase {
    private let window = PortableWindow(size: CGSize(width: 400, height: 200))
    private static var time = 0.0
    private var gone = 0
    private var savedMotion = LoomModalView.reduceMotion

    override func setUp() {
        savedMotion = LoomModalView.reduceMotion
        LoomModalView.reduceMotion = { false }
        Self.time = max(Self.time, LoomHostClock.now + 100)
        LoomHostMotion.now = { Self.time }
    }

    override func tearDown() {
        LoomModalView.closeAll()
        pass(1)
        LoomModalView.reduceMotion = savedMotion
        LoomHostMotion.now = { LoomHostClock.now }
    }

    private func pass(_ seconds: Double) {
        Self.time += seconds
        LoomHostMotion.advance(to: Self.time)
    }

    private func show(_ content: LoomScreenHost, key: String? = nil, closable: Bool = true) -> (() -> Void)? {
        Hosts.current.notice(content, size: CGSize(width: 100, height: 40), key: key, closable: closable, fades: true, in: window) { [weak self] in self?.gone += 1 }
    }

    func testANoticeFadesInTheMiddleOfItsWindowAndOut() throws {
        let content = LoomScreenHost()
        content.view.autoresizingMask = []
        let close = try XCTUnwrap(show(content))
        XCTAssertEqual(content.view.convert(content.view.bounds, to: nil), CGRect(x: 150, y: 80, width: 100, height: 40))
        XCTAssertLessThan(content.view.shownOpacity, 0.2)
        pass(1)
        XCTAssertEqual(content.view.shownOpacity, 1)
        window.setFrame(CGRect(x: 0, y: 0, width: 600, height: 300), display: true)
        XCTAssertEqual(content.view.convert(content.view.bounds, to: nil), CGRect(x: 250, y: 130, width: 100, height: 40))
        close()
        XCTAssertNotNil(content.view.window)
        pass(1)
        XCTAssertNil(content.view.window)
        XCTAssertEqual(gone, 1)
        close()
        XCTAssertEqual(gone, 1)
    }

    func testANoticeLeavesTheWindowUsableAndGivesWayToTheNextOfItsKind() {
        let button = LoomHostView(frame: CGRect(x: 0, y: 0, width: 50, height: 50))
        window.root.addSubview(button)
        let first = LoomScreenHost(), second = LoomScreenHost()
        _ = show(first, key: "saved")
        XCTAssertTrue(window.root.hitTest(CGPoint(x: 10, y: 10)) === button)
        _ = show(second, key: "saved")
        pass(1)
        XCTAssertNil(first.view.window)
        XCTAssertNotNil(second.view.window)
        XCTAssertEqual(gone, 1)
    }

    func testANoticeGoesWithItsWindow() {
        let content = LoomScreenHost()
        _ = show(content)
        window.close()
        pass(1)
        XCTAssertNil(content.view.window)
        XCTAssertEqual(gone, 1)
    }
}
#endif
