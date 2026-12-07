import { Config } from "@remotion/cli/config";
import os from "node:os";

Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setOverwriteOutput(true);
// "angle" is the fast, stable GL backend on macOS; other systems keep Remotion's default.
if (os.platform() === "darwin") Config.setChromiumOpenGlRenderer("angle");
