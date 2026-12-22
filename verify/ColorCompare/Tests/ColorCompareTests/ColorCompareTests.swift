import AppKit
import LoomCore
import LoomTelegram
import LoomUI
import OldColors
import XCTest

extension LoomColorComponents {
    init(_ color: NSColor) {
        let rgb = color.usingColorSpace(.sRGB) ?? color
        self.init(red: Double(rgb.redComponent), green: Double(rgb.greenComponent), blue: Double(rgb.blueComponent), alpha: Double(rgb.alphaComponent))
    }
}


enum Edge {
    static func material(_ value: Value?) -> NSColor? {
        func color(_ components: LoomColorComponents) -> NSColor {
            NSColor(srgbRed: CGFloat(components.red), green: CGFloat(components.green), blue: CGFloat(components.blue), alpha: CGFloat(components.alpha))
        }
        switch LoomMaterialColor(value) {
        case nil: return nil
        case let .solid(components)?: return color(components)
        case let .blend(from, to, fraction)?:
            let base = color(from)
            return base.blended(withFraction: CGFloat(fraction), of: color(to)) ?? base
        }
    }

    static func components(_ color: CGColor) -> Value {
        (NSColor(cgColor: color).map { LoomColorComponents($0) } ?? LoomColorComponents(red: 0, green: 0, blue: 0, alpha: 0)).rgbaRecord
    }

}

final class ColorCompareTests: XCTestCase {
    private var colors: [(String, NSColor)] {
        var out: [(String, NSColor)] = [("clear", .clear), ("black", .black), ("white", .white), ("red", .systemRed), ("text", .labelColor), ("accent", .selectedControlColor),
            ("gray", NSColor(white: 0.37, alpha: 0.6)), ("genericGray", NSColor(genericGamma22White: 0.42, alpha: 1)), ("cmyk", NSColor(deviceCyan: 0.2, magenta: 0.5, yellow: 0.1, black: 0.1, alpha: 0.9))]
        for i in 0..<40 {
            let r = CGFloat(i * 37 % 256) / 255, g = CGFloat(i * 91 % 256) / 255, b = CGFloat(i * 151 % 256) / 255, a = i % 3 == 0 ? 1 : CGFloat(i * 53 % 256) / 255
            out.append(("srgb\(i)", NSColor(srgbRed: r, green: g, blue: b, alpha: a)))
            out.append(("device\(i)", NSColor(deviceRed: r, green: g, blue: b, alpha: a)))
            out.append(("calibrated\(i)", NSColor(calibratedRed: r, green: g, blue: b, alpha: a)))
            out.append(("p3\(i)", NSColor(displayP3Red: r, green: g, blue: b, alpha: a)))
        }
        return out
    }

    func testHex() {
        for (name, c) in colors {
            XCTAssertEqual(c.loomSRGBHex(uppercase: false), OldHex.clampedSRGB(c), name)
            XCTAssertEqual(LoomColorHex.omittingOpaqueAlpha(c.loomSRGBHex(uppercase: false)), OldHex.clampedSRGB(c, omittingOpaqueAlpha: true), name)
        }
    }

    func testHexThroughCGColor() {
        for (name, c) in colors {
            XCTAssertEqual(NSColor(cgColor: c.cgColor)?.loomHex(in: .sRGB, uppercase: false), OldHex.clampedSRGB(c.cgColor), "cg " + name)
            XCTAssertEqual(c.loomHex(in: .sRGB, uppercase: false), OldHex.clampedSRGB(c.cgColor), "band " + name)
        }
    }

    func testComponents() {
        for (name, c) in colors {
            let s = c.usingColorSpace(.sRGB) ?? c
            XCTAssertEqual(LoomColorComponents(c).rgbaList, OldComponents.rgbaList(s), name)
            XCTAssertEqual(LoomColorComponents(s).rgbRecord, OldComponents.rgbRecord(s), name)
            XCTAssertEqual(Edge.components(c.cgColor), OldComponents.srgbaRecord(c.cgColor), name)
            XCTAssertEqual(LoomColorComponents(c).rgbaRecord, OldComponents.srgbaRecord(c.cgColor), "direct " + name)
        }
    }

    func testMaterial() {
        let lists = colors.map { LoomColorComponents($0.1).rgbaList }
        for (i, from) in lists.enumerated() {
            XCTAssertEqual(Edge.material(from), OldComponents.materialColor(from))
            for f in [0, 0.3, 0.5, 1, 1.4, .nan] {
                let value: Value = .record(["from": from, "to": lists[(i * 7 + 3) % lists.count], "fraction": .double(f)])
                XCTAssertEqual(Edge.material(value), OldComponents.materialColor(value))
            }
        }
        for value in [nil, .null, .list([.int(1)])] as [Value?] { XCTAssertEqual(Edge.material(value), OldComponents.materialColor(value)) }
    }

    func testThemeKeys() {
        let base = Dictionary(uniqueKeysWithValues: Set(OldKeys.derived.values).sorted().enumerated().map { ($1, LoomTheme.rgb(UInt32($0 * 0x0A0B0C), 0.7)) })
        for dark in [false, true] {
            var old = base, new = base
            OldKeys.complete(&old, dark: dark)
            LoomSkinThemeKeys.complete(&new, dark: dark, srgb: { LoomTheme.rgb($0) }, faded: { $0.copy(alpha: $0.alpha * CGFloat($1)) ?? $0 })
            XCTAssertEqual(new, old)
        }
    }
}
