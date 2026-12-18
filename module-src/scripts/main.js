/* ============================================================================
   FOUNDRY VTT MODULE - Escape from Castle Mornwatch

   Imports the Castle Mornwatch scene and the Vault Seals macro into the
   world. The active GM is asked once per module version. Existing documents
   are kept unless the GM chooses to replace them.

   Console API (GM):
     game.castleMornwatch.open()     show the import dialog
     game.castleMornwatch.import({ scene: true, macro: true, replace: false })

   Foundry v12 - v13.
   ========================================================================== */

const MODULE_ID = "escape-from-castle-mornwatch";
const IMPORTED_KEY = "importedVersion";
const SCENE_NAME = "Castle Mornwatch";
const MACRO_NAME = "Vault Seals";
const MACRO_ALIASES = ["Vault Seals", "vault-seals", "Seals of the Three Lights"];
const FOLDER_NAME = "Castle Mornwatch";

const levels = () => CONST.DOCUMENT_OWNERSHIP_LEVELS ?? { NONE: 0, LIMITED: 1, OBSERVER: 2, OWNER: 3 };
const normalize = (s) => String(s ?? "").toLowerCase().replace(/[^a-z0-9]/g, "");
const moduleVersion = () => game.modules.get(MODULE_ID)?.version ?? "";

async function fetchAsset(path, as = "text") {
  const url = new URL(`../${path}`, import.meta.url);
  url.searchParams.set("v", moduleVersion());
  const response = await fetch(url, { cache: "no-cache" });
  if (!response.ok) throw new Error(`${path}: HTTP ${response.status}`);
  return as === "json" ? response.json() : (await response.text()).replace(/\r\n/g, "\n");
}

const findScene = () => game.scenes?.find((s) => s.name === SCENE_NAME) ?? null;

function findMacro() {
  const all = game.macros?.contents ?? [];
  for (const name of MACRO_ALIASES.map(normalize)) {
    const hit = all.find((m) => normalize(m.name) === name);
    if (hit) return hit;
  }
  return null;
}

async function folderFor(type) {
  const existing = game.folders?.find((f) => f.type === type && f.name === FOLDER_NAME);
  if (existing) return existing;
  try {
    return await Folder.create({ name: FOLDER_NAME, type });
  } catch (err) {
    console.warn(`${MODULE_ID} | ${type} folder not created:`, err);
    return null;
  }
}

// The scene file is plain data. Ids, authors and stats are reassigned here so
// it imports cleanly into any world.
function prepareScene(data, folder) {
  const scene = foundry.utils.deepClone(data);
  delete scene._id;
  delete scene._stats;
  scene.folder = folder?.id ?? null;
  scene.ownership = { default: levels().NONE };
  for (const d of scene.drawings ?? []) {
    delete d._id;
    d.author = game.user.id;
  }
  for (const key of ["walls", "lights", "tokens", "notes", "sounds", "templates", "tiles"]) {
    for (const doc of scene[key] ?? []) delete doc._id;
  }
  return scene;
}

async function importScene(replace) {
  const existing = findScene();
  if (existing && !replace) return "kept";

  const data = await fetchAsset("scenes/castle-mornwatch.json", "json");
  const folder = await folderFor("Scene");
  if (existing) await existing.delete();

  const scene = await Scene.create(prepareScene(data, folder));
  try {
    const thumb = await scene.createThumbnail();
    if (thumb?.thumb) await scene.update({ thumb: thumb.thumb });
  } catch (err) {
    console.warn(`${MODULE_ID} | thumbnail not created:`, err);
  }
  return existing ? "replaced" : "created";
}

async function importMacro(replace) {
  const command = await fetchAsset("macros/vault-seals.js");
  const existing = findMacro();

  if (existing) {
    if (!replace) return "kept";
    await existing.update({ type: "script", command });
    return "replaced";
  }

  const folder = await folderFor("Macro");
  await Macro.create({
    name: MACRO_NAME,
    type: "script",
    img: "icons/svg/sun.svg",
    command,
    folder: folder?.id ?? null,
    ownership: { default: levels().OBSERVER }
  });
  return "created";
}

function dialogContent() {
  const scene = findScene();
  const macro = findMacro();
  const state = (doc) => (doc ? "already in this world" : "will be created");
  return `
    <div style="display:flex;flex-direction:column;gap:8px">
      <p style="margin:0">Escape from Castle Mornwatch ${foundry.utils.escapeHTML(moduleVersion())}</p>
      <label style="display:flex;gap:6px;align-items:center">
        <input type="checkbox" name="scene" checked /> Scene "${SCENE_NAME}" (${state(scene)})
      </label>
      <label style="display:flex;gap:6px;align-items:center">
        <input type="checkbox" name="macro" checked /> Macro "${MACRO_NAME}" (${state(macro)})
      </label>
      <label style="display:flex;gap:6px;align-items:center">
        <input type="checkbox" name="replace" /> Replace existing copies (deletes your edits)
      </label>
    </div>`;
}

function readForm(root) {
  const get = (name) => root?.querySelector?.(`input[name="${name}"]`)?.checked === true;
  return { scene: get("scene"), macro: get("macro"), replace: get("replace") };
}

function ask() {
  return foundry.applications.api.DialogV2.wait({
    window: { title: "Import Castle Mornwatch" },
    position: { width: 480 },
    content: dialogContent(),
    buttons: [
      {
        action: "import",
        label: "Import",
        default: true,
        callback: (event, button, dialog) => readForm(button?.form ?? dialog?.element ?? dialog)
      },
      { action: "cancel", label: "Not now", callback: () => null }
    ],
    rejectClose: false
  });
}

async function runImport(choice = null) {
  if (!game.user.isGM) {
    ui.notifications.warn("Only a GM can import Castle Mornwatch.");
    return null;
  }

  choice ??= await ask();
  if (!choice) return null;

  const results = {};
  try {
    if (choice.scene) results.scene = await importScene(choice.replace);
    if (choice.macro) results.macro = await importMacro(choice.replace);
  } catch (err) {
    console.error(`${MODULE_ID} | import failed:`, err);
    ui.notifications.error(`Castle Mornwatch import failed: ${err.message}`);
    return null;
  }

  await game.settings.set(MODULE_ID, IMPORTED_KEY, moduleVersion());

  const parts = Object.entries(results).map(([k, v]) => `${k} ${v}`);
  ui.notifications.info(`Castle Mornwatch: ${parts.join(", ") || "nothing imported"}.`);
  return results;
}

Hooks.once("init", () => {
  game.settings.register(MODULE_ID, IMPORTED_KEY, {
    name: "Imported version",
    scope: "world",
    config: false,
    type: String,
    default: ""
  });
});

Hooks.once("ready", () => {
  game.castleMornwatch = {
    open: () => runImport(null),
    import: (choice) => runImport(choice ?? { scene: true, macro: true, replace: false })
  };

  if (!game.user.isGM) return;
  const activeGM = game.users?.activeGM;
  if (activeGM && activeGM.id !== game.user.id) return;
  if (game.settings.get(MODULE_ID, IMPORTED_KEY) === moduleVersion()) return;

  void runImport(null);
});
