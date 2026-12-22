public enum LoomColorHex {
    public static func omittingOpaqueAlpha(_ hex: String) -> String {
        hex.utf8.count == 9 && hex.utf8.first == UInt8(ascii: "#") && hex.lowercased().hasSuffix("ff") ? String(hex.dropLast(2)) : hex
    }
}
