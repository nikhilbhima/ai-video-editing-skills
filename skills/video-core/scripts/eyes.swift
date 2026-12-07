// eyes.swift: every face with how open each eye is (eye contour height / width), to catch closed eyes.
//   swift eyes.swift a.jpg b.jpg ...   ->  "path x y w h left right" (top-left pixels; openness ~0.3+ open, <0.15 closed)
import Foundation
import Vision
import AppKit
func openness(_ r: VNFaceLandmarkRegion2D?) -> Double {
    guard let r = r, r.pointCount > 2 else { return -1 }
    let p = r.normalizedPoints
    let xs = p.map { Double($0.x) }, ys = p.map { Double($0.y) }
    let w = (xs.max()! - xs.min()!), h = (ys.max()! - ys.min()!)
    return w > 0 ? h / w : -1
}
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
    let W = Double(cg.width), H = Double(cg.height)
    let req = VNDetectFaceLandmarksRequest()
    try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([req])
    for f in req.results ?? [] {
        let b = f.boundingBox
        let x = b.minX * W, y = (1 - b.maxY) * H, w = b.width * W, h = b.height * H
        let l = openness(f.landmarks?.leftEye), r = openness(f.landmarks?.rightEye)
        print(String(format: "%@ %.0f %.0f %.0f %.0f %.3f %.3f", (path as NSString).lastPathComponent, x, y, w, h, l, r))
    }
}
