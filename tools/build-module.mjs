// Builds the Foundry VTT module from module-src/, scenes/ and macros/.
//
//   python tools/build_castle_scene.py      (regenerates scenes/castle-mournwatch.json)
//   python tools/build_forest_scenes.py     (regenerates the five forest scene JSONs)
//   python tools/build_greymark_scene.py    (regenerates scenes/greymark-under-siege.json)
//   python tools/build_shadowfen_scene.py   (regenerates scenes/shadowfen-sanctum.json)
//   node tools/build-module.mjs
//   MODULE_REPO=owner/repo node tools/build-module.mjs
//
// Outputs:
//   dist/escape-from-castle-mournwatch/                 installable module folder
//   dist/release/module.json                           release manifest asset
//   dist/release/escape-from-castle-mournwatch.zip      release download asset

import { readFileSync, writeFileSync, mkdirSync, copyFileSync, cpSync, rmSync, existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MODULE_ID = "escape-from-castle-mournwatch";
const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const out = join(root, "dist", MODULE_ID);
const release = join(root, "dist/release");

const SCENE_FILES = [
  "castle-mournwatch.json",
  "forest-hunters-gate.json",
  "forest-broken-bridge.json",
  "forest-tangled-hollow.json",
  "forest-lantern-glade.json",
  "forest-wardens-gate.json",
  "greymark-under-siege.json",
  "shadowfen-sanctum.json"
];
const MACRO_FILES = ["vault-seals.js", "lantern-glade.js", "forest-trail.js", "greymark-rescue.js", "shadowfen-boss-battle.js"];
const ACTOR_FILES = ["encounters.json"];

const moduleJson = JSON.parse(readFileSync(join(root, "module-src/module.json"), "utf8").replace(/^\uFEFF/, ""));
if (moduleJson.id !== MODULE_ID) {
  throw new Error(`module.json id is "${moduleJson.id}", expected "${MODULE_ID}".`);
}

for (const file of SCENE_FILES) {
  const scenePath = join(root, "scenes", file);
  if (!existsSync(scenePath)) {
    throw new Error(`scenes/${file} missing. Run python tools/build_castle_scene.py, python tools/build_forest_scenes.py, python tools/build_greymark_scene.py and python tools/build_shadowfen_scene.py.`);
  }
  JSON.parse(readFileSync(scenePath, "utf8"));
}
for (const file of MACRO_FILES) {
  if (!existsSync(join(root, "macros", file))) {
    throw new Error(`macros/${file} missing.`);
  }
}
for (const file of ACTOR_FILES) {
  const actorPath = join(root, "actors", file);
  if (!existsSync(actorPath)) throw new Error(`actors/${file} missing.`);
  const defs = JSON.parse(readFileSync(actorPath, "utf8"));
  if (!Array.isArray(defs) || defs.some((d) => !d.key || !d.name || !d.type || !d.system)) {
    throw new Error(`actors/${file} must be an array of { key, name, type, img, system } entries.`);
  }
  for (const def of defs) {
    // Actor artwork bundled with the module must exist in the source tree.
    if (typeof def.img === "string" && def.img.startsWith(`modules/${MODULE_ID}/`)) {
      const asset = def.img.slice(`modules/${MODULE_ID}/`.length);
      if (!existsSync(join(root, asset))) {
        throw new Error(`actors/${file}: "${def.name}" img "${def.img}" points to missing ${asset}.`);
      }
    }
    // dnd5e treats save.dc.calculation "flat" as an ability-based DC and ignores
    // the formula, so a flat save DC must use an empty calculation.
    for (const item of def.items ?? []) {
      for (const [activityId, activity] of Object.entries(item.system?.activities ?? {})) {
        if (activity?.save && activity.save.dc?.calculation === "flat") {
          throw new Error(
            `actors/${file}: "${def.name}" / "${item.name}" / activity ${activityId} has ` +
            `save.dc.calculation "flat"; dnd5e treats that as an ability-based DC. Use "" for a flat DC.`
          );
        }
      }
    }
  }
}
if (!existsSync(join(root, "README.md"))) throw new Error("README.md missing.");
if (!existsSync(join(root, "assets/tokens"))) throw new Error("assets/tokens missing.");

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
for (const dir of ["scripts", "scenes", "macros", "actors", "assets"]) mkdirSync(join(out, dir), { recursive: true });
mkdirSync(release, { recursive: true });

writeFileSync(join(out, "module.json"), moduleJsonText, "utf8");
copyFileSync(join(root, "module-src/scripts/main.js"), join(out, "scripts/main.js"));
copyFileSync(join(root, "README.md"), join(out, "README.md"));
for (const file of SCENE_FILES) {
  copyFileSync(join(root, "scenes", file), join(out, "scenes", file));
}
for (const file of MACRO_FILES) {
  copyFileSync(join(root, "macros", file), join(out, "macros", file));
}
for (const file of ACTOR_FILES) {
  copyFileSync(join(root, "actors", file), join(out, "actors", file));
}
// Module-bundled artwork (NPC token images).
cpSync(join(root, "assets"), join(out, "assets"), { recursive: true });

// Foundry expects module.json at the root of the zip.
const zipPath = join(release, `${MODULE_ID}.zip`);
const zipFiles = ["module.json", "README.md", "scripts", "scenes", "macros", "actors", "assets"];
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

console.log(`module ${moduleJson.version} -> dist/${MODULE_ID} (${SCENE_FILES.length} scenes, ${MACRO_FILES.length} macros, ${ACTOR_FILES.length} actor file)`);
console.log(`release assets -> dist/release (${zipTool})`);
if (repo === "OWNER/REPO") {
  console.warn("MODULE_REPO not set: manifest/download use OWNER/REPO. Set it before publishing.");
}
