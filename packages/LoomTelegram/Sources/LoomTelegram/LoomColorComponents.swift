import LoomCore

public struct LoomColorComponents: Equatable {
    private static let rgbShape = LoomShape.builder(["blue", "green", "red"])
    private static let rgbaShape = LoomShape.builder(["alpha", "blue", "green", "red"])

    public let red: Double
    public let green: Double
    public let blue: Double
    public let alpha: Double

    public init(red: Double, green: Double, blue: Double, alpha: Double) {
        (self.red, self.green, self.blue, self.alpha) = (red, green, blue, alpha)
    }

    public init?(_ value: Value?) {
        guard let list = value?.asList, list.count == 4 else { return nil }
        let channels = list.map { $0.asDouble ?? 0 }
        self.init(red: channels[0], green: channels[1], blue: channels[2], alpha: channels[3])
    }

    public var rgbRecord: Value { Self.rgbShape.make(.double(blue), .double(green), .double(red)) }
    public var rgbaRecord: Value { Self.rgbaShape.make(.double(alpha), .double(blue), .double(green), .double(red)) }
    public var rgbaList: Value { .list([.double(red), .double(green), .double(blue), .double(alpha)]) }
}

public enum LoomMaterialColor: Equatable {
    case solid(LoomColorComponents)
    case blend(from: LoomColorComponents, to: LoomColorComponents, fraction: Double)

    public init?(_ value: Value?) {
        guard case let .record(blend)? = value else {
            guard let color = LoomColorComponents(value) else { return nil }
            self = .solid(color)
            return
        }
        guard let from = LoomColorComponents(blend["from"]), let to = LoomColorComponents(blend["to"]),
              let fraction = blend["fraction"]?.asDouble, fraction.isFinite else { return nil }
        self = .blend(from: from, to: to, fraction: fraction)
    }
}
