import FeatureNavigation
import Foundation
import FoundationUtils
import InputDataUI
import LoomCore
import LoomTelegramAPI
import LoomUI
import SwiftSignalKit
import TelegramContext
import TelegramCore
import TelegramTheme
import TelegramUtils
import ThemeSettings

final class NightPage: LoomAppDataHost, LoomBoundLibrary {
    private let context: any AccountContextProtocol
    private let lookup = MetaDisposable()
    private lazy var thumbnails = LoomThemeThumbnails(context: context, presentation: theme, fallback: (context as? LoomUIContextProviding)?.loomImages)

    init(_ context: any AccountContextProtocol) { self.context = context }

    convenience init?(_ arguments: LoomScreenArguments) {
        guard let context = arguments.context else { return nil }
        self.init(context)
    }

    func bind(_ screen: inout LoomScreenConfiguration) { screen.images = thumbnails }
    func attach(_ screen: LoomScreenController) { _ = screen.hostObject("night") { self } }

    func observe(_ request: LoomReadRequest, call _: LoomCall, update: @escaping (Value) -> Void) -> () -> Void {
        let manager = context.sharedContext.accountManager, settings = autoNightSettings(accountManager: manager)
        let values = request.operation == .nightThemes ? thumbnails.catalog(combineLatest(settings, context.engine.themes.themes(accountManager: manager))) : settings |> map { Self.record($0) }
        return (values |> deliverOnMainQueue).start(next: update).dispose
    }

    func perform(_ request: LoomActionRequest, call _: LoomCall) {
        switch request.fields {
        case let .setNightTheme(id):
            guard let theme = thumbnails.preferredTheme(id) else { return }
            save { AutoNightThemePreferences(schedule: $0.schedule, theme: theme, systemBased: $0.systemBased) }
        case let .setNightMode(mode):
            lookup.set(nil)
            schedule { current in
                if mode == "sunrise" { return (.sunrise(latitude: 0, longitude: 0, localizedGeo: nil), current.systemBased) }
                let system = mode == "system"
                if current.systemBased != system { nightModeChanged(system) }
                return (nil, system)
            }
        case let .setNightHours(start, end):
            lookup.set(nil)
            schedule { current in
                if let start, let end { return (.timeSensitive(from: Int32(start), to: Int32(end)), false) }
                guard case let .timeSensitive(from, to) = current.schedule else { return (current.schedule, current.systemBased) }
                return (.timeSensitive(from: start.map(Int32.init) ?? from, to: end.map(Int32.init) ?? to), current.systemBased)
            }
        default: break
        }
    }

    func write(_ request: LoomWriteRequest, call: LoomCall) {
        guard request.operation == .locateNight else { return call.fail("unsupported") }
        call.waiveTimeout()
        let search = (Self.place() |> deliverOnMainQueue).startStandalone(next: { place in
            guard let place else { return call.fail("failed") }
            self.schedule {
                guard case .sunrise = $0.schedule else { return ($0.schedule, $0.systemBased) }
                return (place, $0.systemBased)
            }
            call.reply()
        })
        lookup.set(ActionDisposable {
            search.dispose()
            call.fail("cancelled")
        })
    }

    static func record(_ settings: AutoNightThemePreferences, at time: Date = Date(), timeZone: TimeZone = .current) -> Value {
        var schedule: Value = .null, sun: Value = .null
        switch settings.schedule {
        case let .sunrise(latitude, longitude, geo):
            schedule = ["kind": "sunrise", "latitude": .double(latitude), "longitude": .double(longitude), "geo": .optionalString(geo)]
            if let times = SunTimes(date: time, timeZone: timeZone, latitude: latitude, longitude: longitude) {
                sun = ["sunset": .int(Int(times.sunset.timeIntervalSince1970)), "sunrise": .int(Int(times.sunrise.timeIntervalSince1970))]
            }
        case let .timeSensitive(from, to): schedule = ["kind": "hours", "from": .int(Int(from)), "to": .int(Int(to))]
        case nil: break
        }
        return ["ready": true, "schedule": schedule, "system": .bool(settings.systemBased), "sun": sun]
    }

    private func schedule(_ choose: @escaping (AutoNightThemePreferences) -> (AutoNightSchedule?, Bool)) {
        save {
            let (schedule, system) = choose($0)
            return AutoNightThemePreferences(schedule: schedule, theme: $0.theme, systemBased: system)
        }
    }

    private func save(_ change: @escaping (AutoNightThemePreferences) -> AutoNightThemePreferences) {
        _ = updateAutoNightSettingsInteractively(accountManager: context.sharedContext.accountManager, change).startStandalone()
    }

    private static func place() -> Signal<AutoNightSchedule?, NoError> {
        requestUserLocation() |> mapToSignal { result -> Signal<AutoNightSchedule?, NoError> in
            guard case let .success(fix) = result else { return .single(nil) }
            return reverseGeocodeLocation(latitude: fix.latitude, longitude: fix.longitude) |> map { .sunrise(latitude: fix.latitude, longitude: fix.longitude, localizedGeo: $0?.city) }
        }
    }
}
