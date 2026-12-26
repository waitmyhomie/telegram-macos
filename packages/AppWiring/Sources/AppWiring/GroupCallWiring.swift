import CallsUI
import ChatListUI
import GroupCallScreenUI
import InAppSettings
import InputTextView
import InputView
import TelegramCallsCore

extension LoomRichInputControl: @retroactive GroupCallRichInput {
    public func insertRichText(_ text: Updated_ChatTextInputState) { insert(text) }
}

extension DesktopCapturerWindow: @retroactive GroupCallDesktopCapturerPicker {
    public func orderFrontPicker() { orderFront(nil) }
    public func orderOutPicker() { orderOut(nil) }
}

public func groupCallHooks() -> GroupCallScreenUIHooks {
    var hooks = GroupCallScreenUIHooks()
    hooks.forceUpdateStatusBarIconByDockTile = forceUpdateStatusBarIconByDockTile
    hooks.getCrossAccountGroupCall = { ($0 as? AppShared)?.getCrossAccountGroupCall() }
    hooks.updateCurrentGroupCallValue = { ($0 as? AppShared)?.updateCurrentGroupCallValue($1) }
    hooks.showGroupCall = { ($0 as? AppShared)?.showGroupCall(with: $1) }
    hooks.groupCallContext = { ($0 as? AppShared)?.groupCallContext ?? .single(nil) }
    hooks.currentCall = { ($0 as? AppShared).flatMap { $0.getCrossAccountGroupCall()?.call.internalId ?? $0.getCrossAccountCallSession()?.internalId } }
    hooks.makeNewVoiceChatConfirmation = { context, newPeerId in
        makeNewCallConfirmation(accountContext: context, newPeerId: newPeerId, newCallType: .voiceChat)
    }
    hooks.selectGroupCallJoiner = { context, peerId, completion, canBeScheduled in
        selectGroupCallJoiner(context: context, peerId: peerId, completion: completion, canBeScheduled: canBeScheduled, waiting: ambientInlineWait(context.window, bound: true))
    }
    hooks.isCallActionBlockedByPasscodeLock = callActionBlockedByPasscodeLock
    hooks.presentDesktopCapturerWindow = presentDesktopCapturerWindow
    hooks.findRichInput = LoomRichInputControl.find
    return hooks
}
