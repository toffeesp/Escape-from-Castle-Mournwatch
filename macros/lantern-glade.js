/* ============================================================================
   FOUNDRY VTT MACRO — The Lantern Glade (Part 2 puzzle)

   A three-lantern sequence lock for The Lantern Glade forest scene. The glade
   shows three lanterns: Fox, Owl and Stag. Light them in the right order and
   press "Light the lanterns". The thorn gate is a door wall flagged with
   puzzle id "lantern-glade"; a correct answer opens it and earns the Warden's
   Favor (recognised by the Hollow Warden in The Warden's Gate scene).

   Setup
     • The module imports this macro as a Script macro named "Lantern Glade".
     • Give players Observer permission on the macro so they can run it.
     • The GM runs the macro once first. That creates the journal named in
       CFG.stateJournal, with Owner permission so players can write state.
     • The answer is stored as a hash. Reading the macro does not show it.
       To change the answer, run this in the console and paste the hash into
       CFG.answerHash, then update "solutionHash" in the Lantern Glade scene
       flag puzzle (tools/build_forest_scenes.py -> LANTERN_HASH):

           game.__lanternGladeBuild(["fox", "owl", "stag"])

       Lantern ids are the id values in CFG.lanterns.

   Behaviour
     • Wrong order: lanterns gutter out, sequence resets, attempt whispered
       to the GM; the glade stirs after repeated failures (GM adjudicates).
     • Correct order: the flagged thorn gate wall is opened, lanterns lock,
       chat card posted. Players cannot update Wall documents, so a player's
       solve is relayed over the module socket to a connected GM client,
       which updates the wall and reports back; if no GM answers, the state is
       still solved (Favor earned) and the card tells the party to ask the GM
       to open the gate.
     • GM gets a Reset button; players do not. Reset relocks the gate.

   State lives in flags.world.lanternGlade on the state journal and is shared
   by every client. Foundry v11 - v14.
   ========================================================================== */

(async () => {
  if (!game?.user) return;

  const CFG = {
    title: "The Lantern Glade",
    width: 440,

    // Journal entry that stores shared puzzle state. Created by GM's first run.
    stateJournal: "Lantern Glade — State",

    puzzleId: "lantern-glade",

    lanterns: [
      { id: "fox", glyph: "◆", name: "Fox", color: "#ffb347" },
      { id: "owl", glyph: "●", name: "Owl", color: "#9ad7ff" },
      { id: "stag", glyph: "♛", name: "Stag", color: "#b8e986" }
    ],

    salt: "lanternglade",

    // FNV-1a of "lanternglade:foxowlstag". Build with game.__lanternGladeBuild.
    answerHash: "0x13333764",

    clue: "Quick-foot leads. Round-eye follows. Crown-antler closes.",
    whisperGM: true,
    postToChat: true,

    flavor:
      "Three unlit lanterns stand in the moonlit glade: a fox in the west, an owl to the north-west " +
      "and a stag in the east. Light them in the order the old rhyme demands."
  };

  const FLAG_SCOPE = "world";
  const FLAG_KEY = "lanternGlade";
  const FLAG_PATH = `flags.${FLAG_SCOPE}.${FLAG_KEY}`;
  const DIALOG_KEY = "__lanternGladeDialog";
  const STYLE_ID = "wpn-lantern-glade-styles";

  // Map flags live under the module id. getProperty never throws when the
  // module is inactive, unlike getFlag.
  const MAP_SCOPE = "escape-from-castle-mournwatch";
  const mapFlag = (doc, key) => foundry.utils.getProperty(doc ?? {}, `flags.${MAP_SCOPE}.${key}`);

  const scenePuzzle = mapFlag(canvas.scene, "puzzle") ?? null;
  if (scenePuzzle?.id === CFG.puzzleId || !scenePuzzle?.id) {
    if (scenePuzzle?.clue) CFG.clue = scenePuzzle.clue;
    if (scenePuzzle?.flavor) CFG.flavor = scenePuzzle.flavor;
  }

  const esc = (v) => {
    const s = String(v ?? "");
    const f = foundry.utils?.escapeHTML;
    return f
      ? f(s)
      : s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  };

  const lanternFor = (id) => CFG.lanterns.find((r) => r.id === id) ?? null;

  /* -------------------------------- state --------------------------------- */

  function blankState() {
    return { sequence: [], attempts: 0, solved: false, lastResult: null };
  }

  function readState(journal) {
    const raw = journal?.getFlag?.(FLAG_SCOPE, FLAG_KEY);
    if (!raw || !Array.isArray(raw.sequence)) return blankState();

    const valid = new Set(CFG.lanterns.map((r) => r.id));
    return {
      sequence: raw.sequence.filter((id) => valid.has(id)).slice(-CFG.lanterns.length),
      attempts: Number(raw.attempts) || 0,
      solved: Boolean(raw.solved),
      lastResult: raw.lastResult === "success" || raw.lastResult === "fail" ? raw.lastResult : null,
      doorOpen: typeof raw.doorOpen === "boolean" ? raw.doorOpen : undefined
    };
  }

  async function writeAll(st) {
    try {
      await journal.update({ [FLAG_PATH]: st });
    } catch (err) {
      console.warn("lantern-glade | could not save puzzle state:", err);
      ui.notifications.warn("The lantern puzzle state could not be saved.");
    }
  }

  async function writeKeys(changes) {
    const update = {};
    for (const [key, value] of Object.entries(changes)) {
      update[`${FLAG_PATH}.${key}`] = value;
    }
    try {
      await journal.update(update);
    } catch (err) {
      console.warn("lantern-glade | could not save puzzle state:", err);
      ui.notifications.warn("The lantern puzzle state could not be saved.");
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
      console.warn("lantern-glade | could not create state journal:", err);
      return null;
    }
    return journal ?? null;
  }

  const journal = await getJournal();

  if (!journal) {
    return ui.notifications.warn(
      "The Lantern Glade puzzle is not ready. Ask the GM to run the macro once."
    );
  }
  if (!journal.isOwner) {
    return ui.notifications.warn(
      `Ask the GM to give players Owner permission on the journal "${CFG.stateJournal}".`
    );
  }

  let current = readState(journal);
  if (game.user.isGM && !journal.getFlag(FLAG_SCOPE, FLAG_KEY)) {
    await writeAll(current);
  }

  function state() {
    return current;
  }

  /* ------------------------------- solution -------------------------------- */

  function hashSequence(ids) {
    const text = `${CFG.salt}:${(ids ?? []).join("")}`;
    let h = 2166136261;

    for (let i = 0; i < text.length; i += 1) {
      h ^= text.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }

    return "0x" + h.toString(16).padStart(8, "0");
  }

  function isCorrect(seq) {
    return hashSequence(seq) === CFG.answerHash;
  }

  if (game.user.isGM) {
    game.__lanternGladeBuild = (ids) => hashSequence(Array.isArray(ids) ? ids : []);
  }

  /* -------------------------------- gateway -------------------------------- */

  function puzzleWall() {
    const walls = canvas.scene?.walls?.contents ?? Array.from(canvas.scene?.walls ?? []);
    return walls.find((w) => mapFlag(w, "puzzle") === CFG.puzzleId) ?? null;
  }

  function anyPuzzleWall() {
    for (const scene of game.scenes ?? []) {
      const walls = scene.walls?.contents ?? Array.from(scene.walls ?? []);
      const wall = walls.find((w) => mapFlag(w, "puzzle") === CFG.puzzleId);
      if (wall) return wall;
    }
    return null;
  }

  async function gateSettled(open) {
    for (let i = 0; i < 12; i++) {
      const wall = anyPuzzleWall();
      if (wall && wall.ds === (open ? 1 : 2)) return true;
      await new Promise((resolve) => setTimeout(resolve, 250));
    }
    return false;
  }

  async function setGate(open) {
    // The module relays the wall update through a GM client (players lack
    // permission to update Wall documents). Fall back to a direct update when
    // the module API is unavailable, which still works for a GM.
    const relay = game.castleMournwatch?.setPuzzleDoor;
    const sceneId = canvas.scene?.id ?? null;
    if (typeof relay === "function" && sceneId) {
      for (let attempt = 1; attempt <= 2; attempt++) {
        try {
          const result = await relay({ sceneId, puzzleId: CFG.puzzleId, open });
          if (!result?.ok) {
            console.warn("lantern-glade | the GM relay did not open the thorn gate:", result?.error ?? "unknown error");
          } else if (await gateSettled(open)) {
            return true;
          } else {
            console.warn(`lantern-glade | the thorn gate did not change after the GM relay (attempt ${attempt})`);
          }
        } catch (err) {
          console.warn("lantern-glade | could not change the thorn gate:", err);
        }
      }
      return false;
    }

    const wall = puzzleWall();
    if (!wall) return false;

    try {
      await wall.update({
        // door 1 = regular door; ds 1 = open, 2 = locked
        door: 1,
        ds: open ? 1 : 2,
        [`flags.${MAP_SCOPE}.locked`]: !open,
        [`flags.${MAP_SCOPE}.unlocked`]: open
      });
      return true;
    } catch (err) {
      console.warn("lantern-glade | could not change the thorn gate:", err);
      return false;
    }
  }

  /* --------------------------------- chat ---------------------------------- */

  async function post(content, whisper = null) {
    if (!CFG.postToChat) return;
    const data = { content, speaker: ChatMessage.getSpeaker({ alias: CFG.title }) };
    if (whisper) data.whisper = whisper;
    try {
      await ChatMessage.create(data);
    } catch (err) {
      console.warn("lantern-glade | could not post to chat:", err);
    }
  }

  async function whisperGM(seq) {
    if (!CFG.whisperGM) return;
    const gms = (game.users?.contents ?? []).filter((u) => u.isGM).map((u) => u.id);
    if (!gms.length) return;

    const glyphs = seq.map((id) => lanternFor(id)?.name ?? id).join(" → ");
    await post(
      `<p><strong>${esc(CFG.title)}</strong> — ${esc(game.user.name)}: `
      + `attempt ${state().attempts}, set ${esc(glyphs)}</p>`,
      gms
    );
  }

  /* -------------------------------- styles --------------------------------- */

  const style = `
    .wpn-lg { display:flex; flex-direction:column; gap:10px; line-height:1.3; }
    .wpn-lg-flavor {
      margin:0; font-size:.88em; font-style:italic; opacity:.82;
      border-left:3px solid rgba(0,0,60,.22); padding-left:8px;
    }
    .wpn-lg-slots {
      display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:6px;
    }
    .wpn-lg-slot {
      display:flex; align-items:center; justify-content:center;
      min-height:52px; box-sizing:border-box; font-size:2em;
      border:1px solid rgba(0,0,0,.18); border-radius:6px;
      background:rgba(0,0,0,.035);
    }
    .wpn-lg-runes {
      display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:6px;
    }
    .wpn-lg-rune {
      display:flex; flex-direction:column; align-items:center; gap:2px;
      padding:6px 3px; box-sizing:border-box; color:inherit; cursor:pointer;
      border:1px solid rgba(0,0,0,.16); border-radius:6px;
      background:rgba(0,0,0,.035); font-family:inherit;
    }
    .wpn-lg-rune:hover { background:rgba(0,0,0,.07); border-color:rgba(0,0,0,.3); }
    .wpn-lg-rune:focus-visible { outline:2px solid #7a5c2e; outline-offset:-2px; }
    .wpn-lg-rune[disabled] { cursor:default; opacity:.6; }
    .wpn-lg-mark {
      font-size:2em; line-height:1.1; color:var(--lg-color, inherit);
      font-family:"Segoe UI Symbol", "Noto Sans Symbols 2", "DejaVu Sans", serif;
    }
    .wpn-lg-name {
      font-size:.68em; text-transform:uppercase; letter-spacing:.06em; opacity:.78;
    }
    .wpn-lg-feedback {
      margin:0; min-height:2.6em; padding:6px 8px; border-radius:5px;
      font-size:.88em; background:rgba(0,0,0,.045);
    }
    .wpn-lg-feedback.is-bad { color:#b42318; background:rgba(180,35,24,.09); }
    .wpn-lg-feedback.is-solved { color:#1a7f37; background:rgba(26,127,55,.13); font-weight:700; }
    .wpn-lg-actions { display:flex; gap:6px; }
    .wpn-lg-actions button { flex:1; margin:0; }
    .wpn-lg-attempts { margin:0; font-size:.76em; opacity:.62; text-align:right; }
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

  function glyphFor(id) {
    return lanternFor(id)?.glyph ?? "·";
  }

  function colorFor(id) {
    return lanternFor(id)?.color ?? "inherit";
  }

  function feedback() {
    const st = state();
    if (st.solved && st.doorOpen === false) {
      return { text: "The three lanterns blaze as one, but the thorn gate stays shut. Ask the GM to open it.", cls: "is-bad" };
    }
    if (st.solved) {
      return { text: "The three lanterns blaze as one. The thorn gate parts, and the Warden's Favor is yours.", cls: "is-solved" };
    }
    if (st.lastResult === "fail") {
      return { text: "Wrong order. The lanterns gutter out and the brambles tighten.", cls: "is-bad" };
    }
    if (st.sequence.length) {
      return { text: `Lanterns set: ${st.sequence.map(glyphFor).join(" ")}`, cls: "" };
    }
    return { text: `Light three lanterns. Clue: ${CFG.clue}.`, cls: "" };
  }

  function markup() {
    const st = state();
    const fb = feedback();
    const slots = Array.from({ length: CFG.lanterns.length }, (_, i) => {
      const id = st.sequence[i];
      const col = id ? ` style="color:${esc(colorFor(id))}"` : "";
      return `<div class="wpn-lg-slot"${col}>${esc(glyphFor(id))}</div>`;
    }).join("");

    const runes = CFG.lanterns.map((r) => `
      <button type="button" class="wpn-lg-rune" data-rune="${esc(r.id)}" style="--lg-color:${esc(r.color)}"${st.solved ? " disabled" : ""}>
        <span class="wpn-lg-mark">${esc(r.glyph)}</span>
        <span class="wpn-lg-name">${esc(r.name)}</span>
      </button>`).join("");

    const reset = game.user.isGM
      ? `<button type="button" data-cmd="reset">Reset</button>`
      : "";

    return `
      <div class="wpn-lg${st.solved ? " is-solved" : ""}">
        <p class="wpn-lg-flavor">${esc(CFG.flavor)}</p>
        <div class="wpn-lg-slots">${slots}</div>
        <div class="wpn-lg-runes">${runes}</div>
        <p class="wpn-lg-feedback ${fb.cls}">${esc(fb.text)}</p>
        <div class="wpn-lg-actions">
          <button type="button" data-cmd="test"${st.solved ? " disabled" : ""}>Light the lanterns</button>
          <button type="button" data-cmd="clear"${st.solved ? " disabled" : ""}>Snuff</button>
          ${reset}
        </div>
        <p class="wpn-lg-attempts">${st.solved ? "The way is open." : `Attempts: ${st.attempts}`}</p>
      </div>`;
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
    const st = state();
    const slots = Array.from(root?.querySelectorAll?.(".wpn-lg-slot") ?? []);
    slots.forEach((el, i) => {
      const id = st.sequence[i];
      el.textContent = glyphFor(id);
      el.style.color = id ? colorFor(id) : "";
    });

    const fb = feedback();
    const fbEl = find(root, ".wpn-lg-feedback");
    if (fbEl) {
      fbEl.textContent = fb.text;
      fbEl.className = `wpn-lg-feedback ${fb.cls}`.trim();
    }

    const attemptsEl = find(root, ".wpn-lg-attempts");
    if (attemptsEl) {
      attemptsEl.textContent = st.solved ? "The way is open." : `Attempts: ${st.attempts}`;
    }

    for (const btn of root?.querySelectorAll?.("button[data-cmd], button[data-rune]") ?? []) {
      if (btn.dataset.cmd !== "reset") btn.disabled = st.solved;
    }
    find(root, ".wpn-lg")?.classList.toggle("is-solved", st.solved);
  }

  async function pick(root, lanternId) {
    current = readState(journal);
    if (state().solved) return;

    current.sequence.push(lanternId);
    if (current.sequence.length > CFG.lanterns.length) current.sequence.shift();
    current.lastResult = null;

    refresh(root);
    await writeKeys({ sequence: current.sequence, lastResult: null });
  }

  async function clear(root) {
    current = readState(journal);
    if (state().solved) return;

    current.sequence = [];
    current.lastResult = null;

    refresh(root);
    await writeKeys({ sequence: [], lastResult: null });
  }

  async function test(root) {
    current = readState(journal);
    const st = state();
    if (st.solved) return;
    if (st.sequence.length < CFG.lanterns.length) {
      return ui.notifications.warn("Light all three lanterns first.");
    }

    const ok = isCorrect(st.sequence);
    st.attempts += 1;
    st.lastResult = ok ? "success" : "fail";
    st.solved = ok;
    if (!ok) st.sequence = [];

    refresh(root);
    await writeAll(st);
    await whisperGM(ok ? st.sequence : ["reset"]);

    if (ok) {
      const opened = await setGate(true);
      await writeKeys({ doorOpen: opened });
      const title = opened ? `${esc(CFG.title)} answers` : `${esc(CFG.title)} is answered`;
      const prose = opened
        ? "The three lanterns blaze in order — Fox, Owl, Stag — and the thorn gate parts."
        : "The three lanterns blaze in order — Fox, Owl, Stag — but the thorn gate stays shut. " +
          "Ask the GM to open the gate (a GM client must be connected for it to open automatically).";
      await post(`
        <div class="wpn-lg wpn-lg-card">
          <h3>${title}</h3>
          <p>${prose} The party gains the <strong>Warden's Favor</strong>.</p>
        </div>`);
      if (opened) ui.notifications.info("The thorn gate is open. The Warden's Favor is earned.");
      else ui.notifications.warn("The lantern puzzle is solved and the Warden's Favor is earned, but the thorn gate did not open. Ask the GM to open it.");
    } else {
      await post(`<p>The lanterns gutter out and the briars creak tighter. The sequence resets.</p>`);
      ui.notifications.warn("Wrong order. The lanterns reset.");
    }
  }

  async function reset(root) {
    if (!game.user.isGM) return;
    current = blankState();
    refresh(root);
    await writeAll(current);
    await setGate(false);
    await post(`<p><em>GM reset the Lantern Glade. The lanterns are dark and the thorn gate is locked again.</em></p>`);
    ui.notifications.info("The Lantern Glade reset.");
  }

  async function retryGateIfShut(root) {
    current = readState(journal);
    if (!current.solved || current.doorOpen !== false) return;
    const opened = await setGate(true);
    if (opened) await writeKeys({ doorOpen: true });
    current = readState(journal);
    refresh(root);
  }

  function bind(root) {
    const container = find(root, ".wpn-lg");
    if (!container || container.dataset.bound === "1") return;
    container.dataset.bound = "1";
    void retryGateIfShut(root);

    container.addEventListener("click", (event) => {
      const cmd = event.target?.closest?.("[data-cmd]")?.dataset.cmd;

      if (cmd === "reset") {
        event.preventDefault();
        reset(root);
        return;
      }
      if (state().solved) return;

      if (cmd === "test") {
        event.preventDefault();
        test(root);
        return;
      }
      if (cmd === "clear") {
        event.preventDefault();
        clear(root);
        return;
      }

      const runeBtn = event.target?.closest?.("[data-rune]");
      if (!runeBtn) return;
      event.preventDefault();
      pick(root, runeBtn.dataset.rune);
    });
  }

  /* --------------------------------- dialog --------------------------------- */

  async function openPuzzle() {
    installStyle(style);

    const previous = game[DIALOG_KEY];
    if (previous && typeof previous.close === "function") {
      try {
        await previous.close();
      } catch (err) {
        console.debug("lantern-glade | could not close old window:", err);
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
      current = readState(doc);
      refresh(rootEl);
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
        classes: ["wpn-lantern-glade"],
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
      ui.notifications.error("The Lantern Glade needs a Dialog API; none is available here.");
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
      classes: ["dialog", "wpn-lantern-glade"],
      width: CFG.width
    });

    game[DIALOG_KEY] = dialog;
    dialog.render(true);
  }

  await openPuzzle();
})();
