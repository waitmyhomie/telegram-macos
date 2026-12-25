#if !os(macOS)
import Foundation
import LoomCore
import LoomNavigation

final class HostEvent: LoomInputEvent {
    let eventKind: LoomEventKind
    let eventWindow: LoomHostWindow?
    let locationInWindow: CGPoint
    let keyCode: UInt16
    let eventModifiers: LoomModifierFlags
    let characters: String?
    let eventPhase: LoomEventPhase = [], eventMomentum: LoomEventPhase = []
    let rawScrollDelta = (x: 0.0, y: 0.0, count: 0)
    let timestamp: TimeInterval = 0
    let eventNumber = 0, clickCount = 1
    let deltaX: CGFloat = 0, deltaY: CGFloat = 0, scrollingDeltaX: CGFloat = 0, scrollingDeltaY: CGFloat = -10, magnification: CGFloat = 0
    let hasPreciseScrollingDeltas = true, isDirectionInvertedFromDevice = false, isARepeat = false
    let rotation: Float = 0
    var charactersIgnoringModifiers: String? { characters }

    init(_ kind: LoomEventKind, key: UInt16 = 0, characters: String? = nil, modifiers: LoomModifierFlags = [], at point: CGPoint = CGPoint(x: 50, y: 50), in window: LoomViewWindow) {
        (eventKind, eventWindow, locationInWindow, keyCode) = (kind, window, point, key)
        (self.characters, eventModifiers) = (characters, modifiers)
    }
}
#endif
