#!/usr/bin/env node
const fs = require("fs");
const path = require("path");
const { spawnSync } = require("child_process");

const packageRoot = path.resolve(__dirname, "..");
const venvDir = process.platform === "win32"
  ? path.join(packageRoot, ".venv", "Scripts")
  : path.join(packageRoot, ".venv", "bin");
const venvPython = path.join(venvDir, process.platform === "win32" ? "python.exe" : "python");

// Resolve a supported interpreter before touching an existing environment.
const candidates = process.env.IMAGE_STUDIO_PYTHON
  ? [process.env.IMAGE_STUDIO_PYTHON]
  : ["python3.13", "python3.12", "python3.11", "python3", "python"];
const probe = "import sys; print('%d.%d.%d' % sys.version_info[:3])";
let systemPython, currentVersion;
for (const name of candidates) {
  const version = spawnSync(name, ["-c", probe], { encoding: "utf8" });
  if (version.status === 0 && /^3\.(11|12|13)\./.test(version.stdout.trim())) {
    systemPython = name;
    currentVersion = version.stdout.trim();
    break;
  }
}
if (!systemPython) {
  console.error("Install Python 3.11–3.13 or set IMAGE_STUDIO_PYTHON to a supported executable.");
  process.exit(1);
}

function checked(command, args) {
  const child = spawnSync(command, args, { stdio: "inherit" });
  if (child.error) console.error(child.error.message);
  if (child.status !== 0) process.exit(child.status ?? 1);
}

const args = [path.join(packageRoot, "src", "image_studio.py"), ...process.argv.slice(2)];
// Workspace operations use only the standard library.
if (args.length === 1 || args.includes("--help") || args.includes("-h") || ["init", "clean"].includes(args[1])) {
  checked(systemPython, args);
} else {
  const env = path.join(packageRoot, ".venv");
  const stamp = path.join(env, ".image-studio-version");
  const requirements = path.join(packageRoot, "requirements.txt");
  const fingerprint = currentVersion + ":" + require("crypto").createHash("sha256")
    .update(fs.readFileSync(requirements)).digest("hex");
  if (!fs.existsSync(venvPython) || !fs.existsSync(stamp) || fs.readFileSync(stamp, "utf8") !== fingerprint) {
    checked(systemPython, ["-m", "venv", env]);
    checked(venvPython, ["-m", "pip", "install", "-r", requirements]);
    fs.writeFileSync(stamp, fingerprint);
  }
  checked(venvPython, args);
}
