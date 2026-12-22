import XCTest
import LoomTelegram

final class ColorHexTests: XCTestCase {
    func testOpaqueAlphaIsOmitted() {
        XCTAssertEqual(LoomColorHex.omittingOpaqueAlpha("#168acdff"), "#168acd")
        XCTAssertEqual(LoomColorHex.omittingOpaqueAlpha("#168ACDFF"), "#168ACD")
        XCTAssertEqual(LoomColorHex.omittingOpaqueAlpha("#ffffffff"), "#ffffff")
    }

    func testTranslucentAlphaIsKept() {
        for hex in ["#168acd80", "#168acdfe", "#ffffff00", "#00000000"] {
            XCTAssertEqual(LoomColorHex.omittingOpaqueAlpha(hex), hex)
        }
    }

    func testOtherStringsAreUnchanged() {
        for text in ["", "#", "#ffffff", "168acdff", "accentff!", "accentoff"] {
            XCTAssertEqual(LoomColorHex.omittingOpaqueAlpha(text), text)
        }
    }
}
