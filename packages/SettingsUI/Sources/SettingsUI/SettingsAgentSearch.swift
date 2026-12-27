import Foundation
import TelegramCore
import LoomCore
import SwiftSignalKit
import TelegramContext
import InputDataUI
import LoomUI; import TelegramTheme

public struct SettingsAgentItem: Equatable {
    public let id: Int64
    public let title: String
    public let path: [String]
}

public enum SettingsAgentSearch {
    public static func search<Context: AccountContextProtocol>(context: Context, query: String, limit: Int = 15) -> Signal<[SettingsAgentItem], NoError> {
        return settingsSearchableItems(context: context)
            |> take(1)
            |> map { items in
                let found = Array(searchSettingsItems(items: items, query: query).filter { opensScreen($0.id) }.prefix(limit))
                return zip(found, settingsSearchDisplayTexts(found)).map { SettingsAgentItem(id: $0.id.index, title: $1.title, path: $1.breadcrumbs) }
            }
    }

    static func opensScreen(_ id: SettingsSearchableItemId) -> Bool {
        switch id {
        case .profile(4), .profile(5):
            return false
        case let .language(index):
            return index == 0
        default:
            return true
        }
    }

    public static func open<Context: AccountContextProtocol>(context: Context, id: Int64) -> Signal<Bool, NoError> {
        return settingsSearchableItems(context: context)
            |> take(1)
            |> deliverOnMainQueue
            |> map { items in
                guard let item = items.first(where: { $0.id.index == id }), opensScreen(item.id) else {
                    return false
                }
                item.open(context, context.bindings.rootNavigation()) { presentSettingsSearchController($0, context: context) }
                return true
            }
    }
}

func presentSettingsSearchController(_ controller: LoomScreenHost, context: any AccountContextProtocol) {
    _ = LoomScreens.present(controller, presentation: .automatic, push: { context.bindings.rootNavigation().push($0) }, show: { LoomScreens.present($0, for: context.window) })
}
