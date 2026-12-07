// Faces on stills, free on a Mac (Apple Vision): one line per face, "path x y w h" in top-left pixels.
// With --lips, also the inner and outer lip opening as a fraction of the face's height: the way to see
// whether a speaker has really finished (mouth closed and staying closed) or is about to go on.
//
//   swift $CORE/scripts/faces.swift frames/*.jpg > faces.txt
//   swift $CORE/scripts/faces.swift --lips frames/*.jpg > lips.txt      ("path x y w h inner outer")
//
// For speed on long runs compile it once: swiftc -O faces.swift -o faces, then ./faces ...
// An inner opening under about 0.01 is a closed mouth; while talking it runs about 0.03 to 0.12.
// Needs macOS 12+ and the Xcode command line tools.
import AppKit
import Foundation
import Vision

var paths = Array(CommandLine.arguments.dropFirst())
let lips = paths.first == "--lips"
if lips { paths.removeFirst() }
if paths.isEmpty || paths.first == "--help" {
  print("usage: swift faces.swift [--lips] image ...")
  exit(paths.isEmpty ? 1 : 0)
}
for p in paths {
  guard let img = NSImage(contentsOfFile: p),
        let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { continue }
  let W = Double(cg.width), H = Double(cg.height)
  let req: VNImageBasedRequest = lips ? VNDetectFaceLandmarksRequest() : VNDetectFaceRectanglesRequest()
  try? VNImageRequestHandler(cgImage: cg).perform([req])
  for case let r as VNFaceObservation in req.results ?? [] {
    let b = r.boundingBox
    var line = "\(p) \(Int(b.minX * W)) \(Int((1 - b.maxY) * H)) \(Int(b.width * W)) \(Int(b.height * H))"
    if lips {
      var inner = -1.0, outer = -1.0
      if let lm = r.landmarks {
        if let il = lm.innerLips?.normalizedPoints, !il.isEmpty {
          let ys = il.map { Double($0.y) }; inner = ys.max()! - ys.min()!
        }
        if let ol = lm.outerLips?.normalizedPoints, !ol.isEmpty {
          let ys = ol.map { Double($0.y) }; outer = ys.max()! - ys.min()!
        }
      }
      line += String(format: " %.4f %.4f", inner, outer)
    }
    print(line)
  }
}
