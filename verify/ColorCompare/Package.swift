// swift-tools-version:5.9
import PackageDescription
let package = Package(name: "ColorCompare", platforms: [.macOS(.v10_13)], dependencies: [.package(name: "Loom", path: "../../packages/Loom"), .package(name: "LoomTelegram", path: "../../packages/LoomTelegram")], targets: [
    .target(name: "OldColors", dependencies: [.product(name: "LoomCore", package: "Loom")]),
    .testTarget(name: "ColorCompareTests", dependencies: ["OldColors", .product(name: "LoomTelegram", package: "LoomTelegram"), .product(name: "LoomCore", package: "Loom"), .product(name: "LoomUI", package: "Loom")]),
])
