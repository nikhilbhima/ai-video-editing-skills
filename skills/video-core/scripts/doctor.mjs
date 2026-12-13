#!/usr/bin/env node
// Read-only check of the machine a film will be made on. It installs nothing,
// changes nothing, prints no secrets, and always exits 0 (the agent decides).
//
//   node doctor.mjs          short human summary + what is missing + install commands
//   node doctor.mjs --json   the same as JSON
//
// It reports: OS and version, chip (and Rosetta), CPU, cores, RAM, free disk,
// GPU where cheap to find, the versions of node, npm, python3, ffmpeg (and
// whether it can burn subtitles: libass), ffprobe, blender, yt-dlp, whisper-cli,
// uv, vhs, git, swiftc on a Mac; whether numpy and Pillow import; whether
// Remotion or HyperFrames are installed here; which API keys are SET (names
// only, never values); whether Remotion and HyperFrames can run here; and how
// much 3D (Blender) this machine can take.
import { spawnSync } from "node:child_process";
import os from "node:os";
import fs from "node:fs";
import path from "node:path";

if (process.argv.includes("-h") || process.argv.includes("--help")) {
  console.log(`usage: node doctor.mjs [--json]

Read-only check of this machine for making a film. Installs nothing, prints no
secrets, always exits 0.

Reports: OS and version, chip (and Rosetta), CPU, cores, RAM, free disk, GPU;
versions of node, npm, python3, ffmpeg (and libass for subtitles), ffprobe,
blender, yt-dlp, whisper-cli, uv, vhs, git, swiftc (Mac); whether numpy and
Pillow import; Remotion or HyperFrames in this folder; whisper models; the
free voices (Breeze on Apple silicon, Kokoro anywhere);
which API keys are set (names only); whether Remotion and HyperFrames can run;
the 3D level this machine can take (none, eevee-draft, eevee, cycles); a render
concurrency; and what is missing, with the install command for this OS.

  --json   the same report as JSON`);
  process.exit(0);
}
const asJson = process.argv.includes("--json");
const plat = os.platform(); // darwin | linux | win32
const isWin = plat === "win32";

function run(cmd, args = [], timeout = 6000) {
  try {
    const r = spawnSync(cmd, args, { encoding: "utf8", timeout, shell: isWin, windowsHide: true });
    if (r.error || r.status === null) return null;
    return ((r.stdout || "") + (r.stderr || "")).trim();
  } catch {
    return null;
  }
}
const firstLine = (s) => (s ? s.split(/\r?\n/)[0].trim() : null);
const verOf = (s) => (s ? (s.match(/(\d+\.\d+(?:\.\d+)?)/) || [null, null])[1] : null);
const cmpVer = (a, b) => {
  const pa = String(a).split(".").map(Number);
  const pb = String(b).split(".").map(Number);
  for (let i = 0; i < 3; i++) {
    const d = (pa[i] || 0) - (pb[i] || 0);
    if (d) return d;
  }
  return 0;
};

// ---------- system
const sys = { platform: plat, arch: os.arch(), cores: os.cpus().length, cpu: os.cpus()[0]?.model?.trim() || null };
sys.ramGB = Math.round((os.totalmem() / 2 ** 30) * 10) / 10;
try {
  const st = fs.statfsSync(process.cwd());
  sys.freeDiskGB = Math.round(((st.bavail * st.bsize) / 2 ** 30) * 10) / 10;
} catch {
  sys.freeDiskGB = null;
}
if (plat === "darwin") {
  sys.osName = "macOS";
  sys.osVersion = firstLine(run("sw_vers", ["-productVersion"]));
  sys.chip = firstLine(run("sysctl", ["-n", "machdep.cpu.brand_string"]));
  sys.appleSilicon = /Apple/.test(sys.chip || "") || os.arch() === "arm64";
  sys.rosetta = firstLine(run("sysctl", ["-n", "sysctl.proc_translated"])) === "1";
  if (sys.appleSilicon) sys.gpu = `${sys.chip} integrated GPU (Metal)`;
} else if (plat === "linux") {
  sys.osName = "Linux";
  try {
    const rel = fs.readFileSync("/etc/os-release", "utf8");
    sys.osVersion = (rel.match(/^PRETTY_NAME="?([^"\n]+)/m) || [])[1] || os.release();
  } catch {
    sys.osVersion = os.release();
  }
  sys.glibc = verOf(firstLine(run("ldd", ["--version"])));
} else if (isWin) {
  sys.osName = "Windows";
  sys.osVersion = os.release();
}
const nv = run("nvidia-smi", ["--query-gpu=name,memory.total", "--format=csv,noheader"]);
if (nv && !/not found|failed|error/i.test(nv)) {
  sys.gpu = firstLine(nv);
  sys.vramGB = Math.round((Number((nv.match(/(\d+)\s*MiB/) || [])[1] || 0) / 1024) * 10) / 10;
}

// ---------- tools
const tools = {};
tools.node = process.version.replace(/^v/, "");
tools.npm = verOf(firstLine(run("npm", ["-v"])));
const py = isWin ? "python" : "python3";
tools.python3 = verOf(firstLine(run(py, ["--version"])));
tools.ffmpeg = verOf(firstLine(run("ffmpeg", ["-hide_banner", "-version"])));
tools.ffprobe = verOf(firstLine(run("ffprobe", ["-hide_banner", "-version"])));
let blender = verOf(firstLine(run("blender", ["--version"], 15000)));
if (!blender && plat === "darwin" && fs.existsSync("/Applications/Blender.app/Contents/MacOS/Blender"))
  blender = verOf(firstLine(run("/Applications/Blender.app/Contents/MacOS/Blender", ["--version"], 15000)));
tools.blender = blender;
tools["yt-dlp"] = firstLine(run("yt-dlp", ["--version"]));
const wh = run("whisper-cli", ["--help"]);
tools["whisper-cli"] = wh && /usage/i.test(wh) ? "installed" : null;
tools.uv = verOf(firstLine(run("uv", ["--version"])));
tools.vhs = verOf(firstLine(run("vhs", ["--version"])));
tools.git = verOf(firstLine(run("git", ["--version"])));
if (plat === "darwin") tools.swiftc = ((run("swiftc", ["--version"], 15000) || "").match(/Swift version (\d+\.\d+(?:\.\d+)?)/) || [null, null])[1];
// ffmpeg with libass can burn styled subtitles (the subtitles and ass filters)
const ffFilters = tools.ffmpeg ? run("ffmpeg", ["-hide_banner", "-filters"]) || "" : "";
const ffmpegSubtitles = / subtitles /.test(ffFilters);
const ffmpegFullKeg = ["/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg", "/usr/local/opt/ffmpeg-full/bin/ffmpeg"].find((p) => fs.existsSync(p)) || null;
// Remotion and HyperFrames install per film: look in this folder only
const localVersion = (pkg) => {
  try {
    return JSON.parse(fs.readFileSync(path.join(process.cwd(), "node_modules", pkg, "package.json"), "utf8")).version || null;
  } catch {
    return null;
  }
};
const engines = { remotion: localVersion("remotion"), hyperframes: localVersion("hyperframes") || verOf(firstLine(run("hyperframes", ["--version"]))) };
const pyMods = {};
if (tools.python3) {
  for (const [mod, label] of [["numpy", "numpy"], ["PIL", "Pillow"]]) {
    const out = run(py, ["-c", `import ${mod}; print(${mod}.__version__)`]);
    pyMods[label] = out && !/Error|Traceback/.test(out) ? firstLine(out) : null;
  }
}
const whisperModels = [];
let whisperEnv = null;
if (process.env.WHISPER_MODEL) {
  const wm = process.env.WHISPER_MODEL.replace(/^~(?=\/|$)/, os.homedir());
  whisperEnv = { path: wm, exists: fs.existsSync(wm) };
  if (whisperEnv.exists) whisperModels.push(wm);
}
for (const dir of [path.join(os.homedir(), ".cache", "whisper"), path.join(os.homedir(), ".cache", "whisper.cpp"), "/opt/homebrew/share/whisper-cpp"]) {
  try {
    for (const f of fs.readdirSync(dir)) if (/^ggml-.*\.bin$/.test(f) && !whisperModels.includes(path.join(dir, f))) whisperModels.push(path.join(dir, f));
  } catch {}
}
const kokoroDir = process.env.KOKORO_DIR || path.join(os.homedir(), ".cache", "kokoro");
const kokoroFiles = fs.existsSync(path.join(kokoroDir, "kokoro-v1.0.onnx")) && fs.existsSync(path.join(kokoroDir, "voices-v1.0.bin"));
let kokoroImport = false;
if (tools.python3) {
  const out = run(py, ["-c", "import kokoro_onnx, espeakng_loader; print('ok')"], 15000);
  kokoroImport = Boolean(out && /^ok/m.test(out) && !/Error|Traceback/.test(out));
}
const kokoro = kokoroFiles && kokoroImport;
// Breeze TTS 2 through mlx-audio: the better free voice, Apple silicon only
const breezeOk = plat === "darwin" && Boolean(sys.appleSilicon);
const onPath = (bin) => (process.env.PATH || "").split(path.delimiter).map((d) => path.join(d, bin)).find((f) => fs.existsSync(f));
const breezeBin = onPath("mlx_audio.tts.generate") || [path.join(os.homedir(), ".local", "bin", "mlx_audio.tts.generate")].find((f) => fs.existsSync(f)) || null;
const hfHub = process.env.HF_HUB_CACHE || path.join(process.env.HF_HOME || path.join(os.homedir(), ".cache", "huggingface"), "hub");
const breezeModel = fs.existsSync(path.join(hfHub, "models--mlx-community--Breeze-TTS-2-mlx-8bit", "snapshots"));

// ---------- keys (names only)
const keyNames = ["ELEVENLABS_API_KEY", "MISTRAL_API_KEY", "GEMINI_API_KEY", "FAL_KEY", "OPENAI_API_KEY"];
const keys = Object.fromEntries(keyNames.map((k) => [k, Boolean(process.env[k] && process.env[k].trim())]));

// ---------- fit
const fit = {};
const nodeMajor = Number(tools.node.split(".")[0]);
{
  const why = [];
  if (nodeMajor < 18) why.push("Node 18+ needed (22 recommended)");
  if (plat === "darwin" && sys.osVersion && cmpVer(sys.osVersion, "15.0") < 0) why.push(`macOS ${sys.osVersion}: Remotion's current renderer wants macOS 15 or later`);
  if (plat === "linux" && sys.glibc && cmpVer(sys.glibc, "2.35") < 0) why.push(`glibc ${sys.glibc}: Remotion needs 2.35+`);
  if (isWin && os.arch() === "arm64") why.push("Windows on ARM: Remotion has no renderer build");
  fit.remotion = why.length ? { ok: false, why } : { ok: true };
}
fit.hyperframes = nodeMajor >= 22 && tools.ffmpeg ? { ok: true } : { ok: false, why: [nodeMajor < 22 ? "Node 22+ needed" : null, tools.ffmpeg ? null : "ffmpeg needed"].filter(Boolean) };
// Blender tier: what 3D this machine can render in a sane time.
let tier = "none";
let tierWhy = "";
const chip = sys.chip || "";
if (plat === "darwin") {
  if (!sys.appleSilicon) {
    tier = "eevee-draft";
    tierWhy = "Intel Mac: Blender stops at 4.5 here and renders slowly; use 2.5D plates (a few stills), not animation";
  } else if (/M[3-9] (Pro|Max|Ultra)|M[2-9] (Max|Ultra)/.test(chip) && sys.ramGB >= 18) {
    tier = "cycles";
    tierWhy = `${chip}, ${sys.ramGB} GB: EEVEE animation is fine, Cycles for short shots`;
  } else if (sys.ramGB >= 16) {
    tier = "eevee";
    tierWhy = `${chip}, ${sys.ramGB} GB: EEVEE animation in short shots; render a test frame first`;
  } else {
    tier = "eevee-draft";
    tierWhy = `${chip}, ${sys.ramGB} GB: render 4K stills ("plates") and move a 2D camera over them in Remotion; full animation takes hours`;
  }
} else if (sys.vramGB >= 8) {
  tier = "cycles";
  tierWhy = `${sys.gpu}: GPU rendering is fast`;
} else if (sys.ramGB >= 8) {
  tier = "eevee-draft";
  tierWhy = "no strong GPU found: stills (plates) only";
}
if (!tools.blender) tierWhy = (tierWhy ? tierWhy + ". " : "") + "Blender is not installed (only needed for 3D shots)";
fit.blender = { tier, why: tierWhy };
fit.renderConcurrency = Math.max(1, Math.min(8, sys.ramGB <= 8 ? 3 : sys.ramGB <= 16 ? 4 : Math.floor(sys.cores / 2)));

// ---------- what is missing, with the command for this OS
const pm = plat === "darwin" ? "brew" : isWin ? "winget" : "apt";
const installs = {
  node: { brew: "brew install node", winget: "winget install OpenJS.NodeJS.LTS", apt: "use nvm: https://github.com/nvm-sh/nvm (apt's node is often too old)" },
  python3: { brew: "brew install python", winget: "winget install Python.Python.3.12", apt: "sudo apt install python3 python3-pip python3-venv" },
  ffmpeg: { brew: "brew install ffmpeg", winget: "winget install Gyan.FFmpeg", apt: "sudo apt install ffmpeg" },
  "yt-dlp": { brew: "brew install yt-dlp", winget: "winget install yt-dlp.yt-dlp", apt: "pipx install yt-dlp" },
  "whisper-cli": { brew: "brew install whisper-cpp", winget: "build from https://github.com/ggml-org/whisper.cpp", apt: "build from https://github.com/ggml-org/whisper.cpp" },
  blender: { brew: "brew install --cask blender", winget: "winget install BlenderFoundation.Blender", apt: "sudo snap install blender --classic" },
  "mlx-audio": { brew: "uv tool install --python 3.12 mlx-audio" },
  uv: { brew: "brew install uv", winget: "winget install astral-sh.uv", apt: "curl -LsSf https://astral.sh/uv/install.sh | sh" },
  vhs: { brew: "brew install vhs", winget: "winget install charmbracelet.vhs", apt: "see https://github.com/charmbracelet/vhs#installation" },
  "ffmpeg with libass": { brew: "brew install ffmpeg-full, then for a film session: export PATH=\"$(brew --prefix ffmpeg-full)/bin:$PATH\" (it is keg-only)", winget: "winget install Gyan.FFmpeg (the full build includes libass)", apt: "sudo apt install ffmpeg (Debian and Ubuntu builds include libass)" },
  "Xcode command line tools": { brew: "xcode-select --install", winget: "", apt: "" },
  "numpy + Pillow": { brew: `${py} -m pip install numpy Pillow  (or in a venv: uv venv && uv pip install numpy Pillow)`, winget: "python -m pip install numpy Pillow", apt: "python3 -m pip install numpy Pillow (or a venv)" },
};
const missing = [];
const need = (name, why, size) => missing.push({ name, why, size, cmd: installs[name]?.[pm] });
if (nodeMajor < 18) need("node", "Remotion and the stills script need Node 18+ (22 recommended)", "~100 MB");
if (!tools.python3) need("python3", "every sound and checking script is Python", "~100 MB");
if (!tools.ffmpeg) need("ffmpeg", "reads, mixes, masters and encodes all audio and video", "~80 MB");
if (tools.python3 && (!pyMods.numpy || !pyMods.Pillow)) need("numpy + Pillow", "sound analysis and contact sheets", "~40 MB");
const optional = [];
const opt = (name, why, size) => optional.push({ name, why, size, cmd: installs[name]?.[pm] });
if (!tools["yt-dlp"]) opt("yt-dlp", "only to study reference films", "~20 MB");
if (!tools["whisper-cli"]) opt("whisper-cli", "free word timings (plus a ~150 MB model)", "~10 MB");
if (!tools.blender && tier !== "none") opt("blender", "only for photoreal 3D shots", "~400 MB-1 GB");
if (!tools.uv) opt("uv", "clean Python environments (OpenCV tools, the free voices)", "~30 MB");
if (breezeOk && !breezeBin) opt("mlx-audio", "Breeze, the best free voice on a Mac, plus a 4.6 GB model on first use", "~0.5 GB");
if (!tools.vhs) opt("vhs", "only to record a scripted terminal demo", "~30 MB");
if (tools.ffmpeg && !ffmpegSubtitles) opt("ffmpeg with libass", ffmpegFullKeg ? `only to burn styled captions; installed at ${ffmpegFullKeg} but not first on PATH` : "only to burn styled captions with ffmpeg (the subtitles filter)", "large: ffmpeg-full pulls in about 47 libraries");
if (plat === "darwin" && !tools.swiftc) opt("Xcode command line tools", "the free Apple tools: person cut-out, faces, closed eyes, Voice Isolation, super resolution", "1 to 3 GB");

const report = { system: sys, tools, ffmpegSubtitles, ffmpegFullKeg, engines, python: pyMods, whisperModels, whisperEnv, breeze: { supported: breezeOk, mlxAudio: breezeBin, modelDownloaded: breezeModel }, kokoro: { ready: kokoro, files: kokoroFiles, importsInPython3: kokoroImport, dir: kokoroDir }, keys, fit, missing, optional };

if (asJson) {
  console.log(JSON.stringify(report, null, 1));
  process.exit(0);
}

const yes = (b) => (b ? "yes" : "no");
console.log(`Machine: ${sys.osName || plat} ${sys.osVersion || ""}, ${sys.chip || sys.cpu} (${sys.arch}${sys.rosetta ? ", Node under Rosetta: install the arm64 Node" : ""}), ${sys.cores} cores, ${sys.ramGB} GB RAM, ${sys.freeDiskGB ?? "?"} GB free`);
if (sys.gpu) console.log(`GPU: ${sys.gpu}${sys.vramGB ? `, ${sys.vramGB} GB` : ""}`);
console.log(
  "Tools: " +
    Object.entries(tools)
      .map(([k, v]) => `${k} ${v || "missing"}`)
      .join(", ")
);
console.log(`ffmpeg subtitles (libass): ${yes(ffmpegSubtitles)}${!ffmpegSubtitles && ffmpegFullKeg ? ` (ffmpeg-full is at ${ffmpegFullKeg}; put its folder first on PATH)` : ""}`);
console.log(`In this folder: Remotion ${engines.remotion || "not installed"}, HyperFrames ${engines.hyperframes || "not installed"} (both install per film)`);
if (plat === "darwin") console.log(`Apple built-ins (Vision cut-outs, faces, Voice Isolation): ${tools.swiftc ? "ready, Swift " + tools.swiftc : "need the Xcode command line tools"}${sys.osVersion && cmpVer(sys.osVersion, "26.0") >= 0 && sys.appleSilicon ? "; video super resolution: macOS 26+, check with upscale.swift --check" : ""}`);
if (tools.python3) console.log(`Python libs: numpy ${pyMods.numpy || "missing"}, Pillow ${pyMods.Pillow || "missing"}`);
console.log(
  breezeOk
    ? `Free voice (Breeze, Mac): mlx-audio ${yes(breezeBin)}, model downloaded ${yes(breezeModel)}${breezeModel ? "" : " (about 4.6 GB, fetched on the first tts.py breeze run)"}`
    : "Free voice (Breeze): needs an Apple silicon Mac; Kokoro below is the free voice here"
);
console.log(
  `Free voice (Kokoro): model files in ${kokoroDir} ${yes(kokoroFiles)}, kokoro_onnx imports in ${py} ${yes(kokoroImport)}` +
    (kokoroFiles && !kokoroImport ? ` (it may live in a venv: run tts.py with that venv's python)` : "")
);
console.log(
  `Whisper models: ${whisperModels.length ? whisperModels.map((m) => (m === whisperEnv?.path ? `${m} (WHISPER_MODEL)` : path.basename(m))).join(", ") : "none"}` +
    (whisperEnv && !whisperEnv.exists ? `. WHISPER_MODEL points at a missing file: ${whisperEnv.path}` : "")
);
console.log("Keys set: " + keyNames.map((k) => `${k} ${yes(keys[k])}`).join(", "));
console.log(`Remotion: ${fit.remotion.ok ? "ok" : "NO: " + fit.remotion.why.join("; ")}. HyperFrames: ${fit.hyperframes.ok ? "ok" : "NO: " + fit.hyperframes.why.join("; ")}`);
console.log(`3D: ${tier}. ${tierWhy}`);
console.log(`Suggested render concurrency: ${fit.renderConcurrency}`);
if (sys.freeDiskGB !== null && sys.freeDiskGB < 10) console.log(`Warning: only ${sys.freeDiskGB} GB free; a film project with node_modules and renders needs 2-5 GB, 3D more.`);
if (missing.length) {
  console.log("\nNeeded (ask the user before installing):");
  for (const m of missing) console.log(`  - ${m.name} (${m.size}): ${m.why}\n      ${m.cmd || "see the tool's site"}`);
} else console.log("\nEverything needed is installed.");
if (optional.length) {
  console.log("Optional (only if the plan uses it):");
  for (const m of optional) console.log(`  - ${m.name} (${m.size}): ${m.why}\n      ${m.cmd || "see the tool's site"}`);
}
process.exit(0);
