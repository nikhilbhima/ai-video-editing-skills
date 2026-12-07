// Cut a person out of footage for free, on a Mac (Apple Vision person segmentation, accurate).
//
//   ffmpeg -ss 155.4 -t 12 -i talk.mp4 -vf "crop=608:1080:656:0" -q:v 2 seg/f/%05d.jpg
//   swift $CORE/scripts/cutout.swift seg/f seg/m      (about 0.2 s a frame on an M1)
//   zsh $CORE/scripts/cutout.sh seg person.mov 24000/1001
//
// Writes one 8-bit grayscale mask PNG per frame, at the frame's size, with the same name.
// Re-running skips masks that already exist, so it can be stopped and resumed.
// Needs macOS 12+ and the Xcode command line tools (`xcode-select --install`).
import CoreImage
import Foundation
import Vision

let args = CommandLine.arguments
if args.count < 3 || args[1] == "--help" {
  print("usage: swift cutout.swift <dir of .jpg/.png frames> <mask out dir>")
  exit(args.count < 3 ? 1 : 0)
}
let inDir = args[1], outDir = args[2]
let fm = FileManager.default
try? fm.createDirectory(atPath: outDir, withIntermediateDirectories: true)
let files = try! fm.contentsOfDirectory(atPath: inDir).filter { $0.hasSuffix(".jpg") || $0.hasSuffix(".png") }.sorted()
let ctx = CIContext(options: [.workingColorSpace: NSNull()])
let gray = CGColorSpace(name: CGColorSpace.linearGray)!
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let t0 = Date()
for (n, f) in files.enumerated() {
  let outPath = outDir + "/" + (f as NSString).deletingPathExtension + ".png"
  if fm.fileExists(atPath: outPath) { continue }
  autoreleasepool {
    let img = CIImage(contentsOf: URL(fileURLWithPath: inDir + "/" + f))!
    try! VNImageRequestHandler(ciImage: img).perform([req])
    let m = CIImage(cvPixelBuffer: req.results!.first!.pixelBuffer)
    let sx = img.extent.width / m.extent.width, sy = img.extent.height / m.extent.height
    let scaled = m.transformed(by: CGAffineTransform(scaleX: sx, y: sy)).cropped(to: img.extent)
    try! ctx.writePNGRepresentation(of: scaled, to: URL(fileURLWithPath: outPath), format: .L8, colorSpace: gray)
  }
  if n % 50 == 0 { print(n, "/", files.count, String(format: "%.0fs", Date().timeIntervalSince(t0))); fflush(stdout) }
}
print("done", files.count, String(format: "%.0fs", Date().timeIntervalSince(t0)))
