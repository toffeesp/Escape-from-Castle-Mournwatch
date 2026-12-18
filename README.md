# Escape from Castle Mornwatch

A castle adventure map for Foundry VTT (v12-v13), packaged as a module.

## Contents

- **Castle Mornwatch** scene: Library, Vault, Great Hall, Guard Hall, Armory,
  Entrance Hall and a hidden Crypt, linked by corridors and a secret passage.
  Walls, doors, lights, furniture and GM room notes are included.
  - Library: central pedestal holding a spellbook.
  - Trapped exit door: poison needle (DC 15 Perception to spot, DC 15 Thievery
    to disable, 2d6 poison, basic Fortitude DC 15).
  - Secret doors between the Library and Guard Hall (DC 20 Perception).
  - Vault: locked inner door opened by the Seals of the Three Lights puzzle.
- **Vault Seals** macro: the rune-sequence puzzle that unlocks the inner vault
  door.

## Install

In Foundry: Game Setup -> Add-on Modules -> Install Module -> Manifest URL:

    https://github.com/toffeesp/Escape-from-Castle-Mornwatch/releases/latest/download/module.json

Enable the module in a world and log in as GM. The import dialog creates the
scene and macro in a "Castle Mornwatch" folder. Re-open it at any time with:

    game.castleMornwatch.open()

Players need the **Use Script Macros** permission to run Vault Seals. The GM
runs the macro once first to create its state journal.

## Build

    python tools/build_castle_scene.py
    node tools/build-module.mjs

`build_castle_scene.py` writes `scenes/castle-mornwatch.json`.
`build-module.mjs` writes the module folder and release assets to `dist/`.

## Publish

The `Publish` GitHub Action builds and attaches `module.json` and
`escape-from-castle-mornwatch.zip` to a release.

1. Increase `version` in `module-src/module.json`.
2. Commit and push.
3. Tag the commit with the same version and push the tag:

       git tag 1.0.1
       git push origin 1.0.1

Or run the workflow from the Actions tab; it publishes the current version.
