/* ============================================================================
   FOUNDRY VTT MACRO \u2014 Shadowfen Boss Battle (Part 4 tracker)

   Companion tool for "Shadowfen \u2014 The Grand Wizard's Sanctum". Run it from
   anywhere; on the sanctum scene it reads that scene's
   flags.escape-from-castle-mournwatch.shadowfen object and shows the Grand
   Wizard's phase, the four rune-circle Acolytes, Soul Ward, the round and the
   Zombies risen from the crypt niches.

   Setup
     \u2022 The module imports this macro as a Script macro named "Shadowfen Boss Battle".
     \u2022 Give players Observer permission on the macro so they can run it.
     \u2022 The GM runs the macro once first. That creates the journal named in
       CFG.stateJournal ("Shadowfen Boss Battle \u2014 State") with Owner permission
       so players can read progress and the GM can update it.

   GM tools
     \u2022 Set the Grand Wizard's phase (Grand Wizard / Umbral Form / Defeated).
     \u2022 Mark each of the four Acolytes Chanting or Silent (kill, shove, flee or attack).
     \u2022 End round: advances the round and, while 2+ Acolytes chant and the Grand
       Wizard lives, raises one Zombie in a free crypt niche (max 4). \u00b11 buttons
       adjust the risen count by hand.
     \u2022 Reset all progress (click twice to confirm).

   Soul Ward is derived, never stored: it is active while at least 2 Acolytes
   are Chanting and the Grand Wizard is not Defeated. State lives in
   flags.world.shadowfenBoss on the state journal and is shared by every
   client. Foundry v11 - v14.
   ========================================================================== */

(async () => {
  if (!game?.user) return;

  const CFG = {
    title: "Shadowfen Boss Battle",
    width: 580,
    stateJournal: "Shadowfen Boss Battle \u2014 State",
    sceneName: "Shadowfen \u2014 The Grand Wizard's Sanctum",
    acolytes: [
      { id: "nw", name: "Acolyte \u2014 NW rune circle", short: "NW", x: 1000, y: 850 },
      { id: "ne", name: "Acolyte \u2014 NE rune circle", short: "NE", x: 1500, y: 850 },
      { id: "sw", name: "Acolyte \u2014 SW rune circle", short: "SW", x: 1000, y: 1350 },
      { id: "se", name: "Acolyte \u2014 SE rune circle", short: "SE", x: 1500, y: 1350 }
    ],
    maxRaised: 4,
    minChanters: 2,
    umbralHp: 49,
    initialZombies: 4,
    read: "The black doors of the sanctum open on a hall of obsidian and emerald fire. Six pillars march toward a tiered dais " +
      "where the Grand Wizard of Shadowfen waits before a throne of glass. On the floor a vast ritual circle crawls with green " +
      "light. Four hooded Acolytes stand at rune circles around it, chanting in a hiss that echoes off the stone.",
    goal: "Defeat the Grand Wizard of Shadowfen. Break the Acolytes' chorus to end his Soul Ward and stop the dead rising."
  };

  const FLAG_SCOPE = "world";
  const FLAG_KEY = "shadowfenBoss";
  const FLAG_PATH = `flags.${FLAG_SCOPE}.${FLAG_KEY}`;
  const DIALOG_KEY = "__shadowfenBossBattleDialog";
  const STYLE_ID = "wpn-shadowfen-boss-styles";
  const MAP_SCOPE = "escape-from-castle-mournwatch";
  const mapFlag = (doc, key) => foundry.utils.getProperty(doc ?? {}, `flags.${MAP_SCOPE}.${key}`);

  // Prefer live scene flags so a Replace import updates the rune circle data.
  const sceneInfo = mapFlag(canvas?.scene, "shadowfen")
    ?? mapFlag(game.scenes?.getName?.(CFG.sceneName), "shadowfen");
  if (sceneInfo) {
    if (Array.isArray(sceneInfo.acolytes) && sceneInfo.acolytes.length) {
      CFG.acolytes = sceneInfo.acolytes.map((a) => ({
        id: String(a.id ?? ""), name: String(a.name ?? a.id ?? "Acolyte"),
        short: String(a.short ?? (a.name ?? a.id ?? "?").split(" ")[0] ?? a.id ?? "?"),
        x: Number(a.x) || 0, y: Number(a.y) || 0
      }));
    }
    if (sceneInfo.zombies && Number(sceneInfo.zombies.maxRaised) > 0) {
      CFG.maxRaised = Number(sceneInfo.zombies.maxRaised);
    }
    if (sceneInfo.zombies && Number(sceneInfo.zombies.initial) >= 0) {
      CFG.initialZombies = Number(sceneInfo.zombies.initial);
    }
    if (sceneInfo.ward && Number(sceneInfo.ward.minChanters) > 0) {
      CFG.minChanters = Number(sceneInfo.ward.minChanters);
    }
    if (sceneInfo.boss && Number(sceneInfo.boss.umbralHp) > 0) {
      CFG.umbralHp = Number(sceneInfo.boss.umbralHp);
    }
    if (sceneInfo.read) CFG.read = String(sceneInfo.read);
    if (sceneInfo.goal) CFG.goal = String(sceneInfo.goal);
  }
  const acolyteIds = new Set(CFG.acolytes.map((a) => a.id));

  const esc = (v) => {
    const s = String(v ?? "");
    const f = foundry.utils?.escapeHTML;
    return f ? f(s) : s.replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[c]);
  };

  /* -------------------------------- state --------------------------------- */

  function blankState() {
    const acolytes = {};
    for (const a of CFG.acolytes) acolytes[a.id] = "chanting";
    return { acolytes, boss: "phase1", raised: 0, round: 0 };
  }

  function readState(journal) {
    const raw = journal?.getFlag?.(FLAG_SCOPE, FLAG_KEY);
    const st = blankState();
    if (raw && typeof raw === "object") {
      for (const id of acolyteIds) {
        if (["chanting", "silent"].includes(raw.acolytes?.[id])) {
          st.acolytes[id] = raw.acolytes[id];
        }
      }
      if (["phase1", "phase2", "defeated"].includes(raw.boss)) st.boss = raw.boss;
      st.raised = Math.max(0, Math.min(CFG.maxRaised, Math.round(Number(raw.raised) || 0)));
      st.round = Math.max(0, Math.round(Number(raw.round) || 0));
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
      console.warn("shadowfen-boss-battle | could not save boss battle state:", err);
      ui.notifications.warn("The Shadowfen boss battle progress could not be saved.");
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
      console.warn("shadowfen-boss-battle | could not create state journal:", err);
      return null;
    }
    return journal ?? null;
  }

  function countChanters(st) {
    let n = 0;
    for (const a of CFG.acolytes) if (st.acolytes[a.id] === "chanting") n += 1;
    return n;
  }

  function wardActive(st) {
    return st.boss !== "defeated" && countChanters(st) >= CFG.minChanters;
  }

  function state() {
    return current;
  }

  /* -------------------------------- styles --------------------------------- */

  const style = `
    .wpn-sb { display:flex; flex-direction:column; gap:10px; line-height:1.35;
      max-height:calc(100vh - 190px); overflow-y:auto; overflow-x:hidden;
      padding-right:4px; overscroll-behavior:contain; }
    .wpn-sb-body { display:flex; flex-direction:column; gap:10px; }
    .wpn-sb-sub { margin:0; font-size:.82em; text-transform:uppercase; letter-spacing:.08em; opacity:.65; }
    .wpn-sb-read { margin:0; font-size:.9em; font-style:italic; opacity:.86;
      border-left:3px solid rgba(0,0,0,.18); padding-left:8px; }
    .wpn-sb-goal { margin:0; font-size:.9em; }
    .wpn-sb-summary { display:flex; flex-wrap:wrap; gap:6px; align-items:center; font-size:.84em; }
    .wpn-sb-chip { padding:3px 8px; border-radius:4px; background:rgba(0,0,0,.06); }
    .wpn-sb-chip.is-good, .wpn-sb-chip.is-ward { color:#1a7f37; background:rgba(26,127,55,.14); font-weight:700; }
    .wpn-sb-chip.is-warn { color:#a25b00; background:rgba(162,91,0,.16); font-weight:700; }
    .wpn-sb-chip.is-dead { color:#b42318; background:rgba(180,35,24,.14); font-weight:700; text-decoration:line-through; }
    .wpn-sb-list { display:flex; flex-direction:column; gap:6px; margin:0; padding:0; list-style:none; }
    .wpn-sb-row { display:flex; justify-content:space-between; gap:8px; align-items:center;
      padding:6px 8px; border-radius:4px; background:rgba(0,0,0,.045); }
    .wpn-sb-row.is-chanting { background:rgba(26,127,55,.12); }
    .wpn-sb-row.is-silent { background:rgba(180,35,24,.10); opacity:.85; }
    .wpn-sb-name { font-weight:700; }
    .wpn-sb-detail { font-size:.78em; opacity:.7; display:block; }
    .wpn-sb-status { font-size:.76em; text-transform:uppercase; letter-spacing:.05em; opacity:.78; white-space:nowrap; }
    .wpn-sb-gm { display:flex; flex-direction:column; gap:8px; padding-top:8px;
      border-top:1px solid rgba(0,0,0,.15); }
    .wpn-sb-gm h4 { margin:0; font-size:.78em; text-transform:uppercase; letter-spacing:.08em; opacity:.65; }
    .wpn-sb-gm .wpn-sb-sub2 { margin:0; font-size:.74em; text-transform:uppercase; letter-spacing:.06em; opacity:.6; }
    .wpn-sb-grid { display:grid; grid-template-columns:1fr 1fr; gap:6px; }
    .wpn-sb-buttons { display:flex; flex-wrap:wrap; gap:6px; }
    .wpn-sb-buttons button { flex:1 1 30%; margin:0; font-size:.82em; }
    .wpn-sb-buttons button.is-on { font-weight:700; box-shadow:inset 0 0 0 2px rgba(26,127,55,.65); }
    .wpn-sb-buttons button.wpn-sb-danger { color:#b42318; }
    .wpn-sb-note { margin:0; font-size:.76em; opacity:.6; }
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

  const BOSS_LABEL = {
    phase1: `Phase 1 \u2014 Grand Wizard (above ${CFG.umbralHp} HP)`,
    phase2: `Phase 2 \u2014 Umbral Form (${CFG.umbralHp} HP or fewer)`,
    defeated: "Defeated (0 HP)"
  };
  const BOSS_BUTTON = {
    phase1: "Phase 1 \u2014 Grand Wizard",
    phase2: `Phase 2 \u2014 Umbral Form (\u2264${CFG.umbralHp} HP)`,
    defeated: "Defeated (0 HP)"
  };

  function wardText(st, ward) {
    if (st.boss === "defeated") {
      return "The Grand Wizard is destroyed. The ritual collapses: every remaining Zombie in the sanctum drops inert at the end of the round.";
    }
    if (ward) {
      return `Soul Ward is active: the Grand Wizard has AC 17 and takes 5 less damage from every source. At the end of each round, ` +
        `one Zombie rises in a free crypt niche (${st.raised}/${CFG.maxRaised} risen). At ${CFG.umbralHp} HP or fewer he enters Umbral Form.`;
    }
    return "Soul Ward is down: the Grand Wizard has AC 15 and takes damage normally, and no more Zombies rise. " +
      `At ${CFG.umbralHp} HP or fewer he enters Umbral Form.`;
  }

  function bodyMarkup() {
    const st = state();
    const chanters = countChanters(st);
    const ward = wardActive(st);
    const bossClass = st.boss === "defeated" ? " is-dead" : st.boss === "phase2" ? " is-warn" : "";

    const rows = CFG.acolytes.map((a) => {
      const chanting = st.acolytes[a.id] === "chanting";
      return `<li class="wpn-sb-row${chanting ? " is-chanting" : " is-silent"}">
        <span><span class="wpn-sb-name">${esc(a.name)}</span>
          <span class="wpn-sb-detail">Rune circle at (${a.x}, ${a.y}) &middot; 22 HP, AC 12</span></span>
        <span class="wpn-sb-status">${chanting ? "Chanting" : "Silent"}</span>
      </li>`;
    }).join("");

    let gmHtml = "";
    if (game.user.isGM) {
      const acolyteButtons = CFG.acolytes.map((a) => {
        const chanting = st.acolytes[a.id] === "chanting";
        return `
          <div style="display:flex;flex-direction:column;gap:4px">
            <div style="font-size:.8em;font-weight:700">${esc(a.name)}</div>
            <div class="wpn-sb-buttons">
              <button type="button" data-cmd="acolyte" data-id="${esc(a.id)}" data-status="chanting" class="${chanting ? "is-on" : ""}">Chanting</button>
              <button type="button" data-cmd="acolyte" data-id="${esc(a.id)}" data-status="silent" class="${!chanting ? "is-on" : ""}">Silent</button>
            </div>
          </div>`;
      }).join("");

      const bossButtons = ["phase1", "phase2", "defeated"].map((v) =>
        `<button type="button" data-cmd="boss" data-status="${v}" class="${st.boss === v ? "is-on" : ""}">${esc(BOSS_BUTTON[v])}</button>`
      ).join("");

      const willRaise = ward && st.raised < CFG.maxRaised;
      const endLabel = willRaise ? "End round (+1 Zombie rises)" : "End round";

      gmHtml = `
        <div class="wpn-sb-gm">
          <h4>GM tools</h4>
          <div class="wpn-sb-sub2">Boss phase</div>
          <div class="wpn-sb-buttons">${bossButtons}</div>
          <div class="wpn-sb-sub2">Acolytes at the rune circles</div>
          <div class="wpn-sb-grid">${acolyteButtons}</div>
          <div class="wpn-sb-sub2">Round &amp; risen Zombies</div>
          <div class="wpn-sb-buttons">
            <button type="button" data-cmd="endround">${esc(endLabel)}</button>
            <button type="button" data-cmd="raised" data-delta="-1">\u22121 risen</button>
            <button type="button" data-cmd="raised" data-delta="1">+1 risen</button>
          </div>
          <div class="wpn-sb-buttons">
            <button type="button" data-cmd="clear" class="wpn-sb-danger">Reset all progress</button>
          </div>
          <p class="wpn-sb-note">State is stored on the journal "${esc(CFG.stateJournal)}" and shared with every client. ` +
        `End round auto-raises one Zombie while ${CFG.minChanters}+ Acolytes chant and the Grand Wizard lives (max ${CFG.maxRaised}).</p>
        </div>`;
    }

    return `
      <p class="wpn-sb-sub">Part 4 boss battle \u2014 ${esc(sceneInfo?.sceneName ?? CFG.sceneName)}</p>
      <p class="wpn-sb-read">${esc(CFG.read)}</p>
      <p class="wpn-sb-goal"><strong>Goal:</strong> ${esc(CFG.goal)}</p>
      <div class="wpn-sb-summary">
        <span class="wpn-sb-chip">Round ${st.round}</span>
        <span class="wpn-sb-chip${ward ? " is-ward" : " is-warn"}">Soul Ward: ${ward ? "Active" : "Down"}</span>
        <span class="wpn-sb-chip${chanters >= CFG.minChanters ? " is-good" : " is-warn"}">Chanters: ${chanters}/${CFG.acolytes.length}</span>
        <span class="wpn-sb-chip${bossClass}">Boss: ${esc(BOSS_LABEL[st.boss] ?? st.boss)}</span>
        <span class="wpn-sb-chip${st.raised > 0 ? " is-warn" : ""}">Zombies risen: ${st.raised}/${CFG.maxRaised}</span>
        <span class="wpn-sb-chip">Start: ${CFG.initialZombies} Zombies</span>
      </div>
      <p class="wpn-sb-goal">${esc(wardText(st, ward))}</p>
      <ul class="wpn-sb-list">${rows}</ul>
      ${gmHtml}`;
  }

  function markup() {
    return `<div class="wpn-sb"><div class="wpn-sb-body">${bodyMarkup()}</div></div>`;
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
    const body = find(root, ".wpn-sb-body");
    if (body) {
      body.innerHTML = bodyMarkup();
    } else if (root && typeof root.innerHTML === "string") {
      root.innerHTML = markup();
    }
  }

  function askConfirmReset(root) {
    const container = find(root, ".wpn-sb");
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
    const next = { ...current, acolytes: { ...current.acolytes } };
    if (cmd === "acolyte" && acolyteIds.has(ds.id) && ["chanting", "silent"].includes(ds.status)) {
      next.acolytes[ds.id] = ds.status;
    } else if (cmd === "boss" && ["phase1", "phase2", "defeated"].includes(ds.status)) {
      next.boss = ds.status;
    } else if (cmd === "endround") {
      next.round = current.round + 1;
      if (wardActive(current) && current.raised < CFG.maxRaised) {
        next.raised = current.raised + 1;
      }
    } else if (cmd === "raised") {
      const delta = Number(ds.delta) || 0;
      next.raised = Math.max(0, Math.min(CFG.maxRaised, current.raised + delta));
    } else if (cmd === "clear") {
      Object.assign(next, blankState());
    } else {
      return;
    }
    current = next;
    await writeAll(current);
  }

  function bind(root) {
    const container = find(root, ".wpn-sb");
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
      "The Shadowfen Boss Battle tracker is not ready. Ask the GM to run the Shadowfen Boss Battle macro once."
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
        console.debug("shadowfen-boss-battle | could not close old window:", err);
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
      const wasConfirm = find(rootEl, ".wpn-sb")?.dataset?.confirm === "1";
      current = readState(doc);
      refresh(rootEl);
      if (wasConfirm) {
        const container = find(rootEl, ".wpn-sb");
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
        classes: ["wpn-shadowfen-boss"],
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
      ui.notifications.error("The Shadowfen Boss Battle tracker needs a Dialog API; none is available here.");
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
      classes: ["dialog", "wpn-shadowfen-boss"],
      width: CFG.width
    });

    game[DIALOG_KEY] = dialog;
    dialog.render(true);
  }

  await openTracker();
})();
