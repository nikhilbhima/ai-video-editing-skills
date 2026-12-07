// Apple's Voice Isolation (AUSoundIsolation, the one Final Cut uses) run offline on a file.
//   swift $CORE/scripts/isolate.swift in.wav out.wav [mix 0-100]   (85 is a safe start; re-transcribe after)
import AVFoundation
import AudioToolbox

let args = CommandLine.arguments
guard args.count >= 3 else { print("usage: isolate.swift in.wav out.wav [mix]"); exit(1) }
let mix = args.count > 3 ? Float(args[3])! : 100
let inFile = try AVAudioFile(forReading: URL(fileURLWithPath: args[1]))
let fmt = inFile.processingFormat
let engine = AVAudioEngine()
let player = AVAudioPlayerNode()
let desc = AudioComponentDescription(componentType: kAudioUnitType_Effect, componentSubType: 0x766f6973 /* 'vois' */,
                                     componentManufacturer: kAudioUnitManufacturer_Apple, componentFlags: 0, componentFlagsMask: 0)
let iso = AVAudioUnitEffect(audioComponentDescription: desc)
engine.attach(player); engine.attach(iso)
engine.connect(player, to: iso, format: fmt)
engine.connect(iso, to: engine.mainMixerNode, format: fmt)
if let tree = iso.auAudioUnit.parameterTree {
    for p in tree.allParameters {
        print("param", p.address, p.identifier, p.displayName, p.minValue, p.maxValue, p.value)
        if p.displayName.lowercased().contains("mix") { p.value = mix }
    }
}
try engine.enableManualRenderingMode(.offline, format: fmt, maximumFrameCount: 4096)
try engine.start()
player.scheduleFile(inFile, at: nil)
player.play()
let out = try AVAudioFile(forWriting: URL(fileURLWithPath: args[2]), settings: fmt.settings)
let buf = AVAudioPCMBuffer(pcmFormat: engine.manualRenderingFormat, frameCapacity: 4096)!
let total = inFile.length + Int64(fmt.sampleRate) // a second of tail for the model's latency
while engine.manualRenderingSampleTime < total {
    let n = min(AVAudioFrameCount(4096), AVAudioFrameCount(total - engine.manualRenderingSampleTime))
    let st = try engine.renderOffline(n, to: buf)
    if st == .success { try out.write(from: buf) } else if st == .error { print("render error"); exit(2) }
}
print("done", out.length, "frames")
