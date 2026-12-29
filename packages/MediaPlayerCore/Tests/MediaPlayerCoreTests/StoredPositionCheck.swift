import Foundation
import MediaPlayerCore
import TelegramCore
import XCTest

final class StoredPositionCheck: XCTestCase {
    private final class Old: Codable {
        let timestamp: Double
        init(_ timestamp: Double) { self.timestamp = timestamp }
        init(from decoder: Decoder) throws { timestamp = try decoder.container(keyedBy: StringCodingKey.self).decode(Double.self, forKey: "timestamp") }
        func encode(to encoder: Encoder) throws { var c = encoder.container(keyedBy: StringCodingKey.self); try c.encode(timestamp, forKey: "timestamp") }
    }
    func testOldAndNewReadEachOther() throws {
        XCTAssertEqual(EngineCodableEntry(Old(12.5))?.get(MediaPlaybackStoredState.self)?.timestamp, 12.5)
        XCTAssertEqual(EngineCodableEntry(MediaPlaybackStoredState(timestamp: 7.25))?.get(Old.self)?.timestamp, 7.25)
        XCTAssertEqual(EngineCodableEntry(Old(12.5)), EngineCodableEntry(MediaPlaybackStoredState(timestamp: 12.5)))
    }
}
