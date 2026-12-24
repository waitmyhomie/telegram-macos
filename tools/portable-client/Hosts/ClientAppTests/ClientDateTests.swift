import ChatModeTypes
@testable import ClientApp
import Foundation
import LocalizedDateFormatting
import LoomCore
import Postbox
import SwiftSignalKit
import TelegramCore
import XCTest

final class ClientDateTests: XCTestCase {
    private typealias Format = MessageTextEntityType.DateTimeFormat

    private static let noon: Int32 = 1_798_459_200
    private let group = PeerId(namespace: Namespaces.Peer.CloudGroup, id: PeerId.Id._internalFromInt64Value(7))

    private func open() throws -> SampleApp {
        let sample = try SampleApp(self, opensSettings: false)
        try sample.settle("chats") { sample.chats.contains(self.group) }
        sample.app.main?.open(PeerAndThreadId(peerId: group, threadId: nil))
        try sample.settle("the chat") { sample.history?.peerId == self.group && sample.shows("draft") }
        return sample
    }

    private func read(_ text: String, _ part: String, _ format: Format?, _ date: Int32, _ others: [MessageTextEntity] = [], side: String = "incoming") -> [ClientRun] {
        let range = (text as NSString).range(of: part)
        return ClientParagraph.read(text, others + [MessageTextEntity(range: range.location ..< NSMaxRange(range), type: .FormattedDate(format: format, date: date))], side: side).flatMap(\.runs)
    }

    private func sampleDate(_ sample: SampleApp) throws -> (message: Message, date: Int32, text: String) {
        let id = MessageId(peerId: group, namespace: Namespaces.Message.Cloud, id: 208)
        let message = try XCTUnwrap(first(sample.account.postbox.transaction { $0.getMessage(id) }) ?? nil)
        for entity in message.textEntitiesAttribute?.entities ?? [] {
            if case let .FormattedDate(format?, date) = entity.type, format != .relative { return (message, date, formatDateTimeEntity(format: format, date: date)) }
        }
        throw CocoaError(.featureUnsupported)
    }

    private func reminders(_ sample: SampleApp) -> [Message] {
        first(sample.account.postbox.transaction { transaction in
            var found: [Message] = []
            for space in [Namespaces.Message.ScheduledCloud, Namespaces.Message.ScheduledLocal] {
                transaction.withAllMessages(peerId: sample.account.peerId, namespace: space) { found.append($0); return true }
            }
            return found
        }) ?? []
    }

    func testADateHasTheWordsOfTheApp() throws {
        _ = try SampleApp(self, opensSettings: false)
        let now = Int32(Date().timeIntervalSince1970)
        XCTAssertEqual(formatDateTimeEntity(format: .full(timeFormat: nil, dateFormat: .long, dayOfWeek: true), date: Self.noon), "Monday December 28, 2026")
        XCTAssertEqual(formatDateTimeEntity(format: .relative, date: now - 180), "3 minutes ago")
        XCTAssertEqual(formatDateTimeEntity(format: .relative, date: now + 259_200), "in 3 days")
        let times: [Format.TimeFormat?] = [nil, .short, .long], dates: [Format.DateFormat?] = [nil, .short, .long]
        for time in times {
            for date in dates {
                for day in [false, true] {
                    let format = Format.full(timeFormat: time, dateFormat: date, dayOfWeek: day), text = formatDateTimeEntity(format: format, date: Self.noon)
                    XCTAssertFalse(text.contains("%") || text.contains("FormattedDate") || text.contains("Weekday."), text)
                    XCTAssertEqual(text.isEmpty, time == nil && date == nil && !day)
                    XCTAssertEqual(read("on Monday!", "Monday", format, Self.noon).map(\.text).joined(), "on \(text)!")
                }
            }
        }
    }

    func testADateIsALinkOnBothSides() {
        for side in ["incoming", "outgoing"] {
            let runs = read("See you on Monday, at the bridge", "Monday", nil, Self.noon, side: side)
            XCTAssertEqual(runs.map(\.text), ["See you on ", "Monday", ", at the bridge"])
            XCTAssertEqual(runs.map(\.link), ["", ClientLink.date + String(Self.noon), ""])
            XCTAssertEqual(runs[1].color, "palette.linkBubble_" + side)
        }
    }

    func testAReplacedDateMovesTheFormattingAroundIt() throws {
        _ = try SampleApp(self, opensSettings: false)
        let format = Format.full(timeFormat: nil, dateFormat: .long, dayOfWeek: false)
        let runs = read("a bold day, then code", "day", format, Self.noon, [MessageTextEntity(range: 2 ..< 10, type: .Bold), MessageTextEntity(range: 17 ..< 21, type: .Code)])
        XCTAssertEqual(runs.map(\.text), ["a ", "bold ", "December 28, 2026", ", then ", "code"])
        XCTAssertEqual(runs.map(\.weight), ["regular", "semibold", "semibold", "regular", "regular"])
        XCTAssertEqual(runs.map(\.mono), [false, false, false, false, true])
        XCTAssertEqual(runs.map { !$0.link.isEmpty }, [false, false, true, false, false])
    }

    func testOnlyDatesNameTheirMessage() {
        var paragraph = ClientParagraph(runs: [ClientRun(text: "Monday", link: ClientLink.date + "5", color: ""), ClientRun(text: "#one", link: ClientLink.search + "#one", color: "")])
        paragraph.nameDates(MessageId(peerId: group, namespace: 0, id: 208))
        XCTAssertEqual(paragraph.runs.map(\.link), ["date:5:0:208", "search:#one"])
    }

    func testAClickCopiesTheWholeDate() throws {
        let sample = try open(), found = try sampleDate(sample), full = LocalizedDateFormatting.stringForFullDate(timestamp: found.date), copy = Screen.copy
        var copied: [String] = []
        Screen.copy = { copied.append($0); return true }
        defer { Screen.copy = copy }
        try sample.follow(ClientLink.date, found.text)
        try sample.settle("the menu") { sample.app.window?.value("menu").asList?.isEmpty == false }
        let rows = sample.app.window?.value("menu").asList?.compactMap { $0.fields?["title"]?.asString }
        XCTAssertEqual(rows, [full, sample.app.strings.localized("Chat.Send.SetReminder")])
        try sample.pick(full)
        try sample.settle("the note") { sample.app.window?.value("toast").asString == sample.app.strings.localized("Share.Link.Copied") }
        XCTAssertEqual(copied, [full])
        XCTAssertTrue(sample.app.main?.labels.preview(found.message).contains(found.text) == true)
    }

    func testAReminderBringsTheMessageBackInSavedMessages() throws {
        let sample = try open(), found = try sampleDate(sample)
        try sample.follow(ClientLink.date, found.text)
        try sample.pick(sample.app.strings.localized("Chat.Send.SetReminder"))
        try sample.settle("the time") { sample.sheet == sample.app.strings.localized("ScheduleController.Title") && sample.app.screens["modal"]?.value("sendTitle").asString?.isEmpty == false }
        XCTAssertEqual(reminders(sample).count, 0)
        XCTAssertEqual(sample.app.screens["modal"]?.send("primary"), true)
        try sample.settle("the reminders") { sample.history?.isScheduled == true && sample.history?.peerId == sample.account.peerId && !self.reminders(sample).isEmpty }
        let made = try XCTUnwrap(reminders(sample).first)
        XCTAssertEqual(made.text, found.message.text)
        XCTAssertEqual(made.timestamp / 60, found.date / 60)
        XCTAssertEqual(made.forwardInfo?.author?.id, found.message.author?.id)
    }

    func testALinkWithoutAMessageDoesNothing() throws {
        let sample = try open()
        for link in ["date:", "date:5", "date:5:0", "date:5:0:9999", "date:x:0:208", "date:99999999999:0:208"] { sample.app.screens["history"]?.opened?(link) }
        sample.draw(3)
        XCTAssertEqual(sample.app.window?.value("menu"), .null)
        XCTAssertEqual(sample.dialog, "")
    }
}
