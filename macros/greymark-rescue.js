/* ============================================================================
   FOUNDRY VTT MACRO \u2014 Greymark Rescue (Part 3 tracker)

   Companion tool for "Greymark \u2014 Under Siege". Run it from anywhere; on the
   Greymark scene it reads that scene's flags.escape-from-castle-mournwatch.
   greymark object and shows the five buildings, villagers saved, round pressure
   and the Necrotic Shard's status.

   Setup
     \u2022 The module imports this macro as a Script macro named "Greymark Rescue".
     \u2022 Give players Observer permission on the macro so they can run it.
     \u2022 The GM runs the macro once first. That creates the journal named in
       CFG.stateJournal ("Greymark Rescue \u2014 State") with Owner permission
       so players can read progress and the GM can update it.

   GM tools
     \u2022 Mark a building Saved (+villagers), Threatened, or Overrun (-villagers).
     \u2022 Mark Sister Maren safe or lost, and set the shard's status
       (Active / Destroyed / Consecrated).
     \u2022 Advance the round (shows which buildings are due to break through),
       or reset all progress (click twice to confirm).

   State lives in flags.world.greymarkRescue on the state journal and is shared
   by every client. Foundry v11 - v14.
   ========================================================================== */

(async () => {
  if (!game?.user) return;

  const CFG = {
    title: "Greymark \u2014 Rescue Tracker",
    width: 560,
    stateJournal: "Greymark Rescue \u2014 State",
    sceneName: "Greymark \u2014 Under Siege",
    totalVillagers: 12,
    buildings: [
      { id: "chapel", name: "Dawn Chapel", villagers: 2, breakRound: 4, lossRound: 6 },
      { id: "inn", name: "The Wayfarer Inn", villagers: 3, breakRound: 3, lossRound: 5 },
      { id: "mill", name: "Miller's Millhouse", villagers: 3, breakRound: 4, lossRound: 6 },
      { id: "forge", name: "Branik's Forge", villagers: 2, breakRound: 4, lossRound: 6 },
      { id: "hall", name: "Mayor's Hall", villagers: 2, breakRound: 6, lossRound: 8 }
    ],
    read: "The road drops into Greymark, a small way-village of timber and thatch. Smoke hangs low. " +
      "A black wagon lies shattered beside the square, green light pulsing from a cracked crystal among the corpses. " +
      "Villagers pound on doors and cry from windows as shambling figures drag themselves through the mud.",
    goal: "Save as many of the 12 villagers as possible and stop the zombies by destroying or consecrating the Necrotic Shard."
  };

  const FLAG_SCOPE = "world";
  const FLAG_KEY = "greymarkRescue";
  const FLAG_PATH = `flags.${FLAG_SCOPE}.${FLAG_KEY}`;
  const DIALOG_KEY = "__greymarkRescueDialog";
  const STYLE_ID = "wpn-greymark-rescue-styles";
  const MAP_SCOPE = "escape-from-castle-mournwatch";
  const mapFlag = (doc, key) => foundry.utils.getProperty(doc ?? {}, `flags.${MAP_SCOPE}.${key}`);

  // Prefer live scene flags so a Replace import updates building data.
  const sceneInfo = mapFlag(canvas.scene, "greymark");
  if (sceneInfo) {
    if (Array.isArray(sceneInfo.buildings) && sceneInfo.buildings.length) {
      CFG.buildings = sceneInfo.buildings.map((b) => ({
        id: b.id, name: b.name, villagers: Number(b.villagers) || 0,
        breakRound: Number(b.breakRound) || 0, lossRound: Number(b.lossRound) || 0
      }));
    }
    if (sceneInfo.totalVillagers) CFG.totalVillagers = Number(sceneInfo.totalVillagers);
  }
  const buildingIds = new Set(CFG.buildings.map((b) => b.id));

  const esc = (v) => {
    const s = String(v ?? "");
    const f = foundry.utils?.escapeHTML;
    return f ? f(s) : s.replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[c]);
  };

  /* -------------------------------- state --------------------------------- */

  function blankState() {
    const buildings = {};
    for (const b of CFG.buildings) buildings[b.id] = "threatened";
    return { buildings, maren: "safe", shard: "active", round: 0 };
  }

  function readState(journal) {
    const raw = journal?.getFlag?.(FLAG_SCOPE, FLAG_KEY);
    const st = blankState();
    if (raw && typeof raw === "object") {
      for (const id of buildingIds) {
        if (["threatened", "saved", "overrun"].includes(raw.buildings?.[id])) {
          st.buildings[id] = raw.buildings[id];
        }
      }
      if (["safe", "lost"].includes(raw.maren)) st.maren = raw.maren;
      if (["active", "destroyed", "consecrated"].includes(raw.shard)) st.shard = raw.shard;
      st.round = Math.max(0, Number(raw.round) || 0);
    }
    return st;
  }

  async function writeAll(st) {
    // Foundry v14 deep-merges flag updates; replace the whole value.
    const replace = foundry.data?.operators?.ForcedReplacement?.create;
    const update = replace
      ? { flags: { [FLAG_SCOPE]: { [FLAG_KEY]: replace(st) } } }
      : { [FLAG_PATH]: st };
    try {
      await journal.update(update);
    } catch (err) {
      console.warn("greymark-rescue | could not save rescue state:", err);
      ui.notifications.warn("The Greymark rescue progress could not be saved.");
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
      console.warn("greymark-rescue | could not create state journal:", err);
      return null;
    }
    return journal ?? null;
  }

  function state() {
    return current;
  }

  function stats(st) {
    let saved = 0;
    let lost = 0;
    for (const b of CFG.buildings) {
      if (st.buildings[b.id] === "saved") saved += b.villagers;
      if (st.buildings[b.id] === "overrun") lost += b.villagers;
    }
    return { saved, lost, pending: CFG.totalVillagers - saved - lost };
  }

  /* -------------------------------- styles --------------------------------- */

  const style = `
    .wpn-gr { display:flex; flex-direction:column; gap:10px; line-height:1.35;
      max-height:calc(100vh - 190px); overflow-y:auto; overflow-x:hidden;
      padding-right:4px; overscroll-behavior:contain; }
    .wpn-gr-body { display:flex; flex-direction:column; gap:10px; }
    .wpn-gr-sub { margin:0; font-size:.82em; text-transform:uppercase; letter-spacing:.08em; opacity:.65; }
    .wpn-gr-read { margin:0; font-size:.9em; font-style:italic; opacity:.86;
      border-left:3px solid rgba(0,0,0,.18); padding-left:8px; }
    .wpn-gr-goal { margin:0; font-size:.9em; }
    .wpn-gr-summary { display:flex; flex-wrap:wrap; gap:6px; align-items:center; font-size:.84em; }
    .wpn-gr-chip { padding:3px 8px; border-radius:4px; background:rgba(0,0,0,.06); }
    .wpn-gr-chip.is-saved { color:#1a7f37; background:rgba(26,127,55,.14); font-weight:700; }
    .wpn-gr-chip.is-lost { color:#b42318; background:rgba(180,35,24,.14); }
    .wpn-gr-chip.is-active { color:#a25b00; background:rgba(95,214,138,.18); font-weight:700; }
    .wpn-gr-list { display:flex; flex-direction:column; gap:6px; margin:0; padding:0; list-style:none; }
    .wpn-gr-row { display:flex; justify-content:space-between; gap:8px; align-items:center;
      padding:6px 8px; border-radius:4px; background:rgba(0,0,0,.045); }
    .wpn-gr-row.is-saved { background:rgba(26,127,55,.12); }
    .wpn-gr-row.is-overrun { background:rgba(180,35,24,.12); }
    .wpn-gr-name { font-weight:700; }
    .wpn-gr-detail { font-size:.78em; opacity:.7; display:block; }
    .wpn-gr-status { font-size:.76em; text-transform:uppercase; letter-spacing:.05em; opacity:.75; white-space:nowrap; }
    .wpn-gr-gm { display:flex; flex-direction:column; gap:8px; padding-top:8px;
      border-top:1px solid rgba(0,0,0,.15); }
    .wpn-gr-gm h4 { margin:0; font-size:.78em; text-transform:uppercase; letter-spacing:.08em; opacity:.65; }
    .wpn-gr-grid { display:grid; grid-template-columns:1fr 1fr; gap:6px; }
    .wpn-gr-buttons { display:flex; flex-wrap:wrap; gap:6px; }
    .wpn-gr-buttons button { flex:1 1 30%; margin:0; font-size:.82em; }
    .wpn-gr-buttons button.wpn-gr-danger { color:#b42318; }
    .wpn-gr-note { margin:0; font-size:.76em; opacity:.6; }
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

  const STATUS_LABEL = { threatened: "Threatened", saved: "Saved", overrun: "Overrun" };
  const SHARD_LABEL = { active: "Active", destroyed: "Destroyed", consecrated: "Consecrated" };

  function bodyMarkup() {
    const st = state();
    const s = stats(st);
    const score = s.saved <= 3 ? "grim survival" : s.saved <= 7 ? "hard-won rescue"
      : s.saved <= 11 ? "heroic" : "everyone saved";

    const rows = CFG.buildings.map((b) => {
      const status = st.buildings[b.id] ?? "threatened";
      const cls = status === "saved" ? " is-saved" : status === "overrun" ? " is-overrun" : "";
      return `<li class="wpn-gr-row${cls}">
        <span><span class="wpn-gr-name">${esc(b.name)}</span>
          <span class="wpn-gr-detail">${b.villagers} villager${b.villagers === 1 ? "" : "s"} &middot; break round ${b.breakRound}, loss round ${b.lossRound}</span></span>
        <span class="wpn-gr-status">${esc(STATUS_LABEL[status] ?? status)}</span>
      </li>`;
    }).join("");

    let gmHtml = "";
    if (game.user.isGM) {
      const buildingButtons = CFG.buildings.map((b) => `
        <div style="display:flex;flex-direction:column;gap:4px">
          <div style="font-size:.8em;font-weight:700">${esc(b.name)}</div>
          <div class="wpn-gr-buttons">
            <button type="button" data-cmd="building" data-id="${esc(b.id)}" data-status="saved">Save +${b.villagers}</button>
            <button type="button" data-cmd="building" data-id="${esc(b.id)}" data-status="threatened">Threaten</button>
            <button type="button" data-cmd="building" data-id="${esc(b.id)}" data-status="overrun" class="wpn-gr-danger">Overrun</button>
          </div>
        </div>`).join("");

      const shardButtons = ["active", "destroyed", "consecrated"].map((v) =>
        `<button type="button" data-cmd="shard" data-status="${v}">Shard: ${esc(SHARD_LABEL[v])}</button>`
      ).join("");

      const due = CFG.buildings
        .filter((b) => st.buildings[b.id] === "threatened" && st.round >= b.breakRound && st.round < b.lossRound)
        .map((b) => b.name);
      const lost = CFG.buildings
        .filter((b) => st.buildings[b.id] === "threatened" && st.round >= b.lossRound)
        .map((b) => b.name);

      gmHtml = `
        <div class="wpn-gr-gm">
          <h4>GM tools</h4>
          <div class="wpn-gr-summary">
            <span class="wpn-gr-chip">Round ${st.round}</span>
            <span class="wpn-gr-chip">Sister Maren: ${st.maren === "safe" ? "safe" : "lost"}</span>
          </div>
          ${due.length ? `<p class="wpn-gr-goal"><strong>Due to break through:</strong> ${esc(due.join(", "))}</p>` : ""}
          ${lost.length ? `<p class="wpn-gr-goal"><strong>Villagers endangered:</strong> ${esc(lost.join(", "))}</p>` : ""}
          <div class="wpn-gr-grid">${buildingButtons}</div>
          <div class="wpn-gr-buttons">
            <button type="button" data-cmd="maren">${st.maren === "safe" ? "Mark Maren lost" : "Mark Maren safe"}</button>
            <button type="button" data-cmd="round">Advance round</button>
          </div>
          <div class="wpn-gr-buttons">${shardButtons}</div>
          <div class="wpn-gr-buttons">
            <button type="button" data-cmd="clear" class="wpn-gr-danger">Reset all progress</button>
          </div>
          <p class="wpn-gr-note">Progress is stored on the journal "${esc(CFG.stateJournal)}". Shard destroyed or consecrated collapses every zombie at the end of the round.</p>
        </div>`;
    }

    return `
      <p class="wpn-gr-sub">Part 3 rescue tracker \u2014 ${esc(sceneInfo?.sceneName ?? CFG.sceneName)}</p>
      <p class="wpn-gr-read">${esc(CFG.read)}</p>
      <p class="wpn-gr-goal"><strong>Goal:</strong> ${esc(CFG.goal)}</p>
      <div class="wpn-gr-summary">
        <span class="wpn-gr-chip is-saved">${s.saved} of ${CFG.totalVillagers} saved</span>
        <span class="wpn-gr-chip is-lost">${s.lost} lost</span>
        <span class="wpn-gr-chip">${s.pending} still threatened</span>
        <span class="wpn-gr-chip${st.shard !== "active" ? " is-saved" : " is-active"}">Shard: ${esc(SHARD_LABEL[st.shard] ?? st.shard)}</span>
        <span class="wpn-gr-chip">${esc(score)}</span>
      </div>
      <ul class="wpn-gr-list">${rows}</ul>
      ${gmHtml}`;
  }

  function markup() {
    return `<div class="wpn-gr"><div class="wpn-gr-body">${bodyMarkup()}</div></div>`;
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
    const body = find(root, ".wpn-gr-body");
    if (body) {
      body.innerHTML = bodyMarkup();
    } else if (root && typeof root.innerHTML === "string") {
      root.innerHTML = markup();
    }
  }

  function askConfirmReset(root) {
    const container = find(root, ".wpn-gr");
    if (!container) return true;
    if (container.dataset.confirm === "1") {
      delete container.dataset.confirm;
      return true;
    }
    container.dataset.confirm = "1";
    const btn = find(root, '[data-cmd="clear"]');
    if (btn) btn.textContent = "Click again to reset all progress";
    return false;
  }

  async function apply(cmd, ds) {
    const next = { ...current, buildings: { ...current.buildings } };
    if (cmd === "building" && buildingIds.has(ds.id)) {
      next.buildings[ds.id] = ds.status;
    } else if (cmd === "shard") {
      next.shard = ds.status;
    } else if (cmd === "maren") {
      next.maren = next.maren === "safe" ? "lost" : "safe";
    } else if (cmd === "round") {
      next.round = next.round + 1;
    } else if (cmd === "clear") {
      Object.assign(next, blankState());
    } else {
      return;
    }
    current = next;
    await writeAll(current);
  }

  function bind(root) {
    const container = find(root, ".wpn-gr");
    if (!container || container.dataset.bound === "1") return;
    container.dataset.bound = "1";

    container.addEventListener("click", (event) => {
      const btn = event.target?.closest?.("[data-cmd]");
      if (!btn || !game.user.isGM) return;
      const cmd = btn.dataset.cmd;
      if (cmd === "clear" && !askConfirmReset(root)) return;
      event.preventDefault();
      void apply(cmd, btn.dataset).then(() => refresh(root));
    });
  }

  /* --------------------------------- dialog --------------------------------- */

  const journal = await getJournal();

  if (!journal) {
    return ui.notifications.warn(
      "The Greymark Rescue tracker is not ready. Ask the GM to run the Greymark Rescue macro once."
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

  async function openTracker() {
    installStyle(style);

    const previous = game[DIALOG_KEY];
    if (previous && typeof previous.close === "function") {
      try {
        await previous.close();
      } catch (err) {
        console.debug("greymark-rescue | could not close old window:", err);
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
      const wasConfirm = find(rootEl, ".wpn-gr")?.dataset?.confirm === "1";
      current = readState(doc);
      refresh(rootEl);
      if (wasConfirm) {
        const container = find(rootEl, ".wpn-gr");
        if (container) container.dataset.confirm = "0";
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
        classes: ["wpn-greymark-rescue"],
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
      ui.notifications.error("The Greymark Rescue tracker needs a Dialog API; none is available here.");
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
      classes: ["dialog", "wpn-greymark-rescue"],
      width: CFG.width
    });

    game[DIALOG_KEY] = dialog;
    dialog.render(true);
  }

  await openTracker();
})();
