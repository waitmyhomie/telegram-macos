import LoomCore
import LoomTelegram
import XCTest

final class ColorComponentsTests: XCTestCase {
    private let from = LoomColorComponents(red: 0.1, green: 0.2, blue: 0.3, alpha: 0.4)
    private let to = LoomColorComponents(red: 0.5, green: 0.6, blue: 0.7, alpha: 0.8)

    private func blend(_ fraction: Value?) -> Value {
        var fields: LoomRecord = ["from": from.rgbaList, "to": to.rgbaList]
        if let fraction { fields["fraction"] = fraction }
        return .record(fields)
    }

    func testValuesKeepEveryChannelInPlace() {
        XCTAssertEqual(from.rgbaList, .list([.double(0.1), .double(0.2), .double(0.3), .double(0.4)]))
        XCTAssertEqual(from.rgbRecord, .record(["red": .double(0.1), "green": .double(0.2), "blue": .double(0.3)]))
        XCTAssertEqual(from.rgbaRecord, .record(["red": .double(0.1), "green": .double(0.2), "blue": .double(0.3), "alpha": .double(0.4)]))
    }

    func testListsRoundTrip() {
        XCTAssertEqual(LoomColorComponents(from.rgbaList), from)
        XCTAssertEqual(LoomColorComponents(.list([.int(1), .int(0), .string("x"), .int(1)])), LoomColorComponents(red: 1, green: 0, blue: 0, alpha: 1))
    }

    func testMalformedColorsAreRejected() {
        for value in [nil, .null, .string("#ffffff"), .list([]), .list([.int(1), .int(1), .int(1)]), .record([:])] as [Value?] {
            XCTAssertNil(LoomColorComponents(value))
            XCTAssertNil(LoomMaterialColor(value))
        }
    }

    func testMaterialIsSolidOrBlended() {
        XCTAssertEqual(LoomMaterialColor(from.rgbaList), .solid(from))
        XCTAssertEqual(LoomMaterialColor(blend(.double(0.25))), .blend(from: from, to: to, fraction: 0.25))
    }

    func testBlendNeedsBothColorsAndAFiniteFraction() {
        XCTAssertNil(LoomMaterialColor(blend(nil)))
        XCTAssertNil(LoomMaterialColor(blend(.double(.nan))))
        XCTAssertNil(LoomMaterialColor(blend(.double(.infinity))))
        XCTAssertNil(LoomMaterialColor(.record(["from": from.rgbaList, "fraction": .double(0.5)])))
        XCTAssertNil(LoomMaterialColor(.record(["to": to.rgbaList, "fraction": .double(0.5)])))
    }
}
