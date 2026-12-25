import AppWiring
import ChatHistoryModel
import ImageCanvasUI
import PreviewSenderUI
import XCTest

final class ImageEditorWiringTests: XCTestCase {
    func testTheStartConnectsTheEditorOfAPhoto() {
        let photo = URL(fileURLWithPath: "/photo.jpg"), edited = OpaqueEditedImageData(EditedImageData(originalUrl: photo))
        PreviewSenderImageEditorHooks.install(PreviewSenderImageEditorHooks())
        XCTAssertNil(PreviewSenderImageEditorHooks.shared.originalUrl(edited))
        AppHooks.install()
        XCTAssertEqual(PreviewSenderImageEditorHooks.shared.originalUrl(edited), photo)
    }
}
