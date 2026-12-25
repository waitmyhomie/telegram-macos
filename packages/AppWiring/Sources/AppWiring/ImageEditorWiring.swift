import AppAnalytics
import ChatHistoryModel
import Foundation
import FoundationUtils
import ImageCanvasUI
import ImageDecodeXPC
import InputDataUI
import LoomCore
import LoomUI
import PreviewSenderUI
import SwiftSignalKit
import TelegramContext

func previewSenderEditorHooks() -> PreviewSenderImageEditorHooks {
    var hooks = PreviewSenderImageEditorHooks()
    hooks.originalUrl = { $0.unwrap(as: EditedImageData.self)?.originalUrl }
    hooks.paint = makePreviewPaintEditor
    hooks.editVideo = { context, url, edited, analytics, cancelled, completion in
        makeVideoEditor(context: context, url: url, edited: edited as? EditedVideoData, analytics: analytics, onCancelled: cancelled, completion: completion)
    }
    return hooks
}

private func makePreviewPaintEditor(_ request: PreviewSenderPaintRequest) -> LoomScreenModal? {
    let data = request.existingData?.unwrap(as: EditedImageData.self) ?? EditedImageData(originalUrl: request.url)
    let options = EditImageCanvasOptions(
        onCancelled: request.onCancelled,
        exportImage: { updatedPaintings, updatedEntities, isCurrent, completion in
            guard request.beginExport() else { completion(false); return EmptyDisposable }
            var editedData = data
            editedData.paintings = updatedPaintings
            editedData.entities = updatedEntities
            var applied = false, finished = false
            let new = EditedImageData.generateNewUrl(data: editedData, selectedRect: CGRect(origin: .zero, size: request.image.size), selectedImageSize: request.image.size, allowsAnimation: true) |> deliverOnMainQueue |> afterDisposed {
                Queue.mainQueue().justDispatch {
                    finished = true
                    request.updatePreview(nil)
                    request.finishRendering(applied)
                }
            }
            let subscription = DisposableSet()
            request.setDisposable(subscription)
            request.startRendering {
                if request.retryEditing() { completion(false) }
            }
            if editedData.hasAnimatedStickers {
                let preview = Signal<LoomPixelImage, NoError>.single(request.image) |> deliverOn(resourcesQueue) |> map { editedData.makeImage($0, interface: false) } |> deliverOnMainQueue
                subscription.add(preview.start(next: { if !finished { request.updatePreview($0) } }))
            }
            subscription.add(request.analyticsContext.preservingPresentation(new).start(next: { result in
                guard case let .success(new) = result, isCurrent() else {
                    if request.retryEditing() { completion(false) }
                    return
                }
                let wrapped = editedData.hasntData ? nil : OpaqueEditedImageData(editedData)
                guard request.applyResult(new, wrapped) else { return }
                applied = true
                completion(true)
            }))
            return subscription
        },
        alone: true,
        analyticsContext: request.analyticsContext
    )
    return makeImageCanvas(request.image, context: request.context, actions: data.paintings, entities: data.entities, options: options) { _, _ in } as? LoomScreenModal
}

public func editImageBeforeSending(
    context: any AccountContextProtocol,
    url: URL,
    defaultData: OpaqueEditedImageData?,
    analyticsContext: AnalyticsContext,
    cancelled: @escaping () -> Void,
    dismissed: @escaping () -> Void
) -> Signal<(URL, OpaqueEditedImageData?), NoError> {
    let decoded = Signal<ImageDecodeImage?, NoError> { subscriber in
        subscriber.putNext(isolatedCGImage(contentsOf: url))
        subscriber.putCompletion()
        return EmptyDisposable
    } |> runOn(Queue(queue: ImageDecodeClient.synchronousQueue)) |> deliverOnMainQueue
    return decoded |> mapToSignal { image -> Signal<(URL, OpaqueEditedImageData?), NoError> in
        guard let image else { dismissed(); return .complete() }
        return Signal { subscriber in
            let active = Atomic(value: true)
            let presentation = analyticsContext.beginPresentation()
            let edits = Atomic<(any Equatable)?>(value: nil)
            let opened = LoomScreens.open("avatar.editimage", context: context, native: ["url": url, "image": image,
                "data": defaultData?.unwrap(as: EditedImageData.self) as Any, "analyticsContext": analyticsContext, "edits": edits], style: .alert, onClose: {
                dismissed()
                if active.swap(false) { subscriber.putCompletion() }
            }) { result in
                if result == "cancelled" { cancelled() }
                guard let resultUrl = result.fileURL, active.swap(false) else { return }
                subscriber.putNext((resultUrl, edits.swap(nil).map { OpaqueEditedImageData($0) }))
                subscriber.putCompletion()
            }
            guard let controller = opened as? LoomScreenModal else {
                presentation.end()
                dismissed()
                subscriber.putCompletion()
                return EmptyDisposable
            }
            let onDeinit = controller.onDeinit
            controller.onDeinit = {
                onDeinit?()
                dismissed()
                presentation.end()
            }
            return ActionDisposable { _ = active.swap(false) }
        }
    }
}
