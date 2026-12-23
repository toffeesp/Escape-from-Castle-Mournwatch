/* ============================================================================
   FOUNDRY VTT MODULE - Escape from Castle Mournwatch

   Imports the adventure content into the world: Castle Mournwatch and the
   Vault Seals puzzle macro (Part 1), plus the five Mournwatch Wood scenes and
   the Lantern Glade and Forest Trail macros (Part 2). The active GM is asked
   once per module version. Existing documents are kept unless the GM chooses
   to replace them.

   Content:
     Part 1  Castle Mournwatch (scene), Vault Seals (macro)
     Part 2  Mournwatch Wood — The Hunter's Gate, The Broken Bridge,
             The Tangled Hollow, The Lantern Glade, The Warden's Gate
             (scenes), Lantern Glade and Forest Trail (macros)
              Actors: encounter NPCs and creatures (actors/encounters.json)

   Console API (GM):
     game.castleMournwatch.open()     show the import dialog
     game.castleMournwatch.import({ scene: true, macro: true, actors: true, replace: false })
     game.castleMournwatch.import({ scene: ["lantern-glade"], macro: ["lantern-glade"], replace: true })

   Imported scenes default to Observer ownership so players can see an active
   adventure scene. The Vault Seals and Lantern Glade macros call
   game.castleMournwatch.setPuzzleDoor({ sceneId, puzzleId, open }), which lets
   a player's puzzle solve ask a connected GM client over the module socket to
   open or relock the flagged door wall (player-owned scenes cannot update
   walls directly).

   In the import() options, scene and macro accept a boolean (true = every
   item in that group) or an array of content keys, names or file paths.
   Dependencies are not resolved automatically: importing the Lantern Glade
   macro without its scene is allowed, but the puzzle needs the scene to open
   its thorn gate.

   Foundry v14+.
   ========================================================================== */

const MODULE_ID = "escape-from-castle-mournwatch";
const IMPORTED_KEY = "importedVersion";
const FOLDER_NAME = "Castle Mournwatch";
const SOCKET_EVENT = `module.${MODULE_ID}`;
const DOOR_REQUEST = "puzzle-door-request";
const DOOR_RESULT = "puzzle-door-result";
const DOOR_TIMEOUT_MS = 6000;

// Pending player door requests keyed by requestId, resolved when a GM replies.
const pendingDoorRequests = new Map();

const SCENES = [
  {
    key: "castle", part: 1, name: "Castle Mournwatch",
    file: "scenes/castle-mournwatch.json"
  },
  {
    key: "hunters-gate", part: 2, name: "Mournwatch Wood — The Hunter's Gate",
    file: "scenes/forest-hunters-gate.json"
  },
  {
    key: "broken-bridge", part: 2, name: "Mournwatch Wood — The Broken Bridge",
    file: "scenes/forest-broken-bridge.json"
  },
  {
    key: "tangled-hollow", part: 2, name: "Mournwatch Wood — The Tangled Hollow",
    file: "scenes/forest-tangled-hollow.json"
  },
  {
    key: "lantern-glade", part: 2, name: "Mournwatch Wood — The Lantern Glade",
    file: "scenes/forest-lantern-glade.json"
  },
  {
    key: "wardens-gate", part: 2, name: "Mournwatch Wood — The Warden's Gate",
    file: "scenes/forest-wardens-gate.json"
  }
];

const MACROS = [
  {
    key: "vault-seals", part: 1, name: "Vault Seals",
    file: "macros/vault-seals.js",
    aliases: ["Vault Seals", "vault-seals", "Seals of the Three Lights"],
    img: "icons/svg/sun.svg"
  },
  {
    key: "lantern-glade", part: 2, name: "Lantern Glade",
    file: "macros/lantern-glade.js",
    aliases: ["Lantern Glade", "lantern-glade", "The Lantern Glade"],
    img: "icons/svg/sun.svg"
  },
  {
    key: "forest-trail", part: 2, name: "Forest Trail",
    file: "macros/forest-trail.js",
    aliases: ["Forest Trail", "forest-trail", "Mournwatch Wood Trail"],
    img: "icons/svg/compass.svg"
  }
];

const ACTOR_FILE = "actors/encounters.json";

const levels = () => CONST.DOCUMENT_OWNERSHIP_LEVELS ?? { NONE: 0, LIMITED: 1, OBSERVER: 2, OWNER: 3 };
const normalize = (s) => String(s ?? "").toLowerCase().replace(/[^a-z0-9]/g, "");
const moduleVersion = () => game.modules.get(MODULE_ID)?.version ?? "";
const escapeText = (s) => {
  const e = foundry.utils?.escapeHTML;
  return e ? e(String(s ?? "")) : String(s ?? "");
};

async function fetchAsset(path, as = "text") {
  const url = new URL(`../${path}`, import.meta.url);
  url.searchParams.set("v", moduleVersion());
  const response = await fetch(url, { cache: "no-cache" });
  if (!response.ok) throw new Error(`${path}: HTTP ${response.status}`);
  return as === "json" ? response.json() : (await response.text()).replace(/\r\n/g, "\n");
}

function findSceneByName(name) {
  return game.scenes?.find?.((s) => s.name === name) ?? null;
}

function findMacro(item) {
  const all = game.macros?.contents ?? [];
  const names = [item.name, ...(item.aliases ?? [])].map(normalize);
  return all.find((m) => names.includes(normalize(m.name))) ?? null;
}

function selectedItems(items, selector) {
  if (selector === true) return [...items];
  if (!selector) return [];
  const wanted = new Set((Array.isArray(selector) ? selector : [selector]).map(normalize));
  return items.filter((item) =>
    [item.key, item.name, item.file, ...(item.aliases ?? [])].some((v) => wanted.has(normalize(v)))
  );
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

// Scene files are plain data. Ids, authors and stats are reassigned here so
// they import cleanly into any world.
function prepareScene(data, folder) {
  const scene = foundry.utils.deepClone(data);
  delete scene._id;
  delete scene._stats;
  scene.folder = folder?.id ?? null;
  // Scenes import visible to players (Observer) so an active adventure scene
  // is not a black canvas. The GM can raise or lower this per scene in the
  // scene's configuration afterwards.
  scene.ownership = { default: levels().OBSERVER };
  for (const d of scene.drawings ?? []) {
    delete d._id;
    d.author = game.user.id;
  }
  for (const key of ["walls", "lights", "tokens", "notes", "sounds", "templates", "tiles"]) {
    for (const doc of scene[key] ?? []) delete doc._id;
  }
  return scene;
}

async function importScene(item, replace) {
  const existing = findSceneByName(item.name);
  if (existing && !replace) return "kept";

  const data = await fetchAsset(item.file, "json");
  const folder = await folderFor("Scene");
  if (existing) await existing.delete();

  const scene = await Scene.create(prepareScene(data, folder));
  try {
    const thumb = await scene.createThumbnail();
    if (thumb?.thumb) await scene.update({ thumb: thumb.thumb });
  } catch (err) {
    console.warn(`${MODULE_ID} | thumbnail not created for "${item.name}":`, err);
  }
  return existing ? "replaced" : "created";
}

async function importMacro(item, replace) {
  const command = await fetchAsset(item.file);
  const existing = findMacro(item);

  if (existing) {
    if (!replace) return "kept";
    await existing.update({ type: "script", command });
    return "replaced";
  }

  const folder = await folderFor("Macro");
  await Macro.create({
    name: item.name,
    type: "script",
    img: item.img,
    command,
    folder: folder?.id ?? null,
    ownership: { default: levels().OBSERVER }
  });
  return "created";
}

function findActor(def) {
  return game.actors?.find?.((a) => a.name === def.name && a.type === def.type) ?? null;
}

function ownershipFor(def) {
  return def.playerVisible ? levels().LIMITED : levels().NONE;
}

async function importActors(replace, errors) {
  const defs = await fetchAsset(ACTOR_FILE, "json");
  const folder = await folderFor("Actor");
  const results = {};

  for (const def of defs) {
    try {
      const existing = findActor(def);
      if (existing) {
        if (!replace) {
          results[def.key] = "kept";
          continue;
        }
        await existing.update({ img: def.img, system: def.system, ownership: { default: ownershipFor(def) } });
        await existing.deleteEmbeddedDocuments("Item", existing.items.map((i) => i.id));
        if (def.items?.length) await existing.createEmbeddedDocuments("Item", def.items);
        results[def.key] = "replaced";
        continue;
      }
      await Actor.create({
        name: def.name,
        type: def.type,
        img: def.img,
        system: def.system,
        items: def.items ?? [],
        folder: folder?.id ?? null,
        ownership: { default: ownershipFor(def) }
      });
      results[def.key] = "created";
    } catch (err) {
      console.error(`${MODULE_ID} | actor "${def.name}" import failed:`, err);
      errors.push(`actor "${def.name}": ${err.message}`);
      results[def.key] = "failed";
    }
  }
  return results;
}

function statusOf(doc) {
  return doc ? "already in this world" : "will be created";
}

function dialogContent() {
  const row = (type, item, doc) => `
    <label style="display:flex;gap:6px;align-items:center">
      <input type="checkbox" name="${type}:${escapeText(item.key)}" checked />
      <span>${type === "scene" ? "Scene" : "Macro"} "${escapeText(item.name)}" <span style="opacity:.65">(${statusOf(doc)})</span></span>
    </label>`;
  const heading = (text) => `<div style="font-weight:700;font-size:.8em;text-transform:uppercase;letter-spacing:.06em;opacity:.65;margin-top:4px">${escapeText(text)}</div>`;

  const sceneRows = SCENES.map((s) => row("scene", s, findSceneByName(s.name))).join("");
  const macroRows = MACROS.map((m) => row("macro", m, findMacro(m))).join("");
  const actorRow = `
    <label style="display:flex;gap:6px;align-items:center">
      <input type="checkbox" name="actors" checked />
      <span>Actors: encounter NPCs and creatures (Castle and Mournwatch Wood stat blocks)</span>
    </label>`;

  return `
    <div style="display:flex;flex-direction:column;gap:6px;max-height:60vh;overflow:auto;padding-right:4px">
      <p style="margin:0">Escape from Castle Mournwatch ${escapeText(moduleVersion())}</p>
      <p style="margin:0;font-size:.9em;opacity:.8">Part 1 is the castle and Vault Seals. Part 2 adds the five Mournwatch Wood scenes, Lantern Glade and Forest Trail. Scenes import with Observer ownership for players; change it per scene if you want a scene hidden.</p>
      ${heading("Scenes")}
      ${sceneRows}
      ${heading("Macros")}
      ${macroRows}
      ${heading("Actors")}
      ${actorRow}
      <label style="display:flex;gap:6px;align-items:center;margin-top:6px">
        <input type="checkbox" name="replace" /> Replace existing copies (deletes your edits)
      </label>
    </div>`;
}

function readForm(root) {
  const checked = (name) => root?.querySelector?.(`input[name="${name}"]`)?.checked === true;
  return {
    scene: SCENES.filter((s) => checked(`scene:${s.key}`)).map((s) => s.key),
    macro: MACROS.filter((m) => checked(`macro:${m.key}`)).map((m) => m.key),
    actors: checked("actors"),
    replace: checked("replace")
  };
}

function ask() {
  return foundry.applications.api.DialogV2.wait({
    window: { title: "Import Castle Mournwatch" },
    position: { width: 520 },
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

function summarize(results) {
  const counts = {};
  for (const value of Object.values(results)) counts[value] = (counts[value] ?? 0) + 1;
  return Object.entries(counts).map(([key, n]) => `${n} ${key}`).join(", ");
}

async function runImport(choice = null) {
  if (!game.user.isGM) {
    ui.notifications.warn("Only a GM can import Castle Mournwatch.");
    return null;
  }

  choice ??= await ask();
  if (!choice) return null;

  const sceneItems = selectedItems(SCENES, choice.scene ?? false);
  const macroItems = selectedItems(MACROS, choice.macro ?? false);
  const replace = Boolean(choice.replace);
  const results = { scenes: {}, macros: {}, actors: {} };
  const errors = [];

  for (const item of sceneItems) {
    try {
      results.scenes[item.key] = await importScene(item, replace);
    } catch (err) {
      console.error(`${MODULE_ID} | scene "${item.name}" import failed:`, err);
      errors.push(`scene "${item.name}": ${err.message}`);
    }
  }
  for (const item of macroItems) {
    try {
      results.macros[item.key] = await importMacro(item, replace);
    } catch (err) {
      console.error(`${MODULE_ID} | macro "${item.name}" import failed:`, err);
      errors.push(`macro "${item.name}": ${err.message}`);
    }
  }

  if (choice.actors) {
    try {
      results.actors = await importActors(replace, errors);
    } catch (err) {
      console.error(`${MODULE_ID} | actors import failed:`, err);
      errors.push(`actors: ${err.message}`);
    }
  }

  if (!errors.length) await game.settings.set(MODULE_ID, IMPORTED_KEY, moduleVersion());

  const parts = [];
  if (Object.keys(results.scenes).length) parts.push(`scenes: ${summarize(results.scenes)}`);
  if (Object.keys(results.macros).length) parts.push(`macros: ${summarize(results.macros)}`);
  if (Object.keys(results.actors).length) parts.push(`actors: ${summarize(results.actors)}`);
  if (errors.length) {
    console.error(`${MODULE_ID} | import errors:`, errors);
    ui.notifications.error(`Castle Mournwatch import had ${errors.length} problem(s): ${errors[0]}`);
  }
  ui.notifications.info(`Castle Mournwatch: ${parts.join("; ") || (errors.length ? "nothing imported" : "nothing selected")}.`);
  results.errors = errors;
  return results;
}

/* ----------------------------- puzzle doors ------------------------------ */

// Players cannot update Wall documents even when they own the scene. The
// Vault Seals and Lantern Glade macros therefore call setPuzzleDoor(); a GM
// client performs the wall update (directly, or from a socket request sent by
// a player) and reports whether the door or gate actually opened.

function findScene(sceneId) {
  return game.scenes?.get?.(sceneId) ?? game.scenes?.find?.((s) => s.id === sceneId) ?? null;
}

function findPuzzleWall(scene, puzzleId) {
  const walls = scene.walls?.contents ?? Array.from(scene.walls ?? []);
  return walls.find((w) =>
    foundry.utils.getProperty(w ?? {}, `flags.${MODULE_ID}.puzzle`) === puzzleId
  ) ?? null;
}

async function updatePuzzleDoor({ sceneId, puzzleId, open }) {
  let scene = findScene(sceneId);
  let wall = scene ? findPuzzleWall(scene, puzzleId) : null;
  if (!wall) {
    for (const candidate of game.scenes ?? []) {
      const found = findPuzzleWall(candidate, puzzleId);
      if (found) {
        scene = candidate;
        wall = found;
        break;
      }
    }
  }
  if (!scene) throw new Error(`Scene ${sceneId} was not found.`);
  if (!wall) throw new Error(`The "${puzzleId}" door is not in any scene.`);
  await wall.update({
    door: 1,
    ds: open ? 1 : 2,
    [`flags.${MODULE_ID}.locked`]: !open,
    [`flags.${MODULE_ID}.unlocked`]: Boolean(open)
  });
  return { ok: true };
}

async function onDoorRequest(msg) {
  if (!game.user?.isGM) return;
  const { requestId, sceneId, puzzleId, open } = msg ?? {};
  if (!requestId || !sceneId || !puzzleId) return;
  let response = { ok: false, error: "The GM could not change the door." };
  try {
    await updatePuzzleDoor({ sceneId, puzzleId, open: Boolean(open) });
    response = { ok: true };
  } catch (err) {
    console.error(`${MODULE_ID} | puzzle door request failed:`, err);
    response.error = err?.message ?? String(err);
  }
  game.socket?.emit(SOCKET_EVENT, { type: DOOR_RESULT, requestId, ...response });
}

function requestDoor({ sceneId, puzzleId, open }) {
  const socket = game.socket;
  if (!socket) return Promise.resolve({ ok: false, error: "No socket connection." });
  const requestId = foundry.utils.randomID(16);
  return new Promise((resolve) => {
    const timer = setTimeout(() => {
      if (!pendingDoorRequests.delete(requestId)) return;
      resolve({ ok: false, error: "No GM client answered." });
    }, DOOR_TIMEOUT_MS);
    pendingDoorRequests.set(requestId, {
      resolve: (result) => {
        clearTimeout(timer);
        resolve(result);
      }
    });
    socket.emit(SOCKET_EVENT, {
      type: DOOR_REQUEST, requestId, sceneId, puzzleId, open: Boolean(open)
    });
  });
}

function onDoorResult(msg) {
  const pending = pendingDoorRequests.get(msg?.requestId);
  if (!pending) return;
  pendingDoorRequests.delete(msg.requestId);
  pending.resolve({ ok: Boolean(msg.ok), error: msg.error });
}

async function setPuzzleDoor({ sceneId, puzzleId, open }) {
  const state = Boolean(open);
  if (game.user?.isGM) {
    try {
      return await updatePuzzleDoor({ sceneId, puzzleId, open: state });
    } catch (err) {
      console.error(`${MODULE_ID} | could not change puzzle door:`, err);
      return { ok: false, error: err?.message ?? String(err) };
    }
  }
  return requestDoor({ sceneId, puzzleId, open: state });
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
  game.socket?.on(SOCKET_EVENT, (msg) => {
    if (msg?.type === DOOR_REQUEST) void onDoorRequest(msg);
    else if (msg?.type === DOOR_RESULT) onDoorResult(msg);
  });

  game.castleMournwatch = {
    open: () => runImport(null),
    import: (choice) => runImport(choice ?? { scene: true, macro: true, actors: true, replace: false }),
    setPuzzleDoor
  };

  if (!game.user.isGM) return;
  const activeGM = game.users?.activeGM;
  if (activeGM && activeGM.id !== game.user.id) return;
  if (game.settings.get(MODULE_ID, IMPORTED_KEY) === moduleVersion()) return;

  void runImport(null);
});
