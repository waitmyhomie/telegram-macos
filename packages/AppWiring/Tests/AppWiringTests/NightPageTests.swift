import AccountTestSupport
import FoundationUtils
import InputDataUI
import LoomCore
import LoomTelegramAPI
import PlatformServices
import Postbox
import SwiftSignalKit
import TelegramCore
import ThemeSettings
import XCTest
@testable import SettingsUI

final class NightPageTests: WiringTestCase {
    private final class Location: PlatformLocation {
        var answers: [(Result<PlatformLocationFix, PlatformLocationError>) -> Void] = [], cancelled = 0
        func requestFix(accuracy: PlatformLocationAccuracy, completion: @escaping (Result<PlatformLocationFix, PlatformLocationError>) -> Void) -> PlatformObservation {
            answers.append(completion)
            return PlatformBlockObservation { self.cancelled += 1 }
        }
    }

    private final class Names: PlatformGeocoder {
        func place(at coordinate: PlatformCoordinate, completion: @escaping (PlatformPlace?) -> Void) -> PlatformObservation {
            completion(coordinate.latitude > 60 ? nil : PlatformPlace(street: nil, city: "Lisbon", country: nil, countryCode: nil, state: nil))
            return PlatformBlockObservation {}
        }
        func coordinate(of address: String, completion: @escaping (PlatformCoordinate?) -> Void) -> PlatformObservation { PlatformBlockObservation {} }
    }

    private let location = Location()
    private let lisbon = PlatformLocationFix(latitude: 38.72, longitude: -9.14, accuracy: 100, date: Date())!
    private let north = PlatformLocationFix(latitude: 69.65, longitude: 18.96, accuracy: 100, date: Date())!
    private var answers: [String] = []
    private var page: NightPage!
    private var manager: AccountManager<TelegramAccountManagerTypes> { get throws { try account().sharedContext.accountManager } }

    override func setUp() {
        super.setUp()
        Platform.install(Platform.headless(location: location, geocoder: Names()))
        page = (try? account()).map { NightPage($0) }
    }

    private func setMode(_ mode: String) { LoomActionRequest(.setNightMode, [.string(mode)]).map { page.perform($0, call: LoomCall { _, _ in }) } }
    private func setHours(_ from: Int, _ to: Int) { LoomActionRequest(.setNightHours, [.int(from), .int(to)]).map { page.perform($0, call: LoomCall { _, _ in }) } }

    private func locate(_ name: String) -> LoomCallToken {
        let token = LoomCallToken { [unowned self] result in
            switch result {
            case .success: answers.append(name + " done")
            case let .failure(error): answers.append(name + " " + (error.value.asString ?? ""))
            }
        }
        LoomWriteRequest(.locateNight, []).map { page.write($0, call: LoomCall(token: token) { _, _ in }) }
        return token
    }

    private func settings() throws -> AutoNightThemePreferences {
        let read = expectation(description: "The settings")
        var settings = AutoNightThemePreferences.defaultSettings
        let request = (autoNightSettings(accountManager: try manager) |> take(1) |> deliverOnMainQueue).start(next: { settings = $0 }, completed: { read.fulfill() })
        wait(for: [read], timeout: 10)
        request.dispose()
        return settings
    }

    func testTheSunIsFollowedAtThePlaceOfTheComputer() throws {
        setMode("sunrise")
        XCTAssertEqual(try settings().schedule, .sunrise(latitude: 0, longitude: 0, localizedGeo: nil))
        _ = locate("page")
        location.answers[0](.success(lisbon))
        settle()
        XCTAssertEqual(answers, ["page done"])
        XCTAssertEqual(try settings().schedule, .sunrise(latitude: 38.72, longitude: -9.14, localizedGeo: "Lisbon"))
        _ = locate("again")
        location.answers[1](.success(north))
        settle()
        XCTAssertEqual(try settings().schedule, .sunrise(latitude: 69.65, longitude: 18.96, localizedGeo: nil))
    }

    func testThePageGetsTheTimesOfTheSun() throws {
        let zone = try XCTUnwrap(TimeZone(identifier: "Europe/Lisbon")), noon = Date(timeIntervalSince1970: 1_798_200_000)
        let theme = AutoNightThemePreferences.defaultSettings.theme
        let schedule = AutoNightSchedule.sunrise(latitude: 38.72, longitude: -9.14, localizedGeo: "Lisbon")
        let sun = try XCTUnwrap(SunTimes(date: noon, timeZone: zone, latitude: 38.72, longitude: -9.14))
        XCTAssertEqual(NightPage.record(AutoNightThemePreferences(schedule: schedule, theme: theme, systemBased: false), at: noon, timeZone: zone), [
            "ready": true, "system": false, "schedule": ["kind": "sunrise", "latitude": .double(38.72), "longitude": .double(-9.14), "geo": "Lisbon"],
            "sun": ["sunset": .int(Int(sun.sunset.timeIntervalSince1970)), "sunrise": .int(Int(sun.sunrise.timeIntervalSince1970))],
        ])
        XCTAssertEqual(NightPage.record(AutoNightThemePreferences(schedule: .timeSensitive(from: 22, to: 9), theme: theme, systemBased: false)),
                       ["ready": true, "system": false, "schedule": ["kind": "hours", "from": 22, "to": 9], "sun": .null])
        XCTAssertEqual(NightPage.record(AutoNightThemePreferences(schedule: nil, theme: theme, systemBased: true)), ["ready": true, "system": true, "schedule": .null, "sun": .null])
    }

    func testAnotherChoiceEndsTheSearchForThePlace() throws {
        let choices: [() -> Void] = [{ self.setHours(22, 9) }, { self.setMode("disabled") }, { self.setMode("system") }]
        for (index, choose) in choices.enumerated() {
            setMode("sunrise")
            _ = locate("search \(index)")
            choose()
            XCTAssertEqual(location.cancelled, index + 1)
            XCTAssertEqual(answers.last, "search \(index) cancelled")
            let chosen = try settings()
            location.answers[index](.success(lisbon))
            settle()
            XCTAssertEqual(try settings(), chosen)
        }
        XCTAssertNil(try settings().schedule)
        XCTAssertEqual(answers.count, 3)
    }

    func testALateAnswerLeavesAModeThatWasChosenElsewhere() throws {
        setMode("sunrise")
        _ = locate("page")
        _ = updateAutoNightSettingsInteractively(accountManager: try manager) { AutoNightThemePreferences(schedule: .timeSensitive(from: 21, to: 7), theme: $0.theme, systemBased: $0.systemBased) }.start()
        location.answers[0](.success(lisbon))
        settle()
        XCTAssertEqual(try settings().schedule, .timeSensitive(from: 21, to: 7))
    }

    func testTheSearchGoesOnWithoutThePage() throws {
        setMode("sunrise")
        locate("page").cancel()
        page = nil
        XCTAssertEqual(location.cancelled, 0)
        location.answers[0](.success(lisbon))
        settle()
        XCTAssertEqual(try settings().schedule, .sunrise(latitude: 38.72, longitude: -9.14, localizedGeo: "Lisbon"))
        XCTAssertEqual(answers, [])
    }

    func testWithoutAPlaceThePageSaysSoAndKeepsTheLastOne() throws {
        setMode("sunrise")
        _ = locate("first")
        location.answers[0](.success(lisbon))
        settle()
        _ = locate("second")
        _ = locate("third")
        location.answers[2](.failure(.denied))
        settle()
        XCTAssertEqual(answers, ["first done", "second cancelled", "third failed"])
        XCTAssertEqual(try settings().schedule, .sunrise(latitude: 38.72, longitude: -9.14, localizedGeo: "Lisbon"))
    }

    func testThePageFollowsTheSettingsAndListsTheThemes() throws {
        var night: Value?, themes: LoomRecord = [:]
        let call = LoomCall { _, _ in }
        let stops = [page.observe(try XCTUnwrap(LoomReadRequest(.nightSchedule, [])), call: call) { night = $0 },
                     page.observe(try XCTUnwrap(LoomReadRequest(.nightThemes, [])), call: call) { if case let .record(fields) = $0 { themes = fields } }]
        defer { stops.forEach { $0() } }
        setHours(22, 9)
        waitUntil("The hours are shown") { night == ["ready": true, "system": false, "schedule": ["kind": "hours", "from": 22, "to": 9], "sun": .null] }
        waitUntil("The themes are listed") { themes["local"]?.asList?.count == 7 && themes["localParent"] == "nightAccent" }
        setMode("sunrise")
        func sun() -> LoomRecord? { if case let .record(fields)? = night, case let .record(sun)? = fields["sun"] { sun } else { nil } }
        waitUntil("The sun is shown") { sun() != nil }
        let day = try XCTUnwrap(sun()?["sunset"]?.asInt) - XCTUnwrap(sun()?["sunrise"]?.asInt)
        XCTAssertTrue((43_200 ... 44_100).contains(day), "\(day)")
    }
}
