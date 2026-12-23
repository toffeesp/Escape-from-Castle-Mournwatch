/* ============================================================================
   FOUNDRY VTT MACRO — Forest Trail (Part 2 tracker)

   Companion tool for the five Mournwatch Wood scenes. Run it from anywhere; on
   a forest scene it reads that scene's flags.escape-from-castle-mournwatch.
   forestTrail object and shows the stage, read-aloud text, goal and progress.

   Setup
     • The module imports this macro as a Script macro named "Forest Trail".
     • Give players Observer permission on the macro so they can run it.
     • The GM runs the macro once first. That creates the journal named in
       CFG.stateJournal ("Forest Trail — State") with Owner permission so
       players can read progress and the GM can update it.
     • The lantern sigil is read from the "Lantern Glade — State" journal
       (owned by the Lantern Glade macro). It shows "Warden's Favor earned"
       once the lantern puzzle is solved.

   GM tools
     • Mark this stage complete / Reopen this stage (saved in world flags on
       the state journal under flags.world.forestTrail.completed).
     • Go to the next or previous scene.
     • On The Warden's Gate scene: open the locked Warden's Gate door wall
       (flag wardenGate).
     • Clear all progress (click twice to confirm).

   State lives in flags.world.forestTrail on the state journal and is shared
   by every client. Foundry v11 - v14.
   ========================================================================== */

(async () => {
  if (!game?.user) return;

  const CFG = {
    title: "Mournwatch Wood — Forest Trail",
    width: 540,
    stateJournal: "Forest Trail — State",
    lanternJournal: "Lantern Glade — State",
    totalStages: 5,
    stages: [
      { id: "hunters-gate", order: 1, title: "The Hunter's Gate", short: "Hunter's Gate", scene: "Mournwatch Wood — The Hunter's Gate" },
      { id: "broken-bridge", order: 2, title: "The Broken Bridge", short: "Broken Bridge", scene: "Mournwatch Wood — The Broken Bridge" },
      { id: "tangled-hollow", order: 3, title: "The Tangled Hollow", short: "Tangled Hollow", scene: "Mournwatch Wood — The Tangled Hollow" },
      { id: "lantern-glade", order: 4, title: "The Lantern Glade", short: "Lantern Glade", scene: "Mournwatch Wood — The Lantern Glade" },
      { id: "wardens-gate", order: 5, title: "The Warden's Gate", short: "Warden's Gate", scene: "Mournwatch Wood — The Warden's Gate" }
    ]
  };

  const FLAG_SCOPE = "world";
  const FLAG_KEY = "forestTrail";
  const FLAG_PATH = `flags.${FLAG_SCOPE}.${FLAG_KEY}`;
  const DIALOG_KEY = "__forestTrailDialog";
  const STYLE_ID = "wpn-forest-trail-styles";

  // Map flags live under the module id. getProperty never throws when the
  // module is inactive, unlike getFlag.
  const MAP_SCOPE = "escape-from-castle-mournwatch";
  const mapFlag = (doc, key) => foundry.utils.getProperty(doc ?? {}, `flags.${MAP_SCOPE}.${key}`);

  const stageIds = new Set(CFG.stages.map((s) => s.id));
  const rawStage = mapFlag(canvas.scene, "forestTrail");
  const currentStage = rawStage && stageIds.has(rawStage.id) ? rawStage : null;

  const esc = (v) => {
    const s = String(v ?? "");
    const f = foundry.utils?.escapeHTML;
    return f
      ? f(s)
      : s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  };

  const formatText = (v) => esc(v).replace(/\r?\n/g, "<br>");

  /* -------------------------------- state --------------------------------- */

  function blankState() {
    return { completed: {} };
  }

  function readState(journal) {
    const raw = journal?.getFlag?.(FLAG_SCOPE, FLAG_KEY);
    const completed = {};
    if (raw && raw.completed && typeof raw.completed === "object") {
      for (const id of stageIds) {
        if (raw.completed[id]) completed[id] = true;
      }
    }
    return { completed };
  }

  async function writeAll(st) {
    // Foundry v14 deep-merges flag updates, so writing {completed:{}} over
    // {completed:{stage:true}} leaves the old key behind. Use the ForcedReplacement
    // constructor (v14+) to replace the whole flag value; older Foundry keeps the
    // plain update.
    const replace = foundry.data?.operators?.ForcedReplacement?.create;
    const update = replace
      ? { flags: { [FLAG_SCOPE]: { [FLAG_KEY]: replace(st) } } }
      : { [FLAG_PATH]: st };
    try {
      await journal.update(update);
    } catch (err) {
      console.warn("forest-trail | could not save trail progress:", err);
      ui.notifications.warn("The Forest Trail progress could not be saved.");
    }
  }

  async function getJournal() {
    let journal = game.journal?.getName?.(CFG.stateJournal) ?? null;
    if (journal || !game.user.isGM) return journal;

    try {
      journal = await JournalEntry.create({
        name: CFG.stateJournal,
        ownership: { default: CONST.DOCUMENT_OWNERSHIP_LEVELS.OWNER },
        flags: { [FLAG_SCOPE]: { [FLAG_KEY]: blankState() } }
      });
    } catch (err) {
      console.warn("forest-trail | could not create state journal:", err);
      return null;
    }
    return journal ?? null;
  }

  function favorEarned() {
    try {
      const journal = game.journal?.getName?.(CFG.lanternJournal) ?? null;
      const raw = journal?.getFlag?.(FLAG_SCOPE, "lanternGlade");
      return Boolean(raw?.solved);
    } catch (err) {
      return false;
    }
  }

  function findScene(name) {
    if (!name) return null;
    return game.scenes?.getName?.(name)
      ?? (game.scenes?.contents ?? []).find((s) => s.name === name)
      ?? null;
  }

  /* ------------------------------ GM actions ------------------------------- */

  function askConfirmReset(root) {
    const container = find(root, ".wpn-ft");
    if (!container) return true;
    if (container.dataset.confirm === "1") {
      delete container.dataset.confirm;
      return true;
    }
    container.dataset.confirm = "1";
    const btn = find(root, '[data-cmd="clear"]');
    if (btn) btn.textContent = "Click again to clear all progress";
    return false;
  }

  async function toggleComplete(root) {
    if (!game.user.isGM || !currentStage) return;
    current = readState(journal);
    const id = currentStage.id;
    if (current.completed[id]) {
      delete current.completed[id];
    } else {
      current.completed[id] = true;
    }
    await writeAll(current);
    refresh(root);
    const done = Boolean(current.completed[id]);
    ui.notifications.info(done
      ? `Forest Trail: ${currentStage.title} marked complete.`
      : `Forest Trail: ${currentStage.title} reopened.`);
  }

  async function clearProgress(root) {
    if (!game.user.isGM) return;
    current = blankState();
    await writeAll(current);
    refresh(root);
    ui.notifications.info("Forest Trail: all progress cleared.");
  }

  async function openWardenGate() {
    if (!game.user.isGM) return false;
    const walls = canvas.scene?.walls?.contents ?? Array.from(canvas.scene?.walls ?? []);
    const wall = walls.find((w) => mapFlag(w, "wardenGate"));
    if (!wall) {
      ui.notifications.warn("No Warden's Gate door wall was found in this scene.");
      return false;
    }

    try {
      await wall.update({
        door: 1,
        ds: 1,
        [`flags.${MAP_SCOPE}.locked`]: false,
        [`flags.${MAP_SCOPE}.unlocked`]: true
      });
      ui.notifications.info("The Warden's Gate swings open.");
      try {
        await ChatMessage.create({
          content: "<p><em>The Warden's Gate swings open.</em></p>",
          speaker: ChatMessage.getSpeaker({ alias: "The Warden's Gate" })
        });
      } catch (err) {
        console.debug("forest-trail | could not post gate chat card:", err);
      }
      return true;
    } catch (err) {
      console.warn("forest-trail | could not open the Warden's Gate:", err);
      ui.notifications.error("Could not open the Warden's Gate.");
      return false;
    }
  }

  async function goScene(sceneName) {
    const scene = findScene(sceneName);
    if (!scene) {
      ui.notifications.warn(`Scene "${sceneName}" is not in this world. Import it from the Castle Mournwatch dialog.`);
      return false;
    }

    try {
      if (typeof scene.activate === "function") {
        await scene.activate();
      } else if (typeof scene.view === "function") {
        await scene.view();
      } else {
        ui.notifications.warn("This Foundry version does not expose a scene view method.");
        return false;
      }
    } catch (err) {
      console.warn("forest-trail | could not open scene:", err);
      ui.notifications.error(`Could not open scene "${sceneName}".`);
      return false;
    }

    const dlg = game[DIALOG_KEY];
    if (dlg && typeof dlg.close === "function") {
      try {
        await dlg.close();
      } catch (err) {
        console.debug("forest-trail | could not close window after travel:", err);
      }
    }
    return true;
  }

  /* -------------------------------- styles --------------------------------- */

  const style = `
    .wpn-ft { display:flex; flex-direction:column; gap:10px; line-height:1.35; }
    .wpn-ft-body { display:flex; flex-direction:column; gap:10px; }
    .wpn-ft-sub { margin:0; font-size:.82em; text-transform:uppercase; letter-spacing:.08em; opacity:.65; }
    .wpn-ft-progress { display:flex; align-items:center; gap:6px; }
    .wpn-ft-pip {
      width:28px; height:28px; border-radius:50%; box-sizing:border-box;
      display:flex; align-items:center; justify-content:center;
      font-size:.82em; font-weight:700; border:1px solid rgba(0,0,0,.3);
      background:rgba(0,0,0,.05); opacity:.75; flex:0 0 auto;
    }
    .wpn-ft-pip.is-done { background:rgba(26,127,55,.2); border-color:rgba(26,127,55,.6); color:#1a7f37; opacity:1; }
    .wpn-ft-pip.is-current { box-shadow:0 0 0 2px rgba(201,162,74,.75); opacity:1; }
    .wpn-ft-pip-label { font-size:.78em; opacity:.68; margin-left:4px; }
    .wpn-ft-stage h3 { margin:0 0 4px; font-size:1.05em; }
    .wpn-ft-done { margin-left:6px; font-size:.72em; color:#1a7f37; text-transform:uppercase; letter-spacing:.06em; }
    .wpn-ft-read {
      margin:0; font-size:.9em; font-style:italic; opacity:.86;
      border-left:3px solid rgba(0,0,0,.18); padding-left:8px;
    }
    .wpn-ft-goal { margin:0; font-size:.9em; }
    .wpn-ft-nav { margin:0; font-size:.8em; opacity:.68; }
    .wpn-ft-favor {
      margin:0; padding:5px 8px; border-radius:5px; font-size:.84em;
      background:rgba(0,0,0,.045);
    }
    .wpn-ft-favor.is-on { color:#1a7f37; background:rgba(26,127,55,.13); font-weight:700; }
    .wpn-ft-gm {
      display:flex; flex-direction:column; gap:8px; padding-top:8px;
      border-top:1px solid rgba(0,0,0,.15);
    }
    .wpn-ft-gm h4 {
      margin:0; font-size:.78em; text-transform:uppercase; letter-spacing:.08em; opacity:.65;
    }
    .wpn-ft-notes { font-size:.86em; }
    .wpn-ft-notes summary { cursor:pointer; opacity:.85; }
    .wpn-ft-notes p { margin:6px 0 0; line-height:1.35; }
    .wpn-ft-buttons { display:flex; flex-wrap:wrap; gap:6px; }
    .wpn-ft-buttons button { flex:1 1 44%; margin:0; }
    .wpn-ft-buttons button.wpn-ft-danger { color:#b42318; }
    .wpn-ft-note { margin:0; font-size:.76em; opacity:.6; }
  `;

  function installStyle(css) {
    let tag = document.getElementById(STYLE_ID);
    if (!tag) {
      tag = document.createElement("style");
      tag.id = STYLE_ID;
      document.head.appendChild(tag);
    }
    if (tag.textContent !== css) tag.textContent = css;
  }

  /* -------------------------------- markup --------------------------------- */

  function bodyMarkup() {
    const st = state();
    const favor = favorEarned();

    const pips = CFG.stages.map((s) => {
      const done = Boolean(st.completed[s.id]);
      const cur = currentStage?.id === s.id;
      const cls = ["wpn-ft-pip", done ? "is-done" : "", cur ? "is-current" : ""].filter(Boolean).join(" ");
      return `<span class="${cls}" title="${esc(s.title)}">${done ? "✓" : s.order}</span>`;
    }).join("");

    let stageHtml;
    if (currentStage) {
      const done = Boolean(st.completed[currentStage.id]);
      const nav = [];
      if (currentStage.prevLabel) nav.push(`← ${esc(currentStage.prevLabel)}`);
      if (currentStage.nextLabel) nav.push(`${esc(currentStage.nextLabel)} →`);
      stageHtml = `
        <div class="wpn-ft-stage">
          <h3>Stage ${esc(currentStage.order)} of ${CFG.totalStages}: ${esc(currentStage.title)}${done ? ' <span class="wpn-ft-done">✓ complete</span>' : ""}</h3>
          <p class="wpn-ft-read">${esc(currentStage.read)}</p>
          <p class="wpn-ft-goal"><strong>Goal:</strong> ${esc(currentStage.goal)}</p>
          ${nav.length ? `<p class="wpn-ft-nav">${nav.join(" &nbsp;·&nbsp; ")}</p>` : ""}
        </div>`;
    } else {
      stageHtml = `<p class="wpn-ft-read">You are not standing on the Mournwatch Wood trail. Part 2 begins south of Castle Mournwatch and runs through five linked clearings, from The Hunter's Gate to the Warden's Gate.</p>`;
    }

    const favorHtml = `<p class="wpn-ft-favor${favor ? " is-on" : ""}">${favor
      ? "Lantern sigil lit — the party has earned the Warden's Favor."
      : "Lantern sigil not yet lit — the Warden's Favor has not been earned."}</p>`;

    let gmHtml = "";
    if (game.user.isGM) {
      const buttons = [];
      if (currentStage) {
        const done = Boolean(st.completed[currentStage.id]);
        buttons.push(`<button type="button" data-cmd="toggle-complete">${done ? "Reopen this stage" : "Mark stage complete"}</button>`);
        if (currentStage.next) {
          buttons.push(`<button type="button" data-cmd="go" data-scene="${esc(currentStage.next)}">Go to ${esc(currentStage.nextLabel || currentStage.next)}</button>`);
        }
        if (currentStage.prev) {
          buttons.push(`<button type="button" data-cmd="go" data-scene="${esc(currentStage.prev)}">Back to ${esc(currentStage.prevLabel || currentStage.prev)}</button>`);
        }
        if (currentStage.id === "wardens-gate") {
          buttons.push(`<button type="button" data-cmd="open-gate">Open the Warden's Gate</button>`);
        }
      } else {
        const first = CFG.stages[0];
        buttons.push(`<button type="button" data-cmd="go" data-scene="${esc(first.scene)}">Go to ${esc(first.scene)}</button>`);
      }
      buttons.push(`<button type="button" data-cmd="clear" class="wpn-ft-danger">Clear all progress</button>`);

      gmHtml = `
        <div class="wpn-ft-gm">
          <h4>GM tools</h4>
          ${currentStage ? `<details class="wpn-ft-notes"><summary>GM notes for this stage</summary><p>${formatText(currentStage.gm)}</p></details>` : ""}
          <div class="wpn-ft-buttons">${buttons.join("")}</div>
          <p class="wpn-ft-note">Progress is stored on the journal "${esc(CFG.stateJournal)}". Marking stages is optional bookkeeping.</p>
        </div>`;
    }

    return `
      <p class="wpn-ft-sub">Part 2 trail tracker — Mournwatch Wood</p>
      <div class="wpn-ft-progress" title="Trail progress">${pips}<span class="wpn-ft-pip-label">${Object.keys(st.completed).length} of ${CFG.totalStages} complete</span></div>
      ${stageHtml}
      ${favorHtml}
      ${gmHtml}`;
  }

  function markup() {
    return `<div class="wpn-ft"><div class="wpn-ft-body">${bodyMarkup()}</div></div>`;
  }

  /* ------------------------------ interaction ------------------------------ */

  function find(root, selector) {
    if (!root) return null;
    if (typeof root.querySelector === "function") return root.querySelector(selector);
    return root.find?.(selector)?.[0] ?? null;
  }

  function toElement(root) {
    if (!root) return null;
    if (typeof root.querySelector === "function") return root;
    return root[0] ?? null;
  }

  function refresh(root) {
    const body = find(root, ".wpn-ft-body");
    if (body) {
      body.innerHTML = bodyMarkup();
    } else if (root && typeof root.innerHTML === "string") {
      root.innerHTML = markup();
    }
  }

  function bind(root) {
    const container = find(root, ".wpn-ft");
    if (!container || container.dataset.bound === "1") return;
    container.dataset.bound = "1";

    container.addEventListener("click", (event) => {
      const btn = event.target?.closest?.("[data-cmd]");
      if (!btn) return;
      const cmd = btn.dataset.cmd;

      if (cmd === "go") {
        event.preventDefault();
        void goScene(btn.dataset.scene);
        return;
      }
      if (!game.user.isGM) return;

      if (cmd === "toggle-complete") {
        event.preventDefault();
        void toggleComplete(root);
        return;
      }
      if (cmd === "open-gate") {
        event.preventDefault();
        void openWardenGate();
        return;
      }
      if (cmd === "clear") {
        event.preventDefault();
        if (askConfirmReset(root)) void clearProgress(root);
        return;
      }
    });
  }

  /* --------------------------------- dialog --------------------------------- */

  const journal = await getJournal();

  if (!journal) {
    return ui.notifications.warn(
      "The Forest Trail tracker is not ready. Ask the GM to run the Forest Trail macro once."
    );
  }
  if (!journal.isOwner) {
    return ui.notifications.warn(
      `Ask the GM to give players permission on the journal "${CFG.stateJournal}".`
    );
  }

  let current = readState(journal);
  if (game.user.isGM && !journal.getFlag(FLAG_SCOPE, FLAG_KEY)) {
    await writeAll(current);
  }

  function state() {
    return current;
  }

  async function openTracker() {
    installStyle(style);

    const previous = game[DIALOG_KEY];
    if (previous && typeof previous.close === "function") {
      try {
        await previous.close();
      } catch (err) {
        console.debug("forest-trail | could not close old window:", err);
      }
    }

    let rootEl = null;
    let hookId = null;
    let closeHook = null;
    let dialog = null;

    hookId = Hooks.on("updateJournalEntry", (doc, changes) => {
      if (doc.id !== journal.id || !rootEl) return;
      const flags = changes?.flags?.[FLAG_SCOPE];
      if (!flags || !(FLAG_KEY in flags)) return;
      const wasConfirm = find(rootEl, ".wpn-ft")?.dataset?.confirm === "1";
      current = readState(doc);
      refresh(rootEl);
      if (wasConfirm) {
        // keep the pending clear confirmation state across unrelated updates
        const container = find(rootEl, ".wpn-ft");
        if (container) {
          container.dataset.confirm = "0";
        }
      }
    });

    let cleaned = false;
    const cleanup = () => {
      if (cleaned) return;
      cleaned = true;
      if (hookId !== null) Hooks.off("updateJournalEntry", hookId);
      if (closeHook !== null) Hooks.off("closeDialogV2", closeHook);
      if (game[DIALOG_KEY] === dialog) game[DIALOG_KEY] = null;
    };

    const DialogV2 = foundry.applications?.api?.DialogV2;

    if (DialogV2) {
      dialog = new DialogV2({
        window: { title: CFG.title },
        classes: ["wpn-forest-trail"],
        position: { width: CFG.width },
        content: markup(),
        buttons: [{ action: "close", label: "Close", default: true }]
      });

      dialog.addEventListener?.("close", cleanup, { once: true });
      closeHook = Hooks.on("closeDialogV2", (app) => {
        if (app === dialog) cleanup();
      });

      game[DIALOG_KEY] = dialog;
      await dialog.render({ force: true });
      rootEl = dialog.element;
      bind(rootEl);
      return;
    }

    if (typeof Dialog !== "function") {
      cleanup();
      ui.notifications.error("The Forest Trail tracker needs a Dialog API; none is available here.");
      return;
    }

    dialog = new Dialog({
      title: CFG.title,
      content: markup(),
      buttons: { close: { label: "Close" } },
      default: "close",
      render: (root) => {
        rootEl = toElement(root);
        bind(rootEl);
      },
      close: cleanup
    }, {
      classes: ["dialog", "wpn-forest-trail"],
      width: CFG.width
    });

    game[DIALOG_KEY] = dialog;
    dialog.render(true);
  }

  await openTracker();
})();
