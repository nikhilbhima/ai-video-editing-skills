// Cut the main object out of a still, free on a Mac (Apple Vision foreground instance mask, macOS 14+):
// a generated object on a plain or black ground (a glass slab, a device, a badge) as an RGBA PNG, so it
// can float over the speaker instead of filling the frame with its own black.
//
//   swift $CORE/scripts/objcut.swift in.png out.png
//
// Writes the still's size with a soft edge (Vision's own matte). Check the result over a mid-grey: a
// thin glass rim on black can come out partly missing; generate on a darker or plainer ground and retry.
import CoreImage
import Foundation
import Vision

let a = CommandLine.arguments
if a.count < 3 || a[1] == "--help" {
  print("usage: swift objcut.swift in.png out.png")
  exit(a.count < 3 ? 1 : 0)
}
guard let img = CIImage(contentsOf: URL(fileURLWithPath: a[1])) else { print("can't read", a[1]); exit(1) }
let req = VNGenerateForegroundInstanceMaskRequest()
let h = VNImageRequestHandler(ciImage: img)
do { try h.perform([req]) } catch { print("Vision failed:", error); exit(1) }
guard let r = req.results?.first, !r.allInstances.isEmpty else { print("no object found in", a[1]); exit(1) }
let buf = try! r.generateMaskedImage(ofInstances: r.allInstances, from: h, croppedToInstancesExtent: false)
try! CIContext().writePNGRepresentation(of: CIImage(cvPixelBuffer: buf), to: URL(fileURLWithPath: a[2]),
                                        format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
print(a[2], r.allInstances.count, "instances")
