// Builds the Foundry VTT module from module-src/, scenes/ and macros/.
//
//   python tools/build_castle_scene.py      (regenerates scenes/castle-mornwatch.json)
//   node tools/build-module.mjs
//   MODULE_REPO=owner/repo node tools/build-module.mjs
//
// Outputs:
//   dist/escape-from-castle-mornwatch/                 installable module folder
//   dist/release/module.json                           release manifest asset
//   dist/release/escape-from-castle-mornwatch.zip      release download asset

import { readFileSync, writeFileSync, mkdirSync, copyFileSync, rmSync, existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MODULE_ID = "escape-from-castle-mornwatch";
const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const out = join(root, "dist", MODULE_ID);
const release = join(root, "dist/release");

const moduleJson = JSON.parse(readFileSync(join(root, "module-src/module.json"), "utf8"));
if (moduleJson.id !== MODULE_ID) {
  throw new Error(`module.json id is "${moduleJson.id}", expected "${MODULE_ID}".`);
}

const scenePath = join(root, "scenes/castle-mornwatch.json");
if (!existsSync(scenePath)) throw new Error("scenes/castle-mornwatch.json missing. Run python tools/build_castle_scene.py.");
JSON.parse(readFileSync(scenePath, "utf8"));

const repo = (process.env.MODULE_REPO ?? "OWNER/REPO")
  .trim()
  .replace(/^https?:\/\/github\.com\//i, "")
  .replace(/\.git$/i, "")
  .replace(/\/+$/, "");
if (!/^[^/\s]+\/[^/\s]+$/.test(repo)) {
  throw new Error(`MODULE_REPO must look like "owner/repo", got "${repo}".`);
}
const repoUrl = `https://github.com/${repo}`;

moduleJson.url = repoUrl;
moduleJson.manifest = `${repoUrl}/releases/latest/download/module.json`;
moduleJson.download = `${repoUrl}/releases/download/${moduleJson.version}/${MODULE_ID}.zip`;
const moduleJsonText = `${JSON.stringify(moduleJson, null, 2)}\n`;

rmSync(out, { recursive: true, force: true });
rmSync(release, { recursive: true, force: true });
for (const dir of ["scripts", "scenes", "macros"]) mkdirSync(join(out, dir), { recursive: true });
mkdirSync(release, { recursive: true });

writeFileSync(join(out, "module.json"), moduleJsonText, "utf8");
copyFileSync(join(root, "module-src/scripts/main.js"), join(out, "scripts/main.js"));
copyFileSync(join(root, "README.md"), join(out, "README.md"));
copyFileSync(scenePath, join(out, "scenes/castle-mornwatch.json"));
copyFileSync(join(root, "macros/vault-seals.js"), join(out, "macros/vault-seals.js"));

// Foundry expects module.json at the root of the zip.
const zipPath = join(release, `${MODULE_ID}.zip`);
const zipFiles = ["module.json", "README.md", "scripts", "scenes", "macros"];
const tries = process.platform === "win32"
  ? [["tar", ["-a", "-c", "-f", zipPath, ...zipFiles]], ["zip", ["-qr", zipPath, ...zipFiles]]]
  : [["zip", ["-qr", zipPath, ...zipFiles]], ["tar", ["-a", "-c", "-f", zipPath, ...zipFiles]]];

let zipTool = null;
for (const [command, args] of tries) {
  try {
    execFileSync(command, args, { cwd: out, stdio: "pipe" });
    zipTool = command;
    break;
  } catch (err) {
    if (command === tries.at(-1)[0]) throw new Error(`Release zip not created: ${err.message}`);
  }
}

writeFileSync(join(release, "module.json"), moduleJsonText, "utf8");

console.log(`module ${moduleJson.version} -> dist/${MODULE_ID}`);
console.log(`release assets -> dist/release (${zipTool})`);
if (repo === "OWNER/REPO") {
  console.warn("MODULE_REPO not set: manifest/download use OWNER/REPO. Set it before publishing.");
}
