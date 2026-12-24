public var localizedString: (String, [CVarArg]) -> String = { key, _ in key }

public struct LocalizedPluralHashes {
    public init(zeroHolder: UInt64, zero: UInt64, one: UInt64, two: UInt64, few: UInt64, many: UInt64, other: UInt64) {}
}

public func translate(key: String, hash: UInt64, _ values: [CVarArg] = []) -> String { localizedString(key, values) }

public func translate(key: String, pluralHashes: LocalizedPluralHashes, _ values: [CVarArg]) -> String { localizedString(key, values) }
