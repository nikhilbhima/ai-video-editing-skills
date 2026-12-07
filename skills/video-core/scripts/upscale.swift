// Apple's built-in video super resolution, free and local (VideoToolbox VTSuperResolutionScaler,
// macOS 26 or later on Apple Silicon). 4x only. Reads rgb24 frames on stdin, writes 4x rgb24 frames
// on stdout, using the frames before each one so detail stays steady from frame to frame.
//
//   swiftc -O upscale.swift -o upscale                 (build once; about 30 s)
//   ./upscale --check                                   (is it supported here, is Apple's model ready)
//   ./upscale --download                                (fetch Apple's model once; ask the user first)
//   ffmpeg -i in.mp4 -f rawvideo -pix_fmt rgb24 - | ./upscale W H \
//     | ffmpeg -f rawvideo -pix_fmt rgb24 -s (4W)x(4H) -r 30 -i - -c:v libx264 -crf 14 -pix_fmt yuv420p out.mp4
//
// W and H are the input size. The output is 4W x 4H: scale it back down to the size you need
// (a 480x270 crop becomes 1920x1080). Like every upscaler it can smooth skin and fine texture:
// on faces, blend it with a plain resize and judge it at full size.
import Foundation
import VideoToolbox
import CoreVideo

func err(_ s: String) { FileHandle.standardError.write((s + "\n").data(using: .utf8)!) }
let args = CommandLine.arguments

if args.count >= 2 && (args[1] == "--check" || args[1] == "--download") {
    print("supported:", VTSuperResolutionScalerConfiguration.isSupported)
    print("scale factors:", VTSuperResolutionScalerConfiguration.supportedScaleFactors)
    guard let cfg = VTSuperResolutionScalerConfiguration(frameWidth: 640, frameHeight: 360, scaleFactor: 4, inputType: .video,
        usePrecomputedFlow: false, qualityPrioritization: .normal, revision: VTSuperResolutionScalerConfiguration.defaultRevision)
    else { print("config: not available on this machine"); exit(1) }
    let ready = cfg.configurationModelStatus == .ready
    print("model ready:", ready, "(\(cfg.configurationModelPercentageAvailable) % available)")
    if !ready && args[1] == "--download" {
        let sem = DispatchSemaphore(value: 0)
        cfg.downloadConfigurationModel { e in print("download finished", e.map { "with error: \($0)" } ?? "ok"); sem.signal() }
        sem.wait()
        print("model ready now:", cfg.configurationModelStatus == .ready)
    } else if !ready {
        print("run with --download to fetch Apple's model (ask the user first)")
    }
    exit(0)
}

guard args.count >= 3, let W = Int(args[1]), let H = Int(args[2]), W > 0, H > 0 else {
    err("usage: upscale W H  (rgb24 frames on stdin, 4x rgb24 on stdout) | upscale --check | upscale --download")
    exit(2)
}
let OW = W * 4, OH = H * 4
guard let cfg = VTSuperResolutionScalerConfiguration(frameWidth: W, frameHeight: H, scaleFactor: 4, inputType: .video,
    usePrecomputedFlow: false, qualityPrioritization: .normal, revision: VTSuperResolutionScalerConfiguration.defaultRevision)
else { err("super resolution is not available for \(W)x\(H) on this machine"); exit(1) }
guard cfg.configurationModelStatus == .ready else {
    err("Apple's super resolution model is not on this Mac yet: run `upscale --download` once (ask the user first)")
    exit(1)
}
let proc = VTFrameProcessor()
do { try proc.startSession(configuration: cfg) } catch { err("start: \(error)"); exit(1) }

func makeBuffer(_ w: Int, _ h: Int, _ attrs: [String: Any]) -> CVPixelBuffer {
    var base = attrs; base[kCVPixelBufferIOSurfacePropertiesKey as String] = [:] as [String: Any]
    var pb: CVPixelBuffer?
    CVPixelBufferCreate(nil, w, h, kCVPixelFormatType_64RGBAHalf, base as CFDictionary, &pb)
    return pb!
}
let inBytes = W * H * 3
var prevSrc: VTFrameProcessorFrame? = nil, prevOut: VTFrameProcessorFrame? = nil
var n: Int64 = 0
let stdin = FileHandle.standardInput, stdout = FileHandle.standardOutput
var outRGB = [UInt8](repeating: 0, count: OW * OH * 3)
while true {
    var data = Data()
    while data.count < inBytes {
        let chunk = stdin.readData(ofLength: inBytes - data.count)
        if chunk.isEmpty { break }
        data.append(chunk)
    }
    if data.count < inBytes { break }
    let src = makeBuffer(W, H, cfg.sourcePixelBufferAttributes)
    CVPixelBufferLockBaseAddress(src, [])
    let sbase = CVPixelBufferGetBaseAddress(src)!, sstride = CVPixelBufferGetBytesPerRow(src)
    data.withUnsafeBytes { (raw: UnsafeRawBufferPointer) in
        let p = raw.bindMemory(to: UInt8.self)
        for y in 0..<H {
            let row = (sbase + y * sstride).bindMemory(to: Float16.self, capacity: W * 4)
            for x in 0..<W {
                let i = (y * W + x) * 3
                row[x*4] = Float16(Float(p[i]) / 255); row[x*4+1] = Float16(Float(p[i+1]) / 255)
                row[x*4+2] = Float16(Float(p[i+2]) / 255); row[x*4+3] = 1
            }
        }
    }
    CVPixelBufferUnlockBaseAddress(src, [])
    let dst = makeBuffer(OW, OH, cfg.destinationPixelBufferAttributes)
    let t = CMTime(value: n, timescale: 30)
    let sf = VTFrameProcessorFrame(buffer: src, presentationTimeStamp: t)!
    let df = VTFrameProcessorFrame(buffer: dst, presentationTimeStamp: t)!
    let params = VTSuperResolutionScalerParameters(sourceFrame: sf, previousFrame: prevSrc, previousOutputFrame: prevOut,
        opticalFlow: nil, submissionMode: prevSrc == nil ? .random : .sequential, destinationFrame: df)!
    let sem = DispatchSemaphore(value: 0); var perr: Error? = nil
    proc.process(parameters: params) { _, e in perr = e; sem.signal() }
    sem.wait()
    if let e = perr { err("frame \(n): \(e)"); exit(1) }
    CVPixelBufferLockBaseAddress(dst, .readOnly)
    let dbase = CVPixelBufferGetBaseAddress(dst)!, dstride = CVPixelBufferGetBytesPerRow(dst)
    for y in 0..<OH {
        let row = (dbase + y * dstride).bindMemory(to: Float16.self, capacity: OW * 4)
        for x in 0..<OW {
            let o = (y * OW + x) * 3
            outRGB[o] = UInt8(max(0, min(255, Float(row[x*4]) * 255 + 0.5)))
            outRGB[o+1] = UInt8(max(0, min(255, Float(row[x*4+1]) * 255 + 0.5)))
            outRGB[o+2] = UInt8(max(0, min(255, Float(row[x*4+2]) * 255 + 0.5)))
        }
    }
    CVPixelBufferUnlockBaseAddress(dst, .readOnly)
    stdout.write(Data(outRGB))
    prevSrc = sf; prevOut = df; n += 1
}
proc.endSession()
err("done \(n) frames")
