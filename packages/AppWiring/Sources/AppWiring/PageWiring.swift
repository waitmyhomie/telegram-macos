import ChannelSettingsUI
import ChatHistoryModel
import ChatModeTypes
import ChatUI
import EntertainmentUI
import FeatureNavigation
import FeatureScreensUI
import Foundation
import GroupCallScreenUI
import InAppSettings
import InputDataUI
import InputView
import LoomUI
import PeerModerationUI
import PollResultsUI
import Postbox
import PremiumUI
import PreviewSenderUI
import QrStudioUI
import SwiftSignalKit
import TelegramCore
import TelegramMedia
import TelegramTheme
import TelegramUtils

public extension AppHooks {
    internal static func installPages() {
        FeatureNavigationHooks.install(featureNavigation)
        PollResultsHooks.install(pollResultsHooks())
        GroupCallScreenUIHooks.install(groupCallHooks())
        WallpaperHooks.install(WallpaperHooks(makeChatPreview: { context in
            let interaction = ChatInteraction(chatLocation: .peer(PeerId(0)), context: context, disableSelectAbility: true)
            return ChatLoomAppearancePreview(interaction: interaction, layout: .wallpaper)
        }, animatedEmojies: { context, emojis in
            return context.diceCache.animatedEmojies(for: emojis)
        }))
        PremiumAppActions.installLimit()
        DateSelectorAppActions.install()
        InactiveChannelsAppActions.install()
        ReportAppActions.install()
        BoostHooks.installFeatureInfoAction()
        register(.qrStudioMakeEmojiPicker, or: nil) { context, input in
            guard let picker = AppEmojiPicker(context, mode: .emoji, presentation: input.0, glass: true, staticEmojiFilter: input.1, sendEmoji: { emoji, _ in input.2(nil, emoji) }, sendAnimatedEmoji: { sticker, _, _, _, _ in input.2(sticker.file._parse(), nil) }) else {
                return nil
            }
            let chatInteraction = picker.chatInteraction
            return QrStudioEmojiPicker(controller: picker.controller, setSelected: { [weak panel = picker.panel] fileIds, unicode in
                _ = chatInteraction
                let custom = fileIds.sorted(by: { ($0.value, $0.key) < ($1.value, $1.key) }).map { EmojiesSectionRowItem.SelectedItem(source: .custom($0.key), type: .normal, index: $0.value) }
                let builtin = unicode.sorted(by: { ($0.value, $0.key) < ($1.value, $1.key) }).map { EmojiesSectionRowItem.SelectedItem(source: .builtin($0.key), type: .normal, index: $0.value) }
                panel?.setSelectedItems(custom + builtin)
            })
        }
    }

    static var featureNavigation: FeatureNavigationHooks {
        var hooks = FeatureNavigationHooks()
        hooks.hasFeatureModal = { kind, modal in
            switch kind {
            case .premiumBoarding:
                return findPremiumBoarding(in: modal?.window, isAboveTo: modal) != nil
            case .previewSender:
                return AttachmentComposer.hasPreviewSenderModal(above: modal)
            }
        }
        hooks.requestUserLocation = LocationNavigation.requestLocation
        return hooks
    }
}

extension ChatLoomAppearancePreview: @retroactive WallpaperChatPreview {
    public func update(messages: [Message], presentation: TelegramPresentationTheme) {
        let entries: [ChatHistoryEntry] = messages.map { message in
            .MessageEntry(message, MessageIndex(message), true, .bubble, .Full(rank: nil, rankType: .none, header: .normal), nil, ChatHistoryEntryData(nil, MessageEntryAdditionalData(), AutoplayMediaPreferences.defaultSettings))
        }
        self.update(entries: entries, presentation: presentation)
    }
}
