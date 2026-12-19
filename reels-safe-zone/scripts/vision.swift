// Prints one JSON object per image: text boxes and eye heights, as fractions of the frame, origin top-left.
import Foundation
import Vision

var out: [[String: Any]] = []
for path in CommandLine.arguments.dropFirst() {
    let text = VNRecognizeTextRequest()
    text.recognitionLevel = .accurate
    text.recognitionLanguages = ["ko-KR", "en-US"]
    text.usesLanguageCorrection = false
    let face = VNDetectFaceLandmarksRequest()
    do {
        try VNImageRequestHandler(url: URL(fileURLWithPath: path), options: [:]).perform([text, face])
    } catch {
        FileHandle.standardError.write("\(path): \(error)\n".data(using: .utf8)!)
        exit(1)
    }
    let texts: [[String: Any]] = (text.results ?? []).compactMap { o in
        guard let c = o.topCandidates(1).first else { return nil }
        let b = o.boundingBox
        return ["text": c.string, "conf": c.confidence,
                "box": [b.minX, 1 - b.maxY, b.maxX, 1 - b.minY]]
    }
    let faces: [[String: Any]] = (face.results ?? []).map { f in
        let b = f.boundingBox
        var d: [String: Any] = ["box": [b.minX, 1 - b.maxY, b.maxX, 1 - b.minY]]
        let pts = [f.landmarks?.leftEye, f.landmarks?.rightEye].compactMap { $0 }.flatMap { $0.normalizedPoints }
        if !pts.isEmpty {
            let y = pts.map { Double($0.y) }.reduce(0, +) / Double(pts.count)
            d["eye_y"] = 1 - (Double(b.minY) + y * Double(b.height))
        }
        return d
    }
    out.append(["file": path, "texts": texts, "faces": faces])
}
print(String(data: try! JSONSerialization.data(withJSONObject: out), encoding: .utf8)!)
