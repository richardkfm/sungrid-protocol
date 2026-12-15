# Sungrid Protocol — Issue Backlog

GitHub Issues are currently **disabled** on this repository, so these could not be opened as actual GitHub issues (attempted via the API, got `410 Issues has been disabled in this repository`). This file holds the exact content, ready to paste in as-is once Issues is enabled (repo Settings → Features → Issues), or to import via `gh issue create` / the GitHub UI.

Once Issues is enabled, these can be created in order and this file can be trimmed down to just a pointer, or deleted.

---

### 1. Port mods/ra's gameplay into mods/sungrid

**Labels:** `phase:1`, `type:content`, `good-first-issue`

**Phase:** 1 — Baseline playable shell (see `docs/ROADMAP.md`)

**Purpose:** Replace the placeholder SDK example-mod content in `mods/sungrid` (already renamed to Sungrid branding as part of the Mod SDK migration) with real gameplay forked from `mods/ra`. No new rules/mechanics yet — this is a content port, not a design pass.

**Scope:**
- Pull `mods/ra`'s rules/sequences/maps from the fetched engine's bundled copy (`engine/mods/ra` after `fetch-engine.sh` runs) or the public OpenRA/OpenRA repo, since `mods/ra` is no longer vendored in this repo.
- Replace `mods/sungrid`'s current placeholder content (rules, sequences, maps, chrome, fluent strings) with the ported RA content.
- Keep `mod.yaml`/`mod.config` metadata as already set by the Mod SDK migration (mod id `sungrid`, etc.) — no changes needed there.
- No new units/buildings/rules design in this issue — straight port only.

**Dependencies:** Depends on the Phase 0 docs + Mod SDK migration PR being merged, since it defines this exact approach and already did the renaming/scaffolding.

**Definition of done:** `mods/sungrid` builds, plays real Red Alert-derived gameplay (not the SDK's placeholder example content), and appears as its own distinct entry (not "Red Alert") in the OpenRA mod chooser.

---

### 2. Verify baseline playable shell (skirmish vs. AI)

**Labels:** `phase:1`, `type:content`

**Phase:** 1 — Baseline playable shell (see `docs/ROADMAP.md`)

**Purpose:** Prove `mods/sungrid` is genuinely playable with real content before any solarpunk content work starts, per the "fastest path to a playable prototype" sequencing in `docs/ARCHITECTURE.md`.

**Scope:**
- Launch `mods/sungrid`.
- Play a full skirmish match against the built-in AI.
- Confirm destruction victory/defeat triggers correctly.
- Confirm no crashes and assets load correctly under the mod id.

**Dependencies:** Blocked by #1 "Port mods/ra's gameplay into mods/sungrid."

**Definition of done:** A complete skirmish match can be played start-to-finish with a normal win/loss result and no crashes.

---

### 3. Confirm CI is green on real mod content

**Labels:** `phase:0`, `type:engine`

**Phase:** 0/1 — Bootstrap / Baseline playable shell

**Purpose:** CI (`ci.yml`) already builds/validates `mods/sungrid` against the fetched engine as part of the Mod SDK migration — but only against the SDK's placeholder example content so far. This issue confirms CI still passes once #1 replaces that placeholder with real `mods/ra`-derived content, per `docs/CONTRIBUTING.md`'s PR checklist ("builds cleanly").

**Scope:**
- Re-run CI (`make check`, `make test`) against #1's ported content and fix anything that breaks.
- Confirm CI still fails on an intentionally broken mod build/rules parse.

**Dependencies:** Blocked by #1.

**Definition of done:** CI is green against real `mods/ra`-derived content; a PR that intentionally breaks `mods/sungrid` still fails CI.

---

### 4. Add Solar Array + Battery Bank building stubs

**Labels:** `phase:2`, `type:content`, `area:energy`

**Phase:** 2 — First solarpunk content layer (see `docs/ROADMAP.md`, `docs/BUILDINGS.md`)

**Purpose:** First visible solarpunk content pass, entirely data-driven.

**Scope:**
- Solar Array: reflavor of the power plant (`Power` trait, new name/sequence, placeholder or recolored art is fine).
- Battery Bank: reflavor of the silo/storage building as **placeholder economy only** — this is not yet the Grid Reserve Vault mechanic (that's issue #6/#7).
- No new C# traits.

**Dependencies:** Blocked by #2.

**Definition of done:** Both buildings are buildable in a skirmish match, function correctly (power generation / storage), and don't regress the Phase 1 baseline.

---

### 5. Add Recycling Depot (salvage-based economy building)

**Labels:** `phase:2`, `type:content`, `area:economy`

**Phase:** 2 — First solarpunk content layer (see `docs/ROADMAP.md`, `docs/BUILDINGS.md`)

**Purpose:** Second economy stream rewarding map control and battlefield cleanup, per the Recycling Depot spec in `docs/BUILDINGS.md`.

**Scope:**
- Refinery-adjacent building that reclaims Credits from destroyed units/buildings (wrecks).
- Data-driven where possible; flag in the PR if wreck-salvage genuinely requires new trait logic (see `docs/ARCHITECTURE.md` friction points).

**Dependencies:** Blocked by #2.

**Definition of done:** Buildable, and produces Credits from battlefield wreckage during a test skirmish match.

**Resolution:** The original "produces Credits from battlefield wreckage" DoD was never actually met — Phase 2 shipped `RCYD` as a YAML-only reflavor with a flat, unconditional `CashTrickler` and no wreck detection or collection mechanic at all. Investigated during a later design pass (recycling/trash-collection design, see `docs/BUILDINGS.md` #3): death-triggered wreck salvage has no existing trait support in this ruleset and would need new custom C# to implement, contradicting the data-driven-first preference in `docs/ARCHITECTURE.md`. Corrected design instead reuses the existing Ore/Gems economy machinery for a new map-placed `Scrap` resource: `RCYD` gained `Refinery`/`DockHost`/`StoresPlayerResources`/`FreeActor` (mirroring `PROC`/`HARV`), and a new dedicated `SGHAU` "Hauler Drone" unit (small, unarmed, ground-mobile — `Harvester` requires `Mobile`, so it can't be a flying unit like `SGDRO`/`SGDRS`) collects Scrap and docks at `RCYD`. The original `CashTrickler` baseline is retained unconditionally since no currently-shipped map has `Scrap` patches painted (that requires the in-game Map Editor against a real local build, and is tracked as a separate follow-up — hand-painting `chernobyl` first as the initial testable instance). Real completion: `world.yaml`/`player.yaml`/`vehicles.yaml`/`structures.yaml`/`sequences/misc.yaml`/`fluent/rules.ftl` changes land the mechanic; the map-painting follow-up and DockHost/DockOffset visual tuning against a real client remain open, same caveat pattern as other Phase 5 content in this repo's history.

---

### 6. RFC: Grid Reserve trait design — RESOLVED

**Resolution:** Design implemented and documented in the "Technical design (resolved RFC)" section of `docs/GAME_MODES.md` alongside issue #7's implementation. Summary: the Vault is the existing Battery Bank (`SILO`) actor gaining a `GridReserveVault` trait rather than a new building; `GridReserveManager` (per-player) tracks totals/target in integer-only arithmetic; `GridReserveController` (world) owns the lobby toggle, Lockdown countdown, and Grid Decay, and resolves the win by force-completing the winner's `MissionObjectives` (riding the existing `ConquestVictoryConditions` required-objective gate rather than touching `Player.WinState` directly). See the doc for the full reasoning and the explicit couplings/assumptions it calls out.

**Labels:** `phase:3`, `type:design`, `area:grid-reserve`, `risk:scope-trap`

**Phase:** 3 — Economic victory mode MVP (see `docs/GAME_MODES.md`, `docs/ARCHITECTURE.md`)

**Purpose:** This is the project's first genuinely new C# system and its highest-risk technical item (deterministic/lockstep-safe custom win condition). Per `docs/CONTRIBUTING.md`'s RFC workflow, design it in an issue before writing implementation code.

**Scope:**
- Concrete trait design for the Vault building: deposit tracking (irreversible, per-tick rate cap), per-Vault capacity cap, destruction-drain behavior (~50% Reserve loss + attacker Credit reward), and the hold-to-win "Grid Lockdown" countdown hook into OpenRA's `MissionObjectives`/win-condition framework.
- Explicit check for multiplayer lockstep determinism (no floating point drift, no client-only randomness).
- Update `docs/GAME_MODES.md` and/or `docs/ARCHITECTURE.md` in this issue/PR if the concrete design diverges from the current spec.

**Dependencies:** Blocked by #2. Should ideally follow #4/#5 so there's a stable content base to build on, but is not strictly blocked by them.

**Definition of done:** RFC issue resolved with a design that's been sanity-checked against OpenRA's existing win-condition/resource trait patterns; docs updated to match; ready to hand to an implementation issue.

---

### 7. Implement Grid Reserve Vault trait + win condition — IMPLEMENTED, needs engine-build verification

**Status:** `GridReserveVault`, `GridReserveManager`, and `GridReserveController` are implemented in `OpenRA.Mods.Sungrid/GridReserve/` and wired into `mods/sungrid/rules/{structures,player,world}.yaml`. This was built against the pinned engine's actual trait source (fetched read-only from `OpenRA/OpenRA` at `ENGINE_VERSION` to confirm exact APIs — `PlayerResources`, `MissionObjectives`, `ConquestVictoryConditions`, `RevealsShroud`, `ILobbyOptions`, condition granting), but **could not be compiled or run in the environment this was implemented in** (no access to build the pinned engine there). CI (`ci.yml`) builds against the real fetched engine and is the first real compile of this code — treat its result as the actual verification, and expect to iterate on any build errors it surfaces. The 1v1 local test match described below still needs a human playtester.

**Labels:** `phase:3`, `type:engine`, `area:grid-reserve`

**Phase:** 3 — Economic victory mode MVP (see `docs/GAME_MODES.md`)

**Purpose:** Implement the resolved RFC — the actual Grid Reserve mechanic that makes the economic victory mode exist.

**Scope:**
- Vault building trait (deposit/capacity/destruction-drain) per the resolved RFC.
- Win-condition trait for the Grid Lockdown countdown (start on reaching target, cancel/reset if Reserve drops below target).
- Lobby toggle for the mode; destruction victory remains available and unaffected when toggled off.

**Dependencies:** Blocked by #6.

**Definition of done:** A 1v1 local test match can be won via Grid Reserve end-to-end (deposit → reach target → hold Lockdown → win), and destruction victory still works normally when the mode is toggled off.

---

### 8. Add Grid Reserve HUD/scoreboard elements — IMPLEMENTED, needs engine-build + visual verification

**Status:** All four HUD elements are now implemented. The two that were previously deferred — the per-player sidebar bar and the all-players scoreboard — were added in Phase 4 as `GridReserveHudLogic` and `GridReserveStandingsLogic` (`OpenRA.Mods.Sungrid/GridReserve/`), wired into `mods/sungrid/chrome/ingame-player.yaml` and `mods/sungrid/chrome/ingame-observer.yaml`. Both were written against the pinned engine's actual widget/logic source (`ProgressBarWidget`, `LabelWidget`, `ChromeLogic`, `ObserverStatsLogic`, etc., fetched read-only from `OpenRA/OpenRA` at `ENGINE_VERSION`), the same approach #7 used — but **could not be compiled or rendered in the environment this was implemented in** (no engine build access there either). CI is the first real compile; layout/positioning (the fixed `X`/`Y` coordinates chosen to avoid the existing sidebar art without overlap) has not been visually confirmed in a running client and should be checked in the first real playtest.

**Labels:** `phase:3`, `phase:4`, `type:engine`, `area:grid-reserve`

**Phase:** 3/4 — Economic victory mode MVP / Playtest Hardening (see `docs/GAME_MODES.md`)

**Purpose:** Make Grid Reserve legible and dramatic to play, not just functional — the countdown broadcast and minimap reveal are core anti-turtle mechanics, not cosmetic.

**Scope:**
- Per-player Reserve bar with numeric current/target. **Done** — `GridReserveHudLogic` drives a `ProgressBar` + label centered at the top of `ingame-player.yaml`'s HUD, reading `GridReserveManager.TotalReserve`/`Target` directly; hides itself via the new `GridReserveController.Enabled` accessor when the lobby option is off.
- Broadcast banner + audio cue to all players when a Lockdown countdown starts or cancels. **Done** (Phase 3) — unchanged.
- Minimap reveal of a player's Vault locations once their Reserve hits 50% of target. **Done** (Phase 3) — unchanged.
- End-of-match scoreboard showing final Reserve totals for all players regardless of win condition used. **Done** — `GridReserveStandingsLogic` lists up to 8 players' current/target Reserve in `ingame-observer.yaml`. Placed there rather than a dedicated post-game screen because `MissionObjectives.EarlyGameOver: true` (set in `rules/player.yaml`) already drops every remaining participant into the observer/spectator widget tree the moment the match resolves (`Player.Spectating` flips true off `WinState`), so this panel is visible to everyone at match end regardless of which victory condition triggered it.

**Dependencies:** Blocked by #7 (implemented; pending CI/build verification — see #7's status note).

**Definition of done:** All four HUD elements are visible, correctly triggered, and verified in a test match. Implementation is complete; remaining work is purely verification — confirm layout/readability in a rendered client and that nothing overlaps existing sidebar art, as part of issue #9's playtest pass.

---

### 9. 3-4 player Grid Reserve playtest + balance pass

**Status:** Mechanical/technical bar cleared, balance question still open. Built the engine from source and ran a headless 4-player (1 real client + 3 AI bots: normal/normal/turtle) Grid-Reserve-enabled skirmish on a temperate 4-player map (Chernobyl) for ~4.5 minutes of simulated time. Confirmed via `perf.log`/`server.log`: `GridReserveManager`, `MissionObjectives`, and `HarvesterBotModule` all initialized correctly per player, the world loaded, the match started, and there were zero exceptions or desyncs across the run. This rules out crash/desync risk under real multi-player load. **It does not answer this issue's actual question** — the AI bots don't meaningfully engage with Grid Reserve strategy (they're not turtling deliberately or contesting vaults), so "can a player win by hiding" and "does a raid disrupt a leader's countdown" are still unverified and need real human players. The automated harness used for this (a temporary, local-only, never-committed CLI flag added to the gitignored `engine/` to headlessly fill a skirmish lobby with bots) is documented in `docs/PLAYTESTING.md`'s "Headless / automated testing" section for reuse.

**Labels:** `phase:3`, `phase:4`, `type:content`, `area:grid-reserve`, `risk:scope-trap`

**Phase:** 3/4 — Grid Reserve MVP / Playtest Hardening (see `docs/GAME_MODES.md`)

**Purpose:** Grid Reserve's entire value proposition depends on turtling being a losing strategy. This issue exists specifically to stress-test that, not just general balance — see "Top 3 scope traps" #2 in `docs/BLUEPRINT.md`.

**Scope:**
- Run structured 3-player and 4-player matches with Grid Reserve enabled.
- Specifically probe: can a player win by hiding and never engaging? Does a Vault raid meaningfully disrupt a leader's Lockdown countdown in practice?
- Tune Reserve targets, decay rate, deposit caps, and minimap reveal threshold from `docs/GAME_MODES.md` based on results; update the doc if numbers change.

**Dependencies:** Blocked by #8.

**Definition of done:** At least one recorded match is won via Grid Reserve with a documented instance of a Vault raid affecting the outcome; no playtest match is won by a strategy reviewers would describe as "just hide and wait."

---

### 10. Set up first external playtest build/packaging

**Status:** Packaging build verified, cross-machine dry-run still open. Ran the actual `packaging/linux/buildpackage.sh` build. It compiles the engine + mod in Release mode, stamps the given version into `mod.yaml`, and assembles a complete AppDir bundle (~103MB: all engine + mod DLLs, launcher wrapper, desktop file, icon) — confirmed it registers and launches correctly via its `AppRun` entrypoint in a headless run. The final step (wrapping the AppDir into a single-file AppImage via the third-party `appimagetool` binary) could not complete in this environment because the session's GitHub access is scoped to `richardkfm/sungrid-protocol` only and the proxy blocks fetching arbitrary third-party release binaries from `github.com` — an environment limitation, not a packaging bug. This issue's actual definition of done (a non-team playtester installing and completing a match unassisted on a different machine) still needs a real external tester.

A first real cross-machine attempt was made and failed: a host advertised online, and a second player (not on the same LAN) could neither find it in the server browser nor connect directly via the host's public IP:port. Diagnosed (not yet re-tested) by reading the actual pinned-engine source rather than guessing — see `docs/PLAYTESTING.md`'s new "Troubleshooting: hosted online, but the other player couldn't find or join it" section for the full detail. Two independent, non-exclusive causes: (1) the server browser hides version/mod-incompatible games by default (`GameServer.cs`'s `IsCompatible`/`ExternalMod.MakeKey` check), and `mods/sungrid/mod.yaml`'s `Metadata.Version` is the unstamped `{DEV_VERSION}` placeholder outside of a packaged build, so a from-source host paired with a packaged-release client (or two different alpha tags) won't match; (2) the direct-IP:port failure is the stronger signal — it points at the host's `Server.ListenPort` (default 1234/TCP) not actually being reachable from the public internet (missing router port-forward, host firewall, or CGNAT/double-NAT, which forwarding can't fix from the host's side). `MasterServerPinger` posting to `master.openra.net` prints a `notification-no-port-forward` message straight into the host's lobby chat/`server.log` when this happens — check there first next time before assuming it's a mod bug.

**Labels:** `phase:4`, `phase:5`, `type:content`

**Phase:** 4/5 prep — Playtest Hardening / Faction Flavor (see MVP definition in `docs/BLUEPRINT.md` section 4)

**Purpose:** Get a build that a non-team playtester can install and run unassisted — this is the concrete "ready for first public testers" gate.

**Scope:**
- Package a distributable build of `mods/sungrid` (installer or archive, per platform as feasible).
- Write minimal install/run instructions for testers.
- Dry-run the install process on a machine that isn't the founder's dev environment.

**Dependencies:** Blocked by #9. Should also follow enough of Phase 5's building roster to be worth external testing (see `docs/ROADMAP.md`), but packaging work itself can start in parallel.

**Definition of done:** A non-team playtester successfully installs the build and completes a full match unassisted.

---

### 11. Add remaining Phase 5 building roster (Cryptominer, Datacenter for AI, Drone Bay, Grid Defense Turret, Smart Grid Relay, Resilience Shelter, Sensor Array) — IMPLEMENTED, needs engine-build verification

**Status:** All 7 buildings are implemented as pure YAML in `mods/sungrid/rules/structures.yaml` (`SGCRY`, `SGDAI`, `SGDRN`, `SGTUR`, `SGREL`, `SGSHL`, `SGSNS`), plus two small additive fragments in `mods/sungrid/rules/defaults.yaml` (`^Building` gains a `ProximityExternalCondition`-gated `DamageMultiplier` for Resilience Shelter's aura; `^Vehicle` gains one for Drone Bay's speed bonus) and fluent strings in `mods/sungrid/fluent/rules.ftl`. No new C# traits were needed — see `docs/BUILDINGS.md`'s per-building notes for what stock traits ended up covering things originally assumed to need custom trait work (`GrantConditionOnPowerState`, `ProximityExternalCondition`, `CashTrickler`/`DetectCloaked`/`RevealsShroud` composition). Built against the pinned engine's actual trait source (`GrantConditionOnPowerState`, `CashTrickler`, `DetectCloaked`, `ProximityExternalCondition`, `PlayerResources`), fetched read-only from `OpenRA/OpenRA` at `ENGINE_VERSION`, the same approach used for Grid Reserve — but **could not be compiled or run in the environment this was implemented in**. CI is the first real compile; a human playtest is still needed.

**Labels:** `phase:5`, `type:content`, `area:energy`, `area:economy`, `area:defense`, `area:intelligence`, `area:logistics`

**Phase:** 5 — Faction Flavor (see `docs/ROADMAP.md`, `docs/BUILDINGS.md`)

**Scope:**
- All 7 buildings, universal (no `~structures.allies`/`~structures.soviet` gating), matching the Phase 2 buildings' pattern.
- Placeholder art only (each reuses an existing structure's sprite) — see `docs/BUILDINGS.md`'s new art note. Real custom art, a faction-cohesive palette pass, and a sound/music pass are separate, not-yet-started Phase 5 deliverables (see `docs/ROADMAP.md`).
- Reconciled a stale discrepancy: `docs/BUILDINGS.md` had staged Smart Grid Relay, Resilience Shelter, and Sensor Array as "post-Phase 5," while `docs/ROADMAP.md`'s Phase 5 deliverables named all 7. Updated `docs/BUILDINGS.md`'s staging notes to match the roadmap rather than leave the docs drifted.

**Dependencies:** None blocking — additive to the existing tech tree, doesn't touch Grid Reserve or the Phase 1-2 economy buildings.

**Definition of done:** All 7 buildings are buildable in a skirmish match, function as described, CI is green, and a human playtest confirms no regressions to the existing build order/economy loop. Remaining Phase 5 scope (real art, palette cohesion pass, sound/music) tracked separately, not part of this issue.

---

### 12. Solar Array custom art pass — FIRST PASS DONE, needs a real artist polish pass

**Status:** `POWR`/`APWR` now render dedicated solar-panel-array art (`sgpwr`/`sgapwr` images, `mods/sungrid/bits/sgpwr.png` + `sgapwr.png` + icons) instead of the stock RA power-plant sprite, via a `RenderSprites: Image:` override and new sequence blocks in `mods/sungrid/sequences/structures.yaml`. Shipped as a `PngSheet`-format sprite (added to `mod.yaml`'s `SpriteFormats`) rather than a hand-authored indexed `.shp`, since that's the tractable path without a dedicated pixel-art tool/artist. Confirmed loading and rendering in a live headless skirmish with no regressions (icon renders in the build palette, damaged-idle state is visually distinct with scorch/crack detail, existing vendored `powrdead.shp`/`apwrdead.shp` death animations and shared bib decals are reused unchanged). **This is explicitly a first pass, not final production art** — it establishes the palette/tone (solar-panel blues, gold power-conduit accent, green reclaiming the base, sandbag wear per `docs/ART_DIRECTION.md`) but is programmatically drawn, not a human/dedicated pixel-art pass, and the `make` (construction) sequence is a single static frame rather than a proper build-up animation. A real artist pass matching the rest of the roster's eventual quality bar is still open work.

**Labels:** `phase:5`, `type:art`, `area:energy`

**Phase:** 5 — Faction Flavor (see `docs/ROADMAP.md`, `docs/ART_DIRECTION.md`)

**Purpose:** The mod is named after this building's fiction and it currently has zero distinct visuals. `POWR`/`APWR` ("Solar Array"/"Advanced Solar Array") are a pure name-and-flavor-text reflavor of the vanilla RA power plant — `mods/sungrid/sequences/structures.yaml` still points them at the stock, unrecolored `powr.shp`/`apwr.shp` sprites (no `RenderSprites.Image` override, no palette change). Every other Phase 2/5 building shares this "placeholder art" debt, but Solar Array is the one whose absence is most visible: it's the title concept, the first building most players place, and the building `docs/ART_DIRECTION.md`'s palette direction ("warm solar-panel blues/blacks, sun-gold accents") was written to describe. Called out ahead of the general Phase 5 art/palette pass (referenced in #11 and `docs/ROADMAP.md`'s Phase 5 deliverables) so it isn't just one line item among ten equally-weighted buildings.

**Scope:**
- New indexed-palette sprite art for `POWR`/`APWR` (idle, damaged-idle, and existing death/build-up animation slots — see current `powr`/`apwr` sequence blocks in `mods/sungrid/sequences/structures.yaml` for the frame contract to match), depicting a grid-tied solar panel array per `docs/ART_DIRECTION.md`'s tone/palette guardrails (not utopian/pristine — panels with visible wear, mounting hardware, maybe sandbags/improvised bracing).
- Lock the sprite resolution/frame/naming conventions this establishes as the de facto Phase 5 asset pipeline baseline (`docs/ART_DIRECTION.md`'s "Asset pipeline" section currently says this needs to happen before more than one contributor produces art — this issue is a reasonable place for that baseline to actually get set, rather than deciding it in the abstract).
- Update `RenderSprites`/sequence references only if the new art requires a different filename/frame layout than the current `powr.shp`/`apwr.shp` slot; otherwise this is asset-only, no rules.yaml logic changes.
- Out of scope: the other 7 Phase 5 buildings' placeholder art (tracked generally under #11's "remaining Phase 5 scope" note), a second faction's art set, sound/music.

**Dependencies:** None blocking — Solar Array's mechanics (`Power` trait) are untouched and already playtested since Phase 2; this is asset-only.

**Definition of done:** `POWR`/`APWR` render with dedicated solar-panel sprite art (not stock RA power-plant art) in a skirmish match, matching `docs/ART_DIRECTION.md`'s palette/tone guardrails, with no regression to power generation behavior. **Met by the first pass above** for the mechanical/visual-distinctness bar; remaining open work is a real artist pass (proper indexed-palette pixel art, an actual construction/build-up animation) to replace the programmatically-drawn placeholder, tracked as a follow-up rather than reopening this issue.

---

### 13. Phase 6 chrome first-pass reskin — FIRST PASS DONE, cursors/terrain still blocked

**Status:** `mods/sungrid/uibits/dialog.png`, `sidebar.png`, and `loadscreen.png`(+`-2x`/`-3x`) recolored from stock RA's beige/maroon to the palette now locked in `docs/ART_DIRECTION.md`, via a scripted piecewise hue remap (only the stock reddish band shifts to green, so untouched hues and every file's exact canvas dimensions/`chrome.yaml` sub-region rects are preserved — verified byte-for-byte identical dimensions before/after). A real finding surfaced doing this: `sidebar.png`'s "no radar built yet" placeholder art (`chrome.yaml`'s `sidebar-allies`/`sidebar-soviet` `radar:` regions) and `loadscreen.png` contained the **literal stock Allied chevron and Soviet hammer-and-sickle logos** baked into this mod's own committed art. Both were replaced with a procedural placeholder emblem (gold hexagon/sun motif, locked palette) rather than ship unrelated faction IP while the rest of Phase 6 is pending. The recolor/emblem script is checked in as `mods/sungrid/uibits/reskin_chrome.py`, with `mods/sungrid/uibits/PLACEHOLDER_ART.md` alongside it — a file-by-file table of exactly which pixels are placeholder, their pixel-rect location, and how a human designer replaces them (hand-paint over the existing canvas, or tweak the script's palette/shape constants and re-run), co-located with the art specifically so it doesn't require re-reading this backlog entry to find.

Cursors (`cursors.yaml`) and terrain tilesets (`mods/sungrid/tilesets/*.yaml`) are **not** touched by this pass and remain fully stock — both are Westwood `.shp`-format sprite sheets that need OpenRA's built `utility` tool (from the fetched `engine/`) to decode/encode, which wasn't available in the environment this pass was done in. Same for the main-menu shellmap (`maps/desert-shellmap/`, distinct from the loading-screen splash `loadscreen.png` above) — its terrain is the same blocked `.shp` format. Mod-chooser chrome and rendered-client verification (including confirming the Phase 3/4 Grid Reserve HUD still reads cleanly against the new skin) also remain open.

**Labels:** `phase:6`, `type:art`, `area:ui`

**Phase:** 6 — World & UI Visual Identity Overhaul (see `docs/ROADMAP.md`, `docs/ART_DIRECTION.md`)

**Purpose:** `docs/ROADMAP.md`'s Phase 6 deliverables call for custom UI chrome "replacing stock RA's beige/gold frame." This is a first pass toward that, using the same "programmatic first pass now, real artist pass later" approach issue #12 used for Solar Array — and, like #12, it surfaced a real content problem (literal faction IP in the mod's own art) worth fixing immediately rather than leaving until a full art pass.

**Scope:**
- Recolor `dialog.png`, `sidebar.png`, `loadscreen.png`(+2x/3x) to the locked palette in `docs/ART_DIRECTION.md`, preserving exact canvas dimensions and `chrome.yaml` region geometry.
- Replace the literal Allied/Soviet logos found in `sidebar.png`/`loadscreen.png` with a placeholder emblem — not final logo art, but not shipping unrelated faction IP either.
- Out of scope: cursors, terrain tilesets, the main-menu shellmap (all blocked on engine-build access), mod-chooser chrome, unit/building sprites, real designer logo art.

**Dependencies:** None blocking for this first pass. Cursors/terrain/shellmap need an environment where `make`/`fetch-engine.sh` can actually build the engine (for `utility`'s SHP encode/decode).

**Definition of done for this issue:** Chrome PNGs read as Sungrid Protocol rather than stock RA, with no literal Allied/Soviet branding remaining, and no regression to `chrome.yaml`'s region geometry. **Met by the first pass above.** Remaining Phase 6 scope (cursors, terrain, shellmap, mod-chooser chrome, rendered-client verification, a real designer pass replacing the placeholder emblem) tracked as follow-up work, not part of this issue.

---

### 14. Replace Flame Infantry and Flame Tower — DONE

**Status:** A tone/content call (immolation weapons don't fit the project), not a balance or design-doc-driven change, so there's no RFC/spec to update. Initially implemented as a straight removal, then revised to a like-for-like **replacement** so the Soviet tech tree doesn't lose a slot: `E4` (Flame Infantry) → **`DISR`, Disruptor Trooper**; `FTUR` (Flame Tower) → **`ARCT`, Arc Turret**. Both replacements keep the original's exact `Buildable`/`Health`/`Armor`/cost/prerequisite/tech-level slot and the same chassis art (`e4.shp`/`ftur.shp`+bib, reused under the new actor ids — the models themselves were never the issue, only the weapon), so the tech tree, AI build orders, and balance are unchanged in shape. Only the weapon changed:
- **`Disruptor`** (replaces `Flamer`) and **`ArcDischarge`** (replaces `FireballLauncher`), `mods/sungrid/weapons/other.yaml` — same damage/spread/versus/burst numbers as the weapons they replace, `DamageTypes` swapped from `FireDeath, Incendiary` to `ElectricityDeath`, and no napalm/scorch effects (`LeaveSmudge` now `SmudgeType: Crater`, no `CreateEffect`).
- Fluent text reframes both as grid-current/disruptor-based rather than fire-based.

Every reference updated to point at the new ids instead of dangling or disappearing:
- `mods/sungrid/rules/ai.yaml`: `arct` added back into `EnemyBaseBuildingTypes`, all four bot tiers' `DefenseTypes`/`BuildingFractions`/`BuildingDelays` (same weights `ftur` had: 3/2000, 10/1500, 13, 2), and all four `ProtectionTypes` lists.
- `mods/sungrid/maps/desert-shellmap/rules.yaml`: paratrooper `DropItems` now drops `DISR` where it used to drop `E4`.
- `DISR`'s `Prerequisites` points at `arct` (was `ftur`) — the coupling itself (trooper requires the tower first) is preserved, just renamed.
- The Giant Ant's `AntFireball` weapon (which inherited from the now-removed `FireballLauncher`) was re-pointed at the shared `^FireWeapon` template both it and `FireballLauncher` originally descended from, with the two fields it needed (`Projectile.TrailImage`/`Image`) copied in explicitly — unaffected by the Flamer/FireballLauncher removal either way.

**Labels:** `type:content`, `type:bug`

**Phase:** Not tied to a specific roadmap phase — a tone/content correction applicable regardless of phase.

**Purpose:** Direct tone call: flamethrower/incendiary-against-infantry weapons don't fit the project. Replacing rather than deleting keeps the Soviet early-game tech tree (an anti-infantry static defense, an anti-structure trooper gated behind it) intact rather than quietly losing two roster slots.

**Scope:**
- Replace `E4`/`FTUR` with `DISR`/`ARCT`, reusing the original chassis art and every `Buildable`/cost/prerequisite/tech-tier value unchanged.
- New `Disruptor`/`ArcDischarge` weapons matching the original `Flamer`/`FireballLauncher` damage numbers, re-themed away from fire.
- Update every AI list/dict, the map drop table, and the actor-to-actor prerequisite to reference the new ids.
- Out of scope: other fire-based weapons (e.g. `Napalm`, used by an airstrike-style support power) — only the two units named were in scope.

**Dependencies:** None.

**Definition of done:** `DISR`/`ARCT` are buildable in the same tech-tree slot `E4`/`FTUR` occupied, with equivalent stats and no fire/incineration mechanic; no dangling reference to the old or new ids anywhere in `mods/sungrid`. **Met.** Still needs the same engine-build verification every other content change in this backlog is pending on (no build access in this environment) — in particular, confirming `ftur.shp`/`e4.shp` (pulled from the RA content pack, not committed in this repo) actually render correctly under the new `arct`/`disr` sequence keys.

---

### 15. Rename the two playable sides away from "Allies"/"Soviet" — PARTIALLY DONE

**Status:** The two umbrella sides are renamed in every player-facing string: **Allies → The Consortium** (capital/technocratic bloc), **Soviet → The Assembly** (scarcity-adapted, improvisational bloc) — a direct fiction request, not derived from a design doc. Updated in `mods/sungrid/fluent/rules.ftl`: the `faction-allies`/`faction-soviet`/`faction-randomallies`/`faction-randomsoviet` fluent entries, and every building/unit name or description that said "Allied"/"Soviet" as an adjective (Tech Center, Barracks, the two fake-structure decoys, Medium/Heavy Tank's flavor text).

**What's deliberately left unrenamed, and why:** the umbrella rename does **not** touch the five individual playable country sub-factions underneath it (`faction-england`/`france`/`germany` under the old Allies side, `faction-russia`/`faction-ukraine` under the old Soviet side, each with real-world-coded special units — British Spy, Tesla Tank, Demolition Truck, etc.) — that's a separate, larger creative decision (new names for five sub-factions, and specifically whether "Russia"/"Ukraine" as opposing in-game factions is something to keep given real-world context) that shouldn't be assumed. Also left alone: every place "Allies"/"Soviet" appears as an **internal identifier** rather than displayed text — `~structures.allies`/`~structures.soviet` prerequisite conditions, `Side: Allies`/`Side: Soviet` in `world.yaml`'s `Faction` definitions, `RandomAllies`/`RandomSoviet` palette-remap keys in `chrome.yaml`, `Allied*`/`Soviet*` notification keys in `audio/notifications.yaml` (the audio files themselves are still stock RA voice lines literally saying "Soviet Empire has fallen" — a Phase 7 audio-pass concern, not a text one), `Soviets:`/`Allies:` palette keys in `campaign-palettes.yaml`, and the ~300 `Owner: Allies`/`Owner: Soviets`/`PlayerReference@Allies`/`PlayerReference@Soviets` entries in the main-menu shellmap (`maps/desert-shellmap/map.yaml`) — none of these are ever displayed as text to a player, so renaming them would be pure internal-plumbing churn with real risk of a typo silently breaking the shellmap or a prerequisite gate.

**Labels:** `type:content`

**Phase:** Not tied to a specific roadmap phase — a tone/fiction correction applicable regardless of phase.

**Purpose:** `docs/BACKLOG.md`'s own earlier audits (and a direct ask) flagged that the two sides were still literally named "Allies"/"Soviet" — the single most player-visible remaining piece of unrenamed Red Alert content, read on every faction-picker screen and in dozens of unit/building tooltips.

**Scope:**
- Rename the two umbrella `Faction` display names and every adjectival "Allied"/"Soviet" use in building/unit fluent text.
- Leave internal ids, palette keys, notification keys, and shellmap ownership data untouched — not player-visible, not in scope.
- Out of scope: the five sub-faction names, their real-world-coded special units, and the RA-original stock voice-line audio.

**Dependencies:** None.

**Definition of done for this pass:** No player-facing string reads "Allies"/"Allied"/"Soviet" anywhere in `mods/sungrid` (confirmed via a full grep of `mods/sungrid/fluent/`). **Met.** Sub-faction naming and the audio pass remain open, tracked separately rather than folded into this issue.

---

### 16. Menu & intro first-boot redesign — FIRST PASS DONE, mainmenu layout/cursors/shellmap terrain still blocked

**Status:** Direct ask: the game should read as distinctly not-Red-Alert from the moment it boots, not just once you're in a match. Three things landed in this pass:

- **Fixed a real regression from issue #14:** `maps/desert-shellmap/map.yaml` (the map that runs as the animated main-menu background) still placed six actors as `ftur` — the Flame Tower removed in #14 and replaced with `arct` (Arc Turret). Since `FTUR` no longer exists as an actor type, the shellmap would have failed to load its background battle entirely — the main menu itself was broken by that earlier change and this went unnoticed because there was no build/render access to catch it. All six (`Actor68`, `112`, `113`, `114`, `187`, `188`) now place `arct` instead.
- **Replaced `mods/sungrid/icon.png`/`icon-2x.png`/`icon-3x.png`** (the window/taskbar icon, and the icon shown for this mod in the OpenRA mod chooser — arguably the single most-seen-at-boot asset there is): the stock file was a literal Soviet red star with a hammer-and-sickle, unmodified since the Phase 1 content port. Replaced outright with the same procedural gold-hexagon/sun/green-band emblem used elsewhere in the Phase 6 chrome pass (`reskin_chrome.py`'s new `process_icons()`), at each file's existing canvas size (32/64/96px).
- **Reworded two loading-screen tip strings** (`loadscreen-loading` in `fluent/mod.ftl`) that referenced other franchises' iconography with no thematic tie to Sungrid ("Activating Skynet...", "Compiling EVA...") to grid/energy-flavored equivalents ("Balancing the Grid...", "Composting Scrap...").

**What's still blocked, and why:** the things that would move the needle most are exactly the items issue #13 already flagged as needing a built engine or new authored assets, unchanged by this pass:
- **Main menu widget layout itself** (button arrangement, title placement) is `common|chrome/mainmenu.yaml` per `mod.chrome.yaml` — engine-owned, not overridden by `mods/sungrid`. The Phase 6 chrome pass already reskins everything that layout draws from (`dialog.png`/`sidebar.png`/`loadscreen.png`'s colors and emblem, the custom `Title` font), so the visual *content* is already Sungrid; a from-scratch widget layout override would need to duplicate the engine's `MainMenuLogic` widget-ID contract with no way to render/verify it in this environment — deferred rather than risk a silent breakage.
- **Cursors and terrain tilesets** (including the shellmap's own terrain, distinct from its actor placement fixed above) are unchanged stock `.shp` assets — same `utility`-tool/build-access blocker as issue #13.
- **Main menu music.** The main menu's background track is `audio/music.yaml`'s `intro` entry (`Hidden: true`, i.e. not in the jukebox list — directly referenced by id) — this is stock Red Alert's own theme audio file, arguably as recognizable as the visuals were. Changing it needs a newly composed/licensed track, which is explicitly Phase 7 (`docs/ROADMAP.md`'s "Unit & Audio Identity Pass") scope, not something this pass can produce.
- **FMV intro / mod-chooser splash video**, if any, is stock content-pack video, same asset-authoring blocker as issue #13.

**Labels:** `phase:6`, `type:art`, `type:bug`, `area:ui`

**Phase:** 6 — World & UI Visual Identity Overhaul (see `docs/ROADMAP.md`, `docs/ART_DIRECTION.md`)

**Purpose:** A player's very first impression is the mod-chooser icon, the boot window icon, and the main menu — if any of those still read as stock Red Alert (or are broken outright), everything else in Phase 6 is undercut before a match even starts.

**Scope:**
- Fix the `ftur` shellmap actor-id regression from issue #14.
- Replace the literal stock Soviet icon set with the locked Phase 6 emblem.
- Polish loading-tip copy for thematic consistency.
- Out of scope (blocked, tracked here for visibility): main menu widget layout, cursors, terrain tilesets (including the shellmap's own terrain), main menu music, any FMV/video intro.

**Dependencies:** None blocking for this pass. The remaining items need either a built engine (`fetch-engine.sh`/`make`, for `utility`'s SHP encode/decode and for actually rendering/verifying a `mainmenu.yaml` override) or new composed audio/video assets (Phase 7).

**Definition of done for this pass:** The shellmap loads without a dangling actor reference, and the icon shown in the taskbar/window chrome/mod chooser is Sungrid's own emblem rather than a stock faction logo. **Met.** Main menu layout, cursors, terrain, and music remain open, explicitly tracked above rather than implied "done" by this issue's title.

---

### 17. Unblock and verify engine-build access for cursors/terrain — RESOLVED, ready to hand to an art/wiring pass

**Status:** Issues #13 and #16 both named the same recurring blocker for the rest of Phase 6: no session doing that work had access to a built engine, so `utility`'s `.shp` encode/decode could never be exercised. `docs/PLAYTESTING.md`'s "Headless / automated testing" section already documented the environment recipe from #9/#10/#12's work (apt-installed `dotnet-sdk-8.0`, the `CryptoUtil.SHA1Hash([])` ambiguity workaround, the `ra-quickinstall` content package), but nobody had actually run it through to the specific commands #13/#16 need. This pass did:

- **Engine build, from this repo's own history, no external download needed.** `mod.config`'s `ENGINE_VERSION` (`bf4102a0...`) was pinned to the exact commit this repo's own `bleed` branch sat at — so `./engine` was populated directly from a `git worktree add`/checkout of `origin/bleed` instead of fighting `fetch-engine.sh`'s zip download, which a scoped GitHub token/proxy may block. **Note for reproducing this: `bleed` has since been deleted from the remote** (see `CLAUDE.md`'s "Working conventions"), but its history is not lost — `main` was built directly on top of it, so `git checkout <ENGINE_VERSION SHA>` (or `git worktree add`/`git show` against that SHA) still works against `origin/main` in any full (non-shallow) clone; a shallow clone may need `git fetch --unshallow` first. Confirmed the pinned commit hits the documented `CS0121` `CryptoUtil.SHA1Hash([])` ambiguity under SDK `8.0.128` (installed via `sudo apt-get install -y dotnet-sdk-8.0`); applying the one-line local-only fix (`Array.Empty<byte>()`) in the gitignored `engine/` let `make` complete with **0 warnings, 0 errors** for both the engine and `OpenRA.Mods.Sungrid` — the first time Phase 3's Grid Reserve traits and Phase 5's building roster have been confirmed to compile by anyone/anything other than a manual one-off (see below on CI).
- **Content assets, legitimately.** Fetched `ra-quickinstall.zip` from a mirror in `ra-quickinstall-mirrors.txt`, verified its SHA1 matches the one already documented in `PLAYTESTING.md`, extracted into `<SupportDir>/Content/ra/v2/`. This is OpenRA's own official freeware redistribution, not a piracy workaround.
- **The actual thing #13/#16 needed proven, not just theorized:** extracted the real `mouse.shp` (the file `cursors.yaml`'s stock cursor definitions point at) via `utility.sh --extract`, decoded it to 222 individual PNG frames via `--png mouse.shp temperat.pal`, and re-encoded those PNGs back into a working `.shp` via `--shp` — a clean round-trip. Repeated the same for a terrain tile (`clear1.tem`, a `temperat.yaml` template) via `--extract`/`--png`/`--shp`.
- **One real technical wrinkle surfaced, worth flagging before someone starts the actual art pass:** `--shp` always writes a generic SHP-TS-style container, not a byte-identical re-encode of the original `.tem` TmpRA format. Reconstructing a tileset template likely means pointing `tilesets/temperat.yaml`'s `Images:` field at the new `.shp` output (the mod's `SpriteFormats` list already includes `ShpTS` alongside `TmpRA`) rather than assuming the round-trip preserves the `.tem` container — this wasn't tested end-to-end in a running client and should be the first thing whoever picks up the actual terrain reskin confirms.

**A second, unrelated finding surfaced doing this:** GitHub Actions shows **zero recorded workflow runs ever** on this repo, despite `ci.yml` being configured to trigger on every push/PR to `main`. Every "implemented, needs engine-build verification" status note across this backlog (issues #7, #8, #11, #14) was written assuming CI would eventually compile it — it apparently never has. This pass's manual `make` is the first real compile confirmation for any of that code. Worth checking whether Actions is disabled at the repo level the same way Issues is (see this file's intro) — if so, that's a bigger gap than any single issue here.

**Labels:** `phase:6`, `type:engine`, `area:ui`

**Phase:** 6 — World & UI Visual Identity Overhaul (see `docs/ROADMAP.md`)

**Purpose:** Every Phase 6 status note since #13 named the same blocker without anyone actually testing whether it still held. It didn't — this closes that gap so the remaining Phase 6 work (real cursor art, terrain retexture, main menu widget layout) is scoped purely as art/design/wiring work, not environment access.

**Scope:**
- Document a working recipe for building the engine and exercising `utility`'s SHP tooling without relying on `fetch-engine.sh`'s network path or a full manual RA install (this issue; `docs/PLAYTESTING.md` already carries the detailed steps).
- Prove the cursor and terrain `.shp`/`.tem` decode→edit→encode loop actually works, not just that the commands exist.
- Flag the `ENGINE_VERSION`-pin compile bug and the CI-never-ran finding for a real decision rather than silently working around them forever.
- Out of scope: doing the actual cursor/terrain art, verifying the round-tripped assets render correctly in a live client (no display was exercised in this pass — `PLAYTESTING.md`'s Xvfb recipe covers that for whoever picks this up next), fixing CI or bumping `ENGINE_VERSION`.

**Dependencies:** None blocking. Builds on the environment recipe `PLAYTESTING.md` already documented from #9/#10/#12.

**Definition of done:** A real `.shp` cursor and a real `.tem` terrain tile both round-tripped through `utility.sh --extract`/`--png`/`--shp` without error, using a legitimately-obtained content package and a from-source engine build. **Met.** Two decisions are now ready for a human call rather than another engineering pass rediscovering the same blocker: (1) `ENGINE_VERSION` is pinned to a commit that doesn't compile under current `.NET 8` SDK patch versions — per `docs/CONTRIBUTING.md`'s RFC process for engine bumps, this needs either a documented required local patch step or a deliberate re-pin, not a silent per-session workaround; (2) CI has never actually run — worth confirming whether Actions is disabled repo-wide before assuming any future green check means anything.

---

### 18. Phase 6 terrain reskin (temperate, snow, desert) — FIRST PASS DONE for all three, live-client verification still open

**Status:** Recolored the temperate tileset toward `docs/ART_DIRECTION.md`'s locked palette via a **palette-only** edit, not by touching individual tile sprites. `mods/sungrid/bits/reskin_terrain_palette.py` reads the stock `temperat.pal` (extracted via `utility.sh --extract`, per issue #17's now-working recipe) and applies a piecewise hue remap — the dominant tan/dirt/rust band (hue 0-45°) shifts toward the locked green, a small set of near-pure bright highlights (ore/gem glint accents) shift toward the locked sun-gold hex instead so they stay visually distinct from the green ground, and blues (water)/grays (rock, roads) are left untouched. Output is a new file, `mods/sungrid/bits/sungrid-temperat-terrain.pal`, and `rules/palettes.yaml`'s `PaletteFromFile@terrain-temperat` now points at it instead of stock `temperat.pal`.

**Why palette-only, and why it's safe:** `rules/palettes.yaml` already declares terrain (`Name: terrain`) and units/buildings (`Name: player`) as separate `PaletteFromFile` entries, even though both loaded from the same stock file before this change. Repointing only `terrain`'s `Filename` recolors terrain tiles and neutral scenery (trees/rocks, which render via the same `terrain` palette) without touching unit, building, or weapon-effect colors — those traits still load the unmodified stock `temperat.pal`. It also means zero risk to tile geometry/boundaries (the actual `.tem` sprite data is never touched, only the color each index maps to), sidestepping the exact risk `docs/ROADMAP.md`'s Phase 6 section calls out about individual tile-sprite edits.

**First iteration was too subtle to matter:** a straight port of the chrome pass's hue band (±25° from red) only touched 12% of the tileset atlas's pixels at low magnitude — barely perceptible once composited. Widened to a 45° band (verified against the actual stock palette dump, not guessed) to catch the dominant tan "clear ground" tone; this touches ~22% of pixels with a visually obvious result, confirmed via `utility.sh --dump-sheets` (the same composited sprite-sheet-plus-palette code path the live game renders through) diffed against a stock-palette render of the same tileset.

**Labels:** `phase:6`, `type:art`, `area:world`

**Phase:** 6 — World & UI Visual Identity Overhaul (see `docs/ROADMAP.md`, `docs/ART_DIRECTION.md`)

**Purpose:** `docs/ROADMAP.md`'s Phase 6 deliverables call for a reskinned temperate tileset with a "living, reclaimed industrial" look. This is a first pass toward that — same "programmatic first pass now, real artist pass later" approach issues #12/#13 used, adapted for terrain's palette-based rendering instead of per-sprite art.

**Scope:**
- Recolor the temperate tileset's terrain-only palette per the locked palette in `docs/ART_DIRECTION.md`, leaving tile geometry, water, and unit/building/effect colors untouched.
- Verify via the actual composited sprite-sheet render (`--dump-sheets`), not just the raw palette swatch, since what matters is how it looks once tiles are drawn.
- Out of scope: individual tile sprite/decoration art, cliffs/scenery actor sprites themselves (only their palette), live-client rendered verification with a real camera view (attempted twice now, still not completed — see below), the main-menu shellmap's own terrain (uses the `DESERT` tileset, but its own actor placements, not this palette-only pass's scope in the sense of a rendered-client check).

**Follow-up pass — snow and desert (same issue, same technique):**
- **Snow:** the temperate pass's exact recolor logic ported directly, no adjustments needed. Snow's dominant "clear ground" color (white/light gray, near-zero saturation) is never matched by the hue-based touch condition, so actual snow stays snow — only the exposed dirt/rock breaking through it shifts toward green. 79/256 palette entries changed, confirmed via `--dump-sheets` diffed against stock: cliff structure, water, and the snow itself all read correctly, with visible green moss/dirt patches where the stock render showed brown/olive.
- **Desert:** the direct port does not work and was caught before shipping, not after. Desert's dominant "clear ground" color sits inside the same warm hue band the recolor targets (unlike temperate/snow, where it's a minority accent) — a straight port turns the whole visible sand surface solid green, erasing the desert identity outright, confirmed visually via `--dump-sheets` (not just inferred from the entry count). A brightness-based taper was tried next and still read as "green field" — so much of what looks like sand spans a wide brightness range, not just the brightest highlight, that a gradual reduction still washed the whole surface. What actually worked: a hard brightness cutoff (`reskin_terrain_palette.py --max-value=0.5`) that recolors only entries at or below that value, leaving bright sunlit dune sand untouched and shifting only darker shadowed crevices/rock toward green. 54/256 entries changed; confirmed visually — desert still reads as desert, with a distinct, deliberate green accent in the low spots, not a wash.
- `reskin_terrain_palette.py` now takes an output filename and an optional `--max-value=N` hard cutoff as arguments, generalizing what was previously temperate-only, hardcoded logic.
- `rules/palettes.yaml`'s `PaletteFromFile@terrain-snow`/`@terrain-desert` now point at `sungrid-snow-terrain.pal`/`sungrid-desert-terrain.pal` respectively, same pattern as temperate's entry.

**Dependencies:** Builds directly on issue #17's engine-build/content-access recipe.

**Definition of done for this pass:** All three tilesets visibly read as recolored toward the locked palette when composited (verified via `--dump-sheets` diff against stock for each), with tile geometry, water, and non-terrain sprite colors unaffected, and each tileset's own biome identity (snow reads as snow, desert reads as desert) intact rather than replaced. **Met for the composited-sheet verification, for all three tilesets.** Not yet met, and attempted twice now without success: an actual live-client screenshot with a real camera view — Xvfb + a quick-loaded skirmish, including a longer stabilization wait on the second attempt to rule out a timing issue. Sidebar/minimap chrome render correctly both times; the world viewport is fully black regardless of wait time, because the no-bots `Launch.Map` quick-load path (`ServerType.Local`, not `Skirmish`) places no starting units anywhere on the map, so there's no vision/shroud-clearing at all — not a rendering defect, and not something more patience fixes. Confirming this needs the documented `Launch.SkirmishBots` engine patch from `docs/PLAYTESTING.md` (a real, if temporary, C# addition to the gitignored `engine/`), which is a large enough undertaking that it's better scoped as its own follow-up than folded into another attempt at this issue.

---

### 19. GitHub Actions turns out not to be disabled — first real CI run found and fixed 4 latent bugs

**Status:** Issue #17 flagged "CI has never actually run — worth confirming whether Actions is disabled repo-wide" as an open question. It wasn't disabled: a docs-only PR (#27) that happened to also touch `mod.config` and `.github/workflows/ci.yml` (outside `ci.yml`'s `paths-ignore: '*.md'` filter) triggered the very first Continuous Integration run in this repo's history, on both the Linux and Windows jobs. It found real problems immediately:

- **4 analyzer errors** in `OpenRA.Mods.Sungrid/GridReserve/` (Phase 3/4 code, never compiled by anything but a manual one-off before — see issue #17): an unused `using OpenRA.Network;` in `GridReserveController.cs`, unused `using OpenRA.Traits;` in both `GridReserveHudLogic.cs` and `GridReserveStandingsLogic.cs` (`IDE0005`), and a manual `bool` field plus expression-bodied getter in `GridReserveController.cs` that should be an auto-property (`IDE0032`). Fixed by removing the dead imports and converting `Enabled` to `public bool Enabled { get; private set; }`.
- **45 rules/map validation errors** (`make test`), all pre-existing content bugs invisible until `--check-yaml`/map-testing actually ran for the first time:
  - `rules/misc.yaml`'s Soviet heavy-squad crate reward and all three `rules/ai.yaml` `UnitBuilderBotModule` tiers still referenced the removed `e4` (Flame Infantry, replaced by `disr`/Disruptor Trooper in issue #14) — that rename's own notes claimed every reference was updated, but crate rewards and AI unit-composition weights were missed. Fixed: `e4` → `disr` in both files.
  - `SGDRN` (Drone Bay)'s `Prerequisites` referenced `oilb` — not a dangling id (a civilian neutral oil-derrick prop actor genuinely named `OILB` still exists on many maps), but the wrong id: it doesn't have a `Buildable` trait, so it can never satisfy a prerequisite. The actual Recycling Depot (renamed `OILB`→`RCYD` specifically to avoid colliding with this civilian prop, per an earlier fix referenced in issue #17) was the evident intended target. Fixed: `oilb` → `rcyd`.
  - `SGTUR` (Grid Defense Turret) and `SGREL` (Smart Grid Relay) both listed `powr` (Solar Array's actor id) as a prerequisite, but `POWR`/`APWR` both carry a `ProvidesPrerequisite: Prerequisite: anypower` trait, which replaces rather than supplements the default auto-provided own-id prerequisite — so `powr` was never actually satisfiable, and every other power-gated building in the ruleset already correctly requires `anypower` instead. Fixed: `powr` → `anypower` in both.
- Confirmed a real, previously undocumented SDK-patch-version divergence beyond issue #17's `CryptoUtil` finding: CI's `actions/setup-dotnet@v5`-installed SDK (`8.0.422`) does not hit that `CryptoUtil.SHA1Hash([])` ambiguity at all (the engine step built clean, 0 warnings/0 errors, no workaround needed) — it's specific to newer patch versions like the apt-installed `8.0.128` used in issue #17's manual verification. The reverse also showed up: a local `dotnet build -c Debug -warnaserror` against the same commit under `8.0.128` reported ~921 `IDE0055` formatting errors across vendored `engine/` source that CI's `8.0.422` never flags at all. Local verification under a different SDK patch version is not a reliable stand-in for CI's actual result in either direction.

**Labels:** `type:bug`, `type:content`, `type:engine`

**Phase:** Not tied to a specific roadmap phase — cross-cutting correctness fixes surfaced by CI running for the first time.

**Purpose:** Resolves issue #17's open "is CI actually disabled" question (no — it just hadn't been triggered by anything since `paths-ignore` skips markdown-only changes and every prior PR happened to stay within that filter), and fixes every defect that first real run surfaced rather than treating a suddenly-working safety net as someone else's problem.

**Scope:**
- Fix the 4 analyzer findings and 45 rules/map validation errors listed above.
- Document that CI actually works and was never disabled.
- Out of scope: auditing for further latent bugs beyond what this one CI run surfaced (a full audit would need deliberately re-running CI against every historical PR, which is disproportionate); the `ENGINE_VERSION`/SDK-patch-version RFC issue #17 already flagged, still open.

**Dependencies:** None blocking.

**Definition of done:** CI green on both Linux and Windows jobs for a real PR. **Met** — confirmed via the actual re-triggered CI run (both jobs completed with conclusion `success` on PR #27), not just the local `utility.sh --check-yaml` verification (also clean) that preceded it. `docs/BACKLOG.md`'s and `CLAUDE.md`'s "CI has never run" language is now stale and updated accordingly.

---

### 20. RFC: Re-pin ENGINE_VERSION to a patched commit fixing the CryptoUtil ambiguity — APPROVED AND IMPLEMENTED

**Problem:** `mod.config`'s `ENGINE_VERSION` is pinned to `bf4102a029f132824d682069fce1105d56fc5e96`. That exact commit fails to compile under some `.NET 8` SDK patch versions with a `CS0121` ambiguous-overload error (`CryptoUtil.SHA1Hash([])` — the empty collection expression matches both the `byte[]` and `string` overloads). Confirmed behavior:
- Fails under `8.0.128` (installable via `sudo apt-get install -y dotnet-sdk-8.0` on Ubuntu/Debian — a completely ordinary, likely-common local setup path).
- Builds clean under `8.0.422` (what `actions/setup-dotnet@v5` currently resolves to on GitHub's hosted runners, hence CI itself has never hit this — see issue #19).

This means the project currently only "works" by accident of which exact SDK patch version happens to be installed, with no visible error message pointing at the cause. Anyone building locally with a newer/different patch than CI's is likely to hit a hard, confusing compile failure on their very first `make`.

**Why this needs an RFC:** Any `ENGINE_VERSION` change is `type:engine` per `docs/CONTRIBUTING.md`'s RFC workflow, gated on a design issue before implementation — this is that issue.

**Proposed solution (validated, not just theorized):** Pin to a single cherry-picked fix on top of the exact same commit, rather than bumping to a newer upstream commit.

- No external fork needed: `richardkfm/sungrid-protocol` started as a direct fork of the OpenRA engine, and `bf4102a...` — the exact pinned commit — is still fully present in this repo's own history (it's an ancestor of `main`, even though the old `bleed` branch pointer that used to name it directly was deleted per issue #17's cleanup).
- A new branch, `engine-patch/bf4102a-cryptoutil-fix`, starts at that exact commit and adds one line on top (commit `83c2b72`): `CryptoUtil.SHA1Hash([])` → `CryptoUtil.SHA1Hash(Array.Empty<byte>())`, unambiguously resolving to the `byte[]` overload with identical behavior.
- Verified end-to-end: the commit's GitHub archive URL (`https://github.com/richardkfm/sungrid-protocol/archive/83c2b72.../zip`) downloads successfully, and the resulting tree builds with **0 warnings, 0 errors** under `8.0.128` — the exact SDK version that fails against the current pin.

**Concrete change, if approved:**
```
mod.config:
  ENGINE_VERSION="83c2b72eec1ec493b9ed6e6b631bbab7f270929a"
  AUTOMATIC_ENGINE_SOURCE="https://github.com/richardkfm/sungrid-protocol/archive/${ENGINE_VERSION}.zip"
```
(`AUTOMATIC_ENGINE_SOURCE` currently hardcodes `OpenRA/OpenRA`'s archive URL — it needs to point at this repo instead, since that's where the patched commit lives.)

**Risk assessment:** Effectively zero behavioral drift. The change is a single disambiguating call rewrite with identical runtime output — not a real engine upgrade, and none of the months of intervening upstream OpenRA history that a genuine version bump would drag in (which could break the Grid Reserve traits and Phase 5 building YAML written against this exact commit's API surface, per `docs/ARCHITECTURE.md`'s original rationale for pinning in the first place).

**Alternatives considered:**
1. **Do nothing.** CI (`8.0.422`) isn't affected, so merges keep working. Rejected as the primary fix: leaves every future local contributor to rediscover this exact failure with no clear error pointing at the cause, indefinitely.
2. **Document the workaround only** (already partly done in `docs/PLAYTESTING.md`, from issue #17's investigation). Zero risk, zero engineering cost, but doesn't fix the underlying fragility — still requires an active memory of "go read that one subsection" the first time someone hits it cold.
3. **Bump `ENGINE_VERSION` to a current upstream commit.** Rejected for now: solves this one bug but reintroduces the exact migration-risk tradeoff `docs/ARCHITECTURE.md` deliberately avoided by pinning — real API drift across months of upstream changes, needing a full re-validation pass across Grid Reserve and the Phase 5 building roster. Disproportionate for a one-line compile fix; could be revisited separately if there's ever a reason to track upstream more closely.
4. **Pin to a personal fork of `OpenRA/OpenRA` itself**, per `docs/ARCHITECTURE.md`'s originally-stated fallback for engine-level friction points. Works, but needs a separate repo to own and maintain — strictly more overhead than option in "Proposed solution" above for the same one-line result, now that it's confirmed this repo's own history already contains everything needed.

**Labels:** `type:engine`, `type:design`, `risk:scope-trap`

**Phase:** Not tied to a specific roadmap phase — cross-cutting build-tooling fix.

**Scope:**
- Decision needed: approve the re-pin above, or direct a different approach (see alternatives).
- If approved: update `mod.config`'s `ENGINE_VERSION`/`AUTOMATIC_ENGINE_SOURCE` in a follow-up PR, confirm `fetch-engine.sh` still resolves/builds correctly against the new source, and remove or update the now-resolved workaround note in `docs/PLAYTESTING.md`.
- Out of scope: any actual upstream engine version bump (alternative 3 above); creating/maintaining a separate personal fork repo (alternative 4).

**Dependencies:** None blocking. Builds on issue #17's verification and the `engine-patch/bf4102a-cryptoutil-fix` branch already pushed.

**Definition of done:** A recorded decision (approve the re-pin, or an explicit alternative) — this RFC issue is about the decision, not the implementation. **Met** — approved. Implemented: `mod.config`'s `ENGINE_VERSION`/`AUTOMATIC_ENGINE_SOURCE` now point at the patched commit per "Concrete change" above. Verified via the real `fetch-engine.sh`/`make` flow (not a manual workaround) under `8.0.128` — the exact SDK version that failed against the old pin — with 0 warnings/0 errors.

**One real wrinkle during implementation, worth recording:** a PR was opened attempting to merge `engine-patch/bf4102a-cryptoutil-fix` directly into `main` (rather than just re-pointing `mod.config` at it). That's not how this is meant to work, and it doesn't merge cleanly: the branch is a snapshot of the *pre-SDK-migration* engine tree (`OpenRA.Game/`, etc. at the repo root, matching commit `bf4102a`'s original layout), while `main`'s own history deleted all of those root-level files as part of the SDK migration (engine content becomes a gitignored fetched dependency, not vendored source). Merging the two produces a modify/delete conflict on `Map.cs`, and force-resolving it in favor of the incoming side would resurrect the entire old engine tree as committed files in `main` — exactly what the Mod SDK pattern exists to avoid. That PR was closed unmerged. `engine-patch/bf4102a-cryptoutil-fix` is not meant to ever merge into `main` — it exists solely as a fetch target, downloaded by commit SHA via its GitHub archive URL, the same way `OpenRA/OpenRA` was downloaded from before.

---

### 21. Windows packaging job fails: missing `wine32`/multiarch breaks `rcedit` version-stamping — FIXED

**Problem:** The user manually pushed the `alpha1` tag to test `packaging.yml`'s release flow. The Linux AppImage job succeeded (and is confirmed the correct downloadable artifact: `SungridProtocol-alpha1-x86_64.AppImage`), but the Windows Installers job failed, and the macOS Disk Image job never started (stuck `queued`, `runner_id: 0` — a GitHub-hosted `macos-13` runner availability/queueing issue, not a repo config problem; no action taken here).

**Root cause (confirmed from the actual job log, not guessed):** `packaging/windows/buildpackage.sh` builds the Windows launcher `.exe` successfully, then shells out to `wine64 rcedit-x64.exe ... --set-product-version ...` to stamp version metadata and the icon onto it. The workflow's `Prepare Environment` step only installed `nsis wine64`. Wine's own first-run output says exactly what's wrong:
```
it looks like wine32 is missing, you should install it.
multiarch needs to be enabled first.  as root, please
execute "dpkg --add-architecture i386 && apt-get update &&
apt-get install wine32"
```
Ubuntu 22.04's distro-packaged `wine64` (6.0.3~repack) still depends on the `wine32`/i386 multiarch component for its own registry/config initialization, even to run a 64-bit-only tool like `rcedit-x64.exe`. Without it, Wine's first-run config bootstrap fails partway through, `rcedit` gets fed a broken/empty environment, and crashes immediately with `Fatal error: Unable to parse version string for ProductVersion` (exit code 1) — a downstream symptom of the missing dependency, not a bug in the version string itself.

**Fix:** `.github/workflows/packaging.yml`'s Windows job now runs `sudo dpkg --add-architecture i386` before `apt-get update`, and installs `wine32 wine64` (not just `wine64`).

**Scope:** This one workflow file, one job. Out of scope: the macOS job's `queued` stall (looks like GitHub-hosted macOS runner capacity, not a repo bug — worth a retry, not a config change); a real second release-tag test to confirm the fix end-to-end (needs another manual tag push from the user, since this session can't push tags/trigger releases itself without being asked).

**Dependencies:** None.

**Definition of done:** `packaging.yml` installs `wine32` alongside `wine64` for the Windows job. **Met.** Full green confirmation (re-running the release workflow against a new tag) is still pending — that's the user's call on when to cut the next test tag.

**Labels:** `type:build`, `type:ci`

**Phase:** Cross-cutting build-tooling fix (release packaging, not tied to a specific content phase).

---

### 22. Datacenter for AI and Drone Bay had no real tech-tree/logistics identity — FIXED

**Problem:** Design review of the two Phase 5 buildings found that despite their names and flavor text, neither did what it implied. `SGDAI` ("Datacenter for AI... battlefield analytics") only trickled a little cash and gave vision/cloak detection — it had the standard auto-provided `sgdai` prerequisite id, but nothing in the ruleset actually required it, so it never functioned as a tech gate the way `dome`/`atek`/`stek` do. `SGDRN` ("Drone Bay... autonomous delivery drones") produced no drones at all — it was purely a `ProximityExternalCondition` vehicle speed aura, a deliberate Phase 5 descope noted in `docs/BUILDINGS.md` at the time.

**Fix:**
- `SGDAI` is now a real tech gate: `PDOX` (Chronosphere), `IRON` (Iron Curtain), and `MSLO` (Missile Silo) all require `sgdai` in addition to their existing `atek`/`stek`/`techcenter` + `~techlevel.unrestricted` gates.
- `SGDRN` gained `Production`/`Exit`/`RallyPoint` traits (Vehicle queue), mirroring `WEAP`'s existing pattern, and now builds a new unit: `SGDRO` ("Recon Drone") in `mods/sungrid/rules/vehicles.yaml` — a fast, unarmed, wide-vision scout, `Inherits: ^Vehicle`, reusing `JEEP`'s sprite (`RenderSprites.Image: jeep`) per the same placeholder-art-reuse precedent as the rest of the Phase 5 roster. `SGDRO` requires both `sgdrn` and `sgdai`, so the AI Data Center is literally what unlocks the Drone Bay's drone production — tying the two buildings' fantasies together.
- The existing `CashTrickler`/`RevealsShroud`/`DetectCloaked` on `SGDAI` and the speed aura on `SGDRN` were kept as-is rather than removed, so the buildings still fill their original economy/logistics role in addition to the new gating role.
- Fluent descriptions for `actor-sgdai` and `actor-sgdrn` updated to mention the new tech-gate/production relationship; `actor-sgdro` added.

**Scope:** `mods/sungrid/rules/structures.yaml` (`SGDAI`, `SGDRN`, `PDOX`, `IRON`, `MSLO`), `mods/sungrid/rules/vehicles.yaml` (new `SGDRO`), `mods/sungrid/fluent/rules.ftl`. No new C# — same stock-trait-composition approach (`Production`, `Exit`, `RallyPoint`) already used by `WEAP`/`HPAD`.

**Verification:** Could not run `make test` (`./utility.sh --check-yaml`) in this environment — no fetched engine/`dotnet` available, the same constraint noted in issue #11. Manually verified: tab-consistent indentation matching surrounding YAML, no actor id collisions (`SGDRO` is unique), and every new `Prerequisites:` reference (`sgdai`, `sgdrn`) resolves to an actual actor definition. **A real engine build/YAML-check and a human playtest are both still needed post-merge** — same outstanding gap as the rest of the Phase 5 roster.

**Labels:** `type:content`, `type:balance`, `area:economy`, `area:logistics`, `area:intelligence`

**Phase:** 5 — Faction Flavor (follow-up correction to the original roster).

---

### 23. Recon Drone (SGDRO) drove on wheels — FIXED, now an actual flying unit

**Problem:** Issue #22's `SGDRO` ("Recon Drone", built from the Drone Bay) was implemented as a ground vehicle (`Inherits: ^Vehicle`, reusing `JEEP`'s sprite) — the fastest way to get "a drone gets built" working, but a drone that drives on wheels doesn't match the fantasy at all.

**Fix:** `SGDRO` moved from `mods/sungrid/rules/vehicles.yaml` to `mods/sungrid/rules/aircraft.yaml` and is now `Inherits: ^Helicopter`. Every existing flying unit in the roster is either an armed combat helicopter (`HELI`/`HIND`/`MH60`), a jet (`MIG`/`YAK`), or `TRAN` (Chinook transport, the only unarmed and fully-buildable helicopter) — no small "scout drone" sprite exists to reuse. `U2` ("Spy Plane") is the closer thematic match but is structurally unsuited: it's a `^NeutralPlane`-based, non-`Buildable` actor spawned only by a support power, with `-Selectable`/`-Voiced` stripped and no VTOL/hover — reusing it would mean undoing most of its overrides. `TRAN` was the better donor: already unarmed, already `^Helicopter`-based, so `SGDRO` reuses its sprite (`RenderSprites.Image: tran`), rotor animation overlays, and husk, but with stats scaled down (`HP: 6000` vs. `TRAN`'s 14000, `Speed: 170` vs. 128, `Cost: 500` vs. 900, no `Cargo`) and `RevealsShroud` widened (`Range: 10c0`) for a recon role. `SGDRN` (Drone Bay) now mirrors `HPAD`'s aircraft-production block (`Exit@1` geometry, `RallyPoint: ForceSetType: Helicopter`, `Production: Produces: Aircraft, Helicopter`, `Reservable`, `ProductionBar`) instead of `WEAP`'s vehicle one, since `SGDRN` already reuses `HPAD`'s sprite/footprint.

**One real wrinkle avoided, worth recording:** issue #22's own follow-up fix (commit `c434a83`) had already broken CI once by referencing a `notmobile` condition nothing granted. Before writing this version, the `^Helicopter`/`^Plane`/`^NeutralPlane` inheritance chain (`mods/sungrid/rules/defaults.yaml:587-687`) was checked to confirm exactly which conditions it grants (`airborne`, `cruising`) — `SGDRO` only references those plus `being-captured` (granted by the base `CaptureManager`), and does not reference `notmobile` anywhere.

**Scope:** `mods/sungrid/rules/aircraft.yaml` (new `SGDRO`), `mods/sungrid/rules/vehicles.yaml` (old `SGDRO` removed), `mods/sungrid/rules/structures.yaml` (`SGDRN`'s production block). No fluent text changes needed — `actor-sgdro`'s existing description never implied ground movement. No new C#, no new art.

**Verification:** Same constraint as issue #22 — no engine/`dotnet` available in this sandbox, so `make test` couldn't run locally; CI on the pushed branch is the first real check. Manually verified: every `RequiresCondition`/`PauseOnCondition` on the new block resolves to a condition actually granted in the inheritance chain, `SGDRN`'s `Production: Produces:` list matches `SGDRO`'s `Buildable: BuildAtProductionType: Helicopter`, `TRAN.Husk` (referenced by `SpawnActorOnDeath`) exists, and `SGDRO` is defined exactly once across the ruleset. **A real engine build/YAML-check and a human playtest are both still needed post-merge.**

**Labels:** `type:content`, `area:logistics`

**Phase:** 5 — Faction Flavor (second follow-up correction to the Drone Bay/AI Data Center pairing).
### 23. Windows packaging still fails after issue #21's fix: `rcedit` version string, not `wine32`, was the real cause — FIXED, confirmed on a real release tag

**Problem:** The user cut the `alpha2` release tag expecting issue #21's `wine32` fix to have resolved Windows packaging. It didn't: the `Windows Installers` job on the real `alpha2` run failed with the exact same crash as `alpha1` — `Fatal error: Unable to parse version string for ProductVersion` — even though `wine32` was installed correctly this time (confirmed in the job log: `wine32:i386` sets up cleanly, no multiarch complaint). The Linux AppImage job succeeded again, producing `SungridProtocol-alpha2-x86_64.AppImage`; the macOS job stayed stuck `queued` (same pre-existing GitHub-hosted `macos-13` capacity issue as before, unrelated to this repo — still out of scope).

**Root cause (confirmed from the actual `alpha2` job log — issue #21's `wine32` diagnosis was an incorrect guess, made without a second data point):** `packaging/windows/buildpackage.sh` builds a "backwards" version string for `rcedit --set-product-version` because rcedit's version parser (`parse_version_string` in electron/rcedit, confirmed from its source) rejects any string that doesn't start with a digit — it's just `swscanf_s(str, "%hu.%hu...")` chains, no fallback for a letter-led string. The swap logic is:
```sh
TAG_TYPE="${TAG%%-*}"
TAG_VERSION="${TAG#*-}"
BACKWARDS_TAG="${TAG_VERSION}-${TAG_TYPE}"
```
This only produces a digit-led string when `TAG` has a `type-version` shape like `release-20240101` (giving `20240101-release`). This repo's actual release tags are `alpha1`/`alpha2` — no dash — so `${TAG%%-*}` and `${TAG#*-}` both leave `TAG` unchanged, and `BACKWARDS_TAG` becomes `alpha2-alpha2`: still letter-led. rcedit rejects it immediately, before doing anything wine/multiarch-related. Installing `wine32` (issue #21) fixed a real but unrelated warning in the same log region and made no difference to this crash — the `alpha2` run proves it.

**Fix:** `packaging/windows/buildpackage.sh` now detects the no-dash case (`TAG_TYPE == TAG_VERSION` after the swap) and falls back to a synthetic digit-led string (`0-${TAG}`) instead of producing a letter-led one. Tags that do follow the `type-version` shape (`release-*`, `playtest-*`, `devtest-*`) are unaffected and keep the original backwards-swap behavior.

**Scope:** `packaging/windows/buildpackage.sh` only. Out of scope: the macOS `queued` stall (unrelated, pre-existing, GitHub-hosted runner capacity — not a repo config problem); renaming the `alpha1`/`alpha2` tag convention itself (the fix makes the script tolerate the existing convention rather than requiring the tags to change).

**Dependencies:** Builds on / corrects issue #21. `wine32` should stay installed — it's still needed for wine's own bootstrap — this just wasn't the blocking bug.

**Definition of done:** `BACKWARDS_TAG` is guaranteed to start with a digit for both dashed (`release-20240101` → `20240101-release`) and non-dashed (`alpha2` → `0-alpha2`) tags — verified locally by running the substitution logic standalone. **Met and confirmed end-to-end:** the `alpha17` release's `Release Packaging` run (2026-07-17) shows the `Windows Installers` job completing with `conclusion: success`, confirmed via the GitHub Actions API — the first real green Windows packaging job in this repo's history.

**Labels:** `type:build`, `type:ci`

**Phase:** Cross-cutting build-tooling fix (release packaging, not tied to a specific content phase).

---

### 24. Drones were unarmed/faction-neutral — gave each faction its own, balanced

**Problem:** Issue #23 made `SGDRO` ("Recon Drone") an actual flying unit, but left it unarmed, faction-neutral, and only moderately fragile (`HP: 6000`, cost 500) — not the cheap, weakly-armed, very-fragile asymmetric harasser the fiction implied, and with no faction identity behind it.

**Fix:**
- `SGDRN` (Drone Bay) is now Assembly-exclusive: `~structures.soviet` added to its `Buildable.Prerequisites`, matching the exact idiom `AGUN`/`SAM` already use. `SGDRO` needed no direct faction tag — it's transitively gated once only the Assembly can build `sgdrn`, the same relationship `TRAN`/`HELI` have to the Consortium-exclusive `HPAD`. Doc research (`docs/BACKLOG.md` issue #15's "scarcity-adapted, improvisational" characterization of The Assembly vs. The Consortium's "capital/technocratic" one, plus `docs/ART_DIRECTION.md`'s unassigned "decentralized/drone-based" faction axis) supports this assignment.
- `SGDRO` tuned down: `Cost: 500 → 350`, `HP: 6000 → 3000`, armed with a new weak weapon `DroneRocket` (`mods/sungrid/weapons/missiles.yaml`, `Inherits: ^AntiGroundMissile`, `Burst: 2` small rockets at `Damage: 700` each, slower `ReloadDelay: 80` than any existing ground missile) via `Armament`/`AttackAircraft`.
- Added a Consortium counterpart, `SGDRS` ("Strike Drone", `mods/sungrid/rules/aircraft.yaml`), built from the existing Consortium-exclusive `HPAD` rather than a new building (`Prerequisites: ~hpad, sgdai, ~techlevel.high`, mirroring `SGDRO`'s `sgdrn, sgdai, ~techlevel.high` structure). Reuses `MH60`'s (Black Hawk) sprite/rotor-overlay/husk rather than `TRAN`'s, so it reads as visually distinct. Pricier (`Cost: 600`) and slightly harder-hitting (new weapon `DroneRocket.Strike`, `Inherits: DroneRocket` with `Damage: 950`) than the Assembly's drone, but kept close rather than a different tier, and still `Armor: Type: Light` / low `HP: 3500` — "still very easy to take down," per the request.
- No new dedicated counter unit was added on either side: both drones stay `Light`-armored, and the existing faction-neutral `E3` Rocket Soldier (300 cost, `RedEye` weapon does 100% damage versus `Light`) already answers either one decisively, as does each side's own `AGUN`/`SAM` AA structure.
- Fluent text updated for `actor-sgdrn`/`actor-sgdro`; `actor-sgdrs` added.

**Scope:** `mods/sungrid/rules/structures.yaml` (`SGDRN`), `mods/sungrid/rules/aircraft.yaml` (`SGDRO` tuned, new `SGDRS`), `mods/sungrid/weapons/missiles.yaml` (new `DroneRocket`/`DroneRocket.Strike`), `mods/sungrid/fluent/rules.ftl`. No new C#, no new building, no new art (both drones reuse existing helicopter sprites).

**Verification:** Same constraint as issues #22/#23 — no engine/`dotnet` available in this sandbox, so `make test` couldn't run locally; CI on the pushed branch is the first real check. Manually verified: `SGDRS`/`DroneRocket`/`DroneRocket.Strike` don't collide with existing ids, `SGDRN`'s new `~structures.soviet` tag doesn't drop its existing `proc`/`rcyd` prerequisites, both `Armament.Weapon` references resolve, `MH60.Husk` (referenced by `SGDRS`'s `SpawnActorOnDeath`) exists, and `SGDRS`'s single-pair `WithIdleOverlay@ROTORAIR`/`@ROTORGROUND` block matches `MH60`'s own pattern (not `TRAN`/`SGDRO`'s dual-rotor one). **A real engine build/YAML-check and a human playtest (balance feel, not just correctness) are both still needed post-merge.**

**Labels:** `type:content`, `type:balance`, `area:logistics`

**Phase:** 5 — Faction Flavor (third follow-up correction to the Drone Bay/AI Data Center pairing).

---

### 25. Shellmap APC still dropped `e4` — third missed reference from issue #14's rename — FIXED

**Problem:** A real-build playtest reported seeing the game's Solar Array buildings (expected) but no new units, and Flame Infantry still present — despite issue #14 replacing it with `DISR` (Disruptor Trooper). `mods/sungrid/maps/desert-shellmap/rules.yaml`'s `APC` override still had `Cargo.InitialUnits: e1, e1, e2, e3, e4` — a third leftover reference to the removed `E4` actor in the very same file, distinct from the two already caught and fixed in the same rename: the `ParatroopersPower.DropItems` line 11 lines below it (fixed in #14 itself) and the six `ftur` map-actor placements in the sibling `map.yaml` (fixed in #16). This `InitialUnits` line sits in the shellmap's own `APC`'s passenger list — the animated main-menu background battle — so it's exactly the kind of thing a player would notice within seconds of launching the game, and exactly the kind of reference `--check-yaml`/`make test` should catch as a dangling actor id.

**Fix:** `e4` → `disr` in that one line, matching the lowercase-id convention the rest of the `InitialUnits` list already uses (`e1, e1, e2, e3`).

**Root cause:** Three independent references to the same removed actor id, spread across two files, all introduced or left behind by the same rename. Each was found and fixed in a separate pass (#14 itself, #16, and now this one) rather than all at once — grepping for a bare `e4`/`E4` token across `mods/sungrid` (not just the specific lines the original commit message called out) would have caught all three at once.

**Labels:** `type:bug`, `type:content`

**Phase:** Not tied to a specific roadmap phase — follow-up correctness fix to issue #14.

**Verification:** Confirmed via a full-repo grep for bare `e4`/`E4`/`ftur`/`FTUR` tokens across `mods/sungrid/**/*.yaml` (excluding compiled `.oramap` binaries and the legitimate `e4.shp`/`ftur.shp` art-filename reuse noted in #14) — no remaining dangling references. No engine/`dotnet` available in this sandbox, so `make test`/a real client launch couldn't be run locally; CI and a human playtest on the pushed branch are the real checks.

---

### 26. Energy economy rebalance, faction power identity, and Ant/Zombie replacement

**Problem:** Power was too easy to solve once — `APWR` (Advanced Solar Array) was a strictly better
power-per-credit investment than `POWR` (Solar Array), and `SGDAI` (Datacenter for AI) drained only -60 power
with zero power-state interaction despite gating both factions' drone units. Both factions also shared a
single universal power building line with no faction-specific identity, and the Consortium's Strike Drone
(`SGDRS`) was bolted onto the Helipad rather than getting its own dedicated Drone Bay like the Assembly's
`SGDRN`. Separately, the neutral capturable "Bio-Research Lab" (`bio` prerequisite, used by the `chernobyl`
map's Creeps player) unlocked literal `Zombie`/`Ant` units — classic "It Came from Red Alert" B-movie
easter-egg content that reads as 90s filler rather than fitting the grid-contamination tone.

**Fix:**
- `APWR.Valued.Cost`: 500 → 1000 (power stays +200) — flips it from a strict upgrade into a real tradeoff.
- `SGCRY` (Cryptominer): `Power.Amount` -120 → -150; `GrantConditionOnPowerState@STRAINED.ValidPowerStates`
  `Low` → `Low, Critical`, closing a gap where income silently dropped to 0 instead of the intended reduced
  rate at Critical power.
- `SGDAI` (Datacenter for AI): `Power.Amount` -60 → -140; added `GrantConditionOnPowerState@NORMAL`/`@STRAINED`
  (matching `SGCRY`'s pattern) gating a new split `CashTrickler@NORMAL`/`@STRAINED` (20→8/tick) and
  `DetectCloaked` (`RequiresCondition: grid-normal` — cloak detection cuts out entirely below Normal power).
- `SGDRO`/`SGDRS`: added `GrantConditionOnPowerState@NORMAL`/`@STRAINED` on each drone itself (confirmed via
  this repo's own pre-SDK-migration git history that the trait only needs `Owner.PlayerActor`, not a
  `Building`, so it works on aircraft) gating their own `Armament.RequiresCondition` — drones lose their
  weapons fleet-wide once their owner's grid drops to Critical power, not just those near a building.
- Two new faction-exclusive power buildings in `structures.yaml`: `SGWND` ("Wind Turbine Array", Assembly —
  cheap/early/fragile: `Cost: 400`, `Power: +70`, `HP: 30000`, `~techlevel.low`) and `SGHYD` ("Hydrogen Plant",
  Consortium — expensive/late/hardened: `Cost: 1200`, `Power: +350`, `HP: 90000`, `Armor: Heavy`,
  `dome, atek, ~techlevel.high`). Both additive alongside `POWR`/`APWR`, not replacements.
- New `SGDRA` ("Aerial Fabrication Bay", Consortium) mirrors `SGDRN` mechanically with faction-flipped
  prerequisites; `SGDRS.Buildable.Prerequisites` moved from `~hpad, sgdai` to `sgdra, sgdai`.
- `Zombie`/`Ant`/`FireAnt`/`ScoutAnt`/`WarriorAnt` and the `bio` neutral building reflavored in place (actor
  ids and the `bio` prerequisite token unchanged — `desert-shellmap/rules.yaml` overrides `Ant`'s
  prerequisites directly and the `chernobyl` map references the neutral actor by id): `Zombie` → "Blighted",
  `Ant` line → "Swarmling"/"Cinderling"/"Scoutling"/"Bulwarkling", `bio` → "Containment Ruins". Same
  "reskin the fluff, keep the chassis" pattern as issue #14's Flame Infantry → Disruptor Trooper.
- Full rationale, exact numbers, and a suggestions-only list of further Phase 7 reskin candidates (not
  implemented in this pass) written up in the new `docs/ENERGY_BALANCE.md`.

**Scope:** `mods/sungrid/rules/structures.yaml` (`APWR`, `SGCRY`, `SGDAI` retuned; new `SGWND`, `SGHYD`,
`SGDRA`), `mods/sungrid/rules/aircraft.yaml` (`SGDRO`/`SGDRS` power gating, `SGDRS` prerequisites),
`mods/sungrid/fluent/rules.ftl` (new/updated fluent for all of the above plus `actor-zombie`/`actor-ant`/
`actor-bio`), `docs/BUILDINGS.md`, `docs/ENERGY_BALANCE.md` (new), `docs/concept-art/faction-roster-dossier.html`.
No new C#, no new art (new buildings reuse existing placeholder sprites per the established Phase 5
convention; Ant/Zombie keep their existing sprites).

**Verification:** No engine/`dotnet` available in this sandbox, so `make test`/a real client launch couldn't
be run locally; CI's rules/map validator (confirmed active per issue #19) is the primary correctness gate on
the pushed branch. Manually grepped for every new/changed actor id and prerequisite token (`SGWND`, `SGHYD`,
`SGDRA`, `sgdra` replacing `hpad` on `SGDRS`) across `mods/sungrid/` to confirm nothing else referenced the
old wiring, and cross-checked every `GrantConditionOnPowerState`/`RequiresCondition` condition-name pair for
exact string matches (a mismatch is a silent no-op, not a CI error). **A human playtest for balance feel is
still needed post-merge — this pass is untested for actual match-length energy pressure and faction parity.**

**Labels:** `type:balance`, `type:content`, `area:economy`

**Phase:** Not tied to a specific roadmap phase — a rebalance/faction-identity pass following up on the
Phase 5 building roster.

---

### 27. Phase 7 first wave: three unit renames, and an honest map of what's still blocked

**Problem:** `docs/ENERGY_BALANCE.md`'s "Phase 7 reskin candidates" section listed several 90s-style unit
names as suggestions only. `docs/ROADMAP.md` flags Phase 7 (core unit/vehicle sprite and audio identity) as
not started and as the roadmap's biggest scope-creep risk ("no natural stopping point... cap scope to the
core skirmish roster before declaring the phase done") — so the goal here was to turn a few of those
suggestions into an actual scoped, capped, low-risk first wave rather than attempt the whole phase at once.

**Fix:**
- Renamed three units via `mods/sungrid/fluent/rules.ftl` (plus one matching update in `chrome.ftl`) —
  `V2RL` "V2 Rocket Launcher" → "Surge Rocket Launcher", `QTNK` "MAD Tank" → "Tremor Tank" (matches its
  existing seismic mechanic), `U2` "Spy Plane" → "Recon Plane" (matches the mod's existing recon vocabulary —
  Sensor Array, Recon Drone). Also updated the `SpyPlane` support power's own display name
  (`.airstrikepower-spyplane-name`) and its two mentions inside `AFLD`'s description text, the `U2` husk name,
  and `chrome.ftl`'s deploy-tooltip line that named "MAD Tanks."
- Confirmed all three are faction-general (no `~vehicles.<sub-faction>` gate) before touching them — this
  was a deliberate filter, not an oversight: `TTNK` (Tesla Tank, Russia-gated) and `DTRK` (Demolition Truck,
  Ukraine-gated) were also strong candidates but are exactly the kind of real-world-coded sub-faction special
  unit issue #15 flagged as "a separate, larger creative decision... shouldn't be assumed." Asked the user
  directly whether to include them; they confirmed **defer**. `CTNK` (Chrono Tank, Germany-gated) was left
  alone for the same reason without needing to ask again, same category.
- None of the three renamed units needed a weapon/warhead change (unlike the `DISR`/`ARCT` precedent from
  issue #14) — their underlying mechanics already fit the setting, only the literal real-world Cold War names
  were the clash. So the entire change is confined to fluent text: no `rules/*.yaml`, no `sequences/*.yaml`,
  no new weapon file, no actor id change.
- Documented what's genuinely blocked rather than pretending it's done: core roster sprite work
  (`E1`/`E2`/`E3`, `1TNK`–`4TNK`) and the announcer voice/ambient music pass need real new art or audio
  assets, or a locked generation pipeline — neither exists yet. `docs/ART_DIRECTION.md`'s asset-pipeline note
  requires sprite resolution/frame conventions/a shared palette file to be locked before art work starts, and
  there's no image-generation tooling in this environment that could produce game-ready indexed-palette
  sprite sheets matching OpenRA's frame/facing conventions. Recommended a `type:design` RFC (per
  `docs/CONTRIBUTING.md`'s workflow) to settle the pipeline question before any of that work starts, rather
  than attempting it blind.

**Scope:** `mods/sungrid/fluent/rules.ftl` (`actor-v2rl`, `actor-qtnk`, `actor-u2-name`, `actor-u2-husk-name`,
`actor-afld`'s two Special Ability mentions and `.airstrikepower-spyplane-name`, `actor-afld-ukraine-description`),
`mods/sungrid/fluent/chrome.ftl` (one deploy-tooltip line), `docs/ENERGY_BALANCE.md` (candidates list updated
to reflect done/deferred/blocked), `docs/BACKLOG.md` (this entry). No `rules/*.yaml`, no `sequences/*.yaml`,
no new C#, no new art.

**Verification:** Grepped the whole `mods/sungrid/` tree for the old display strings ("V2 Rocket Launcher",
"MAD Tank", "Spy Plane") after editing to confirm no other file hardcoded the literal text outside the fluent
keys changed — found and fixed two more mentions inside `AFLD`'s own description block and one in
`chrome.ftl` that a narrower first pass would have missed. Confirmed no duplicate fluent keys introduced. No
engine/`dotnet` available in this sandbox; CI's rules/map validator is the primary correctness gate on the
pushed branch, though there's little for it to catch here since no actor id/weapon/sequence changed.

**Labels:** `type:content`, `area:units`

**Phase:** 7 — Unit & Audio Identity (first wave; the bulk of the phase — core roster sprites, sub-faction
units, audio — remains explicitly unstarted, see `docs/ENERGY_BALANCE.md`).

---

### 28. Shellmap Lua still spawned `e4` — a fourth missed reference from issue #14's rename, in a file type no prior audit checked — FIXED

**Problem:** Reported from an actual Windows alpha7 playtest: Flame Infantry was still visibly present in the
main-menu shellmap battle, despite issue #14 replacing it with `DISR` (Disruptor Trooper) and issues #16/#25
each fixing a leftover `e4`/`ftur` reference in the shellmap's `map.yaml`/`rules.yaml`. Root cause:
`mods/sungrid/maps/desert-shellmap/desert-shellmap.lua` — the script that actually drives the shellmap's
animated background battle — still spawned `"e4"` in four places: `BeachUnitTypes` (the beach-landing wave
sent via `SendSovietUnits(Entry7.Location, BeachUnitTypes, 15)`) and all three Soviet barracks'
`ProducedUnitTypes` lists (`SovietBarracks1`/`2`/`3`, each producing `dog, e1, e2, e3, e4, shok` on a loop via
`ProduceUnits`). This is the actual mechanism that puts units on screen in the shellmap — `map.yaml`'s static
actor placements (fixed in #16) and `rules.yaml`'s APC cargo (fixed in #25) are one-shot; the Lua script's
recurring production/reinforcement loops are what a player watching the main menu for more than a few seconds
actually sees.

**Why this was missed three times over:** Every prior `e4`/`ftur` audit (#14's own fix, #16, #25) explicitly
scoped its verification grep to `mods/sungrid/**/*.yaml` — none of them checked `.lua`. This repo has exactly
two Lua scripts (`mods/sungrid/scripts/campaign.lua`, clean, and this one), so the blind spot was narrow but
exactly where it mattered: the one script that runs every time the game launches.

**Fix:** `e4` → `disr` in all four spots in `desert-shellmap.lua`, matching the established replacement.

**Root cause:** Same as #25's: a rename covered by grepping one file type, re-verified by grepping the same
file type again. Fourth instance of the same missed reference, in a fourth distinct location, across three
separate follow-up passes.

**Labels:** `type:bug`, `type:content`

**Phase:** Not tied to a specific roadmap phase — follow-up correctness fix to issue #14.

**Verification:** Grepped the entire `mods/sungrid/` tree (not just `.yaml`) for bare `e4`/`E4`/`ftur`/`FTUR`
tokens, this time explicitly including `.lua`, `.ftl`, and every other extension — confirmed the only
remaining hits are legitimate art-filename reuse (`e4.shp`/`ftur.shp`/`fturmake.shp`/`fturicon.shp`,
per #14's "same chassis art, different actor id" design) and unrelated hex color codes
(`E4E4E4`, `ABB7E4`) that happen to contain the substring. No engine/`dotnet` available in this sandbox, so
`make test`/a real client launch couldn't be run locally; CI and a human playtest on the pushed branch are the
real checks — this fix should be re-verified against an actual alpha8-equivalent build before considering the
shellmap's `e4`/`ftur` cleanup finished for real.

---

### 29. Every release since alpha1 has shipped without a macOS build — the packaging job never runs — PARTIALLY FIXED, see #30

**Problem:** None of the alpha1–alpha7 GitHub releases have a `.dmg` asset, despite `.github/workflows/packaging.yml`
having a `macos` job and `packaging/macos/buildpackage.sh` being a complete, working OpenRA Mod SDK macOS
packaging script (universal x86_64+arm64 launcher, codesigning/notarization support if secrets are set, disk
image assembly). The macOS job in every one of the seven `Release Packaging` workflow runs to date shows
`conclusion: cancelled`, `runner_id: 0`, and zero steps ever started — it sat queued for exactly 24 hours before
GitHub auto-cancelled it, never once acquiring a runner. The Windows and Linux jobs in the same runs all
succeeded normally.

**Root cause:** The job was pinned to `runs-on: macos-13`. GitHub began deprecating the macOS 13 runner image on
2025-09-22 and fully retired it by 2025-12-08 (see
[github.blog/changelog/2025-09-19-github-actions-macos-13-runner-image-is-closing-down](https://github.blog/changelog/2025-09-19-github-actions-macos-13-runner-image-is-closing-down/)).
By the time of this repo's first tagged release (alpha1, 2026-07-12), `macos-13` was no longer a schedulable
runner label at all, so every job requesting it queued forever instead of failing fast — the eventual 24-hour
auto-cancellation looks like a hang, not a clear error, which is why this went unnoticed across seven releases.

**Fix:** `runs-on: macos-13` → `runs-on: macos-14` in `.github/workflows/packaging.yml`. No changes needed to
`packaging/macos/buildpackage.sh` — it already cross-compiles both the x86_64 and arm64 launcher/mod assemblies
via `dotnet publish -r osx-x64`/`osx-arm64` and `clang -target x86_64-apple-macos.../arm64-apple-macos...`, so it
does not depend on the runner's own host architecture (macos-14 runners are Apple Silicon/arm64).

**Labels:** `type:bug`, `type:engine`

**Phase:** Not tied to a specific roadmap phase — release infrastructure fix.

**Verification:** Confirmed via the GitHub Actions API that the `macOS Disk Image` job in the workflow runs
backing releases alpha1 through alpha7 all show `runner_id: 0` and no job steps, consistent with never being
scheduled. This fix was confirmed to solve the *scheduling* half of the problem: alpha8's `macos` job actually
acquired a `macos-14` runner and ran for the first time ever — but it then failed for an unrelated reason,
tracked separately as issue #30, so alpha8 still shipped without a `.dmg`.

---

### 30. macOS packaging job now runs (issue #29) but fails: `buildpackage.sh` references engine files the pinned engine commit doesn't have — FIXED, confirmed on a real release tag

**Problem:** With issue #29's runner fix landed, alpha8's `Release Packaging` run gave the `macOS Disk Image` job
a real `macos-14` runner for the first time in this repo's history — engine fetch and compile both succeeded —
but the "Package Disk Image" step then failed after 19 seconds:

```
clang: error: no such file or directory:
'.../packaging/macos/../..//./engine/packaging/macos/apphost-mono.c'
```

**Root cause:** This repo's `packaging/macos/buildpackage.sh` (mod-SDK-level, not engine) compiles a "mono"
fallback launcher variant, expecting `apphost-mono.c` and `checkmono.c` to exist under
`${ENGINE_DIRECTORY}/packaging/macos/` and installing a third `osx-x64`+`mono` assembly set alongside the native
x86_64/arm64 ones. The pinned `ENGINE_VERSION` commit (`461c7c73c6565f1e2ba557701ad58766d734a428`, itself an
ancestor of this repo's own pre-Phase-0 history — see `CLAUDE.md`'s "Engine version pinning" section) predates
that engine-side mono-fallback feature: its `packaging/macos/` directory only has `Info.plist.in`, `apphost.c`,
`buildpackage.sh` (the engine's own, unused old vendored-fork-era script — superseded by this repo's SDK-level
one), `entitlements.plist`, `launcher.m`, and `utility.m` — no `apphost-mono.c`, no `checkmono.c`. Checked
`launcher.m` at that pinned commit directly: it only ever dispatches to `apphost-arm64`/`apphost-x86_64` (grepped
for "mono", zero hits), confirming the mono fallback path is entirely unused/unreachable dead weight for this
engine version, not a required capability that's merely missing a source file.

**Fix:** Simplified `packaging/macos/buildpackage.sh` to match what the pinned engine actually supports and what
its own historical vendored script already did (confirmed by inspecting that commit's own now-unused
`buildpackage.sh`, which also only ever builds+installs x86_64 and arm64 native variants):
- Dropped the `mono` assembly directory, the `apphost-mono.c`/`checkmono.c` clang compile steps, and the
  `mono`-target `install_assemblies`/`install_mod_assemblies` calls.
- Raised `MINIMUM_SYSTEM_VERSION` in `Info.plist` from `10.11` to `10.15` and the `Launcher-x86_64` apphost's
  clang `-target` from `x86_64-apple-macos10.11` to `x86_64-apple-macos10.15`, since `10.15` is the actual floor
  for native (non-mono) .NET on macOS and matches what the engine's own historical script set.

**Labels:** `type:bug`

**Phase:** Not tied to a specific roadmap phase — release infrastructure fix, follow-up to issue #29.

**Verification:** Confirmed via the GitHub Actions API that `apphost-mono.c`/`checkmono.c` are absent from the
pinned engine commit's tree (`git ls-tree` against a direct fetch of that SHA) and that `launcher.m` at the same
commit has no mono-related code path. **Confirmed end-to-end on a real release tag:** the `alpha17` release's
`Release Packaging` run (2026-07-17) shows the `macOS Disk Image` job completing with `conclusion: success` on a
`macos-14` runner, confirmed via the GitHub Actions API — the first real green macOS packaging job in this
repo's history.

---

### 31. Roster survey gaps G7/G8 (drone cost skew, Cryptominer payback) — flagged for playtest, no rules change yet

**Problem:** `docs/BUILDINGS.md`'s July 2026 roster survey found two possible balance issues that don't have an obvious correct fix without real match data:

- **G7 — Drone cost/performance skew.** The Consortium's Strike Drone (`SGDRS`) pays +71% cost over the Assembly's Recon Drone (`SGDRO`, 600 vs 350) for +17% HP, +36% damage, and −12% speed. Could be reasonable faction flavor (Consortium's centralized/hardened identity vs. Assembly's decentralized/scarcity-adapted one), or could mean the Assembly gets strictly more value per credit.
- **G8 — Cryptominer payback is short and raid-proof.** `SGCRY`'s 45 cr/50 ticks (≈1,350 cr/min at normal speed) pays back its 1800 build cost plus ~600 of supporting power infrastructure in roughly 2 minutes — after which, unlike a Harvester, that income never leaves the base to be raided.

**Why no rules change:** Both gaps are plausibly-fine-as-is per each faction's declared identity (`docs/ART_DIRECTION.md`), and retuning either without seeing how they play out in a real 3+ player match would just be substituting one guess for another — the same reasoning the roster survey itself gave when it flagged these for playtest rather than proposing numbers.

**Action:** Tracked here so it isn't lost as a one-line doc suggestion. Both should be evaluated against a real skirmish/Grid Reserve playtest (`docs/PLAYTESTING.md`, and the existing 3+ player structured-playtest task in issue #9) — specifically: does the Assembly's drone economy noticeably underperform the Consortium's at matching investment, and does a Cryptominer-heavy build order measurably outperform Harvester-based econ once raiding is a real threat.

**Labels:** `type:balance`, `needs:playtest`

**Phase:** 5 — Faction Flavor (follow-up to the roster survey; no phase work blocked on this).

**Verification:** N/A — no code/rules change in this issue by design. Resolved when a playtest either confirms the current numbers are fine or a follow-up issue lands a specific retune backed by observed match data.

---

### 32. Roster survey gaps G5/G6: SGTUR shared GUN's weapon, HIND was disabled dead content — FIXED

**Problem:** Two more findings from the July 2026 roster survey (`docs/BUILDINGS.md`):

- **G5** — `SGTUR` (Grid Defense Turret, buildable by both factions off bare `anypower`) fired the exact same `TurretGun` weapon as `GUN` (Consortium-only Turret, needs `tent`). Since `SGTUR` was cheaper to reach and available to both sides, `GUN` was close to dead content for the Consortium.
- **G6** — `HIND` carried `~disabled` in its `Buildable.Prerequisites` (inherited as-is from stock RA) and was gated to the Consortium's `~hpad`, so it was unreachable dead content — and with `MH60`/`TRAN`/`HELI` all on the Consortium's Helipad, the Assembly had no helicopter at all (fixed-wing only via `AFLD`).

**Fix:**
- Added a new weapon, `GridPulseCannon` (`mods/sungrid/weapons/ballistics.yaml`), identical to `TurretGun` in damage/reload/range so `SGTUR`'s existing cost/prereq tradeoff is unchanged, but reflavored as an energy weapon (`ElectricityDeath` instead of `ExplosionDeath`) with an inverted armor profile: 100% vs Light armor (drones, scouts, light vehicles), only 55% vs Heavy — vs. `TurretGun`'s 75%/100%. `SGTUR.Armament.Weapon` now points at it. `SGTUR` is the shared, power-scaled anti-harassment turret; `GUN` keeps its niche as the Consortium's harder-hitting anti-armor gun.
- `HIND` (`mods/sungrid/rules/aircraft.yaml`): dropped `~disabled` and `~hpad`; re-gated to `~afld, ~techlevel.medium`. `AFLD` (`mods/sungrid/rules/structures.yaml`) gained `Helicopter` in its `Production.Produces` (was `Aircraft, Plane` only) to allow it. No stat or weapon changes — still `Cost: 1500`, `HP: 10000`, `ChainGun`.
- Renamed via fluent (`actor-hind` in `mods/sungrid/fluent/rules.ftl`) from "Hind" — a real-world Mi-24 NATO reporting name — to **"Wasp Gunship"**, matching the Assembly's decentralized/drone-based identity and the same "drop the real-world Cold War designation" pattern already applied to `V2RL`/`QTNK`/`U2` (issue #27). Husk tooltip name updated to match.

**Scope:** `mods/sungrid/weapons/ballistics.yaml` (new `GridPulseCannon`), `mods/sungrid/rules/structures.yaml` (`SGTUR.Armament`, `AFLD.Production`), `mods/sungrid/rules/aircraft.yaml` (`HIND.Buildable.Prerequisites`), `mods/sungrid/fluent/rules.ftl` (`actor-hind`, `actor-hind-husk-name`). No new C#, no new art — `HIND` reuses its existing stock sprite/sequences/husk, already present in `mods/sungrid/sequences/aircraft.yaml` and `mods/sungrid/rules/husks.yaml`.

**Labels:** `type:balance`, `type:content`

**Phase:** 5 — Faction Flavor (roster survey follow-up).

**Verification:** Confirmed `ai.yaml`'s four `ModularBot@*` entries already list `hind` in their generic `AirUnitsTypes` wishlist (dead weight until now, since bots only build what's actually reachable) — no AI-side change needed to make bots use it. Confirmed no other reference to `~disabled`/`~hpad` remained on `HIND`, and that `GridPulseCannon` doesn't collide with an existing weapon id. No engine/`dotnet` available in this sandbox, so `make test`/a real client launch couldn't be run locally — CI and a human playtest on the pushed branch are the real checks.

---

### 33. Phase 6 wrap-up: engine build + real live-client verification achieved for the first time, cursor palette first pass, and a real main-menu title bug caught by it — FIXED

**Status:** Every prior Phase 6 backlog entry (#13, #16, #17, #18) independently hit the same wall: no session doing that work had both a built engine *and* a real content pack at once, so nothing in Phase 6 had ever actually been seen rendered by a running client — only composited sprite-sheet dumps. This pass had genuine network + build access, so it went all the way through, and the payoff was immediate: the very first real screenshot of the mod's own main menu showed its single largest heading reading **"OpenRA"**, not "Sungrid Protocol" — a bug invisible to every previous check because it only exists in the rendered chrome, not in any YAML a linter or `--check-yaml` pass would flag.

**What made the full pipeline possible this time (all done fresh in this session, nothing pre-existing):**
- Unshallowed the local clone (`git fetch --unshallow`) so the pinned `ENGINE_VERSION` commit (`461c7c73c6...`, an ancestor of `main` per `CLAUDE.md`'s "Engine version pinning" section) was actually present locally, then `git worktree add` checked it out and symlinked it in as `./engine` (gitignored, never committed) rather than fighting `fetch-engine.sh`'s zip path.
- `sudo apt-get install -y dotnet-sdk-8.0` (8.0.128) plus `make` built both the engine and `OpenRA.Mods.Sungrid` clean — 0 warnings, 0 errors, matching issue #17's earlier finding that the current pin compiles fine.
- Downloaded the official freeware `ra-quickinstall.zip` from a working mirror, verified its SHA1 (`44241f68e69db9511db82cf83c174737ccda300b`, matches `docs/PLAYTESTING.md`'s documented hash exactly), and extracted it to `~/.config/openra/Content/ra/v2/` (the actual Linux `SupportDir` path per `OpenRA.Game/Platform.cs` — not previously written down anywhere in this repo's docs).
- With both in place, `Mod=sungrid ./utility.sh --check-yaml` ran clean (exit 0) against the full ruleset and every shipped map — the first real confirmation of this since issue #19's CI run, but now reproducible locally on demand.
- Installed `xvfb`, `imagemagick`, and `xdotool`; launched the actual client (`./launch-game.sh Game.Mod=sungrid`) under `Xvfb :99`, drove it through the first-run setup dialogs with `xdotool`, and captured real screenshots with `import -window root` — the first genuine live-client renders in this repo's history, not composited dumps.

**What the live render confirmed working correctly, for real, for the first time:** the Phase 6 chrome recolor (issue #13) and the desert-tileset terrain recolor (issue #18, via the main-menu shellmap) render together cohesively — green-tinted dialog/sidebar chrome, the placeholder gold-hexagon emblem (issue #16), and the recolored ground all read as one consistent world, not a patchwork. The shellmap's battle plays correctly with no crash and no dangling actor reference (confirming issues #16/#25/#28's fixes hold). The default cursor renders crisply in the actual client scene (confirmed by forcing `Graphics.DisableHardwareCursors=true` so the cursor draws into the captured framebuffer rather than as a separate host-composited layer invisible to `import`).

**What it found broken (fixed in this pass):** `label-main-menu-title` — the fluent key `common|chrome/mainmenu.yaml`'s `Label@MAINMENU_LABEL_TITLE` widget reads — was never overridden in `mods/sungrid/fluent/chrome.ftl`, so it fell through to the engine's own stock default (`engine/mods/common/fluent/chrome.ftl`: `label-main-menu-title = OpenRA`). Every other Phase 6 pass touched the art (`dialog.png`, `sidebar.png`, the icon, the emblem) but nobody had actually seen the assembled main menu to notice the literal title text underneath all of it was untouched stock. Audited every other `= OpenRA` string in the engine's stock chrome fluent file before fixing just this one: the rest (`label-openra` on the credits screen's own "Engine" tab, "Requires OpenRA forum account", "Download the latest version of OpenRA from www.openra.net", "OpenRA Resource Center") all correctly refer to the real upstream OpenRA project/forum/services this mod is built on and depends on — those are correct as-is and were left alone.

**Cursor palette — first pass, with a real near-miss caught before shipping:** `docs/ROADMAP.md`'s Phase 6 deliverables call for "a custom cursor set replacing the stock RA cursors." Real custom cursor art (new pointer shapes) needs a dedicated pixel artist and wasn't attempted. What was tractable with the tooling now proven working: reusing the same palette-recolor technique issue #18 already validated for terrain, since `mods/sungrid/rules/palettes.yaml`'s `PaletteFromFile@cursor` was still pointing at plain stock `temperat.pal`. The first attempt — just repointing it at the already-existing `sungrid-temperat-terrain.pal` — was tested properly this time (decoding `mouse.shp`/`nopower.shp`/`attackmove.shp` via `utility.sh --png` against both palettes and diffing all 222 frames pixel-by-pixel) rather than assumed safe, and it wasn't: 112 of 222 frames changed, and the change flipped the entire "blocked"/"attack"/"nuke"/danger cursor family from red to green, because the terrain script's touched hue band (hue≤45° or ≥330°, chosen to catch temperate's dominant tan ground color) also contains pure saturated red — exactly the color classic RA's cursor set uses for "can't do this here." Shipping that straight reuse would have silently broken half the mod's cursor-based player feedback, a real legibility regression `docs/ART_DIRECTION.md`'s own "legibility first" pillar exists to prevent.

Fix: a dedicated `mods/sungrid/bits/reskin_cursor_palette.py` (adapted from `reskin_terrain_palette.py`) adds a protected "semantic-red" exclusion (hue within 20° of pure red, saturation > 0.5) so blocked/attack/nuke/danger cursors keep their exact stock color regardless of brightness, while the non-semantic accents (the sell "$" and repair/goldwrench wrench family) still pick up a subtle green tint consistent with the rest of the recolored world. Output is `mods/sungrid/bits/sungrid-cursor.pal` (54/256 entries changed, vs. the unsafe attempt's much larger and semantically-wrong diff); `PaletteFromFile@cursor`'s `Filename` now points at it. Re-verified the same rigorous way: every previously-broken blocked/attack/nuke frame now diffs at 0 changed pixels against stock; only frames with no semantic-red content differ at all.

**What's still genuinely open, not just re-flagged:** the main menu's own widget *layout* (button placement, panel arrangement) is still stock `common|chrome/mainmenu.yaml` — only its title text and the art it draws from are now Sungrid's own; a full custom layout override remains a larger, separate undertaking. The main menu music sting is still stock RA's `intro` track (real composed/licensed audio, explicitly Phase 7 scope per issue #16). Real custom cursor *shapes* (not just a palette tint) still need a dedicated art pass. A live-client camera view of an actual temperate-tileset skirmish (as opposed to the desert-tileset main-menu shellmap, now confirmed) was attempted again with the now-working full pipeline via `Launch.Map=<uid>` directly into a temperate map (`chernobyl`) — confirmed exactly the same limitation issue #18 already documented: the sidebar/build palette render correctly, but the battlefield viewport is fully black because the no-bots `ServerType.Local` quick-load path places no starting units anywhere on the map, so there's no shroud-clearing at all. This is not a rendering defect and not something this pass's environment access changes — actually seeing the temperate recolor in a live camera view still needs the documented `Launch.SkirmishBots` engine patch, which remains correctly scoped as its own separate follow-up (large enough to not fold into this pass, per issue #17's original assessment).

**Scope:** `mods/sungrid/fluent/chrome.ftl` (`label-main-menu-title`), `mods/sungrid/rules/palettes.yaml` (`PaletteFromFile@cursor.Filename`), `mods/sungrid/bits/reskin_cursor_palette.py` (new), `mods/sungrid/bits/sungrid-cursor.pal` (new). No C#, no changes to `engine/` (gitignored, never committed, exactly as `CLAUDE.md` requires).

**Labels:** `type:bug`, `type:art`, `area:ui`

**Phase:** 6 — World & UI Visual Identity Overhaul.

**Verification:** `Mod=sungrid ./utility.sh --check-yaml` clean (exit 0) against the full ruleset and every shipped map, run locally against a real built engine (not CI) for the first time since issue #19. Real live-client screenshots (attached to the PR discussion, not just described) confirm the main-menu title fix and cursor rendering. Cursor palette change verified via exhaustive per-frame pixel diffing of all 222 cursor frames against stock, both before the fix (confirming the regression) and after (confirming it's gone). This is the first Phase 6 entry in this backlog whose "Verification" section describes things actually observed running, rather than inferred from a composited dump or deferred to "CI and a human playtest."

---

### 34. Custom art for the rest of the Sungrid-original roster (buildings + drones) — FIRST PASS DONE

**Problem:** `docs/BACKLOG.md` issue #12 gave Solar Array (`POWR`/`APWR`) dedicated art, but every other Sungrid-original building added in Phase 5/the energy rebalance pass — Cryptominer (`SGCRY`), Datacenter for AI (`SGDAI`), Drone Bay (`SGDRN`), Aerial Fabrication Bay (`SGDRA`), Grid Defense Turret (`SGTUR`), Smart Grid Relay (`SGREL`), Resilience Shelter (`SGSHL`), Sensor Array (`SGSNS`), Wind Turbine Array (`SGWND`), Hydrogen Plant (`SGHYD`) — was still shipping with a `RenderSprites.Image` override pointing at a completely unrelated *existing* building's sprite (respectively: `atek`, `dome`, `hpad`, `afld`, `sam`, `gap`, `iron`, `kenn`, `sam`, `proc`). This was flagged as generic "placeholder art debt" in `docs/BUILDINGS.md`, but it's worse than that in two concrete cases: `SGTUR` and `SGWND` **both** rendered the exact same sprite as the real `SAM` Site — three unrelated buildings sharing one silhouette, a direct violation of `docs/ART_DIRECTION.md`'s non-negotiable "every unit and building must have a distinct, readable silhouette" rule. The two Recon/Strike Drone units (`SGDRO`/`SGDRS`) had the same problem: both fully reused `TRAN`'s (Chinook) and `MH60`'s (Black Hawk) manned-helicopter bodies respectively, with docs explicitly noting "no new art" as still-open for both.

**Fix:** Extended issue #12's "programmatic first pass now, real artist pass later" approach to this whole list, scoped per the same "don't redraw what's roughly the same or easy to adapt" call issue #14 made for `DISR`/`ARCT` reusing `E4`/`FTUR`'s chassis art:

- **10 buildings got genuinely new art**, generated by a new `mods/sungrid/bits/gen_concept_art.py` (Pillow) and shipped as `PngSheet`-format sprites (idle + damaged-idle frames, matching Solar Array's exact "single static make-frame, not a proper build-up animation" simplification) plus dedicated 32x24 build-palette icons: `SGCRY`/`SGDAI` (server-rack motifs, distinguished by legacy-gray-and-rust vs. neat blue-black-and-gold per `docs/ART_DIRECTION.md`'s "military/industrial counterpoint" guardrail), `SGDRN`/`SGDRA` (open improvised scaffold vs. enclosed hardened hangar, matching the Assembly/Consortium decentralized-vs-centralized philosophy split), `SGSHL` (a bunkered dome with a sandbag row, per the "not utopian" guardrail), `SGSNS` (a mast-mounted radar dish), `SGREL` (a small relay pylon), and `SGTUR` (a genuinely rotating turret — a 64-frame, 32-facing idle + 32-facing damaged `UseClassicFacings` sheet, generated by rotating one drawn frame with Pillow, the same technique now proven for the two drone bodies below).
- **`SGWND`/`SGHYD` were treated as "easy to adapt" rather than fully new motifs**: both are mechanically just other power buildings, so they're drawn as variants of Solar Array's already-established "grid-tied panel array" visual language (ground strip + gold conduit band) rather than inventing unrelated designs — `SGWND` swaps the solar-panel frames for two sparse turbine-and-rotor poles (cheaper/thinner, matching its "cheap, mass-producible" fantasy and 2x3 `POWR`-family footprint), `SGHYD` swaps them for two large gold-banded tanks (bigger/heavier, matching its Heavy-armor, 3x3 `APWR`-family footprint and late-game cost).
- **`SGDRO`/`SGDRS` got dedicated small-drone silhouettes** (32-facing `UseClassicFacings` body sheets, no damaged-idle -- matching `tran`/`mh60`/`heli`, none of which define one either): a green quadcopter-style body for the Assembly's Recon Drone, a larger blue-black-and-gold body with visible weapon-pod accents for the Consortium's Strike Drone. Rotor-blur overlays (`WithIdleOverlay@ROTOR*`) still reuse the shared generic `lrotor.shp`/`rrotor.shp`/`yrotorlg.shp` assets unchanged (a blurred disc isn't part of either drone's distinct identity, the same "shared generic FX asset" convention bib decals already use) -- `SGDRO`'s dual-rotor offsets were retuned down from `TRAN`'s (597,0,213 / -597,0,341 -> 350,0,130 / -350,0,200) to match its much smaller body; `SGDRS`'s single centered rotor needed no change.
- **`SGHAU` (Hauler Drone) was initially left alone** on the same "reuse the chassis, easy to adapt" reasoning as `DISR`/`ARCT` -- but that call was reversed in a follow-up pass: `SGHAU` and `HARV` rendering identically was a real gameplay-clarity bug, not just missing flavor, since it made a Hauler Drone (which collects Scrap) visually indistinguishable from an idle/broken Ore Truck. It now gets a dedicated hex-chassis cargo-sled silhouette -- deliberately not truck-shaped -- with a rear cargo canister whose fill level reads the unit's current cargo state directly. `WithHarvesterSpriteBody.ImageByFullness` needs three parallel images with an identical frame layout (`sghau`/`sghauhalf`/`sghauempty`, each idle 32-facing + harvest 8-facing + an 8-frame dock approach + a 7-frame dock-loop idle blink, 55 frames total), generated by `sghau_frames()` in the same script; the fullness state is which image is active, not an animation baked into any one image's own frames, matching `harv`/`harvempty`/`harvhalf`'s own convention. The icon is shared/inherited across all three fullness states, same as stock `harv`.
- Every new sequence block reuses the bib/minibib decal (and, for `SGHYD`, the death animation) already wired for whichever building it used to borrow art from, rather than inventing new ones -- e.g. `sgtur:` reuses `SAM`'s `mbSAM.*` minibib and `gunmake.shp` base-pad placeholder exactly the way the stock `sam:` sequence block already does, and `sghyd:` reuses `APWR`'s `apwrdead.shp` death animation.

**Scope:** `mods/sungrid/bits/gen_concept_art.py` plus its 28 generated PNGs (`sgcry`/`sgdai`/`sgdrn`/`sgdra`/`sgshl`/`sgsns`/`sgrel`/`sgwnd`/`sghyd` sheets+icons, `sgturturret.png`+icon, `sgdro`/`sgdrs` sheets+icons, `sghau`/`sghauhalf`/`sghauempty` sheets + shared `sghauicon.png`). New sequence blocks in `mods/sungrid/sequences/structures.yaml`, `mods/sungrid/sequences/aircraft.yaml`, and `mods/sungrid/sequences/vehicles.yaml`. `RenderSprites.Image` repointed (and `SGDRO`'s rotor `WithIdleOverlay` offsets retuned) in `mods/sungrid/rules/structures.yaml` and `mods/sungrid/rules/aircraft.yaml`; `SGHAU`'s `RenderSprites.Image` and `WithHarvesterSpriteBody.ImageByFullness` repointed in `mods/sungrid/rules/vehicles.yaml`. No trait/behavior changes, no C#.

**Labels:** `type:art`, `area:buildings`, `area:units`, `area:ui`

**Phase:** 5/6 follow-up (closes the "placeholder art" gap `docs/BUILDINGS.md` flagged for buildings 4-13, plus the drone half of the Phase 7 roster-art gap `docs/BACKLOG.md` issue #27 documented as blocked).

**Definition of done:** Every building/unit in this list, including `SGHAU`, renders a sprite distinct from any other actor's, in the locked `docs/ART_DIRECTION.md` palette, with no regression to any trait's behavior. **Met by this pass** for the distinctness/readability bar (verified via composited NEAREST-upscaled preview renders of every sheet, every rotation set, every fullness variant, and every icon -- no engine/live-client access in this environment, same constraint issue #12's own first pass had). A real artist pass (hand-painted indexed-palette pixel art, proper build-up animations) remains open follow-up work, same status as Solar Array's own remaining gap.

### 35. SGHAU's `harvest` sequence crashed the game on load — FIXED

**Problem:** A real local build/launch (alpha11, CachyOS Linux, reported directly from a user's terminal) crashed immediately on shellmap load with `System.InvalidOperationException: sungrid|sequences/vehicles.yaml:58: sghau.png does not contain frames: 55,56,...,95`. Issue #34's SGHAU follow-up copied HARV's own `harvest: Start:32, Length:8, Facings:8` sequence block verbatim, but never accounted for how OpenRA's `SpriteCache` actually resolves a sequence that sets both `Length` and `Facings`: total frames consumed is `Length x Facings` (facing-major layout), not `Length` alone -- that's exactly why HARV's real `harv.shp` has its own `dock` starting at frame 96 (32 + 8x8 = 96), not 40. `sghau.png` was only ever generated with a self-contained 55-frame layout (idle 32 + harvest 8 + dock 8 + dock-loop 7), so the sequence definition was asking for 64 frames of `harvest` alone -- frames 55-95 straight out of bounds -- when only 8 were ever drawn (one static "scoop" pose per facing, no per-facing animation loop). This was invisible to CI, which validates rules/map references but doesn't load sprites through a real renderer.

**Fix:** Dropped the erroneous `Length: 8` from `sghau`'s `harvest:` block in `mods/sungrid/sequences/vehicles.yaml`, leaving `Start: 32` / `Facings: 8` (default `Length: 1`, matching the `1tnk`/`v2rl`-style facings-only convention used everywhere else in this file for a single static frame per facing). That correctly consumes just 8 frames (32-39), leaving `dock` at 40 and `dock-loop` at 48 valid against the real 55-frame `sghau.png`/`sghauhalf.png`/`sghauempty.png` sheets -- no art regeneration needed, since the already-generated `harvest` frames were always a per-facing pose set, not a per-facing animation.

**Scope:** `mods/sungrid/sequences/vehicles.yaml` only (one line removed). No art, rules, or trait changes.

**Labels:** `type:bug`, `area:units`

**Phase:** 5/6 follow-up (regression from issue #34's SGHAU follow-up).

**Definition of done:** `sghau`/`sghauhalf`/`sghauempty` load without a frame-count exception. Verified by re-deriving the exact frame math against the real generated PNG's `FrameAmount: 55` metadata; not yet re-verified against a real client launch in this environment (no engine/live-client access here -- same constraint as issue #34's own art verification), so this should be treated as fixed-by-inspection until confirmed on the next real local build.

### 36. ARCT and DISR still visually read as Flame Tower/Flame Infantry — FIXED

**Problem:** A real local build/launch confirmed `ARCT` (Arc Turret) still rendered `FTUR`'s (Flame Tower) exact sprite and build-palette icon in the sidebar, even though issue #14 swapped its weapon and name away from fire back in an earlier pass. Issue #14 deliberately kept the original chassis art on both `ARCT` and `DISR` (Disruptor Trooper, still on `E4`'s/Flame Infantry's `e4.shp`) on an "the models themselves were never the issue, only the weapon" call -- reasonable at the time, but in practice it's the same silhouette-identity mismatch issue #34's `SGHAU` reversal already established as a real bug class for this project: a player sees a flame-nozzle tower and a flamethrower-armed trooper in the build menu and reasonably concludes flame weapons are still in the game, contradicting the project's own "immolation weapons don't fit" tone call from issue #14 in the first place.

**Fix:** Extended `mods/sungrid/bits/gen_concept_art.py` with dedicated art for both, reversing issue #14's chassis-reuse call the same way issue #34 reversed it for `SGHAU`:
- **`ARCT`** gets a new two-frame (idle/damaged-idle) sheet plus icon via the same `flat_buildings`/`two_frame_sheet` pipeline every other Sungrid-original 1x1 building uses: a squat discharge base with a forked electrode and a small arc bridging the two prongs -- deliberately not a nozzle/fuel-tank shape, reading as "electric discharge" rather than "flamethrower." Its `make` (build-up) sequence was also switched from reusing `fturmake.shp`'s flame-colored construction FX to the same "single static make-frame" simplification `sgrel`/`sgsns` already use (`Start: 0, Length: 1`), so no flame-colored animation remains anywhere in `ARCT`'s render path. The `mbFTUR.*` bib/ground-shadow decal is still reused unchanged -- purely a structural footprint shadow, not a thematic asset, same "borrowed decal" convention `KENN` reusing `mbSILO` already establishes elsewhere in this ruleset.
- **`DISR`** gets a fully self-contained new 437-frame sheet (`disr.png`, 20x26 frames) covering every sequence it actually uses -- `stand`/`stand2`/`run`(6x8 facing-major)/`shoot`(16x8)/`prone-run`(4x8)/`prone-shoot`(16x8)/`idle1`(14)/`idle2`(16)/`die1`-`die5`(8/8/8/12/18)/`parachute`(1) -- drawn as a simple abstract humanoid (a rotatable geometric glyph, matching this whole file's established "flat shapes, not hand-painted detail" first-pass style) carrying a backpack discharge cell (blue-black + gold, replacing `E4`'s fuel tank) and a green weapon rod, with a gold spark accent during `shoot`/`prone-shoot` instead of a flame jet. `prone-stand`/`prone-stand2` reuse `prone-run`'s own frames via `Stride: 4` rather than needing separate art, exactly matching `e1`'s/`e4`'s own original convention for those two sequences. `die6` (electro-zap) and `die-crushed` (corpse) stay on the shared generic tileset FX assets, unchanged -- the same "shared generic FX asset" convention rotor blur and bib decals already use elsewhere in this file.
- Applied issue #35's lesson directly this time: every facing-dependent sequence's frame count was computed as `Length x Facings` (facing-major layout) up front, and the generated PNG's `FrameAmount` metadata (437) was cross-checked against the sequence math before wiring, rather than discovered by a crash.

**Scope:** `mods/sungrid/bits/gen_concept_art.py` plus 4 new generated PNGs (`arct.png`+icon, `disr.png`+icon). `mods/sungrid/sequences/structures.yaml`'s `arct:` block and `mods/sungrid/sequences/infantry.yaml`'s `disr:` block repointed to the new files with recomputed `Start`/`Length` offsets. No rules-file changes needed -- neither actor had an explicit `RenderSprites.Image` override, since both sequence blocks already share their actor's lowercase id. No trait/weapon/balance changes.

**Labels:** `type:art`, `area:buildings`, `area:units`

**Phase:** 5/6 follow-up (closes the art-debt half of issue #14's "models were never the issue" call, once it turned out they were).

**Definition of done:** `ARCT` and `DISR` render sprites with no flame/fire visual cues anywhere (idle, damaged, build-up, icon, all animation states), distinct from `FTUR`/`E4`. Verified by cross-checking `disr.png`'s `FrameAmount: 437` metadata against the sequence math for every named animation state, and by re-running the generator to confirm all prior PNGs stay byte-identical (deterministic). Not yet verified against a real client launch in this environment (no engine/live-client access here), so -- same as issue #35 -- this should be treated as fixed-by-inspection until confirmed on the next real local build.

### 37. Battery Bank silently drained Credits into Grid Reserve in every game, including with the mode off — FIXED

**Problem:** A player reported that building the Battery Bank (`SILO`, the Grid Reserve Vault actor) made their Credits vanish -- the Grid Reserve counter climbed while spendable cash cratered to zero, and selling the building never refunded anything, making the building "unplayable." Root cause: `GridReserveVaultInfo`/`GridReserveVault` (`OpenRA.Mods.Sungrid/GridReserve/GridReserveVault.cs`) is attached unconditionally to `SILO` in `mods/sungrid/rules/structures.yaml` with no `RequiresCondition` gate, and its `ITick.Tick` deposit logic never checked whether the `gridreserve` lobby checkbox was even on. Only `GridReserveController` (the world-actor win-condition/countdown/decay trait) read that checkbox into its own `Enabled` flag, and only used it to gate HUD visibility and the Lockdown/Decay state machine -- the actual Credits-into-Reserve siphon on every Vault ran regardless, in ordinary destruction-victory matches (Grid Reserve off by default) exactly the same as in a real Grid Reserve match. Per `docs/GAME_MODES.md`, deposits are deliberately irreversible and forfeited on sale -- correct behavior *when the mode is on*, but with no toggle check that irreversibility applied permanently to every game, silently confiscating treasury income into a pool with no UI, no win condition, and no way to ever spend it.

**Fix:** `GridReserveManager` (`OpenRA.Mods.Sungrid/GridReserve/GridReserveManager.cs`) now resolves its own `Enabled` flag from the `gridreserve` lobby option in `WorldLoaded`, the same way `GridReserveController` already does, and `BeaconActive`/`LockdownEligible` both short-circuit on it. `GridReserveVault.Tick` now returns immediately when `manager.Enabled` is false, before touching `PlayerResources` or the beacon condition -- so with Grid Reserve off (the default), the Battery Bank goes back to being just its Phase 2 self (`StoresPlayerResources` credit-storage-cap building), and the deposit/forfeiture behavior only engages when a lobby actually opts into Grid Reserve.

**Scope:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveManager.cs`, `OpenRA.Mods.Sungrid/GridReserve/GridReserveVault.cs`. No rules/YAML or art changes -- the Vault is still the same `SILO` actor either way.

**Labels:** `type:bug`, `area:economy`

**Phase:** 3 follow-up (regression present since Grid Reserve's original Phase 3 implementation, not caught until a real destruction-victory playtest with the mode left off).

**Definition of done:** With the `gridreserve` lobby checkbox off, building a Battery Bank no longer reduces spendable Credits or grants any Reserve. With it on, deposit/capacity/destruction/decay/minimap-reveal behavior is unchanged from the existing Phase 3 design in `docs/GAME_MODES.md`. Not yet verified against a real client launch in this environment (no engine/live-client access here, same constraint noted on several recent entries) -- fixed-by-inspection against the trait code and `GridReserveController`'s existing `Enabled`-gating pattern, pending confirmation on the next real local build.

---

### 38. Vault DepositRate (750 Credits/sec) likely far exceeds normal income, defeating "spend vs save" once Grid Reserve is on — CONFIRMED BY PLAYTEST, FIXED IN ISSUE #68

**Problem:** A player who re-tested Grid Reserve after issue #37's fix (this time with the `gridreserve` checkbox actually on) reported being pinned at zero spendable Credits for the whole match while their Battery Bank's Reserve climbed steadily -- distinct from issue #37 (which happened even with the mode *off*). The math suggests this isn't a report of a bug in the deposit logic itself, but a balance gap in the shipped constants: `GridReserveVaultInfo.DepositRate = 30` Credits/tick, at OpenRA's normal-speed tick rate of ~25 ticks/second, is ~750 Credits/second per Vault -- likely well above what a typical early-to-mid Sungrid economy (a couple of harvesters/haulers cycling resources) actually generates. If so, any Vault with capacity remaining will absorb essentially all incoming Credits the instant they arrive, not just the "dump the whole treasury in one panic move" scenario `docs/GAME_MODES.md`'s Core Rules describe the per-tick cap as guarding against. That would mean a player effectively cannot spend Credits on units/defenses at all while any Vault is still filling, contradicting `docs/VISION.md` pillar 3 ("spend vs save is a first-class strategic decision") -- the current numbers may make it "save only," not a choice.

**Why no rules change yet:** The 750/sec figure is a back-of-envelope estimate against a rough sense of typical income, not measured against a real playtest with actual harvester counts, refinery throughput, and simultaneous unit spending. Retuning `DepositRate` (or introducing a spendable-cash floor the Vault won't drain below) without that data would be substituting one guess for another -- the same reasoning already applied to issue #31's roster-balance gaps. `docs/GAME_MODES.md`'s technical-design section already flags `DepositRate`, `Capacity`, and the Lockdown/Decay tick constants as provisional pending issue #9's playtests, so this isn't a new category of uncertainty, just a specific instance of it worth tracking explicitly.

**Action:** Evaluate against a real Grid Reserve skirmish playtest (`docs/PLAYTESTING.md`, issue #9's structured-playtest task): measure actual Credits/second income at various economy sizes and compare against the 750/sec cap; if income is consistently well under the cap (as the estimate above suggests), consider either lowering `DepositRate` to a value closer to typical income, or gating deposits to only pull Credits above a configurable minimum operating balance, so a Vault draws down *surplus* rather than *all* income. Either change would need a `docs/GAME_MODES.md` update in the same PR per the RFC workflow in `docs/CONTRIBUTING.md`, since it changes a documented rule.

**Labels:** `type:balance`, `needs:playtest`, `area:grid-reserve`, `area:economy`

**Phase:** 3 follow-up (surfaced immediately after issue #37 restored normal Grid Reserve behavior). Originally logged as non-blocking on the assumption the mode stayed off by default; issue #39 flips that default to on, so this balance gap now affects every standard match rather than only opt-in ones and should be prioritized for the next real playtest accordingly.

**Verification:** N/A -- no code/rules change in this issue by design. Resolved when a playtest either confirms the current `DepositRate` is survivable against real income rates, or a follow-up issue lands a specific retune (or floor mechanism) backed by observed match data.

---

### 39. Grid Reserve enabled by default, plus a one-time in-match rules popup

**Request:** Grid Reserve is the mode that differentiates Sungrid Protocol's economy from vanilla RA, so it should be the standard lobby experience rather than an opt-in extra players have to discover. Paired requirement: since most players will now hit the mode without ever having read `docs/GAME_MODES.md`, the game itself needs to explain the core rules somewhere, rather than relying on the existing sidebar Reserve bar (which shows *progress* but not *what it means* or *why Credits stopped being spendable*).

**Change:**
- `GridReserveControllerInfo.CheckboxEnabled` flipped from `false` to `true` in `mods/sungrid/rules/world.yaml`'s `GridReserveController:` block. The checkbox remains a normal, host-toggleable lobby option -- this only changes what a fresh lobby starts with. Destruction victory is unaffected either way (per `docs/VISION.md` pillar 7, Grid Reserve has always been additive, never a replacement).
- New `GridReserveBriefingLogic` (`OpenRA.Mods.Sungrid/GridReserve/GridReserveBriefingLogic.cs`) attached to a new `Container@GRID_RESERVE_BRIEFING` in `mods/sungrid/chrome/ingame-player.yaml`: a small (520x240), non-blocking dialog centered on screen, summarizing the Core Rules (automatic deposits, irreversibility, multi-Vault requirement, destruction/sale forfeiture, 50%-of-target minimap reveal) with a "Got it" dismiss button. Follows the exact same `controller.Enabled`-gated `IsVisible` pattern already proven in `GridReserveHudLogic`/`GridReserveStandingsLogic` -- hides itself entirely (no code path touches `PlayerResources` or anything gameplay-relevant) when the lobby checkbox is off. New fluent keys added to `mods/sungrid/fluent/chrome.ftl` (`label-grid-reserve-briefing-title/line1-5`, `button-grid-reserve-briefing-close`); no C# needed for the static text itself since `Label`/`Button` widgets resolve `Text:` as a fluent key directly, same as the existing `gamesave-loading.yaml` screen.
- Not a true modal: it doesn't cover the full screen and doesn't block input to the rest of the game, matching the "small popup" framing this was asked for as -- a player can ignore or click past it and keep playing immediately.
- Also corrected two stale claims found in `docs/GAME_MODES.md`'s "Technical design" section while editing it: the per-player Reserve sidebar bar and the observer Reserve-totals scoreboard were listed as an open issue #8 follow-up, but both (`GridReserveHudLogic`/`GridReserveStandingsLogic`) were already fully implemented and wired in-tree.

**Scope:** `mods/sungrid/rules/world.yaml` (one field), `mods/sungrid/chrome/ingame-player.yaml` (new container), `mods/sungrid/fluent/chrome.ftl` (new keys), new file `OpenRA.Mods.Sungrid/GridReserve/GridReserveBriefingLogic.cs`, plus `docs/GAME_MODES.md` and `CLAUDE.md` updated to match (per the RFC workflow in `docs/CONTRIBUTING.md` -- this changes a documented rule, the default-on toggle).

**Labels:** `type:content`, `type:engine`, `area:grid-reserve`

**Phase:** 3 follow-up.

**Definition of done:** A fresh lobby has the Grid Reserve checkbox checked by default and can still be unchecked normally. Starting a match with it on shows the rules popup once, dismissible, without blocking play; starting with it off shows nothing. Not yet verified against a real client launch in this environment (no engine/live-client access here, same constraint noted on every other Chrome-touching entry in this backlog) -- the widget hierarchy and `IsVisible`/`OnClick` wiring were built by directly mirroring `GridReserveHudLogic`'s already-proven pattern rather than guessed at blind, but text line lengths/wrapping against the actual font metrics and the popup's on-screen layout should be confirmed on the next real local build, same as issue #38's coupled balance concern.

### 40. Quality pass over all programmatic sprite art (shading, damage states, unit outlines, cameo icons) — DONE

**Request:** "Go through all graphics we produced and make a better one" — a second, across-the-board quality pass on the full programmatically-generated sprite set from issues #12/#34/#36 (all 12 flat buildings including Solar Array/Advanced Solar Array, the Grid Defense Turret, both drones, the Hauler Drone's three fullness variants, and the Disruptor Trooper's full 437-frame sheet, plus all 17 sidebar icons).

**What the first pass got wrong / left flat, found by rendering a scaled-up contact sheet of every sheet+icon:**
- Everything was a single flat fill per shape: no light source, no edge shading, no depth anywhere.
- **The damaged building frames were pixel-identical to the idle frames** — a real bug, not just a style gap: `two_frame_sheet()` read each building's damage-blotch list *before* the draw function that produces it had run, so the scorch pass always received an empty list. Every building in the game showed zero visual damage feedback at low HP.
- Facing rotations (turret, drones, hauler, all 400+ DISR facings) were rotated at native sprite resolution with BICUBIC, smearing 1-2px details into mush.
- Icons were transparent whole-frame LANCZOS downscales: the motif (already small in-frame) ended up ~15px wide floating on transparency, unreadably muddy in the sidebar.
- Units had no readability outline, so silhouettes bled into terrain (docs/ART_DIRECTION.md's own silhouette rule).
- DISR's trooper was a uniform gray blob — head, torso, and legs all `LEGACY_GRAY` with no arms.

**Fix (all in `mods/sungrid/bits/gen_concept_art.py`, one commit, no YAML/rules changes — every sheet keeps its exact first-pass frame size, count, and layout order, so the sequences wired in issues #34/#36 are untouched):**
- Everything now draws 4x supersampled through a coordinate-scaling `SD` wrapper and LANCZOS-downscales, so curves/diagonals/rotations resolve cleanly. Facing rotation happens at 4x *before* the downscale.
- One consistent top-left key light: `box3d`/`dome3d`/`vcyl` shading helpers give every mass lit top/left and shaded bottom/right edges; ground strips and gold conduit bands got edge shading, expansion seams, and irregular grass tufts instead of solid bars.
- Damaged frames are real now: each building redraws itself with `damaged=True` — status lights go dark, a solar panel cracks, a turbine stops, the Datacenter's data line flickers out — plus soft scorch blotches and rust streaks (`scorch()`).
- All unit frames (turret, drones, hauler, every DISR frame) get a 1px dark readability outline (`outline_sprite`, alpha-dilation based) applied per-frame after downscale; verified against both green (temperate) and tan (desert) backdrops.
- Icons are proper sidebar cameos (`make_icon`): motif rendered at 4x, cropped to content, fitted onto a shaded blue-black panel with a border and ground line — matching how RA's own .shp cameos are opaque cards, not floating cutouts.
- DISR redrawn: distinct pale helmet with gold visor, green suit with belt and lit shoulder line, actual arms (counter-swinging in the walk cycle, extended when aiming), two-tone legs with boots, walk bob, idle breathing, and a proper spark-star muzzle flash on the discharge prod.
- Solar Array/Advanced Solar Array (`sgpwr`/`sgapwr`) folded into this generator with the same treatment — issue #12's original generator script was never committed, so this also closes that regenerability gap; the whole set now comes from one script.

**Scope:** `mods/sungrid/bits/gen_concept_art.py` (rewrite) + regenerated `sgpwr/sgapwr/sgcry/sgdai/sgdrn/sgdra/sgshl/sgsns/sgrel/sgwnd/sghyd/arct/sgturturret/sgdro/sgdrs/sghau{,half,empty}/disr` PNGs and all 17 `*icon.png` cameos. No sequence/rules/chrome changes.

**Labels:** `type:art`, `area:mod-content`

**Phase:** 5/6 follow-up (still "first-pass programmatic art, not final production art" — a real artist pass remains open, same status as before).

**Definition of done:** Regenerating via `python3 gen_concept_art.py` reproduces every file; all sheets keep first-pass frame metadata (verified: same FrameSize/FrameAmount on every output); damaged-idle frames are visibly distinct from idle for all 12 flat buildings; units carry outlines and read against both light and dark terrain in composite renders. Not yet verified against a real client launch in this environment (no engine/live-client access here, same constraint as issues #34/#36) — frame layouts are byte-compatible with what already rendered correctly in-game, so the risk surface is visual quality only, not loading.

### 41. Chrome redesign: original UI art replacing the recolored stock chrome — FIRST PASS DONE

**Context:** Issue #13's chrome pass was explicitly a stopgap: a scripted hue-remap (`reskin_chrome.py`) of the stock RA `dialog.png`/`sidebar.png`/`loadscreen*.png`, plus a crude placeholder emblem. Every pixel of chrome was still derived from stock art, so the UI kept reading as "recolored OpenRA" — the exact "reskinned RA" problem `docs/ART_DIRECTION.md`'s Phase 6/7 section names as the biggest remaining identity gap.

**What changed:** All chrome is now generated from scratch by a new `mods/sungrid/uibits/gen_chrome.py` — zero stock-derived pixels remain in `dialog.png`, `sidebar.png`, `loadscreen.png`(+`-2x`/`-3x`), or the mod icons (`mods/sungrid/icon*.png`). `reskin_chrome.py` is deleted (its input assumption — stock art on disk — no longer holds; the new generator is idempotent by construction, depending only on itself).

- **Visual language ("grid-glass"):** solar-panel blue-black surfaces with a faint photovoltaic cell-grid texture, living-green structural frames with the same top-left lit-edge convention as the issue #40 sprite pass, and sun-gold strictly for highlighted/active states, filaments, and the emblem. Deliberately flat/clean — no brushed-metal noise, the single most recognizable stock-RA chrome tell.
- **Faction accents** follow the established identities (issue #34): Consortium (allies chrome ids) = gold, Assembly (soviet ids) = green; observer chrome is neutral. Applies to sidebar button states, moneybin strips, icon-slot recesses, and the radar-placeholder accent line.
- **Emblem redesigned** (supersampled, replacing the first-pass placeholder): a sun rising over a two-tone living-green horizon inside a hexagonal grid cell, vertex nodes and filaments feeding an outer ring — "the sun feeds the grid." Used in both radar placeholders, the loadscreen badge, and the window/taskbar icons.
- **Geometry contract intact:** every canvas size and every `chrome.yaml` `Regions`/`PanelRegion` rect is unchanged (button blocks, dialog borders/corners drawn as tileable cross-section profiles, `dialog5`'s pure-black tile, the 253px-wide loadscreen stripe drawn on a 23px period so it tiles seamlessly, etc.). No YAML changes anywhere.

**Verification:** all rects re-derived from `chrome.yaml` and hard-coded in the generator; a mock sidebar assembled by cropping the exact region coordinates confirms bands, insets, button states, and emblems land where the engine will sample them. Not yet verified in a live client (same constraint as issues #34/#36/#40) — geometry is byte-compatible with what already rendered, so the risk surface is visual quality only, not loading.

**Labels:** `type:art`, `area:chrome`

**Phase:** 6 (still programmatic first-pass art — a human-designer pass remains open follow-up, but the "derived from stock RA art" status is now fully closed for chrome).

**Definition of done:** `python3 mods/sungrid/uibits/gen_chrome.py` reproduces every file; no output derives from stock pixels; all `chrome.yaml` rects unchanged; `PLACEHOLDER_ART.md` rewritten to describe the new state.

### 42. Chrome redesign (issue #41) emptied the build menu: opaque `background-iconrow` overlay hid every production icon — FIXED

**Found in a live playtest** right after issue #41 merged: the production/build palette rendered completely empty (nothing buildable visible), though hovering and clicking the invisible slots still worked — a dead giveaway that the icons were present but painted over. The category-tab navigation strip also read as "overlapping"/embedded in a solid green panel.

**Root cause:** in `mods/sungrid/chrome/ingame-player.yaml`, the `PALETTE_FOREGROUND` widget (which draws the `background-iconrow` region) is listed *after* `ProductionPalette` inside `SIDEBAR_PRODUCTION`, so the engine renders it *on top of* the buildable icons, once per icon row. In stock RA that overlay is transparent over the icon cells (it only supplies thin cell frames). Issue #41's `gen_chrome.py` rewrite mistook `background-iconrow` (`0,116,238,47`) for a "production tab row" background and filled it with an opaque photovoltaic panel — so every row's overlay completely covered the icons beneath it. The tabs (drawn last, in front) stayed visible but looked embedded in the opaque fill.

**Fix (one region in `mods/sungrid/uibits/gen_chrome.py`, `sidebar.png` regenerated):** `background-iconrow` is now cleared to fully transparent and draws only thin 1px cell frames (green with a lit top edge) aligned to the three `ProductionPalette` icon columns (X:42/105/168, 62px cells). Icons show through cleanly again; the tabs sit in front on their own backing. No YAML, no `chrome.yaml` rects, no other region touched — verified by compositing the exact widget stack (iconbg backing → icons → iconrow overlay → tabs) offline.

**Labels:** `type:bug`, `area:chrome`

**Phase:** 6 (issue #41 follow-up).

### 43. Sungrid-original roster ignored player/team color (fixed gold instead of the house-color touch); cameos were half-resolution — FIXED

**Reported from a playtest:** every Sungrid-original building carried a fixed **sun-gold** accent while the ported RA buildings carried a **red** touch — the player's team/house color. The mismatch made the custom roster read as "not integrated." Separately, the build-menu cameos looked soft next to legacy ones.

**Root cause (color):** the custom roster shipped as **truecolor** PngSheets. Truecolor sprites don't participate in OpenRA's player-color remap at all, so they showed their literal gold regardless of owner — no team color, next to stock buildings whose remap band (indices 80–95 of the `player` palette) shows the owner's color. **Root cause (cameos):** the cameos were authored at 32×24 and upscaled ~2× into the 62×46 sidebar slot, so they were half the source resolution of legacy 64×48 cameos.

**Fix (all in `mods/sungrid/bits/gen_concept_art.py`; regenerated PNGs; no rules/sequence changes):**
- The generator now emits every building/unit sheet as an **indexed** sprite on the stock RA player palette (`temperat.pal`, committed alongside the script). OpenRA loads an indexed PNG as an `Indexed8` sprite and renders it through the trait's palette — which for these actors is already the default `player` palette — so `PlayerColorPalette`'s remap of indices 80–95 now applies. The gold "grid-live" accent is mapped onto that remap ramp (by luminance) so it becomes the **owner's color**; every other pixel maps to its nearest fixed palette entry. Buildings, the Grid Defense Turret, both drones, the Hauler Drone (all fullness states), the Disruptor Trooper and Arc Turret all now carry the house-color touch like stock actors. Confirmed the mechanism by reading the engine's own `PngSheetLoader`/`Png`/`SheetBuilder` from this repo's pre-Phase-0 history (indexed frames go to the indexed sheet and sample the game palette; the embedded PLTE is metadata only, not baked in), and by simulating the 80–95 remap offline against a red player ramp.
- Cameos are regenerated at full **64×48** (was 32×24), matching legacy cameo resolution; they stay truecolor (cameos render on the fixed `chrome` palette and aren't team-colored, same as stock).

**Trade-off accepted:** indexed sprites are 1-bit alpha, so the issue #40 anti-aliased edges/soft glows harden — which actually reads as *more* consistent with the stock RA indexed sprites, i.e. the "seamless integration" that was asked for. The locked-green tones shift slightly to their nearest RA-palette entries (the "signature green" constraint was explicitly dropped as outdated).

**Labels:** `type:bug`, `type:art`, `area:mod-content`

**Phase:** 6/7 (still first-pass programmatic art; a real-artist pass remains open). Not yet verified in a live client here (no engine access), but the PNG format (`Indexed8`, colortype 3, FrameSize/FrameAmount tEXt preserved) and the 80–95 remap are validated statically against the engine source and offline simulation.

### 44. Sungrid-original cameos had no baked-in name label like the stock RA cameos — FIXED

**Reported from a playtest** (screenshot of the build menu): the ported stock RA cameos in the sidebar carry the actor name baked into the sprite (BARRACKS / SUB PEN / ORE REFINERY), but the Sungrid-original cameos generated by `gen_concept_art.py` had none, so they read as inconsistent next to the stock ones. (The hover tooltip already shows the full name, but the baked-in label is the legacy visual affordance and its absence was conspicuous.)

**Fix (all in `mods/sungrid/bits/gen_concept_art.py`; regenerated the 17 `*icon.png` cameos; no rules/sequence changes):**
- `make_icon` now takes an optional `label` and bakes an uppercase name across the bottom of the cameo, matching the stock RA style. An `ICON_LABELS` map holds the display names (mirroring `mods/sungrid/fluent/rules.ftl` — cosmetic text, not an engine-resolved `FluentReference`).
- `draw_icon_label` word-wraps the name to the 64px width, picks the largest **FreeSansBold** size (10→7px) that fits within a ~20px bottom band, darkens a gradient strip behind the text for legibility over any motif, and draws pale text with a 1px shadow. FreeSansBold is the same family the build menu itself uses (`mods/sungrid/mod.chrome.yaml` Fonts), with fallbacks to common system paths then PIL's default bitmap font so the generator stays runnable anywhere.
- Cameos remain truecolor 64×48 (unchanged from issue #43); only the label is new. The longest names wrap to 2–3 lines and stay inside the frame.

**Labels:** `type:art`, `area:mod-content`

**Phase:** 6/7 (first-pass programmatic art). Verified offline via a 4× contact-sheet render of all 17 cameos (labels legible, in-frame, consistent with the stock baked-in style); not yet checked in a live client here (no engine access).

### 45. Photographic "real-style" cameos cut from concept-art scenes — DONE (first pass)

**Player request:** the programmatic geometric cameos read as flat next to the ported stock RA cameos (which are rendered building shots). Asked for cameos closer to the legacy look, offering rendered concept-art scenes to cut from.

**Source art:** two author-supplied concept renders committed under `docs/concept-art/cameo-sources/` (`desert-base.png` — a "spec sheet" desert base covering most of the roster; `grid-scene.png` — the NOVAYA ZARYA hero scene; `desert_base2.png` — a wider desert render used for the Hauler Drone). See `docs/LICENSE_NOTES.md` for provenance/placeholder status. All 17 Sungrid-original actors mapped cleanly across these, so this became a complete photographic cameo set rather than the partial POC first scoped — no mixed-style menu.

**Implementation (new `mods/sungrid/bits/gen_photo_cameos.py`; regenerated the 17 `*icon.png`; no rules/sequence changes):**
- A `CROPS` map holds each actor's `(source, box)`; the script cover-fits the crop to the 64×48 cameo frame, adds a subtle edge vignette, and reuses `gen_concept_art.py`'s border recipe + `draw_icon_label` so the baked uppercase name label is identical to the programmatic cameos.
- Only cameos change — the in-world sprite sheets (indexed, team-colored) are untouched, and cameos stay truecolor (they render on the fixed `chrome` palette, not team-colored). Same filenames/frame, so no sequence YAML changes.
- `gen_concept_art.py` is retained as the programmatic fallback generator.
- The Hauler Drone was reframed to the cab-less 6-wheeled rover in `desert_base2.png` (the `desert-base.png` hauler had a driver cab and read as a manned truck).
- **Follow-up re-source pass:** nine cameos were re-cut from `desert_base2.png` (a wider, higher-quality re-render of the same base) where its crops read cleaner — Hydrogen Plant, Resilience Shelter, Wind Turbine Array, Sensor Array, Strike Drone, Grid Defense Turret, Aerial Fab, Arc Turret, Smart Grid Relay. This notably fixed the hazy Wind Turbine Array. A `LABEL_OVERRIDES` map also shortens two baked labels that were long at 64px — "Datacenter for AI" → "AI Datacenter", "Aerial Fabrication Bay" → "Aerial Fab" (cameo-only cosmetic text; the in-game tooltip name in `rules.ftl` is unchanged).

**Known-soft first-pass crops** (flagged, not blocking): Datacenter for AI is conceptually close to Cryptominer (both equipment racks). Recon vs Strike Drone are both quadcopters (airborne vs landed) by nature.

**Labels:** `type:art`, `area:mod-content`

**Phase:** 6/7. Verified offline via a 4× contact-sheet render of all 17 (framing + label legibility); not yet checked in a live client here (no engine access).

### 46. Cameo labels didn't match the stock ones (multi-line, green-tinted) — FIXED

**Player request** (with an in-game screenshot): harmonize the Sungrid-original cameo labels with the ported stock RA cameos in the same menu (BARRACKS / NAVAL YARD / ORE REFINERY / …) — specifically: **max one line, white font**, matching the stock look.

**Cause:** `draw_icon_label` (in `gen_concept_art.py`, shared by both cameo generators) word-wrapped long names to 2–3 lines and drew them in a green-white mix (`mix(GREEN_ACCENT, white, 0.65)`), so the Sungrid cameos read as a different family than the single-line white stock labels beside them.

**Fix (label baker only; regenerated the 17 `*icon.png` via `gen_photo_cameos.py`; no rules/sequence changes):**
- One line always — the wrap step is gone; the baker now picks the largest FreeSansBold size from an **8px ceiling down to 5px** whose single-line width fits, so short names sit at the stock ~8px scale (no longer towering over their neighbors) and long names auto-shrink to stay on one line, exactly how the stock cameos behave.
- Pure white text (`255,255,255`) over a thin dark legibility strip sized to the single line, with the 1px black shadow kept so it reads over any photo.
- One-line-only shrinks the longest names, so a player pass flagged seven as too small to read; they were shortened via `LABEL_OVERRIDES` (cameo-only cosmetic text — the in-game tooltip name in `rules.ftl` is unchanged): Advanced Solar Array→"Adv Solar Array", Hydrogen Plant→"Hydrogen Plt", Resilience Shelter→"Res Shelter", Wind Turbine Array→"Wind Turbine", Disruptor Trooper→"Disruptor", Grid Defense Turret→"Grid Turret", Smart Grid Relay→"Grid Relay" (joining the earlier AI Datacenter / Aerial Fab). Shortening any other label further is a one-line `LABEL_OVERRIDES` change.

**Labels:** `type:art`, `area:mod-content`

**Phase:** 6/7. Verified offline via a 6× contact-sheet render of all 17 (single-line, white, legibility); not yet checked in a live client here (no engine access).

### 47. Recycling Depot (RCYD) was the one Sungrid-original building missed by the photo-cameo pass — FIXED

**Player request** (with an in-game screenshot): the Recycling Depot had no dedicated cameo graphic or name subtitle like the rest of the roster.

**Cause:** RCYD renders its in-world sprite by reusing the stock `oilb.shp` derrick (`RenderSprites: Image: oilb`), so its build-menu cameo inherited `oilb`'s stock icon and it was never part of the 17-actor photo-cameo set (issues #45/#46).

**Fix (cameo + wiring only; no gameplay/stat changes):**
- Added an 18th photo cameo `rcydicon.png` to `gen_photo_cameos.py` — a bin of reclaimed scrap metal cut from `desert-base.png` (the clearest "reclaims scrap → credits" read, and visually distinct from every other cameo), with the baked white label "RECYCLING DPT" (`LABEL_OVERRIDES["rcyd"]`; the `rules.ftl` tooltip name stays "Recycling Depot").
- Gave RCYD its own `rcyd` sequence image that mirrors `oilb`'s world sequences (idle/damaged/make/bib all from `oilb.shp`) so the **in-world derrick is unchanged**, and only its `icon` points at the new cameo. This keeps the shared civilian `OILB` derrick on the stock icon rather than overriding `oilb` globally. `RCYD`'s `RenderSprites.Image` switched `oilb`→`rcyd`.

**Labels:** `type:art`, `area:mod-content`

**Phase:** 6/7. Verified offline via a cameo render; not yet checked in a live client here (no engine access).

### 48. In-world sprite quality pass, batch 1 of N: Solar Array / Advanced Solar Array / Cryptominer — DONE (first three)

**Player request:** after the photographic cameo work landed, asked what it would take to bring the same quality bar to the low-level in-world sprites (not just build-menu cameos) for the Sungrid-original roster. In-world sprites can't reuse the cameo approach (photo crops don't survive team-color palette indexing or the game's fixed overhead camera angle — see the write-up in this conversation), so the agreed plan is an incremental quality pass on the existing `gen_concept_art.py` programmatic pipeline (frame sizes/counts held constant, so no sequence YAML churn), starting with three buildings as a test batch before committing to the rest of the roster.

**Fix (`mods/sungrid/bits/gen_concept_art.py` only; regenerated `sgpwr.png`/`sgapwr.png`/`sgcry.png` in-world sheets; `*icon.png` cameos, rules, and sequences untouched):**
- Replaced the flat front-elevation `_solar_panel` helper with `tilted_collector`: the cell surface is now a shallow parallelogram tilted back-and-up (matching the game's overhead dimetric angle), with a top-down sky-gleam ramp, cell mullions following the shear, and a lit aluminium frame — panels read as angled collectors catching the sky instead of flat vertical rectangles.
- Added a `capped_box` helper (lit top face + shaded side face + front face) and used it for Advanced Solar Array's ground-level storage cell and Cryptominer's server-rack blocks, replacing the flat-front `box3d` reuse with genuine volume; Cryptominer's racks now draw back-row-then-front-row so overlaps read correctly.
- The gold conduit band (the team-color remap element, indices 80–95) was deliberately left on the existing flat `draw_gold_band`/`contact_shadow` grammar — an earlier iteration tried a cast-shadow effect that darkened/notched the band and muddied the team-color read, so that was reverted.
- Frame sizes/counts are byte-identical to before (sgpwr/sgcry 66×54×2, sgapwr 90×60×2), so `sequences/structures.yaml` needed no changes.

**Deferred:** the rest of the roster (Datacenter for AI, Drone Bay, Aerial Fabrication Bay, Grid Defense Turret, Smart Grid Relay, Resilience Shelter, Sensor Array, Wind Turbine Array, Hydrogen Plant, Arc Turret, the drones, Disruptor Trooper, and Recycling Depot's still-stock in-world sprite) is explicitly out of scope for this pass — planned as follow-up batches using the same `tilted_collector`/`capped_box` vocabulary where applicable. *(Done across issues #58 (batch 2), #64/#65/#66, #71 and #73 (batch 3), which closes this list.)* Stock-RA-derived units are a separate, larger Phase 7 effort (see `docs/ART_DIRECTION.md`).

**Labels:** `type:art`, `area:mod-content`

**Phase:** 6/7 (first-pass programmatic art, quality iteration). Verified offline via before/after contact-sheet renders and a simulated team-color (palette-remap) preview confirming the gold conduit band still recolors correctly per owner; not yet checked in a live client here (no engine access).

### 49. Phase 6 remaining open items: real cursor art, main-menu layout cleanup, original music sting, engine build+SkirmishBots patch actually run — DONE (cursors/menu/music), SkirmishBots patch confirmed working past its documented blocker with one new one found

**Request:** close out what was left of Phase 6 per `docs/ROADMAP.md`'s deliverables, deferring terrain/scenery specifically (tracked separately, issue #18's own remaining scope). Mid-task, a live screenshot surfaced two more items: the main menu was still pulling OpenRA's own "Battlefield News" feed (upstream release announcements, not Sungrid's) and showing a "Connect to an OpenRA forum account" prompt — both real upstream-OpenRA services this project doesn't run, folded into the same pass.

**What made this pass different from issues #13/#16/#17/#18/#33: full engine build + live verification, done fresh in this session.** `sudo apt-get install -y dotnet-sdk-8.0`, `git fetch --unshallow` + `git worktree add ./engine <ENGINE_VERSION SHA>` (per `CLAUDE.md`'s pinning section), `ra-quickinstall.zip` from a working mirror (SHA1 verified against `docs/PLAYTESTING.md`'s documented hash), Xvfb + `launch-game.sh` + `xdotool`/`import` for real screenshots — the same recipe issues #17/#33 established, run through again end-to-end rather than assumed stale.

**1. Real cursor art (`mods/sungrid/bits/gen_cursor_art.py`, new) — replaces issue #33's palette-tint-only pass.** `mouse.shp`/`nopower.shp`/`attackmove.shp` are now genuinely new "grid-glass" pointer art (arrow, 8-directional scroll chevrons, move/attack/target reticles, a recognizable wrench with an open jaw and hex bolt-head, deploy/sell/heal/capture/guard/ability/chrono/nuke/c4 glyphs, lightning-bolt power icons, attack/assault-move crosshairs), not a recolor of stock RA pixels. Ships as **truecolor RGBA PngSheets, not indexed** — `CursorManager.cs` only resolves a `Palette` for `Indexed8` frames, so no team-color/palette work was needed, unlike the building-sprite indexing issue #43 did. `PngSheetLoader.TryParseSprite` sniffs PNG magic bytes rather than trusting the filename extension, so these PNGs are written directly to files literally named `mouse.shp`/etc. — no `utility.sh --shp` round-trip, no engine-build dependency for regeneration once the frame metadata (`FrameSize`/`FrameAmount` PNG tEXt chunks, same convention as `gen_concept_art.py`) is right. Every cursor's exact `(Start, Length)` from `mods/sungrid/cursors.yaml` is preserved, so no YAML changes were needed there. Verified live: the pointer renders correctly in both the main menu and an in-game lobby screenshot.

**2. Main menu cleanup (`mods/sungrid/chrome/mainmenu.yaml`, new mod override; `mod.chrome.yaml` repoints `common|chrome/mainmenu.yaml` → `sungrid|chrome/mainmenu.yaml`):**
- Dropped `NEWS_BG` (the `DropDownButton@NEWS_BUTTON` that fetches `master.openra.net/gamenews`) and `PLAYER_PROFILE_CONTAINER` (`LoadLocalPlayerProfileLogic`, the "Connect to an OpenRA forum account" prompt) — both `MainMenuLogic.cs` widget lookups use `GetOrNull`/are self-contained `ChromeLogic`, so omitting them is a clean no-op removal (confirmed by reading `LoadAndDisplayNews`'s `newsBG != null` guard), not a hidden/zero-size hack, and no network call to `master.openra.net` happens at all once the widget doesn't exist.
- A new `Label@SUNGRID_TAGLINE` fills the vacated header slot (`label-main-menu-tagline` in `mods/sungrid/fluent/chrome.ftl`: "A solarpunk reinterpretation of the classic RTS formula").
- This is also the first actual override of the main menu's own widget layout (`docs/ROADMAP.md`'s "custom cursor set... main menu background art" deliverable previously stopped at the art `mainmenu.yaml` draws from and the title text fixed in issue #33 — the layout file itself was still 100% stock `common|chrome/mainmenu.yaml` until now).
- One expected side effect: `common|fluent/chrome.ftl`'s `dropdownbutton-news-bg-button` key is now unused (flagged by `--check-yaml` as a warning, not an error — it's an engine-internal fluent file, not something this mod can edit, and the warning is the correct/expected signal that the widget referencing it is gone).

**3. Original main-menu music (`mods/sungrid/bits/gen_intro_music.py`, new; `mods/sungrid/bits/intro.wav`, new; `mods/sungrid/audio/music.yaml`'s `intro:` entry gains `Extension: wav`).** The `intro` track (`Hidden: true`, referenced directly by id, not in the jukebox) was still stock Red Alert's own theme, pulled from `content|intro.aud` since nothing overrode it — flagged as Phase 7 scope in issue #16 at the time ("needs a newly composed/licensed track"), revisited here with the same programmatic-first-pass posture the art passes use instead of waiting indefinitely for one. `MusicInfo.cs`'s `Filename` resolution defaults to `<id>.aud` unless a block sets `Extension:` explicitly — `mod.yaml`'s `SoundFormats: Aud, Wav` already supports `Wav`, so adding `Extension: wav` and shipping `intro.wav` in `sungrid|bits` (loaded after content packages specifically to override same-named content assets, per `mod.yaml`'s own comment) was enough; no new package/search-path wiring needed. The track itself is synthesized from oscillators (detuned sine pads, a plucked arpeggio, a sub bass, a filtered noise bed) with simple ADSR/feedback-delay DSP — an original ~42s loop (4-chord progression × 4 repeats at 92 BPM), not a real composition. Verified: `Mod=sungrid ./utility.sh --extract intro.wav` resolves it through the mod's own filesystem (same `TryOpen(Filename)` path `MusicInfo.Load` uses), valid RIFF/WAVE header, mono 16-bit PCM (within `WavReader.cs`'s supported 1–2 channel range). Provenance recorded in `docs/LICENSE_NOTES.md`.

**4. Engine-build + `Launch.SkirmishBots` patch (issue #17/#33's documented but never-fully-verified follow-up) — pushed further than either prior attempt, found and fixed a real race, found one new open blocker.** See `docs/PLAYTESTING.md`'s "Headless / automated testing" section for the full technical detail (a join-handshake race that could start a match with the human client unplaced, `SkirmishLogic`'s own auto-bot-fill interacting with the patch's own `slot_bot` calls, and confirmation via a real 4-player match that played to conclusion with distinct bot scores on the post-game objectives panel). **What's now confirmed working, for the first time:** a headless `Launch.Map=<uid> Launch.SkirmishBots=<types>` launch reaches a genuine `ServerType.Skirmish` match, with the human client correctly slotted and a real starting base actor placed at a real non-zero `HomeLocation` (confirmed via `SpawnStartingUnitsInfo`), which is strictly further than issues #18/#33 got (both stopped at "no bots, no starting units, `ServerType.Local`"). **What's still open, a third time now:** even with all of the above confirmed correct and the viewport explicitly re-centered on the local player's spawn, the battlefield camera view is still fully black — `World.RenderPlayer` correctly resolves to the local player, but that player's `Shroud` reports nothing explored despite owning a real, correctly-placed actor. Root cause not found; scoped as its own follow-up per `docs/PLAYTESTING.md`'s notes rather than a fourth open-ended debugging pass.

**Scope:** `mods/sungrid/bits/gen_cursor_art.py` (new) + regenerated `mouse.shp`/`nopower.shp`/`attackmove.shp`; `mods/sungrid/bits/gen_intro_music.py` (new) + `mods/sungrid/bits/intro.wav` (new); `mods/sungrid/audio/music.yaml` (one field); `mods/sungrid/chrome/mainmenu.yaml` (new); `mods/sungrid/mod.chrome.yaml` (one line); `mods/sungrid/fluent/chrome.ftl` (one new key); `docs/PLAYTESTING.md`, `docs/LICENSE_NOTES.md` updated to match. No rules/trait/gameplay changes. Terrain/scenery (`docs/ROADMAP.md`'s remaining Phase 6 deliverable) explicitly deferred, not touched.

**Labels:** `phase:6`, `type:art`, `type:engine`, `area:ui`

**Phase:** 6 — World & UI Visual Identity Overhaul.

**Definition of done:** Cursors, main menu chrome, and music no longer derive from or point at stock/upstream OpenRA content; `--check-yaml` clean (one expected/explained warning); all changes verified in a real live client via Xvfb screenshots, not just offline renders. **Met** for cursors/menu/music. The `Launch.SkirmishBots` live-camera-view goal remains open, tracked above and in `docs/PLAYTESTING.md` rather than re-closed prematurely.

### 50. Stray decorative rectangle baked into the sidebar money-bin background, right next to the live cash icon — FIXED

**Player report** (with an in-game screenshot of the build sidebar): a small gold-outlined box rendering immediately left of the "$" cash readout, looking like a rendering glitch.

**Cause:** `gen_chrome.py`'s `gen_sidebar()` (issue #41) drew a purely decorative "recessed credit readout" accent rectangle (`d.rectangle((4, y + 6, 9, y + 21), ...)`) into both money-bin background variants (`background-moneybin` at y=54 Assembly-green / y=85 Consortium-gold in `sidebar.png`). That band of the background is not actually static art — `chrome/ingame-player.yaml`'s `Image@SIDEBAR_MONEYBIN` draws the live `GameTimerLogic` label and, inside `LabelWithTooltip@CASH`, a real `Image@CASH_ICON` (`cash-icons`/`cash-normal`, sourced from stock `glyphs.png`, byte-identical and correctly positioned — not itself at fault) on top of this exact region at runtime. The baked rectangle sat a few pixels to the left of that live icon with nothing connecting them, reading as an orphaned, unexplained shape rather than intentional decoration.

**Fix (`mods/sungrid/uibits/gen_chrome.py` only; regenerated `sidebar.png`; no other atlas or rules/sequence changes):** removed the stray `d.rectangle(...)` accent from the money-bin loop for both faction variants, leaving the recessed panel background (`inset(...)`) and the bottom baseline underline (which sits clear of the icon/timer band) as the only background decoration — the live cash/power icons and timer now render into a clean background with nothing behind them fighting for the same space.

**Labels:** `type:art`, `area:ui`, `phase:6`

**Phase:** 6/7. Verified via before/after crops of both money-bin variants at the exact `background-moneybin` region coordinates; not re-verified in a live client in this pass (the issue and fix are both purely in the static background atlas, unrelated to the still-open `Launch.SkirmishBots` live-viewport blocker in issue #49).

### 51. Both factions' radar-placeholder badge rendered identical gold, despite per-faction `accent` plumbing already existing — FIXED. Sidebar panel-width "mismatch" investigated — NOT a bug, existing RA geometry made more visible by the new bordered art style

**Player report** (same screenshot as issue #50): "should not both factions have their own logo?" — the Consortium and Assembly radar-placeholder badges (`sidebar-allies`/`sidebar-soviet`'s `radar` region) looked pixel-identical.

**Cause:** `gen_chrome.py`'s `emblem(size, accent=SUN_GOLD)` already took an `accent` parameter and `gen_sidebar()` already called it once per faction (`emblem_panel(222, SUN_GOLD)` for Consortium, `emblem_panel(222, GREEN_ACCENT)` for Assembly) — but inside `emblem()`, every draw call for the ring, hexagon outline/filaments/vertex nodes, sun disc, sun highlight, and rays was hardcoded to `SUN_GOLD` directly instead of using the `accent` parameter. The parameter was only ever wired into one nearly-invisible thin baseline stroke beneath the horizon band, so the two factions' badges differed by a single sub-pixel-scale line and read as identical.

**Fix (`gen_chrome.py`'s `emblem()` only; regenerated `sidebar.png`; `dialog.png`/`loadscreen*.png`/icons unaffected since their call sites already pass the default gold accent):** replaced every hardcoded `SUN_GOLD` reference inside `emblem()` with the `accent` parameter (ring, hex outline/filaments/nodes, sun disc + highlight, rays). The horizon band itself stays the fixed living-green two-tone treatment (a shared "grid" element, not a faction marker) per `docs/ART_DIRECTION.md`'s "Consortium gold, Assembly green" faction-accent rule — Assembly's badge is now a genuinely distinct green sun-over-horizon mark, not a gold recolor in name only. Main-menu logo/mod icon (which don't take a faction) are unaffected, since they already called `emblem()`/`emblem_panel()` with the default gold accent.

**Width investigation (no code change; not a bug):** the player also flagged the build-queue icon grid looking narrower than the money-bin/radar panels above it. Measured directly against the screenshot: true, the icon-grid area is narrower than the money-bin bar by a proportionally larger margin than the radar panel is. Traced to `chrome/ingame-player.yaml` (completely unmodified by this project — confirmed identical to stock `ra/chrome/ingame-player.yaml`): `Image@RADAR` is inset `X:8` within its 238px-wide container (a 222px radar on a 238px panel, matching the `radar` region size in `chrome.yaml`), and the build-queue icon area only spans local X:40–230 (`ProductionPalette@PRODUCTION_PALETTE`'s `X:42`/`IconSize:62,46`/`IconMargin:1,1` three-column math), because the category-tab button column (`Container@PRODUCTION_TYPES`, X:7–36) occupies the left ~40px of the same 238px width — both proportions are original, unaltered classic-RA sidebar geometry, not something this mod's YAML introduced. Comparing against stock RA's own `uibits/sidebar.png` confirmed why it wasn't noticeable there: stock draws the radar/icon-row regions as a plain background **texture with no rectangular border**, so the differing widths never read as "boxes." `gen_chrome.py` (issue #41) deliberately gives every region its own visible frame (the documented "grid-glass … living-green structural frames" language), which is what turns this always-present, harmless geometric fact into a visible step between differently-sized bordered boxes. This is a legitimate art-style side effect, not a layout defect — flagged for a possible follow-up (softening/unifying the per-region border treatment) rather than fixed unilaterally here, since it's a style-direction call.

**Labels:** `type:art`, `area:ui`, `phase:6`

**Phase:** 6/7. Logo fix verified via before/after crops of both `radar` regions side by side. Width investigation verified via direct pixel measurement against the player's screenshot and a comparison render against stock RA's own sidebar atlas; no fix applied pending a style-direction decision.

### 52. Faction badges redesigned as two genuinely distinct marks, not a recolor of the shared sun/hex logo — DONE

**Player request:** after issue #51 made the two badges different colors, asked for the badges to actually be *different logos* — and explicitly not to default back to "green" or "sun" imagery just because the mod's overall tone is eco/solarpunk. Asked to ground the redesign in what the docs already say about the two factions rather than invent new lore.

**Research:** `docs/BUILDINGS.md`/`docs/ART_DIRECTION.md` already establish a concrete, doc-backed axis that the previous badge (a recolored copy of the shared sun-over-hex brand mark) didn't reflect at all: Consortium = "capital/technocratic," "hardened, centralized... infrastructure philosophy" (`docs/BUILDINGS.md`'s Hydrogen Plant fantasy line); Assembly = "scarcity-adapted, improvisational," "decentralized, improvisational infrastructure philosophy," "cheap, mass-producible" (Wind Turbine Array's fantasy line), plus `docs/ART_DIRECTION.md`'s explicit "differentiate through material and infrastructure philosophy (e.g. decentralized/drone-based vs. centralized/hardened grid)" guidance for whenever a second faction gets its own art.

**Fix (`gen_chrome.py` only — two new functions, `emblem_panel` gains a `kind` dispatch; regenerated `sidebar.png`; the shared neutral mark used by the main-menu logo, loadscreen badge, and mod icon is untouched, still the original sun-over-horizon emblem, since only the two in-sidebar faction placeholder badges were in scope):**
- **Consortium — "Citadel Seal" (`emblem_consortium`):** a thick fortress-wall hex with a concentric inner wall (vault), a 16-tick metering ring just inside the panel edge (ledger/gauge precision), spokes converging *inward* from every outer vertex to a single core (capital concentrating to one point — the deliberate mirror of the old mark's filaments feeding *outward*), square rivet nodes (precision hardware, not organic dots), and a cut-diamond core standing in for a vault asset instead of a sun disc. No sun, no green.
- **Assembly — "Swarm Rig" (`emblem_assembly`):** three unevenly sized hex nodes in an asymmetric peer mesh (no single hub, unlike the Consortium's hub-and-spokes), hand-kinked strut cabling with welded rivet-dot joints, and a three-blade drone rotor on the largest node standing in for a sun. Genuinely smaller/scrappier footprint than the Consortium's frame-filling seal — a deliberate contrast (monumental capital vs. scrappy distributed scale), not an oversight.
- Still uses the established Consortium-gold/Assembly-green accent colors (issue #43/#51's convention, used throughout the rest of each faction's chrome), since the request was for distinct *iconography*, not a wider faction-color overhaul that would touch every other bordered chrome element.

**Labels:** `type:art`, `area:ui`, `phase:6`

**Phase:** 6/7. Verified via before/after crops of both `radar` regions side by side and a direct bounding-box check that neither mark clips its panel; confirmed via `git status` that only `sidebar.png` changed (loadscreen/icon/main-menu logo, which use the unrelated neutral mark, are untouched).

### 53. Sidebar border treatment softened — the issue #51 style-direction follow-up, now actioned

**Player request:** "soften sidebar" — picking up the follow-up issue #51 flagged but deliberately didn't act on unilaterally (a hard-edged, full-contrast frame drawn around every sidebar region, differently sized, reading as a visible "step" between boxes).

**Fix (`mods/sungrid/uibits/gen_chrome.py` only; regenerated `sidebar.png` + `loadscreen.png`/`-2x`/`-3x`; `dialog.png`/mod icons untouched — neither uses the touched primitives):**
- `inset()` (money-bin strips, icon-slot recesses, support-power slots): switched from a hard-edged `rectangle` outline to a `rounded_rectangle` with the frame color blended 35% toward the fill — same recessed-slot cue, much lower contrast, rounded corners instead of sharp ones.
- `emblem_panel()` (radar placeholders + loadscreen badge): the original 3-ring, full-contrast outline (`BLACKLINE`/`GREEN_MID`/shade) collapsed to a single low-contrast (`GREEN_MID` blended 30% toward `PANEL`) rounded outline — the single biggest "hard box" in the sidebar, now a much lighter frame.
- `background-iconrow` (the production-icon row): dropped the full per-column box outline entirely, keeping only a faint lit top edge per column (also blended down in contrast) — reads as a shelf the icons sit on rather than a fenced grid of cells.
- No `chrome.yaml` rects, canvas sizes, or geometry touched anywhere — purely pixel-content softening within already-addressed regions, per the file's own geometry contract.

**Scope note:** `emblem_panel()` is shared by the sidebar radar placeholders and the loadscreen badge, so the loadscreen badge picked up the same softer single-ring frame as a side effect — a deliberate call for visual consistency across the two surfaces rather than adding a second, sidebar-only frame style. `dialog.png`'s own button-block borders (a different UI element — interactive buttons, not background panel framing) were left alone; the request was about the panel framing the width-mismatch report was actually about.

**Labels:** `type:art`, `area:ui`, `phase:6`

**Phase:** 6/7. Verified via before/after crops of the money-bin strips, radar panels, icon-row, and loadscreen badge (composited over the panel background color to check real rendered contrast, not raw alpha); confirmed via `git status` that only `sidebar.png`/`loadscreen*.png` changed (icons untouched, since `gen_icons()` calls `emblem()` directly, not `emblem_panel()`). Not yet verified in a live client here (no engine access in this environment).

### 54. `DTRK`'s sub-faction renamed: Ukraine → Iran — DONE (display text only, matching the Allies/Soviet rename pattern)

**Request:** "replace Ukraine with Iran" — the Ukraine sub-faction (`DTRK` Demolition Truck, `AFLD.Ukraine`) is real-world-coded, exactly the category `docs/BACKLOG.md` issue #15/`docs/ENERGY_BALANCE.md` flagged as "a separate, larger creative decision... shouldn't be assumed" and left untouched until directly asked. Directly asked this time, for this one sub-faction.

**Scope decision:** followed the exact precedent issue #15 already set for the two umbrella sides (Allies→Consortium, Soviet→Assembly): rename only what's ever shown to a player, leave every internal identifier alone. Confirmed via a full-repo grep for `ukraine`/`Ukraine` that every occurrence outside `fluent/rules.ftl` is a non-displayed internal id or key — `Faction@ukraine`'s `InternalName: ukraine`, `~vehicles.ukraine`/`~structures.ukraine`/`~aircraft.ukraine`/`~infantry.ukraine` prerequisite gates, `ProvidesPrerequisite@ukraine`/`@ukrainianstructure`, `AFLD.Ukraine`'s actor id, `ai.yaml`'s `afld.ukraine` build weights and `UkraineParabombs` order name, `audio/voices.yaml`'s `ukraine:` voice-pack key, `chrome.yaml`'s `ukraine:` palette-remap key, `campaign-palettes.yaml`'s `Ukraine:` key (read by the `code-19` campaign map), and `metrics.yaml`'s `FactionSuffix-ukraine` — none of these render as text a player ever sees. Only two lines in `fluent/rules.ftl` do: `faction-ukraine.name` and the leading line of `.description`.

**Fix (`mods/sungrid/fluent/rules.ftl` only, 2 lines changed; no rules/sequence/AI/palette/id changes anywhere):**
```
faction-ukraine =
    .name = Iran
    .description = Iran: Demolitions
     Special Ability: Parabombs
     Special Unit: Demolition Truck
```
`DTRK` (Demolition Truck) itself is unchanged — same chassis, same `DemoTruck` weapon, same `Parabombs` support power — this is a country-label swap, not a new unit design, matching how issue #27's `V2RL`/`QTNK`/`U2` renames also only touched fluent text where the underlying mechanic already fit. `docs/BUILDINGS.md`'s roster-survey table labels (`Assembly (Ukraine)` → `Assembly (Iran)`, the `AFLD` row's "Ukraine variant" note) and `docs/ENERGY_BALANCE.md`'s deferred-list writeup updated to match; the still-deferred `TTNK`/Russia and `CTNK`/Germany items are untouched and remain their own separate decision.

**Scope:** `mods/sungrid/fluent/rules.ftl` (2 lines), `docs/BUILDINGS.md`, `docs/ENERGY_BALANCE.md`. No `rules/*.yaml`, no `sequences/*.yaml`, no `ai.yaml`, no palette/chrome changes, no new C#, no new art — same "fluent-only" footprint as issue #27's three unit renames.

**Labels:** `type:content`, `area:units`

**Phase:** Not tied to a specific roadmap phase — sub-faction identity correction, direct request.

**Verification:** Grepped the full `mods/sungrid/` tree for `ukraine`/`Ukraine` (case-insensitive) after editing to confirm the only remaining "Ukraine" string is the internal `Faction@ukraine`/`~vehicles.ukraine`-style identifiers (by design, per the Allies/Soviet precedent) and that no other file hardcoded the old display text outside the two fluent lines changed. No engine/`dotnet` available in this sandbox, so `make test`/a real client launch couldn't be run locally; CI's rules/map validator is the primary correctness gate on the pushed branch, though there's little for it to catch here since no actor id/rules file changed.

### 55. Remaining real-world-coded sub-factions (England, France, Germany, Russia) renamed — DONE

**Request:** direct follow-up to issue #54 — "name all remaining sub factions." The four other sub-factions still carried real country names, the same deferred category `docs/ENERGY_BALANCE.md` and `docs/BACKLOG.md` issue #15 had explicitly flagged as "a separate, larger creative decision... shouldn't be assumed."

**Direction taken:** England/France/Germany were given fictional in-universe identities — matching how the two umbrella sides were already handled (Allies→**The Consortium**, Soviet→**The Assembly**), each grounded directly in the sub-faction's own existing special-unit fantasy rather than an arbitrary new name, and following the same "The ___" naming convention the umbrella renames established. Russia was a real-country swap instead, on direct request — same pattern as issue #54's Ukraine→Iran:

| Old | New | Grounded in |
|---|---|---|
| England | **The Ledger** | Counterintelligence (British Spy/Mobile Gap Generator) — an audit-and-surveillance specialist, doubling as a pun on the Consortium's capital-technocratic "bookkeeping" identity. |
| France | **The Mirage** | Deception (fake structures, Phase Transport) — illusion/phase-cloaking tech. |
| Germany | **The Epoch** | Chronoshift Technology (Chrono Tank) — a time-manipulation R&D institute. |
| Russia | **China** | Real-country swap on direct request (initially drafted as a fictional "The Coil," corrected to China before this branch merged — no separate historical record needed for a name that never landed on `main`). |

Iran (issue #54) is untouched — it wasn't part of "remaining," having already been directly named.

**Fix (`mods/sungrid/fluent/rules.ftl` only; no rules/sequence/AI/palette/id changes anywhere, same footprint as issue #54):** `faction-england`/`france`/`germany`/`russia`'s `.name`/`.description` values updated to the table above (`faction-russia`'s internal fluent key is unchanged even though the displayed name is now China, same "internal id stays put" precedent as `faction-ukraine` displaying "Iran"). The one unit-level nationality adjective in the whole tree, `actor-spy-england-disguisetooltip-name = British Spy`, became `= Auditor` to match The Ledger's new identity — confirmed via a full grep of `mods/sungrid/fluent/` that no other unit name contained a nationality adjective (`Tesla Tank`/`Chrono Tank`/`Phase Transport`/`Shock Trooper`/`Mobile Gap Generator` were already generic). Every internal id (`Faction@england`/`france`/`germany`/`russia`'s `InternalName:`, `~vehicles.<x>`/`~structures.<x>` prerequisite gates, `SPY.England`'s actor id, `ai.yaml`'s faction-conditional build lists, `chrome.yaml`/`campaign-palettes.yaml`'s per-country palette-remap keys, `audio/voices.yaml`'s voice-pack keys) is untouched — same precedent issues #15 and #54 already established.

**Scope:** `mods/sungrid/fluent/rules.ftl` (faction blocks + one disguise-tooltip key). `docs/BUILDINGS.md`'s roster-survey table labels (`Consortium (England)` → `Consortium (The Ledger)`, etc.) and `docs/ENERGY_BALANCE.md`'s now-resolved deferred-list writeup updated to match. No `rules/*.yaml`, no actor ids, no AI/palette changes, no new C#, no new art.

**Labels:** `type:content`, `area:units`

**Phase:** Not tied to a specific roadmap phase — sub-faction identity correction, direct follow-up request to issue #54.

**Verification:** Grepped the full `mods/sungrid/` tree for `England`/`France`/`Germany`/`Russia` (case-sensitive) after editing — the only remaining hits are internal identifiers (`SPY.England`'s actor id in `rules/infantry.yaml`, the palette-remap keys in `rules/campaign-palettes.yaml`), confirmed by inspection to be non-displayed. Checked `mods/sungrid/fluent/rules.ftl` for duplicate top-level fluent keys after editing (194 keys, none duplicated) to rule out a syntax regression. No engine/`dotnet` available in this sandbox; CI's rules/map validator is the primary correctness gate on the pushed branch, though there's little for it to catch here since no actor id/rules file changed.

### 56. Faction logos redone and rolled out to the lobby flag slots — the Consortium/Assembly slots no longer show the stock Allied eagle / Soviet hammer-and-sickle

**Request:** "redo the two faction logos according to the ideology written in docs."

**Research:** issue #52 had already designed two ideology-grounded marks (Consortium "Citadel Seal": hardened/centralized/capital-technocratic; Assembly "Swarm Rig": decentralized/improvisational/drone-based, per `docs/BUILDINGS.md`'s infrastructure-philosophy fantasy lines and `docs/ART_DIRECTION.md`'s faction axis) — but only as the two in-sidebar radar placeholder badges. The faction logo a player actually *picks a side by* — the `flags` collection in `chrome.yaml`, rendered in the lobby faction dropdown and the observer UI from `glyphs.png` — still shipped the stock RA sheet: The Consortium's slot carried the stock Allied eagle and The Assembly's the literal Soviet hammer-and-sickle, contradicting both documented identities. Additionally, the issue #52 marks were drawn with thin proportional strokes that turned to mush below ~32px, so they couldn't have been dropped into a 30×15 flag slot as-is.

**Fix (`mods/sungrid/uibits/gen_chrome.py`; regenerated `sidebar.png` + patched `glyphs.png`/`-2x`/`-3x`):**
- `emblem_consortium()`/`emblem_assembly()` redrawn bolder (second pass over issue #52's concepts, same ideology grounding, not new lore): the Citadel Seal's wall is now a solid filled hex band over a translucent keep wash instead of an outline stroke, and the Swarm Rig's nodes/struts got brighter fills and much heavier line weights. Both marks gained a detail tier (`fine = size >= 40`): the metering ticks, inner vault wall, and weld rivet dots only draw at sizes with the pixels to resolve them, so one function now serves both the 222px sidebar badge and the 15px flag.
- New `gen_flags()`: patches the `allies`/`soviet` regions of the three glyph sheets in place with panel-styled plaques carrying the two marks (accent-framed, faction-colored). Unlike the rest of `gen_chrome.py` this deliberately patches rather than regenerates — `glyphs.png` is otherwise still stock content (cash/power icons, checkboxes...) that isn't being replaced; the patch is idempotent for the regions it owns. Verified `glyphs-3x.png` is a genuine 3x layout on an oversized 1024px canvas (checked against stock flag positions) before patching at scale 3.
- `gen_sidebar()`'s radar badges pick the redone marks up automatically (same functions).

**Labels:** `type:art`, `area:ui`, `phase:6`

**Phase:** 6/7. Verified via side-by-side renders of both marks at 222px and 13px, and crops of all three patched glyph scales; sub-faction flag regions confirmed byte-untouched except those changed deliberately by issue #57. Not verified in a live client here (no engine in this sandbox).

### 57. Sub-faction nation/flag corrections: Greece in the Consortium (England's slot), USA (France's slot), and China/Iran flags matching their issue #54/#55 renames

**Request (mid-pass, direct):** "keep all western nation flags, but replace Russia with China and Ukraine with Iran. Also make sure we got Greece as a nation in the consortium (if necessary replace against England)." Followed by: "Replace flag of France with USA please."

**State before:** issues #54/#55 renamed the displayed sub-factions (Russia→China, Ukraine→Iran, England→The Ledger, France→The Mirage) but the `flags` collection still showed the old country art — the "China" faction flew the USSR flag, "Iran" the UkSSR flag. Greece existed only as an unused stock flag slot.

**Fix:**
- **Greece** (replacing England, per the "if necessary replace against England" instruction): `faction-england`'s displayed `.name`/`.description` lead in `fluent/rules.ftl` become "Greece" (The Ledger identity retired; the Auditor special-unit name is kept — it describes the unit, not the country). The stock Greek flag art is copied verbatim from its own unused `greece` slot into the `england` region at all three glyph scales, so the lobby flag matches. Internal ids (`Faction@england`, `SPY.England`, prerequisite gates...) stay untouched, same precedent as issues #15/#54/#55.
- **USA** (replacing France, direct request): `faction-france`'s displayed name becomes "USA" and a programmatic US flag (13 stripes + canton with a legible star-dot grid — 50 stars don't resolve at 15px) is drawn into the `france` slot.
- **China / Iran flags:** programmatic PRC flag (red field, gold five-star canton) into the `russia` slot and Iranian tricolor (green/white/red with a simplified central tulip emblem) into the `ukraine` slot.
- All new flags match the stock sheet's sampled border convention (Consortium-side 1px light-blue `(89,144,255)` frame, Assembly-side red `(191,0,0)`). England's/France's Union Jack/tricolore art is gone from the visible roster but remains recoverable from git history; Germany ("The Epoch") keeps its stock flag and fictional name — the only sub-faction still carrying one, left alone deliberately since it wasn't asked about.

**Scope:** `mods/sungrid/uibits/gen_chrome.py` (`gen_flags()` additions), `glyphs*.png`, `mods/sungrid/fluent/rules.ftl` (2 display names), `docs/BUILDINGS.md`/`docs/ENERGY_BALANCE.md` label updates. No rules/sequence/AI/palette/id changes.

**Labels:** `type:art`, `type:content`, `area:ui`

**Phase:** Not tied to a roadmap phase — sub-faction identity corrections, direct requests.

### 58. In-world sprite quality pass, batch 2: Wind Turbine Array / Grid Defense Turret / Disruptor Trooper — DONE

**Request:** "do three more units including grid turret and disruptor trooper and win[d] energy turbine" — extending issue #48's volumetric technique past its 3-building test batch, per that issue's deferred-scope list.

**Fix (`mods/sungrid/bits/gen_concept_art.py`; regenerated `sgwnd.png`/`sgturturret.png`/`disr.png` only — icons untouched, they're issue #45's photo cameos):**
- **`sgwnd_draw` (Wind Turbine Array):** flat tapered-polygon towers became cylindrical masts (vcyl's horizontal lighting ramp on a tapering silhouette) on `capped_box` concrete footings; the nacelle is a shaded pod with a sphere-read hub; blades are tapered volume polygons on a foreshortened (rx>ry) tip path with full-opacity trailing motion-streak arcs. First attempt used a translucent swept disc for the spinning read — reverted twice: at honest alpha it read as a solid balloon, and the indexed pipeline's 1-bit alpha drops sub-threshold translucency over transparent background entirely, which is why the streaks are opaque dashes instead.
- **`sgtur_turret_draw` (Grid Defense Turret):** constraint documented in-code — all 32 facings come from rotating this one frame, so the housing may only use *radially symmetric* volume cues (a stepped cylinder: skirt → wall → lit top rim → recessed face, radial vent slits, an emitter dome shaded as concentric rings with a dead-center highlight); directional detail lives on the barrel alone (lit spine, induction-coil collars, muzzle collar with lit lip), which genuinely points somewhere.
- **`disr_pose` (Disruptor Trooper):** flat torso rect became a 4-strip cylindrical shading ramp (dark silhouette edges, brightness peaking left of center); the helmet a sphere (dark base, volume, offset upper-left highlight); the backpack discharge cell gained a lit top facet + shaded right edge; limbs a thin lit front line. Pose skeleton, stances, and the 437-frame facing-major layout are untouched.
- Frame sizes/counts byte-compatible throughout (sgwnd 66×54×2, sgturturret 48×44×64, disr 20×26×437), so no sequence YAML changes; team-color verified via the established simulated red/blue palette-remap render (gold band/hub/coils/dome/pips all still land on remap indices 80–95).

**Remaining from issue #48's list:** Datacenter for AI, Drone Bay, Aerial Fabrication Bay, Smart Grid Relay, Resilience Shelter, Sensor Array, Hydrogen Plant, Arc Turret, the three drones, and RCYD's still-stock in-world sprite. *(All since done: Arc Turret in issue #65/#66, Smart Grid Relay and RCYD in issue #71, and the rest — plus both flying drones — in issue #73, which closes this list.)*

**Labels:** `type:art`, `area:mod-content`

**Phase:** 6/7. Verified via before/after frame renders (idle/damaged, multiple facings/stances) from the actual indexed sheets and the team-color simulation; not verified in a live client here (no engine in this sandbox).

### 59. Germany's sub-faction identity reverted from "The Epoch" back to Germany — DONE

**Request:** "change epoch to Germany" — direct reversal of the fictional rename issue #55 gave this sub-faction.

**Fix (`mods/sungrid/fluent/rules.ftl` only, 2 lines; `docs/BUILDINGS.md`/`docs/ENERGY_BALANCE.md` labels updated to match):** `faction-germany`'s `.name`/`.description` lead reverted from "The Epoch" to "Germany". No flag change needed — unlike England/France/Russia/Ukraine, Germany's slot was never touched by issues #56/#57's flag corrections (it always flew the stock German flag regardless of the displayed name), so this is purely a fluent-text change. `CTNK` (Chrono Tank) itself, its Chronoshift Technology fantasy, and every internal id are untouched — same "display text only" footprint as every other sub-faction rename in this project (issues #15/#54/#55).

**Labels:** `type:content`, `area:units`

**Phase:** Not tied to a roadmap phase — sub-faction identity correction, direct request.

### 60. Proposal (not implemented): consolidate the European sub-factions into an EU faction, and Iran/Iraq/etc. into a fictional Federation of the Middle East

**Request:** "write into backlog that we consider putting European nations together into EU. And the fictional Federation of the Middle East (which contains Iran, Iraq and others)."

**Current roster, for reference:** Consortium (Allied side) currently has three selectable sub-factions — Greece (issue #57, was England), USA (issue #57, was France), Germany (issue #59, reverted from The Epoch). Assembly (Soviet side) has two — China (issue #55, was Russia) and Iran (issue #54, was Ukraine).

**The idea:** rather than three separate European nations under the Consortium, consolidate Greece + Germany (and any future European additions) into a single **EU** sub-faction — matching how the Consortium's own fantasy is already "capital-technocratic" and "centralized" (`docs/BUILDINGS.md`), which a supranational bloc arguably expresses more cleanly than three separate flags. Symmetrically, give the Assembly's Iran a similarly-scoped companion: a fictional **Federation of the Middle East** (explicitly named as containing Iran, Iraq, and others) rather than a single-country identity — matching the Assembly's own "decentralized... improvisational" fantasy less as a literal description of the bloc and more as a second regional identity parallel to China's.

**Why this isn't done yet — real design questions, not just an art/label swap like every rename so far:**
- **Mechanically, sub-factions in this ruleset are 1:1 with their unique unit/ability** (`Faction@england` ↔ `SPY.England`/Auditor, `Faction@germany` ↔ `CTNK` Chronoshift, `Faction@russia` ↔ Tesla tech, `Faction@ukraine` ↔ `DTRK` Parabombs). Consolidating Greece+Germany into one "EU" pick means deciding whether EU gets *both* the Auditor and the Chrono Tank (two special units on one sub-faction, breaking the established 1-unit-per-sub-faction pattern), or picking one and retiring the other's mechanic entirely (real content loss). The same fork applies to a Federation of the Middle East absorbing Iran's `DTRK`/Parabombs identity plus whatever an "Iraq" slot would need to bring — there's no Iraq-equivalent unit in the current roster to give it, so "Iraq" would start as flag-only with no mechanical identity, unlike every other sub-faction in this project.
- **`docs/BACKLOG.md`'s own precedent (issues #54/#55/#57/#59) has so far only ever done 1:1 country swaps** (rename the label, and where needed the flag, keep the unit/mechanic/id untouched) — every one of those was a same-scope, low-risk edit. A many-to-one consolidation is a structurally different kind of change: it deletes selectable options from the lobby dropdown (`RandomFactionMembers` lists in `rules/world.yaml` would shrink), which is the first sub-faction change in this project's history to actually remove a player-facing choice rather than relabel one.
- **Scope of "and others"** is open-ended for the Federation of the Middle East (Iraq is named, "others" is not) — worth pinning down which specific countries/units (if any exist to borrow from) before implementation, so the fictional bloc's roster is a deliberate list, not a vague gesture.

**Recommended next step, when this is picked up:** a short design pass to decide (a) whether EU/Federation each keep exactly one existing special unit (recommended — preserves the established 1-sub-faction-1-unit pattern with zero new C#/rules content) or gain a second, and (b) the exact consolidated `RandomFactionMembers` list for `Faction@randomallies`/`Faction@randomsoviet` afterward. Flagged here rather than actioned unilaterally since it changes lobby-visible option counts, unlike every prior rename in this project.

**Labels:** `type:proposal`, `area:units`, `needs-design`

### 61. Build-menu cameo labels still hidden after PR #83's fix — the retuned overflow was smaller, not gone — FIXED

**Player report** (screenshot): Consortium Barracks and War Factory's cameos showed no subtitle at all, and — the detail that actually cracked this — the Recycling Depot cameo was visibly overlapping into the Barracks cell directly above it, with the same pattern repeating elsewhere in the grid. Initial framing guessed a duplicate/extra building throwing off the grid; that wasn't it (`BuildPaletteOrder` audited across the whole `Building` queue, no collisions).

**Root cause:** PR #83 (`a93527f`, merged the day before this report) correctly diagnosed that `ProductionPaletteWidget`'s `IconSize` (62x46, stock/unmodified) is 2px smaller than this mod's cameos (64x48, issue #43) in each dimension, and retuned `IconSpriteOffset` from `-1,-1` to `0,0` to spread that 2px mismatch evenly across all four edges instead of concentrating the full 2px at the top. That reduced the top-edge overflow (roughly 2px down to roughly 1px) but didn't remove it — any amount of *opaque* pixels drawn at a generated cameo's very edge still paints over whatever's adjacent once the widget overflows the slot, and the ported stock cameos (`tenticon.shp`/`weapicon.shp`) bake their label right at their own bottom edge with no margin of their own to absorb it. The player's screenshot was taken with PR #83 already merged, and the residual ~1px overflow was still enough to fully cover those thin stock labels — confirmed independently by the report's description of the Recycling Depot cameo's own picture (not just a stray line) bleeding into the Barracks cell above it, which only makes sense as real opaque content overflowing the row boundary, not a text-clipping issue.

**Fix (`mods/sungrid/bits/gen_concept_art.py` + `gen_photo_cameos.py`; regenerated all 18 `*icon.png` cameos; no rules/sequence/chrome/widget changes):** rather than continuing to chase the exact pixel distribution of a fixed 2px mismatch (offset math that's sensitive to widget internals this repo can't inspect — `engine/` is gitignored), every generated cameo now goes through a new `apply_sidebar_safety_margin()`: the fully-composed 64x48 icon (background, motif, border, baked label) is shrunk onto a 60x44 interior and re-centered on a fresh transparent 64x48 canvas, so there's a genuine 2px *transparent* ring around the real content on every cameo. Whichever edge `ProductionPaletteWidget` ends up overflowing into the neighboring row/column, it's now transparent pixels, not paint — independent of `IconSpriteOffset`'s exact behavior. `IconSpriteOffset` is left at PR #83's `0,0`; this fix doesn't depend on it. Trade-off: cameo content is ~6% smaller within its frame, not visually significant at 64x48 in the sidebar.

**Labels:** `type:bug`, `area:mod-content`

**Phase:** 6/7. Verified offline: checked each regenerated icon's edge-pixel alpha is genuinely 0, and rendered a 4x contact-sheet crop of a few representative cameos (Solar Array, Recycling Depot, Arc Turret) confirming the border/motif/label are all still intact and legible at the new inset scale. Not checked in a live client here (no engine access) — if the live sidebar still shows any clipping after this, the next step is revisiting `IconSize`/`IconMargin` in `chrome/ingame-player.yaml` directly (bigger change: also touches issue #42's hardcoded frame-overlay alignment in `gen_chrome.py`), not another cameo-side margin tweak.

### 62. Build-menu cameos crowd/overlap each other vertically — the real cause was the row *pitch*, not the cameo art — REVERTED, superseded by issue #63

> **Superseded by issue #63.** The pitch-widening diagnosis below was wrong. The next playtest screenshot showed most rows were still not level: the *stock* cameos (Radar Dome, Service Depot, Airfield, Tech Center, Ore Refinery, Kennel, Sub Pen) sat correctly, but four *mod* cameos were shifted up — two badly (Recycling Depot, Adv Solar Array) and two slightly (Solar Array, Wind Turbine) — which a uniform pitch bump can't cause and can't fix. It only made every cameo and its baked label smaller and harder to read ("do not increase inner padding or gaps"). The 47→50 pitch (this issue) and the 2px cameo margin (issue #61) were both reverted; the real per-cameo cause is fixed in issue #63.

**Player report** (screenshot, after issue #61 merged): the whole build-menu grid still read as wrong — "these graphics are moved up and overlapping each other." The player was explicit that this was **not** about the cameo pictures or their subtitles (issue #61's territory) but about the **menu layout**: adjacent cameo rows crowd into each other with no separation.

**Why issue #61 didn't resolve it:** issue #61 gave the *mod-generated* cameos a 2px transparent margin, which helps them, but (a) it can't touch the **stock** `.shp` cameos that fill half this grid (Barracks/Sub Pen/Ore Refinery/Radar Dome/Service Depot/Airfield/Tech Center/Kennel are unmodified ported RA art), and (b) at the current row pitch there's simply no vertical room for a 2px margin to open a visible gap.

**Root cause (confirmed against the engine source, fetched by SHA for the pinned `ENGINE_VERSION`):** `ProductionPaletteWidget.cs` tiles icon cells at a pitch of `IconSize.Y + IconMargin.Y` = `46 + 1` = **47px** (`:513`), and `ClassicProductionLogic.cs` tiles the per-row background/foreground frame templates at `rowHeight = template.Bounds.Height` = **47px** (`:89`/`:108`). But the cameos — stock and mod alike — are **48px tall**. A 48px sprite in a 47px pitch inherently touches/overlaps its neighbor by ~1px, and because these cameos are full-bleed images (no dark card border like stock RA's own cameos rely on), that ~1px of adjacent busy photographic content reads as heavy crowding/overlap. Stock RA ships this exact geometry and "gets away with it" only because its `.shp` cameos carry a baked dark border; this mod's photographic cameos don't. (Verified by faithfully simulating the widget formula with the real committed cameo PNGs: pitch 47 crowds, pitch 50 opens a clean gap.)

**Fix (`mods/sungrid/chrome/ingame-player.yaml` only — three values; no cameo art, no atlas/`sidebar.png` regen, no rules/sequence changes):** widened the row pitch from 47 to **50px** by bumping `ProductionPalette`'s `IconMargin` `1,1` → `1,4` (icon pitch 46+4=50) **and** both `ROW_TEMPLATE` heights (the `PALETTE_BACKGROUND` container and the `PALETTE_FOREGROUND` image) `47` → `50`, so the frame rows tile at the same 50px pitch and stay aligned with the icons. The 47px-tall `background-iconbg`/`background-iconrow` textures still draw at their native height at each row's top (OpenRA `Image` widgets draw at native size; the widget `Height` only drives the tiling pitch via `ClassicProductionLogic`), so the extra 3px per row is a clean gap of the sidebar body showing between the recessed slots — no atlas repack, no `gen_chrome.py` change. Horizontal margin left at 1 (the reported crowding was vertical; columns are width-constrained). `IconSpriteOffset` left at PR #83's `0,0` (the wider pitch dwarfs any 1px offset effect; reverting it would slightly *worsen* the upward poke).

**Labels:** `type:bug`, `area:chrome`, `area:ui`

**Phase:** 6/7. Verified offline via a faithful reconstruction of the widget + `ClassicProductionLogic` geometry (row pitch = template height; icon cell pitch = `IconSize.Y + IconMargin.Y`; sprite centered at `cellTopLeft + 0.5·IconSize + IconSpriteOffset`) rendering the real committed cameos: pitch 47 shows the reported crowding, pitch 50 shows clean per-row gaps for both mod and stock-style cameos. Not checked in a live client here (no engine access).

---

### 63. Build-menu cameos "moved up" — the real per-cameo cause: world-sprite `Offset` leaking into the `icon` sequence, plus reverting the issue #61/#62 hacks — FIXED

**Player report** (screenshot, after issue #62 merged): still wrong. The player pinned it down precisely this time: it is **not** about the cameo pictures or their subtitles, and increasing padding/gaps only makes the tiny images and labels harder to read. Per-cameo:
- **Solar Array** (`SGPWR`) — cameo slightly moved up.
- **Recycling Dpt** (`RCYD`) — moved up *a lot*, still overlapping Barracks above.
- **Adv Solar Arr** (`SGAPWR`) — moved up, overlapping the row above it.
- **Wind Turbine** (`SGWND`) — too much padding.
- Radar Dome, Service Depot, Airfield, Tech Center, Ore Refinery, Kennel, Sub Pen — all look correct.

The tell issues #61/#62 both missed: every "look correct" cameo is a **stock** ported RA cameo, and every wrong one is a **Sungrid-original** cameo. A uniform pitch/margin change (issues #61, #62) can't produce a *per-cameo* vertical offset, so those were the wrong layer.

**Root cause (two independent things, both now fixed):**
1. **`icon` sequences inheriting a world-sprite `Offset`.** `mods/sungrid/sequences/structures.yaml` gives `RCYD` a `Defaults: Offset: 0,-6` and `SGAPWR` a `Defaults: Offset: 0,-10` — correct for their in-world building sprites (RCYD reuses the tall `oilb.shp` derrick; SGAPWR is a tall 90×60 building). But `Offset` in a sequence node's `Defaults` is inherited by **every** sub-sequence including `icon`, so each cameo was drawn shifted up by exactly that amount in the build menu (−6px / −10px — matching "moved up a lot" / "overlapping the row above"). Fixed by adding an explicit `Offset: 0,0` to each affected `icon` sequence (`RCYD`, `SGAPWR`, and the civilian `OILB` for consistency), overriding the inherited world offset. The `bib` sub-sequences already did exactly this, which is what confirmed the mechanism.
2. **The issue #61 2px cameo margin** (`apply_sidebar_safety_margin`, from the wrong "62-vs-64 IconSize overflow" diagnosis) inset every mod cameo's content by 2px, leaving transparent top/bottom strips so the baked label sat 2px higher than a full-bleed stock cameo — the "Solar Array slightly moved up" residue. Reverted: `make_icon` (`gen_concept_art.py`) and `make_photo_icon` (`gen_photo_cameos.py`) now return the full-frame 64×48 cameo, the `apply_sidebar_safety_margin` helper is deleted, and all 18 `*icon.png` were regenerated (content now spans the full `0,0,64,48`, label flush at the bottom edge like stock).
3. **The issue #62 row-pitch bump** (47→50, `IconMargin 1,1`→`1,4`) — reverted to native stock RA geometry (47px, `IconMargin 1,1`) in `ingame-player.yaml`, since it only padded/shrank the menu without addressing the real cause ("do not increase inner padding or gaps").

**Net effect:** every cameo (stock and mod) is now full-bleed 64×48 drawn at `Offset 0,0` at the native 47px pitch — identical treatment across the whole grid, so all rows line up. No rules changes; sequence change is offset-only; chrome change is a revert to stock values; cameo art is a regen (full-frame, no margin).

**Files:** `mods/sungrid/sequences/structures.yaml` (3 `icon` offset overrides), `mods/sungrid/chrome/ingame-player.yaml` (revert pitch to 47/`1,1`), `mods/sungrid/bits/gen_concept_art.py` + `gen_photo_cameos.py` (drop the margin), all 18 `mods/sungrid/bits/*icon.png` (regenerated full-frame).

**Labels:** `type:bug`, `area:chrome`, `area:ui`, `area:art`

**Phase:** 6/7. The offset-leak mechanism is confirmed from the sequence data (the `bib` overrides prove `Defaults: Offset` is inherited by sub-sequences); the full-frame regen is verified by alpha bounds (`0,0,64,48`) and a rendered strip showing labels flush at the bottom edge. Not checked in a live client here (no engine access).

### 64. Disruptor Trooper art rebuilt as real infantry pixel art — the facings were rotated, not drawn — FIXED

**Player report:** "the disruptor trooper does not work out at all! it looks too bad to be taken seriously. any chance you take a look at the gfx of the other units? grasp how they are modeled? copy and enhance that?"

That is the third pass over this sprite (issue #36 gave it dedicated art; issue #58 reshaded it volumetrically), and both earlier passes changed the *shading* while leaving the thing that was actually wrong in place. Decoding the stock art to compare against made it obvious.

**How the stock sheets are actually built** (decoded `mods/sungrid/bits/e6.shp` — engine-independent, the file is in the repo — against `temperat.pal`, plus `heli.shp` to pin the facing convention):
- One stand frame is ~95 pixels: a figure ~6px wide and ~15px tall (helmet 3 rows, torso 7, legs 3, boots 1), using ~10 palette indices, with **no anti-aliasing anywhere**.
- The **feet sit on the frame centre row** — the rest of the canvas is slack (e6: body rows 5–19 of a 39px frame).
- Every frame bakes a **ShadowIndex-4 blob** at the feet, thrown to the lower right (`palettes.yaml` gives the `player` palette `ShadowIndex: 4`).
- The **uniform is on the 80–95 player-remap ramp**, so the mass of the unit carries the owner's colour; small fixed non-remap accents (e6's red toolbox, its yellow hard hat) supply the identity and the local contrast.
- Limbs read because the sleeves are a *different material* (light grey 0x0E) beside the khaki torso, not a neighbouring step of the same ramp.
- Frame 0 faces **north** and frame indices advance **counter-clockwise** (`heli.shp`'s 32 facings: frames 0/8/16/24 point N/W/S/E).

**What was wrong with the shipped `disr.png`** — four structural faults, none of them a shading problem:
1. **Facings were an image-plane rotation of one side-view figure.** Correct for a turret or a top-down drone (which is what the rest of `gen_concept_art.py` does), but for infantry it rendered a man **lying on his side or upside down in seven of the eight directions**. This is the single reason it "looks too bad to be taken seriously".
2. **Wrong scale and wrong position.** ~23px tall against every stock infantryman's ~15, with the feet ~15px *below* the frame centre — so it drew roughly half a cell south of where the actor actually stood, **with the boots clipped off the bottom edge of the frame**.
3. **4× supersample + LANCZOS + a full 1px outline, then 1-bit indexed alpha.** The blur got hard-thresholded on the way to indexed, so edges came out ragged and the interior came out as dither noise — the mush visible in the report.
4. **No shadow at all**, so it floated over the terrain while every other infantryman was anchored.

**Fix (`mods/sungrid/bits/gen_concept_art.py`, regenerated `disr.png` only):**
- New `PC` class: a native-resolution **palette-index canvas** (set/hline/vline/box/blob/ray/stamp/dissolve) plus `sheet_of_indexed`, so infantry are authored one pixel at a time in indices — no scaling, no blending, no outline pass. `save_pngsheet` now passes an already-`P`-mode sheet straight through instead of re-deriving indices from RGB.
- The trooper is rebuilt part by part (`_disr_head`/`_disr_torso`/`_disr_pack`/`_disr_legs`/`_disr_rod`/`_disr_arc`) at stock proportions — 5px wide, 14px tall, boots on the frame centre row — with **all 8 facings drawn as actual viewpoints** (back / three-quarter / profile / front). Torso width, pack coverage, visor placement, stride axis, weapon anchor and draw order (the prod goes *behind* the body on the away-facing frames) all switch per facing.
- Body mass moved onto the **80–95 remap ramp** so ownership reads, reversing issue #43's gold-only remap, which on a 14px figure left almost nothing team-coloured. Identity now rides on fixed accents the remap can't touch: gold visor slit, pulsing charge pip on the discharge cell, a hip cartridge doing the job e6's toolbox does, forked electrode tips, electric-white discharge bolt.
- Grey armoured sleeves beside the remap torso (stock's limb-separation trick), darker legs than torso for a waist, near-black belt, black boots, bright helmet crown with a key-light glint — the local-contrast recipe the stock frames use to stay legible at 14px.
- Baked ShadowIndex-4 blob at the feet on every frame; flattened and widened for prone and for the death collapse.
- Animations rebuilt rather than faked from rotation: a real 6-phase walk cycle (stride along the facing axis, arm swing, 1px body bob), a 16-phase discharge with recoil and a zigzag arc bolt, prone/crawl frames strung along the facing axis with the body foreshortened for the overhead camera, and `die1`–`die5` as an **articulated collapse** (the body chain rotates from upright to flat about the hips while the legs fold), with electrocution flicker on the three zap variants. Fade-out is an ordered **dither dissolve**, because indexed sprites have 1-bit alpha — the first pass's alpha fade was being silently thresholded back to fully opaque or fully absent.
- Frame size (20×26) and the whole 437-frame layout are byte-compatible with the previous sheet, so `mods/sungrid/sequences/infantry.yaml` needs **no edits**; `disricon.png` stays issue #45's photographic cameo (regenerated from `gen_photo_cameos.py` after the sprite regen, so it is unchanged on disk). Re-running the generator leaves every other sprite/cameo in `mods/sungrid/bits` byte-identical, which confirms the `save_pngsheet`/`make_icon` refactor didn't disturb the rest of the roster.

![Disruptor Trooper stand frames, all 8 facings, on the same palette: the shipped rotated sheet (before), the rebuilt per-facing sheet (after), and decoded stock `e6.shp` as the scale/anchor reference.](concept-art/issue64-disr-before-after.png)

**Files:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/disr.png`. Review render: `docs/concept-art/issue64-disr-before-after.png`.

**Labels:** `type:bug`, `type:art`, `area:mod-content`

**Phase:** 6/7. Verified by rendering the regenerated indexed sheet against decoded stock `e6.shp` frames on the *same* palette at 1×/2×/6× (scale, silhouette mass, feet-on-centre, shadow shape all now match), by frame-by-frame renders of every animation group, and by checking the shipped file's metadata/indices (`FrameSize 20,26`, `FrameAmount 437`, 19 distinct indices, index 4 present for the shadow). Not checked in a live client here — the "see a live temperate battlefield" blocker from issue #49 is still open.

**Deferred:** the same "rotate one drawing for every facing" construction is still how `ARCT`'s build-up and the two drones are generated. That is *correct* for the drones and the turret (radially symmetric top-down hardware, noted in-code for `sgtur_turret_draw`), so nothing else in the roster inherits this bug — but if any other humanoid actor gets original art later, it needs `PC`/`disr_upright`'s per-facing approach, not `rotated_frames`.

### 65. Grid Defense Turret and Arc Turret rebuilt as 3D solids — the turret's facings were rotated too — FIXED

**Player request:** "Can you do the same procedure for grid turret and disruptor turret? Taking an example gfx from Legacy game and modify or enhance it. Only if necessary render it in 3d from scratch."

"The same procedure" is issue #64's: decode the stock art in this repo, work out how it is actually built, and rebuild to that recipe rather than reshading what is there. Doing that immediately contradicted #64's own closing note, which excused the turret from the rotated-facings bug on the grounds that it is "radially symmetric top-down hardware". It is not: it is a boxy weapon station seen from an elevated camera, and rotating one drawing of it spins the mount, the shading and the light along with the gun.

**How the stock rotating turret is actually built** (decoded `mods/sungrid/bits/sam2.shp` — engine-independent, the file is in the repo — 48×24, 32 idle facings + 32 damaged):
- **227 pixels are byte-identical across all 32 facings.** The mount is drawn once and never moves; only the superstructure is redrawn.
- Each facing is a genuine **viewpoint of a solid**, with the barrel/rack foreshortening as it swings toward or away from the camera — not the same silhouette at a different angle.
- The **key light stays put in world space**, so the lit faces of the housing do not travel with the gun.
- The whole assembly stays inside ~22×19 px, and one facing uses ~30 palette indices.
- Ground foreshortening is roughly **2:1**: `heli.shp`'s 32-facing sheet gives (22−9)/(37−13) = 0.54 from its north-facing height and west-facing width over a 13px beam.

**What was wrong with the shipped art:**
1. `sgturturret.png` was one drawing spun 32 times (`rotated_frames`), so the drum, its shading and its vents rotated with the barrel. Worse, because the drum was drawn 6px below the frame centre and the frame centre is the pivot, **the mount visibly orbited** as the turret tracked a target.
2. The turret read as a flat keyhole — a top-down ellipse with a striped stick — with no volume at the game's camera angle and no cast shadow, next to ported stock defences that have both.
3. `arct.png` had no volume at all: a flat rounded blob with a 1px mast and a forked electrode, dimmer and smaller than the stock bib drawn underneath it.

**Fix (`mods/sungrid/bits/gen_concept_art.py`; regenerated `sgturturret.png` and `arct.png` only):**
- New **axonometric mesh renderer**: `Mesh` (quads/`box`/`prism`/`strut`), painter-sorted with back-face culling, flat per-face shading from a fixed world-space key light, orthographic projection with the ground plane at the measured 2:1 and height 1:1. `mesh_screen()` projects a model point so screen-space effect overlays can be anchored to geometry instead of hardcoded pixels. Faces carry an explicit draw `order` for detail proud of a parent solid — in this projection higher geometry sorts as nearer, so a band wrapped around a tall hull loses the depth test against that hull's own front face however the key is computed; back-face culling makes ordering it explicitly correct.
- `Mesh.draw_shadow()` flattens each solid onto the ground plane along a shadow slant and fills its 2D hull (per-*face* flattening produced detached slivers). The slant is deliberately not derived from the shading light: stock RA throws building shadows down-right, and matching the ported art matters more here than internal physical consistency — the same split the infantry sheet already makes.
- `indexed_strip()` composes RGBA frames plus native-resolution shadow masks into the indexed sheet. Shadows have to be injected at that point rather than painted into the frame, because `SHADOW_IDX` is excluded from `_index_for`'s nearest-colour search (it is a stencil index, not a colour), so a black blob drawn into the RGBA frame comes back as ordinary near-black paint. This is why the rest of the roster's `contact_shadow()` calls have never produced a visible shadow: they are drawn at alpha 70 and the 1-bit indexed alpha discards them.
- **SGTUR** is now a ring-mounted weapon station: a turntable drawn with ellipses so it is pixel-identical in all 32 facings (sam2's 227-pixel trick), carrying a hull, a recessed cap plate, a cooling/sensor block, a team-coloured conduit band and a barrel mounted *on top of* the hull and offset right of the pivot. Mounting it high keeps the gun visible over the roofline when it points away from the camera; offsetting it means a facing reads from the offset alone, not just the barrel angle. Damaged loses the muzzle collar and ~3px of barrel, so the damage state is in the silhouette, and its blown cap panel sits on the fixed top-left the key light comes from instead of spinning with the gun.
- **ARCT** is a ring-mounted emitter head on a concrete pedestal: hull, brow plate, cooling stack, the same team-coloured capacitor band, a recessed emitter port with green charge pips, and twin discharge rods with team-coloured electrode heads bridged by an arc. The arc is drawn **opaque**, not as a translucent bloom — indexed sprites have 1-bit alpha, so a low-opacity glow is simply thresholded away (issue #64's fade lesson). Damaged snaps the right rod short and kills the arc.
- Face illumination is snapped to `MESH_SHADE_STEPS` levels so a material's faces land on a few flat tones rather than a continuous ramp. This flattens face *interiors* only; the residual index spread (52–70 per facing against stock's 28–35) comes from the 4×→1× downscale blending along face edges and would need native-index authoring, as the infantry sheet uses, to remove entirely.

Frame sizes and counts are unchanged (`sgturturret.png` 48×44 ×64, `arct.png` 40×36 ×2), so `mods/sungrid/sequences/structures.yaml` needs **no edits**, and both cameos stay issue #45's photographic ones (regenerated via `gen_photo_cameos.py` after the sprite regen, unchanged on disk). Re-running the generator leaves every other sprite and cameo in `mods/sungrid/bits` byte-identical.

![Grid Defense Turret across 8 facings — the shipped rotated sheet (before), the rebuilt per-facing sheet (after), and decoded stock `sam2.shp` as the construction reference — plus the Arc Turret's idle and damaged frames before and after.](concept-art/issue65-turrets-before-after.png)

**Files:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/sgturturret.png`, `mods/sungrid/bits/arct.png`. Review render: `docs/concept-art/issue65-turrets-before-after.png`.

**Labels:** `type:bug`, `type:art`, `area:mod-content`

**Phase:** 6/7. Verified by rendering all 32 idle and 32 damaged facings against decoded stock `sam2.shp` facings on the same palette (fixed mount, per-facing foreshortening and stationary key light all now match), and by checking the shipped files' metadata (`FrameSize 48,44` / `FrameAmount 64` and `FrameSize 40,36` / `FrameAmount 2`, index 4 present for the baked shadows, remap indices 80–95 present for the conduit bands). Not checked in a live client here — the "see a live temperate battlefield" blocker from issue #49 is still open.

**Open risk worth a live look:** the old sheet drew its drum 6px below the frame centre; the rebuild centres the assembly on the pivot (biased 3px down) because `WithSpriteTurret` draws the sprite centred on the turret position and `SGTUR`'s `Turreted:` sets no `Offset`. That is geometrically right and it is what stops the mount orbiting, but it does shift where the assembly sits over the stock `gunmake.shp` pad, which cannot be checked without a client.

**Deferred:** the two drones are still generated by `rotated_frames`, which remains correct for them (genuinely top-down, radially symmetric). The rest of the roster still bakes no cast shadow — `Mesh`/`indexed_strip` now make that a small change per building, but it is a separate pass, as is giving the remaining in-world sprites (Datacenter for AI, Drone Bay, Aerial Fabrication Bay, Smart Grid Relay, Resilience Shelter, Sensor Array, Hydrogen Plant, the drones, and Recycling Depot's still-stock sprite) the same volumetric treatment.

### 66. Arc Turret emitter head split into a rotating turret sprite — DONE

**Player request:** "Any chance we add more states of movement like the other one?" — asked after confirming that `ARCT` had only two frames and no turning sprites, while `SGTUR` has 32 facings.

`ARCT` already had a `Turreted:` trait: it turns, and the turn matters mechanically, because `Armament: LocalOffset: 512,0,0` is rotated by the turret's facing, so the discharge spawns from the side facing the target. It simply had no `WithSpriteTurret`, so nothing rotating was ever drawn — the head always pointed the same way no matter what it was shooting. This is the readability gap issue #65 left in place.

**Change** — the same body/turret split `sam:` and `sgtur:` already use:
- `mods/sungrid/bits/arct.png` (unchanged frame geometry, 40×36 ×2) is now the **fixed pedestal alone**: concrete plinth, mount race, anchor bolts and a team-coloured feed lug, drawn with ellipses so it is pixel-identical under every facing of the head — sam2.shp's fixed-mount rule from issue #65.
- New `mods/sungrid/bits/arctturret.png` (40×36 ×64: 32 idle facings + 32 damaged) carries the **emitter head**: hull, brow plate, cooling stack, team-coloured capacitor band, recessed emitter port, and the twin discharge rods with the arc bridging their electrode heads. The arc is re-derived per facing from the projected rod tips (`mesh_screen`), so it tracks the head instead of being pinned to fixed pixels.
- Rods are excluded from the cast shadow (`Mesh.strut(..., shadow=False)`): at this camera a 10px mast throws a shadow longer than the whole footprint, which reads as a smear rather than as contact. Only the head's own mass casts.
- `Turreted: Offset: 0,0,112` draws the turret sprite 112 world units up, which at RA's 24px/1024-unit scale is 2.625px, so the head is authored that much lower inside its own frame (`ARCT_TUR_OY`) for its underside to land back on the pedestal.

**Rules (`mods/sungrid/rules/structures.yaml`)** — `ARCT`'s trait set now mirrors `SAM`/`SGTUR` exactly: added `WithSpriteTurret:` (`RequiresCondition: !build-incomplete`, `Recoils: false`), and swapped the "logical turret, no turret sprite" pattern (`-QuantizeFacingsFromSequence:` + `BodyOrientation: QuantizedFacings: 8`) for the "turret sprite" pattern (`-BodyOrientation:` + `ClassicFacingBodyOrientation:`), which is what `UseClassicFacings: True` sequences require. **Sequences** gained `turret:` / `damaged-turret:` entries pointing at the new sheet.

Deliberately **not** changed: `TurnSpeed: 512`. It is effectively instantaneous — the head snaps to its target's direction rather than sweeping — which was a reasonable value while nothing was drawn. The win here is that a defence now visibly points at what it is engaging; if watching it sweep is wanted, that one value is the knob (`SGTUR`/`SAM` use 120, which is still under a tenth of a second for a full rotation).

![Arc Turret: the static two-frame body it replaced, then the rebuilt idle and damaged sheets composited over the fixed pedestal across 8 of the 32 facings.](concept-art/issue66-arct-turret.png)

**Files:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/arct.png`, `mods/sungrid/bits/arctturret.png` (new), `mods/sungrid/rules/structures.yaml`, `mods/sungrid/sequences/structures.yaml`. Review render: `docs/concept-art/issue66-arct-turret.png`.

**Labels:** `type:art`, `type:enhancement`, `area:mod-content`

**Phase:** 6/7. Verified by compositing the body and turret sheets at the engine's own 2.625px turret lift across all facings and both damage states, and by checking the new sheet's metadata (`FrameSize 40,36`, `FrameAmount 64`, index 4 present for the shadows, remap indices 80–95 present for the band and electrode heads). The rules/sequence change follows `SAM`'s and `SGTUR`'s working pattern trait for trait, and CI's rules and sequence validation covers it, but as with issue #65 this is not checked in a live client — the issue #49 blocker is still open.

---

### 67. AI opponents couldn't play Grid Reserve at all — new `GridReserveBotModule` and a Grid Broker personality

**Player request:** "Any chance we give the AI opponent a skillset or mode for gridmode?"

**Problem:** Grid Reserve has been on by default since issue #39, but nothing in the bot stack knew the mode existed. The only path by which a bot ever built a Vault was `BaseBuilderQueueManager`'s stock silo behaviour, which fires on `playerResources.Resources > 0.8 * ResourceCapacity` — i.e. "my *ore storage* is nearly full," a trigger with no relationship whatsoever to the Reserve target. With a 2-player target of ~30000 and `GridReserveVaultInfo.Capacity = 8000`, reaching Lockdown needs four-plus Vaults; a bot on the overflow path builds one, occasionally two, and only when its ore backs up. So the economic victory was in practice human-only, and every skirmish against bots quietly collapsed back to destruction victory — the mode differentiating this project's economy was decorative in the most common way to actually play the game. Three smaller consequences of the same gap: `SiloTypes` had no `BuildingLimits` entry on any personality (the overflow path was unbounded), bots had no reaction to an opponent visibly banking or holding Lockdown, and there was no lobby-selectable opponent for a player who wanted the economic race to be the match.

**Change:**
- New `GridReserveBotModule` (`OpenRA.Mods.Sungrid/GridReserve/GridReserveBotModule.cs`), a per-`Player` `ConditionalTrait<…>, IBotTick`:
  - Sizes its Vault count off the *Reserve target*: `ceil(Target * CoveragePercent / 100 / Capacity)` clamped to `MaximumVaults`, reading `GridReserveManager.Target` and `GridReserveVaultInfo.Capacity` from rules rather than hardcoding either.
  - Queues one Vault at a time through the Vault's own declared production queue, and only into a queue that is *idle* — `BaseBuilderQueueManager` places whatever finishes at the front of a queue, so slotting one in behind the base builder's own pick would strand the placement. Placement, base radius, power and prerequisite checks are therefore all the stock ones; there is no bespoke placement code here.
  - Reads every enemy's `GridReserveManager` for `BeaconActive`/`LockdownEligible`: an opponent past the 50% reveal threshold switches the bot to `ContestedCoveragePercent` (bank harder), and an opponent holding Lockdown stops Vault spending entirely under `AbandonBankingOnEnemyLockdown` — at that point the race is lost on the clock and the income is worth more as the army that can still break the Lockdown by killing their Vaults.
  - Grants two optional conditions (`EnemyBankingCondition`, `EnemyLockdownCondition`, both unset by default, so `CheckConditions` sees nothing granted-and-unconsumed) exposing that race state to `RequiresCondition` on any other bot module — the hook a future aggression swap would use, with no further C# needed.
  - Short-circuits on `GridReserveManager.Enabled` before touching production, the same lobby-toggle gate issue #37 added to `GridReserveVault`. With the checkbox off the module is inert and bots behave exactly as they did before this change.
- `mods/sungrid/rules/ai.yaml`: one `GridReserveBotModule` instance shared by Rush/Normal/Turtle/Naval at defaults, plus `BuildingLimits: silo: 8` added to all four `BaseBuilderBotModule`s (previously unlimited, so the overflow path could compete with the module for build slots).
- New **Grid Broker AI** personality (`ModularBot@GridBrokerAI`, `Type: gridbroker`, `bot-grid-broker-ai.name` in `mods/sungrid/fluent/rules.ftl`). It reuses every Normal AI module verbatim — its condition is appended to their existing `RequiresCondition` lists rather than duplicating ~70 lines of tuning — and differs only in its own `GridReserveBotModule@gridbroker` instance: `CoveragePercent: 150`, `ContestedCoveragePercent: 175`, `MinimumCash: 800`, `BuildIntervalTicks: 150`, and `AbandonBankingOnEnemyLockdown: false` (it races an opponent's Lockdown rather than conceding it).

**Deliberately not done:** bots still pick attack targets with the engine's stock squad logic, so they do not preferentially raid enemy Vaults, and the Turtle AI does not abandon turtling when an opponent is about to win economically. Both live inside `SquadManagerBotModule`/`Squads/*` target selection, which has no per-actor-type priority configuration — they'd need an engine-level change (an `engine-patch/*` pin) or a full replacement squad module, neither of which is proportionate to a first pass. The two granted conditions above exist so the second one can be tried mod-side first: gating a more aggressive `SquadManagerBotModule` variant on `EnemyLockdownCondition`. That was left out here because swapping squad managers mid-match orphans the disabled instance's squads, which is not something worth shipping without a live playtest behind it.

**Scope:** new file `OpenRA.Mods.Sungrid/GridReserve/GridReserveBotModule.cs`; `mods/sungrid/rules/ai.yaml`; `mods/sungrid/fluent/rules.ftl`; `docs/GAME_MODES.md` (new "AI opponents" section plus a technical-design paragraph, per the RFC workflow in `docs/CONTRIBUTING.md` — this adds documented mode behaviour); `CLAUDE.md`. No changes to any existing Grid Reserve trait, to the Vault actor, or to rules outside `ai.yaml`.

**Labels:** `type:engine`, `type:content`, `area:grid-reserve`, `needs:playtest`

**Phase:** 3 follow-up.

**Definition of done:** With Grid Reserve on, a skirmish bot visibly accumulates Reserve toward the target and can trigger Grid Lockdown; with it off, bot Vault behaviour is unchanged from before. Not verified against a live client in this environment — no `dotnet` SDK is installed here, so the module was written against the fetched `ENGINE_VERSION` sources (`BaseBuilderQueueManager`, `UnitBuilderBotModule`, `ConditionalTrait`, `ModularBot`'s `IsTraitEnabled` tick filter) rather than compiled, and CI is the first real check. The numbers (`CoveragePercent`, `MinimumCash`, the Grid Broker's tuning) are first-pass guesses and are coupled to issue #38's open `DepositRate` question: if a Vault really does absorb ~all income at 750 Credits/sec, a banking bot will starve its own army, and both sets of constants should be retuned together off one playtest rather than separately.

---

### 68. Grid Reserve bots banked themselves into paralysis — the AI built nothing but Vaults, no defenses and no army — FIXED

**Player report,** after playtesting issue #67's new AI: "way too easy — ai only started building silos / missed out on defenses / did not really build any offense / i was already very close to getting to the 30k after realizing there are no attacks towards my base and the base of the enemy is almost defenseless." Screenshot shows the human at 24,000/30,000 Reserve with $6,564 spare, walking four tanks into an essentially undefended enemy base.

**Root cause — this is issue #38, now confirmed with real match data rather than estimated.** `GridReserveVault.Tick` deposited `min(DepositRate, room, GetCashAndResources())` with **no floor whatsoever**, at `DepositRate = 30`/tick ≈ 750 Credits/second *per Vault*. Every bot production path in the engine is gated on spendable cash at exactly the same threshold:

- `BaseBuilderQueueManager.TickQueue`: `if (playerResources.GetCashAndResources() < Info.ProductionMinCashRequirement /* 500 */) return false;` — a broke bot queues nothing in *any* building or defense category.
- `UnitBuilderBotModule.BotTick`: the same 500-Credit gate — no units.
- `BaseBuilderBotModule.NewProductionCashThreshold` (7000–8000): never reached — no additional production buildings.

So issue #67's module, which correctly sized Vault count to the Reserve target (5–6 Vaults, plus up to 8 from the stock overflow path), had every one of those Vaults draining in parallel from a single treasury the moment they finished. The bot's cash sat at zero permanently and it could not build a pillbox, a tank, or a second war factory for the rest of the match. Two aggravating factors on top of the same cause: the Vault (`SILO`) is buildable from the **Defense** queue, the same queue as `pbox`/`gun`/`tsla`/`sam`/`arct`, so a 150-Credit Vault trickling in at near-zero cash blocked every defense behind it for minutes at a time; and the module queued Vaults as fast as the queue went idle, with no pacing against how full the existing ones were.

This was never bot-specific — a human with Vaults filling was equally locked out of spending, which is what issue #38 predicted. It only became *visible* through the AI because a human can look at the sidebar and stop building Vaults, and because issue #39 made the mode on by default.

**Fix, in three parts:**

1. **`GridReserveVaultInfo.MinimumOperatingBalance` (new, default 3000).** Vaults now bank only the surplus *above* a spendable floor: `available = GetCashAndResources() - MinimumOperatingBalance`. Vaults tick in sequence and each re-reads the current balance, so the floor holds across all of a player's Vaults rather than per-Vault. This is issue #38's second suggested remedy ("gating deposits to only pull Credits above a configurable minimum operating balance, so a Vault draws down *surplus* rather than *all* income"), chosen over simply lowering the rate because no rate below a player's income restores the ability to *spend* — only a floor does.
2. **`DepositRate` 30 → 10** (750 → 250 Credits/second per Vault). Still far above what a panic-dump needs to feel like a commitment (a full 8000-capacity Vault takes ~32s from a large treasury), without being an instantaneous sink.
3. **`GridReserveBotModule` pacing.** New `StartDelayTicks` (default 7500 ≈ 5 minutes) so a bot establishes a base and an army before converting income into Reserve at all, and new `ExpandAtFillPercent` (default 80) so it adds the next Vault only once the ones already standing are ~80% full — keeping roughly one Vault filling at a time instead of five. `MinimumCash` dropped 1500 → 2000 as a plain "am I broke" guard, since it is no longer doing the pacing work.

**Also:** the Grid Broker AI now has its own `SquadManagerBotModule@gridbroker` (`SquadSize: 18` vs. the Normal AI's 40) instead of reusing the Normal AI's squad module. Banking is income that could have been army, so a Grid Broker that never pressures its opponent just loses the bank race to an opponent playing normally; the raid is what buys its own Reserve the time it needs. Its `GridReserveBotModule` instance also gained `StartDelayTicks: 5000` and `ExpandAtFillPercent: 65`, i.e. it commits to the economy earlier and wider than the stock personalities, which is its whole identity.

**Scope:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveVault.cs`, `OpenRA.Mods.Sungrid/GridReserve/GridReserveBotModule.cs`, `mods/sungrid/rules/ai.yaml`, `docs/GAME_MODES.md` (Core Rules rule 1, the `GridReserveVault` technical paragraph, the constants table, and the AI opponents section — this changes a documented rule, per the RFC workflow in `docs/CONTRIBUTING.md`), `CLAUDE.md`. Closes issue #38.

**Labels:** `type:bug`, `type:balance`, `area:grid-reserve`, `area:economy`, `needs:playtest`

**Phase:** 3 follow-up.

**Definition of done:** With Grid Reserve on, both a human and a bot retain a spendable balance at all times while Vaults fill, and a bot opponent builds defenses and attacks on a normal schedule instead of standing still. Needs the same kind of real skirmish that found this — the numbers (floor 3000, rate 10, 80% fill gate, 5-minute delay) are reasoned from the engine's own cash gates rather than measured against observed income, so a second playtest should confirm the bot actually reaches Lockdown rather than merely no longer being paralysed.

---

### 69. Grid Reserve bots banked *past* the target, buying an unbreakable Lockdown — plus a new Easy Grid Broker AI — FIXED

**Reported from a playtest screenshot:** the HUD showed `Grid Broker AI 38,413 / 30,000` against `Commander 0 / 30,000`, with the player's summary being "ai opponent crushes me in gridmode" and, on follow-up, "the ai was too hard for me tbh — I just don't understand how AI was able to build that many units AND bank so much funds at the same time."

Two separate problems, one of them a real bug.

**Bug: nothing stopped a Vault banking past the Reserve target.** `GridReserveVault.Tick` filled to `Capacity` with no reference to `GridReserveManager.Target`. Issue #67's `CoveragePercent` (150 for the Grid Broker) sizes Vault *capacity* above the target on purpose, documented as "so that losing a Vault to a raid doesn't immediately put the target out of reach" — but because Vaults filled to capacity regardless, that capacity buffer became a **banked** buffer. The Grid Broker built `ceil(30000 × 1.5 / 8000) = 6` Vaults (48,000 capacity) and banked toward all of it.

This silently deleted the mode's core counterplay. Core Rule 4 in `docs/GAME_MODES.md` says a Lockdown "cancels if Reserve drops below target at any point during the countdown (typically because a Vault was destroyed)" — which only holds while the total sits *at* the target. At 38,413 with ~6,400 per Vault, a kill drains `50% × 6,400 ≈ 3,200`, so breaking the Lockdown needed **three Vault kills inside the 90-second window**, deep in the bot's base. In the reported match the player had no way to contest the win at all.

**Fix:** new `GridReserveVaultInfo.MaximumTargetPercent` (default 100). Deposits are additionally capped so the owner's *total* Reserve — read off the manager, not the Vault — never exceeds that percentage of `Target`. It is re-read every tick rather than latched, so a raid that drops the total below target re-opens banking and the owner has to earn the Lockdown back, which is the loop the docs already describe. Set to 0 to restore fill-to-capacity. With the ceiling in, killing *any single* Vault during a Lockdown drops the total below target and cancels the countdown, as documented. `CoveragePercent` keeps its intended meaning as pure raid redundancy: somewhere to re-bank after losing one.

**Not a bug: how it afforded an army and the banking at the same time.** Verified against `mods/sungrid/rules/ai.yaml` and `mods/sungrid/rules/player.yaml` — bots use the same `PlayerResources` as the human, with no cash bonus, multiplier or handicap anywhere. The real answer is that issue #68's `MinimumOperatingBalance` floor made the bot's economy *more* efficient than a human's, not less:

- The floor pins the bot's spendable balance near 3000 — comfortably above every production gate (`ProductionMinCashRequirement` 500) — and converts everything above it to Reserve. A human typically floats 5–20k unspent between decisions; the bot floats ~3k and banks the rest.
- Its build rate is limited by *queue throughput*, not cash: with `barr: 7`, `tent: 7`, `weap: 4` it produces from many queues in parallel, and once those are saturated the surplus has nowhere else to go. For a Vault-owning bot that otherwise-idle surplus becomes Reserve at nearly zero opportunity cost.
- `InitialHarvesters: 4` plus `AdditionalMinimumRefineryCount: 2` and expansion give it a larger harvester fleet than most players bother to build.

So the banking was largely free money, and the army was simply the Normal AI's army. Worth recording as an interaction rather than a defect — but it does mean the `MaximumTargetPercent` ceiling has a side effect: once at target the bot stops banking, its cash climbs past `NewProductionCashThreshold` (8000), and it starts building *additional* production. The Grid Broker's clock is therefore slowed to compensate (below), and the difficulty complaint is answered with a separate personality rather than by tuning the same one in two directions at once.

**Grid Broker clock slowed:** `CoveragePercent` 150 → 125, `ContestedCoveragePercent` 175 → 150 (both now capacity-only, per the ceiling above), and `StartDelayTicks` 5000 → 9000. The Grid Broker starting to bank *earlier* than every other personality (5000 against the stock 7500) meant its economic clock ran before an opponent had an army to contest it with. It keeps `AbandonBankingOnEnemyLockdown: false` and `ExpandAtFillPercent: 65` — racing rather than conceding is its identity.

**New: Easy Grid Broker AI (sixth lobby personality).** The player asked for both the clock change and an easy variant. The point it makes is that a bot which plays the *economy* well is still a full-strength Normal AI in the *ground war*, and it is the ground war that beats a new player — so unlike the Grid Broker it deliberately does **not** reuse the Normal AI's base modules:

- Own `BaseBuilderBotModule@easygridbroker`: 1 barracks / 1 tent / 1 war factory (against 7/7/4), no `atek`/`stek`/`mslo`/naval/air tech, thinner defenses and longer `BuildingDelays`. Army is throughput-limited rather than cash-limited.
- Own `UnitBuilderBotModule@easygridbroker`: hard `UnitLimits` on *every* line (the Normal AI caps only 4 types, so its army grows until its economy stops it — which for a banking bot is never), capping the total force around 39 units, with no air, naval or heavy tech.
- Own `SquadManagerBotModule@easygridbroker`: `SquadSize: 25` with `SquadSizeRandomBonus: 0`, so the attack force is flat and predictable rather than the Grid Broker's 18–48, plus `MinimumAttackForceDelay: 1500` for a guaranteed rebuilding gap between pushes.
- Own `HarvesterBotModule@easygridbroker` with `InitialHarvesters: 2` (half the Normal AI's). Income is the root lever — it caps banking speed *and* army size without either needing a direct nerf.
- Own `McvExpansionManagerBotModule@easygridbroker` with `MinimumConstructionYardCount: 1`: one base, no expansion. This module is **required, not optional** — it is what deploys the starting MCV, so a personality with no instance of it never builds anything at all.
- Opted out of `SupportPowerBotModule` entirely: no nukes, paratroopers or spy planes.
- Own `GridReserveBotModule@easygridbroker`: `StartDelayTicks: 15000`, `ExpandAtFillPercent: 95`, `BuildIntervalTicks: 400`, `CoveragePercent: 110`, and `AbandonBankingOnEnemyLockdown: true` — banks late, one Vault at a time, and concedes an opponent's Lockdown instead of racing it.

**Scope:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveVault.cs`, `mods/sungrid/rules/ai.yaml`, `mods/sungrid/fluent/rules.ftl`, `docs/GAME_MODES.md` (the `GridReserveVault` technical paragraph, the constants table, and the AI opponents section), `CLAUDE.md`.

**Labels:** `type:bug`, `type:balance`, `area:grid-reserve`, `area:ai`, `needs:playtest`

**Phase:** 3 follow-up.

**Definition of done:** With Grid Reserve on, no player's banked Reserve exceeds the map target, and killing a single Vault during an opponent's Lockdown cancels the countdown. The Easy Grid Broker reaches Lockdown eventually but loses to a player who pressures its base. Both need a real skirmish to confirm — the Easy Grid Broker's numbers in particular are reasoned from the Normal AI's config rather than measured, and the risk to watch is over-nerfing: a bot that never threatens the Reserve target at all is not a teaching opponent either.

---

### 70. The Grid Reserve Vault still looked like an ore silo — dedicated Battery Bank art — DONE

**Player report:** "this is still looking like a silo" — asked for a rendered build-menu cameo cut from the concept renders, and an in-world sprite set taking the design into electric battery storage.

**The gap.** The Vault is the `SILO` actor (`docs/GAME_MODES.md` — deliberately not a new actor id), and every prior art pass left its sprite alone: it still rendered stock RA's `silo2.shp`, a rusty open-topped bin filling with **ore**, plus the stock `siloicon.shp` cameo. This is a different failure from every silhouette bug in issues #34/#36/#58/#64/#65, which were all "two actors look alike." This sprite was perfectly legible and told the player the wrong thing — the building banks Credits as grid capacity, and it is the building the mode's entire win condition runs through. It was also the last Sungrid-original-role building still on borrowed art after issue #34's sweep, which missed it precisely because it *is* a stock actor.

**Reference decoded first, as issues #64/#65 established.** `silo2.shp` decodes to 24×24, 18 frames (9 fill stages then 9 damaged stages), a baked `ShadowIndex`-4 blob, and a fill drawn in indices 83–91 — inside the 80–95 remap ramp, so stock's fill level is *already* team-coloured. That pinned the frame layout the replacement has to hit and confirmed team-colouring the charge is the stock-consistent choice, not an invention.

**In-world sprite (`mods/sungrid/bits/sgvlt.png`, 40×36 × 18, indexed).** A containerised battery energy storage system, taken from the same hardware in `docs/concept-art/cameo-sources/desert_base2.png`: an olive switchgear cabinet with roof louvres behind a front rank of three silver cell canisters. Drawn on the issue #40 building recipe (4× supersample, one top-left key light, `capped_box`/`vcyl`), so it sits with the rest of the roster. Three things are specific to it:

- **Charge is double-coded across all 18 frames.** A discrete 8-segment gauge on the cabinet (one segment per stage, so the exact stage is countable) plus a continuous bottom-up fill in each canister's sight window (what actually reads at RTS zoom). The **damaged** nine keep the readout, dimmed rather than dark — issue #40's bug was 9 identical damaged frames, and here it is also a play issue: Core Rule 4 cancels a Lockdown when Reserve drops below target, so the level has to stay visible while the Vault is being shot at, which is exactly when it matters.
- **Accents are re-stamped at native resolution** (`_vlt_accents`/`sgvlt_frame`). `SUN_GOLD` is what `_index_for` routes onto the remap ramp, but the 4× LANCZOS downscale reaches past a pixel's own block, so even pixel-aligned gold segments picked up enough of the dark bezel beside them to land back on *fixed* palette entries — the first pass produced a gauge whose segments alternated team-coloured and off-palette gold along its length.
- **Mass drawn to the 24px tile, not the 40px frame.** The AI builds Vaults in rows of 4–6 (issue #67), so an over-wide mass would collide; at tile width a row tiles into one continuous battery farm with each unit's charge still individually readable. The shared 36px ground pad is kept, matching the other 1×1 buildings.

No `SHADOW_IDX` shadow: the pad every building here stands on is opaque, so a real cast shadow would only show through the gaps *between* the canisters, which reads as holes in the sprite. A painted contact shadow on the pad grounds it instead.

**Cameo (`sgvlticon.png`).** An 18th photographic cameo on issue #45's recipe — the battery bank cropped from `desert_base2.png` (92, 308, 244, 422), cover-fitted, with issue #46's single-line white baked label ("BATTERY BANK"). Chosen over the other candidate crops because its green-cabinet-behind-silver-cells composition is the same one the in-world sprite draws, so cameo and building read as the same object.

**Wiring.** `SILO` gains `RenderSprites: Image: sgvlt`; a new `sgvlt:` sequence node mirrors the stock `silo:` frame layout (`stages` 0–8, `damaged-stages` 9–17, `make` frame 0, the stock `mbSILO` bib). The stock `silo:` node is left intact rather than repointed, the same split issue #47 used for `rcyd` vs. the shared civilian `oilb` derrick.

**Verified:** engine + mod build clean; `./utility.sh --check-yaml` exits 0 across all maps; `--check-missing-sprites` reports no missing mod-owned sprite (the one `siloicon.shp` miss is the untouched stock node, missing only because RA content isn't installed in this environment); `--png-sheet-export` confirms the engine's own PNG reader parses `FrameSize: 40,36` / `FrameAmount: 18`, which the sequence ranges are consistent with. Re-running both generators leaves every other sprite and cameo in `mods/sungrid/bits` byte-identical.

**Not verified:** no live client render. Frame-count/layout bugs of the issue #35 kind are ruled out by the metadata check above, but this environment has no RA content installed, so the sprite has not been seen in an actual match.

**Scope:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/gen_photo_cameos.py`, `mods/sungrid/bits/sgvlt.png` (new), `mods/sungrid/bits/sgvlticon.png` (new), `mods/sungrid/rules/structures.yaml`, `mods/sungrid/sequences/structures.yaml`, `docs/ART_DIRECTION.md`, `docs/GAME_MODES.md`, `docs/BUILDINGS.md`, `docs/concept-art/issue70-battery-bank.png` (new), `CLAUDE.md`.

**Labels:** `type:art`, `area:grid-reserve`, `phase:6`

**Phase:** 6 — visual identity.

**Definition of done:** The Grid Reserve Vault reads as a battery storage system rather than an ore silo, at every charge stage and in the build menu, and a row of them reads as one installation. Frame sizes/counts match the stock layout so no other rules changed.

---

### 71. Two more sprites that described the wrong mechanic — Recycling Depot and Smart Grid Relay — DONE

**Request:** after issue #70, "any other units or buildings we might need to redesign based on original splashes with different statuses?" — i.e. run issue #70's check across the rest of the roster and fix what it finds.

**The check.** `docs/ART_DIRECTION.md` states the rule issue #70 established: *"Treat 'does this sprite describe what the building actually does?' as a distinct check from 'is this sprite distinguishable from its neighbours?'"* Running it over the roster turned up two failures, both of the #70 kind — perfectly legible sprites telling the player the wrong thing — rather than the silhouette collisions of #34/#36/#58/#64/#65.

**RCYD (Recycling Depot).** Still rendered stock RA's **`oilb.shp` oil derrick**. A pumpjack says "extracts crude oil"; the rules make this a **Scrap refinery** — `Refinery` + `DockHost: Unload` + `StoresPlayerResources: 1000` + `FreeActor: SGHAU` + a baseline `CashTrickler`. Issue #47 gave it a dedicated photographic cameo but explicitly repointed only the icon, leaving the world sprite on the derrick, so after #70 landed it was the last Sungrid-original-role building on borrowed art. Two aggravating details: it is a **1×1** building wearing art drawn for the 2×2 civilian `OILB`, and its stored level was visible only through the selection-only 5-pip decoration.

New `mods/sungrid/bits/rcyd.png` (40×36 × 18, indexed) on the issue #40 building recipe and the #70 stage layout: a sorting hall under a wide-mouthed **shredder hopper**, with an open tipping bay across the front. Fill is double-coded exactly as the Vault's charge is — a discrete 8-segment gauge on the hall face (countable, one segment per stage) plus a continuous **scrap heap** in the bay whose centre-peaked profile grows with the level (what actually reads at RTS zoom). The damaged nine keep the readout dimmed rather than dark, avoiding issue #40's identical-damaged-frames trap. Accents are re-stamped at native resolution (`_rcyd_accents`/`rcyd_frame`) for the reason `_vlt_accents` documents. The hopper's near lip shears away when damaged, so the state reads from the outline alone (issue #65).

**SGREL (Smart Grid Relay).** Its sprite was a relay pylon with radiating distribution lines — it depicted the cluster-pooling fantasy `docs/BUILDINGS.md` records as **explicitly descoped**, while the trait set is a flat **+60 `Power`** source and nothing else. Redrawn as a **pad-mounted transformer** (radiator fin bank, tank, three bushings with energized terminals on a gold conduit band), which is what a small local supply looks like and is the object the concept renders put on this footprint.

That redraw exposed a second, quieter bug on the same actor: **its gold conduit band was not team-coloured at all.** `draw_gold_band` works untouched on the 2×3 buildings because their band is 8px tall, so interior rows survive the 4× LANCZOS downscale as pure `SUN_GOLD` and land on the 80–95 remap ramp. On this 1×1 plinth the band is 3px tall, every row is an edge row, and the whole band came back on *fixed* palette entries (indices 209/213). Fixed with the same native re-stamp (`_sgrel_accents`/`sgrel_frame`, wired through a new `ACCENT_FRAMES` hook in `main()`); remapped pixels went 57 → 181, verified by simulating `PlayerColorPalette` over both sprites.

**Wiring.** The `rcyd:` sequence node moves off `oilb.shp` onto `rcyd.png` with `stages` 0–8 / `damaged-stages` 9–17 / `make` frame 0, mirroring `sgvlt:`; the stock `oilb:` node is left intact so the shared civilian derrick is unaffected (the split #70 used for `sgvlt` vs. `silo`). `RCYD` swaps `WithSpriteBody` for `WithResourceLevelSpriteBody: Sequence: stages`, matching `SILO`. Its bib becomes the `mbSILO` minibib every other 1×1 building in this mod uses (`sgvlt`, `sgsns`) — it had been drawing the 3-cell-wide `bib3` decal under a single cell. `sgrel:` needed no change (frame geometry unchanged).

**Verified in this environment** (engine fetched, `.NET` SDK installed, engine + mod built clean): `./utility.sh --check-yaml` exits 0 across all maps; `--resolved-rules RCYD` confirms `WithSpriteBody` gone and `WithResourceLevelSpriteBody` present on `RenderSprites: Image: rcyd`; `--resolved-sequences rcyd` resolves all six nodes; `--png-sheet-export` confirms the engine's own PNG reader parses `FrameSize: 40,36` / `FrameAmount: 18` (rcyd) and `× 2` (sgrel), which the sequence ranges are consistent with; `--check-missing-sprites` reports **no** missing mod-owned sprite and the total missing count *drops* 3161 → 3157, since the depot no longer references stock `oilb.shp`. Re-running both generators leaves every other sprite and cameo in `mods/sungrid/bits` byte-identical.

**Not verified:** no live client render — this environment has no RA game content installed, so neither sprite has been seen in an actual match. Frame-count/layout bugs of the issue #35 kind are ruled out by the metadata check above.

**Deliberately out of scope** (raised and deferred with the requester): the invisible `grid-normal`/`grid-strained` power-tier states on `SGCRY`/`SGDAI`/`SGTUR` (output and `DetectCloaked` change with no visual cue — `WithIdleOverlay` + `RequiresCondition` is already used on `PROC`, so this is data-driven); `SGHAU`'s three fullness sheets still using the abstract hex sled rather than the splash's flatbed-with-scrap-load; the single-frame `make` build-up on all 13 Sungrid buildings; and issue #48's batch-3 volumetric list (`SGDAI`, `SGDRN`, `SGDRA`, `SGSHL`, `SGSNS`, `SGHYD`, both drones).

**Scope:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/rcyd.png` (new), `mods/sungrid/bits/sgrel.png`, `mods/sungrid/rules/structures.yaml`, `mods/sungrid/sequences/structures.yaml`, `docs/ART_DIRECTION.md`, `docs/BUILDINGS.md`, `docs/concept-art/issue71-rcyd-sgrel.png` (new), `CLAUDE.md`.

**Labels:** `type:art`, `phase:6`

**Phase:** 6 — visual identity.

**Definition of done:** The Recycling Depot reads as a scrap reclamation plant rather than an oil derrick, at every fill stage and in the build menu; the Smart Grid Relay reads as a local power source rather than a distribution network it does not have; both team-colour correctly.

---

### 72. `contact_shadow()` punches a transparent hole through the sprite it is drawn on — DONE (fixed in issue #73)

**Found while implementing issue #71**, verified against unmodified art on `main`.

Issue #65 diagnosed half of this: *"the rest of the roster's `contact_shadow()` calls (alpha 70, under the 1-bit indexed alpha threshold) have never produced a visible shadow."* The other half is worse — it does not merely fail to draw. `to_indexed()` maps any pixel with `a < 128` to `TRANSPARENT_IDX`, and PIL's RGBA draw path leaves the alpha-70 ellipse's own alpha on the result, so wherever `contact_shadow()` overlaps the building's own ground pad it **erases** it, leaving a lens-shaped hole through which terrain shows.

Reproduced on committed art (`sgsns.png`, untouched by #71) — rows 28–30 of the ground pad are transparent in exactly the ellipse's bounding box:

```
28 ..#########..................#########..
29 ..#########..................#########..
30 ..###########..............###########..
31 ..####################################..
```

The same is visible in the "before" column of `docs/concept-art/issue71-rcyd-sgrel.png`: the old relay pylon's pad is missing its middle.

**Affected:** every draw function still calling `contact_shadow()` over its ground strip. Not `sgvlt`/`rcyd`/`sgrel`, which paint an opaque contact shadow instead, nor `sgtur`/`arct`, which bake a real `SHADOW_IDX` shadow via `indexed_strip` (issue #65).

**Fix** is one line in the helper — draw the ellipse opaque (`dim(CONCRETE, …)`, as `sgvlt_draw` does) rather than at alpha 70, or route it through `render_shadow_mask`/`indexed_strip` for a real `SHADOW_IDX` shadow. Deliberately **not** done in #71: it changes every affected sprite, which would have broken that pass's "every other sprite byte-identical" regression check. It belongs with issue #48's batch-3 volumetric pass, which is already going to redraw these buildings and which #65 already scoped the roster-wide shadow work into.

**Labels:** `type:art`, `type:bug`, `phase:6`

**Phase:** 6 — visual identity.

**Definition of done:** No Sungrid-original sprite has transparent pixels inside its own ground pad, and the buildings that should cast a shadow bake a real `SHADOW_IDX` one.

**Resolution (issue #73).** The helper now paints opaque — `dim(base, f)` of whatever it lands on, with `base=SUN_GOLD` for pools that land on the conduit band so the shadow stays on the remap ramp instead of putting a grey bar across a team-coloured strip. Measured over the affected sheets: transparent pixels inside the conduit band went 161/158/152/110/84/80/46/28 → **0** on all eight buildings that have one, and inside the concrete pad 132 (`sgshl`) and 100 (`sgsns`) → **0** on the two that do not.

The second clause of the definition-of-done was answered rather than implemented, and the answer is that a `SHADOW_IDX` cast shadow is the wrong tool for *these* buildings. `indexed_strip` only writes the stencil where the body frame is transparent, so a shadow projected onto the building's own pad is discarded outright — and the pad is most of the frame. Decoding stock `fact.shp` against `temperat.pal` confirms the convention independently: an RA building bakes no long cast shadow, only a 1–3px `ShadowIndex` rim along the lower edge of a silhouette that already fills its frame. The turrets keep their `SHADOW_IDX` shadows (issue #65) because a pedestal genuinely leaves terrain visible around it; a building whose art *is* its footprint gets a painted pool.

---

### 73. In-world sprite quality pass, batch 3: the rest of the roster — DONE

**Request:** "do the next batch on our list" — closing out issue #48's deferred volumetric list (`SGDAI`, `SGDRN`, `SGDRA`, `SGSHL`, `SGSNS`, `SGHYD`, both drones), which issue #71 also nominated as the right place to fix issue #72 since it was going to redraw these sprites anyway.

**Fix (`mods/sungrid/bits/gen_concept_art.py` only; regenerated 8 target sheets + 4 collateral).** Two new shapes join the `capped_box`/`tilted_collector`/`Mesh` vocabulary:

- **`Roof`** — a receding top plane with an `at(u, v)` mapping (u across the eaves, v from eaves to ridge), so rooftop plant can be drawn as a `capped_box` *on* the roof in the right perspective rather than floating over the eaves.
- **`sphere()`** — nested ellipses converging on a small highlight up-and-left of centre, replacing `dome3d`'s three hand-placed blobs. The lit half of the ramp is gamma-curved deliberately: linear puts a pale wash over most of the dome and reads as gloss, not curvature.

Per actor:

- **`SGDAI` (Datacenter for AI):** the flat 4×3 grid of front-elevation tiles became one enclosed hall with a real roof carrying a regular chiller bank, and the server identity moved onto two rows of lit window apertures. It reads as a building instead of a tiled wall.
- **`SGDRN` (Drone Bay):** the 1px A-frame line trusses — effectively invisible on terrain — became box-section masts and a beam with real thickness, and the landing apron became a raised slab whose *top* plane is what the parked drone stands on. Its rotors are drawn **stopped**: a parked airframe on a service pad isn't spinning, and at 16px two clean blades read where a swept ring turns to noise. Damage shears the beam.
- **`SGDRA` (Aerial Fabrication Bay):** flat box with a rounded strip on top → a genuine barrel vault, the front arch swept back and shaded per segment off the same key light, with an arched door big enough to fly through. Choosing a vault is also what keeps it apart from `SGDAI`, the other enclosed hall on the same footprint.
- **`SGSHL` (Resilience Shelter):** real sphere ramp plus projected meridian ribs (a sphere's meridians project to ellipses sharing its vertical extent, so each is a narrower top-half arc), banked into an earth berm with a stepped entry throat, so it meets the ground instead of sitting on the pad like a dropped bead.
- **`SGSNS` (Sensor Array):** three 1px tripod lines → a tapering cylindrical mast on a plinth, with a yoke and an equipment cabinet; the dish is now a genuine concave bowl, lit on its **lower-right** inner face, which is what a dish tilted up-and-left does under this key light and the cue that tells a bowl from a disc at 20px. Gained a gold conduit collar so the team-colour count didn't fall (27 → 8 → 26 remap pixels).
- **`SGHYD` (Hydrogen Plant):** concrete skirts, domed caps built from `sphere()` rather than one flat ellipse with a bright patch on it, a caged access ladder for scale, and a compressor skid with the transfer pipe arching over it. Damage crumples a tank crown and breaks a hoop, so the state reads from the outline.
- **`SGDRO`/`SGDRS` (Recon/Strike Drone):** the four translucent rotor discs were deleted outright by the 1-bit alpha, leaving each drone as a body ringed by four empty circles. They are now opaque blades with one trailing tip streak (`rotor_blur`), and the flat diamond bodies became faceted airframes — Recon slim with a gimbal camera ball, Strike heavier with a raised sensor turret and rail-mounted munitions.

**Issue #72 fixed in the same pass** (see its entry above for the measurements and for why the buildings get a painted pool rather than a `SHADOW_IDX` cast shadow). This is what regenerates the four collateral sheets: `sgpwr`, `sgapwr`, `sgcry` and `sgwnd` are otherwise untouched by this batch, but they all called `contact_shadow()`.

**Verified in this environment** (engine already fetched and built): `./utility.sh --check-yaml` exits 0 across all maps; `--png-sheet-export` confirms the engine's own PNG reader parses every sheet at its **unchanged** `FrameSize`/`FrameAmount` (66,54 ×2; 72,50 ×2; 40,36 ×2; 90,60 ×2; 32,30 ×32; 36,32 ×32), so no sequence YAML was touched; `--check-missing-sprites` reports no missing mod-owned sprite. A `git status` after re-running **both** generators shows exactly the 12 sheets above plus the script — every other sprite and every cameo in `mods/sungrid/bits` is byte-identical, and the cameos in particular are unchanged because `gen_photo_cameos.py` still overwrites the programmatic ones (issues #45/#47). Team colour re-checked by counting remap-ramp (80–95) pixels per sheet; all eight targets carry more than before except `SGSNS`, addressed above.

**Not verified:** no live client render — this environment has no RA game content installed, so none of these has been seen in an actual match.

**Remaining from issue #48's list:** none. The programmatic in-world roster has now had the volumetric pass end to end. Still open and deliberately untouched here: the invisible `grid-normal`/`grid-strained` power-tier states on `SGCRY`/`SGDAI`/`SGTUR`; `SGHAU`'s three fullness sheets still using the abstract hex sled rather than the splash's flatbed-with-scrap-load; and the single-frame `make` build-up on all 13 Sungrid buildings. All three are behaviour/animation gaps rather than "this drawing is flat", which is why they were never part of this list.

**Scope:** `mods/sungrid/bits/gen_concept_art.py`, `sgdai.png`, `sgdrn.png`, `sgdra.png`, `sgshl.png`, `sgsns.png`, `sghyd.png`, `sgdro.png`, `sgdrs.png`, `sgpwr.png`, `sgapwr.png`, `sgcry.png`, `sgwnd.png`, `docs/ART_DIRECTION.md`, `docs/concept-art/issue73-batch3-volumetric.png` (new), `CLAUDE.md`. No rules, sequence, cameo or palette changes.

**Labels:** `type:art`, `type:bug`, `area:mod-content`, `phase:6`

**Phase:** 6/7 — first-pass programmatic art, quality iteration.

**Definition of done:** Every Sungrid-original in-world sprite reads as a solid at the game's overhead camera angle, and no sprite has transparent pixels punched through its own ground pad or conduit band.

---

### 74. Sprite *states*: every Sungrid-original actor was still borrowing another actor's build-up, rubble and husk — DONE (batch 4 of the state work)

**Request:** "search for the next batch of buildings/units that need to be redone: with better sprites and especially all sprite-states (movement/status/destr.)".

**The audit.** Issues #34 → #73 took the roster from "borrows another actor's sprite" to "has its own volumetric sprite", one batch at a time. That work is finished: every Sungrid-original actor has a dedicated in-world *picture*. What none of those passes touched is the set of *states* the engine already asks each actor for, which were still being answered with stock art or with nothing:

| state | what shipped |
|---|---|
| `make:` build-up | 11 of 13 buildings held `Start: 0, Length: 1` — one frame — so they popped in fully formed. `SGTUR` and `SGDRA` borrowed stock `gunmake.shp`, i.e. a *different building's* build-up. Every ported stock building beside them rises over 9–13 frames (`fcommake.shp` is 9, `gapmake.shp` 13). |
| `dead:` rubble | The three buildings that have one (`POWR`/`APWR`/`SGHYD`, on `sgpwr`/`sgapwr`/`sghyd` art) pointed at stock `powrdead.shp` / `apwrdead.shp` — RA power-plant debris under a solar array, and the *advanced* power plant's debris under a hydrogen plant. |
| vehicle/aircraft husks | `SGHAU` → `HARV.EmptyHusk`/`HARV.FullHusk`, i.e. straight back into `hhusk.shp`/`hhusk2.shp`, **the Ore Truck wreck** — putting back the exact sprite collision issue #34's SGHAU follow-up gave the Hauler Drone its own art to end. `SGDRO` → `TRAN.Husk` (a Chinook: a 32×30 quadcopter left a twin-rotor transport spiralling down), `SGDRS` → `MH60.Husk` (Black Hawk). |
| animated idle / status | **Not in this batch.** Zero `WithIdleOverlay` anywhere on a Sungrid actor against 27 animated `idle:`/`active:` nodes among the ported stock buildings. See "Deferred" below. |

**Fix.** All generated by `mods/sungrid/bits/gen_concept_art.py`; the conventions were pinned by decoding the stock art in-repo first (`fcommake.shp`, `gapmake.shp`, `powrdead.shp`, `apwrdead.shp`, `hhusk.shp`, `hhusk2.shp` against `temperat.pal`), the same way issues #64/#65/#70 established theirs.

- **Build-up — 15 new sheets** (`*make.png`, 9 frames each, frame size unchanged from the actor's own). `make_frames()` is a bottom-anchored vertical scale of the finished sprite, monochrome (`construction_tint`) until the final frame. That is deliberately not a hand-drawn scaffold sequence: decoding `fcommake.shp` shows RA's own build-up *is* a squat version of the whole building, base included, growing to full height at constant footprint width, and deriving it keeps 15 build-ups in step with their draw functions instead of needing 15 more of them. The last frame is passed in explicitly (`final=`) rather than re-rendered, so actors whose shipped idle frame is not a plain `render()` — `sgrel` re-stamps accents at native resolution, `arct` carries a baked shadow — hand off to `idle:` without a one-frame pop. Greys sit far from the gold reference ramp, so `_index_for` lands them on fixed palette entries: nothing in a half-built structure is team-coloured, and the owner's colour arrives with the finished frame.
- **Rubble — 3 new sheets** (`sgpwrdead.png`, `sgapwrdead.png`, `sghyddead.png`; 1 frame each, matching stock rubble's own layout). No concrete pad, because `WithBuildingBib` keeps drawing the bib underneath — that is why stock rubble has none either. Each keeps two or three recognisable pieces of the building in the pile (collapsed collector slabs on bent struts; toppled cylinders with sprung hoops) so you can tell what you killed, plus a severed length of gold conduit: stock rubble carries remap-ramp pixels too (`powrdead.shp` is 789 opaque pixels, 32 of them on the ramp), so a wreck still reads as having been someone's.
- **Husks — 2 new sheets** (`sghauhusk.png` / `sghauhuskfull.png`, 32 facings each at the sled's own 34×28, laden and empty like `hhusk`/`hhusk2`) plus four new husk actors. The Hauler wreck is the burnt hex chassis canted over, scoop torn off at the mounts, canister split — dark breach when empty, spilled Scrap when laden. The two drones get husk actors of their own that render **their own sprite**: that is the stock helicopter-husk convention (`TRAN.Husk`/`MH60.Husk` render the intact image too — the wreck is the spin-down and the ground explosion, not a separate burnt sheet), which is also why their fluent names are "Recon Drone"/"Strike Drone" and not "Husk (…)", matching "Chinook"/"Black Hawk" above them.
- **`SGTUR`'s body** stopped being stock art in the process. Its `idle:` was `gunmake.shp` as a placeholder for the shared pad and its `make:` was the same file, so giving it a build-up meant giving it a pad: `sgturpad.png` is an octagonal hardstand drawn to the station's own contact point (`SGTUR_PIVOT_DY`), with a cable trench on the remap ramp. `WithSpriteTurret` is already gated on `!build-incomplete`, so the build-up shows the pad alone and the station pops in on completion — exactly how `SAM`/`GUN`/`AGUN` behave.

**Shadows.** New in this pass, `silhouette_shadow()` derives the `SHADOW_IDX` stencil from a frame's own silhouette offset down-right, rather than from a separate shadow draw pass. Issue #73 established that a *standing* building gets a painted pool and not a cast shadow, because `indexed_strip` only writes the stencil where the body frame is transparent and a building's art fills its own frame. A wreck and a husk are the opposite case — they genuinely leave terrain visible around themselves — and the stock art agrees: `powrdead.shp` bakes 77 `ShadowIndex` pixels, `hhusk2.shp` bakes one per facing.

**Verified with a real engine + mod build in this environment.** `./utility.sh --check-yaml` exits 0 across all maps; `--png-sheet-export` confirms the engine's own PNG reader parses all 21 new sheets at the intended `FrameSize`/`FrameAmount`; `--resolved-rules` confirms the four new husk actors resolve with the right `RenderSprites`/`Tooltip` and that `SGHAU`/`SGDRO`/`SGDRS` now point at them; `--resolved-sequences` confirms every rewired `make:`/`dead:`/`idle:` node; `--check-missing-sprites` reports no missing mod-owned sprite and the total *drops* 3157 → 3149 as three stock rubble/build-up references leave the mod. Re-running **both** generators leaves every other sprite and every cameo in `mods/sungrid/bits` byte-identical.

**Not verified in a live client** — this environment has no RA game content installed, so none of these states has been seen in an actual match.

**Deferred, deliberately** — the animated-state half of the audit, which is a different kind of work (new overlay sequences and rules, not new frames of an existing one) and is proposed as batch 5:

- No `WithIdleOverlay` on any Sungrid actor. `SGWND`'s blades don't turn (issue #58 baked motion streaks instead), `SGSNS`'s dish doesn't sweep, `SGDRN`/`SGDRA` have no production animation the way `afld`/`hpad`/`fix` do.
- `grid-normal` / `grid-strained` on `SGCRY`/`SGDAI`/`SGTUR` still change output and `DetectCloaked` with no visual cue (carried over from issue #73's list), and `drone-uplink` / `drone-uplink-degraded` gate both drones' armament with nothing to show it.
- `ARCT` has no `WithMuzzleOverlay` at all — the Arc Turret fires with no flash; `SGTUR`'s is stock `samfire.shp`.
- Both drone bodies bake four rotors *and* mount stock RA rotor overlays (`lrotor`/`rrotor`/`yrotorlg`) on top, so a drone in flight is wearing two sets of blades.
- `SGHAU`'s three fullness sheets still use the abstract hex sled rather than the splash's flatbed-with-scrap-load.

**Scope:** `mods/sungrid/bits/gen_concept_art.py`, 21 new PNG sheets in `mods/sungrid/bits/`, `mods/sungrid/rules/husks.yaml`, `rules/vehicles.yaml`, `rules/aircraft.yaml`, `sequences/structures.yaml`, `sequences/vehicles.yaml`, `fluent/rules.ftl`, `docs/ART_DIRECTION.md`, `docs/concept-art/issue74-sprite-states.png` (new), `CLAUDE.md`. No palette, cameo, or balance changes.

**Labels:** `type:art`, `type:bug`, `area:mod-content`, `phase:6`

**Phase:** 6/7 — first-pass programmatic art, quality iteration.

**Definition of done:** No Sungrid-original actor answers a build-up, death or husk state with another actor's art, and none of them answers one with a single held frame.

---

### 75. Easy Grid Broker AI won via Grid Reserve in ~15 minutes with zero attacks — `DepositRate` made banking too fast to be worth raiding — FIXED

**Reported from a playtest screenshot:** post-game objectives panel showing `Easy Grid Broker AI (Won)` at a Grid Reserve victory against `Commander (Lost)`, on a 2-player map, with the player's summary: "easy grid ai beats me without any attack after 15 minutes and three grid batteries."

**Not a bug — the deposit-rate arithmetic working exactly as coded, and it isn't AI-specific.** Traced directly through `GridReserveVault.Tick` and `GridReserveBotModule.BotTick`:

- A single Vault fills from 0 to its 8000 `Capacity` in `8000 / DepositRate(10) = 800 ticks ≈ 32 real-time seconds`, and every standing Vault deposits *in parallel* — each ticks independently, gated only by the shared `MinimumOperatingBalance` floor and the `MaximumTargetPercent` ceiling on the owner's total (see issue #69). Neither gate limits how fast the fill happens, only how much total gets banked and how much spendable cash survives it.
- A 2-player map's Target (`BaseTargetPerPlayer(15000) × 2` = 30,000) needs ~4 Vaults to reach under the `MaximumTargetPercent: 100` ceiling. Building and filling those sequentially — respecting `ExpandAtFillPercent` so roughly one Vault fills at a time — is only ~3–4 real-time minutes once banking starts, plus the 90-second Lockdown hold.
- The Easy Grid Broker's own `StartDelayTicks: 15000` (~10 minutes) blocks banking until minute 10; add the ~3–4 minute fill and the 90-second Lockdown and the total lands almost exactly on the reported ~15 minutes. The same fill-time math applies to a human player banking the same way — the Easy AI's zero-attack, capped-army design (issue #69) just means nothing distracts from noticing it, and its capped spending (few buildings/units to sink Credits into) hands it a cash surplus that lets it hit the deposit cap the instant `StartDelayTicks` lifts instead of ramping up gradually.

**Design discussion.** `docs/VISION.md` and `docs/GAME_MODES.md` both intend that Grid Reserve *can* be won without firing a shot — that is the mode's whole point, not a bug to close off. What was missing is the payoff for the opponent: committing to an economic win is supposed to carry a real vulnerability window (the minimap beacon reveal at 50% of Target, then time to redirect an army and kill a Vault before Lockdown resolves, per Core Rule 4) — and at the old rate that window was under a minute in practice, too short to be a usable counterplay for anyone, human or bot.

Two fixes were discussed: decoupling Vault *count* (capacity/raid-redundancy) from banking *speed* with a new per-player aggregate deposit-rate cap on `GridReserveManager`, versus a simpler direct retune of the existing per-Vault `DepositRate`. The aggregate-cap approach is more durable against the same class of issue recurring a fourth time (issues #67 → #68 → #69 were each a different numeric miss on this same trait family), but the plain constant tune was chosen to keep this fix scoped and reversible.

**Fix:** `GridReserveVaultInfo.DepositRate` 10 → 3 Credits/tick (250 → 75 Credits/second per Vault). A single Vault's fill-to-cap time goes from ~32 seconds to ~107 seconds (~1.8 minutes); with several Vaults depositing in parallel near the end of a bank run, the real-time window between the beacon reveal and Lockdown completion stretches from roughly a minute to several minutes. No YAML override existed for this field (`mods/sungrid/rules/structures.yaml` attaches `GridReserveVault:` to `SILO` with no field overrides), so the C# default change alone is sufficient.

**Scope:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveVault.cs`, `docs/GAME_MODES.md` (constants table and the "current shipped defaults" note), `CLAUDE.md`. No rules, sequence, AI (`ai.yaml`), or art changes — this pass was deliberately scoped to the deposit-rate number only, not the Easy Grid Broker's own tuning.

**Labels:** `type:bug`, `type:balance`, `area:grid-reserve`, `needs:playtest`

**Phase:** 3 follow-up.

**Definition of done:** The fill-time arithmetic above is correct for the new constant (checked by hand, not by a build — see caveat below). Not verified in a live client or a real skirmish: this environment has no OpenRA engine fetched (`engine/` is gitignored, not present here) and no RA content installed, so `3` is a reasoned-not-measured first-pass estimate, same as every prior retune of this trait family. A follow-up playtest should confirm the new window is long enough to be a usable raid opportunity without swinging the other way into feeling unresponsive or reopening issue #68's paralysis risk (it shouldn't — `MinimumOperatingBalance` is untouched — but that's exactly the kind of interaction this trait family has produced before).

---

### 76. Grid Lockdown countdown has no visible timer — the player can't tell how long they need to defend it — FIXED

**Reported from a live alpha25 match, two screenshots:** the first showed a large, healthy Sungrid Protocol economy (multiple Ore Refineries, `+$250` delivery pop-ups, a full production roster) with the player confused about why their own Reserve wasn't climbing faster than the AI's despite having "10 ore trucks." The second showed the Reserve HUD bar at `30.000 / 30.000` — target reached — with the follow-up: "when i hit the 30k a timer is being started in alpha25 but i cannot see it."

**Two separate questions, only one of them a gap worth fixing.**

**Not a bug: income size doesn't speed up banking, and that's intentional.** Walked through `GridReserveVault.Tick` with the player: `DepositRate` (3 Credits/tick per Vault as of issue #75) is a flat per-Vault cap, completely decoupled from how much Credits income a player generates — `docs/GAME_MODES.md`'s own framing is "hoarding has to be a sustained commitment, not a last-second reflex." A wallet pinned at `MinimumOperatingBalance` (3000) while Reserve climbs is the Vault working correctly, not stalling. The only two levers that move Reserve total are Vault count (deposits run in parallel, one `DepositRate` share each) and elapsed time. The player confirmed they had 4 Battery Banks built — the correct number for a 30,000 2-player target under the `MaximumTargetPercent: 100` ceiling — and the second screenshot shows they did reach target normally. No code change here; this was a design walkthrough, not a fix.

**Bug: the Lockdown countdown itself was invisible.** `GridReserveController` tracks `lockdownRemaining` per player internally (a private `Dictionary<Player, int>`) and only ever surfaces it as a one-time system-text-line + `Speech` broadcast at the moment Lockdown starts (and again if it cancels) — nothing on-screen updates for the 90 seconds in between. `GridReserveHudLogic`'s Reserve bar just turns its `current / target` label green (`LockdownEligible`) and otherwise keeps showing the same static numbers for the whole hold, since Reserve doesn't move once it's sitting at target. A player who missed or didn't parse the one-line broadcast — easy to do mid-match — had no way to check how much longer they needed to defend the Vaults, undercutting the exact "there's a real window to notice and react" property issue #75 was about restoring.

**Fix:** `GridReserveController` gains a public `LockdownTicksRemaining(Player player)` accessor (mirrors the existing `Enabled` property's role of exposing internal state to HUD widgets read-only). `GridReserveHudLogic` uses it to swap the bar's label to a live `GRID LOCKDOWN — Ns` countdown for the duration of the hold, reverting to the normal `current / target` display the instant the countdown ends (win) or cancels (a Vault raid dropped Reserve below target). New fluent strings (`label-grid-reserve-hud-lockdown`, text + tooltip) follow the existing `label-grid-reserve-hud` pattern; seconds are derived from `world.Timestep` rather than a hardcoded ticks-per-second constant, so the countdown reads correctly at any game speed.

**Scope:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveController.cs`, `OpenRA.Mods.Sungrid/GridReserve/GridReserveHudLogic.cs`, `mods/sungrid/fluent/chrome.ftl`, `docs/GAME_MODES.md`, `CLAUDE.md`. No rules, sequence, AI, or balance-constant changes.

**Labels:** `type:bug`, `area:grid-reserve`, `area:ui`

**Phase:** 3 follow-up.

**Definition of done:** During an active Lockdown, the Reserve HUD label shows a counting-down number of seconds instead of a static current/target readout, and reverts correctly on both win and cancel. Not verified in a live client or a real build — this environment has no OpenRA engine fetched and no dotnet SDK installed, so `World.Timestep` (used to convert ticks to seconds) is used on the strength of it being a long-standing, stable engine API rather than a compiled check; CI and a follow-up playtest should confirm both the build and that the countdown is legible in the 260×32 HUD container without overflowing.

---

### 77. Building-system tech-tree audit: the Drone Bay unlocks a tier before its drones, isn't required to build them, and no bot builds any Sungrid structure — SURVEY (fixes shipped in issue #78)

**Reported by the project owner:** "why would I build a Drone Bay if I can only build drones after building the AI Data Center?" — plus a request to check for issues of the same class across the building system.

**The question is correct, and the answer is that you wouldn't.** `SGDRN`/`SGDRA` are `~techlevel.medium` (prereqs `proc, rcyd`); `SGDRO`/`SGDRS` are `~techlevel.high` *and* additionally gated on `sgdai`, itself `~techlevel.high`. The only correct order is `dome` → `sgdai` (1600) → bay (900) → drone, so the bay's advertised tier never describes when you'd actually build one. In a **Medium**-tech lobby it is strictly dead content — 900 Credits and −20 power for a building whose entire production list is hidden by a tech gate it can't reach — and because its `Produces: Aircraft, Helicopter` enables the shared Aircraft queue, a Medium-tech player with a bay and no Helipad/Airfield gets an Aircraft tab containing zero icons.

**Full survey written up as "Tech-tree & prerequisite logic audit (August 2026)" in `docs/BUILDINGS.md`**, findings T1–T12, alongside July's stat survey (G1–G10). That survey compared cost/HP/power/weapons and caught the dominated buildings; it never looked at what unlocks what, at which tier, or at the two consumers of the roster — `ai.yaml` and the build-palette ordering. This pass does.

Prerequisite and production semantics were verified against the pinned `ENGINE_VERSION` commit (`461c7c73`), not assumed — `TechTree.cs`, `ClassicProductionQueue.cs`, `Traits/Buildings/Refinery.cs`, `ProductionTooltipLogic.cs`. Two engine facts most of the findings rest on: `~` on a prerequisite hides the build icon but is fully enforced for availability (`Watcher.IsHidden` vs `HasPrerequisites`), and `BuildAtProductionType` dispatches to **any** owned producer whose `Produces` list contains the type (`ClassicProductionQueue.BuildUnit`), never to a specific building.

**The three findings worth pulling out of the doc:**

- **T2 — the Drone Bay isn't actually required to build drones, and `docs/ENERGY_BALANCE.md` says otherwise.** Its "Drone Bay parity" section states `SGDRS` "no longer builds from `HPAD`" now that `SGDRA` exists. That change moved the prerequisite (`~hpad, sgdai` → `sgdra, sgdai`) but not the production site: `SGDRS` is still `BuildAtProductionType: Helicopter` and `HPAD` still declares `Produces: Aircraft, Helicopter`, so Strike Drones still roll out of the Helipad. Same on the Assembly side via `AFLD`, which gained `Helicopter` in gap G6's fix. Both bays are prerequisite tokens with a rally point — destroying one doesn't stop the drones, which inverts the raid-pressure property the mod is built on (`docs/VISION.md` #4).

- **T3 — no bot builds, defends, or attacks a single Sungrid-original building.** `ai.yaml` contains zero occurrences of `sgcry`, `sgdai`, `sgdrn`, `sgdra`, `sgtur`, `sgwnd`, `sghyd`, `sgrel`, `sgsns`, `sgshl` or `rcyd` across all 729 lines. All five `BaseBuilderBotModule` instances list stock RA actors only; `PowerTypes: powr,apwr` means no bot ever builds a Wind Turbine Array or Hydrogen Plant, so the entire faction power-identity pass is human-only; `EnemyBaseBuildingTypes`/`ProtectionTypes` omit every Sungrid building, so bot squads don't recognise a Grid Defense Turret as enemy defense and won't defend a Cryptominer. `SILO` is the sole exception, via `SiloTypes` + `GridReserveBotModule` (issue #67). This is issue #37/#68/#69's blind spot one layer out: the Grid Reserve *mode* was taught to the AI, the *roster it plays on* wasn't — and it means every bot match silently exercises only the stock RA tech tree.

- **T4 — three of the four high-tech Sungrid buildings share identical prerequisites, and none is the Tech Center the docs claim.** `SGCRY`, `SGDAI`, `SGSNS` are all exactly `dome, ~techlevel.high`; `SGSHL` adds only the no-op `fact`. But `docs/BUILDINGS.md` entries #4, #5, #9 and #10 each state a "Tech Center-equivalent" prerequisite that doesn't exist in YAML — the same doc/rules drift as gap G2, on four buildings at once. Real consequence: `proc` (1400) → `dome` (1500) → `SGCRY` (1800) reaches a permanent, in-base, un-raidable ~1,350 cr/min income (gap G8) with no Barracks, War Factory or Tech Center built at all. In a mode whose victory condition is banking Credits, that ordering should be deliberate.

Remaining findings, in the doc: **T1** the tier inversion itself (including the undocumented, probably accidental incentive that a bay is a helicopter build-speed booster via `SpeedUp` + `GetBuildTime`); **T5** `SGREL` generates +60 power but is the only power building that doesn't provide `anypower`, so Relays alone can't rebuild a Refinery or another Relay; **T6** `sgdai` is the only Sungrid building gating anything, leaving the original roster a flat set of leaves off `anypower`/`dome`; **T7** `SGSNS` is largely subsumed by `SGDAI` at the same prerequisites; **T8** `RCYD` is a valid Ore Truck drop-off because `Refinery.AcceptResources` filters on nothing; **T9/T10** `SGTUR` sits at Defense palette order 145, past all three superweapons, and the two mirror bays occupy non-adjacent Building slots (202 vs 206); **T11** `SGCRY`/`SGSHL` inherit `^ScienceBuilding` (23 free actors on sell, including 5 Engineers) but `SGDAI` doesn't; **T12** the drones are the only units whose production building is a non-`~` prerequisite.

**Scope of this issue:** `docs/BUILDINGS.md` only — a survey section, no rules, AI, art or balance changes. Deliberately mirrors how G1–G10 were handled (survey first, fixes in scoped follow-ups), and respects this repo's standing rule that balance numbers don't get retuned without match data (issue #31, gaps G7/G8).

**Recommended follow-ups, in confidence order** (full detail in the doc's Suggestions list): (1) one-line `anypower` fix on `SGREL`; (2) give the bays a dedicated `Drone` production type so T2's stated intent actually holds, paired with T12's `~` change; (3) resolve T1 — cheapest option is dropping `sgdai` from the drones' prerequisites, since issue #22's actual requirement was that `sgdai` gate the *superweapons*; (4) renumber `SGTUR` to ~105 and `SGDRA` to 202; (5) decide T4's Tech Center question together with issue #31; (6) teach the bots the roster (its own issue — the numbers are guesses until a bot match is observed); (7) fold T7/T8/T11 into the next balance pass.

**Labels:** `type:docs`, `type:balance`, `area:rules`, `area:ai`, `needs:playtest`

**Phase:** 5 follow-up / 4 (AI).

**Definition of done:** The audit section exists in `docs/BUILDINGS.md` with every finding traced to a specific file and line, and every engine-behaviour claim checked against the pinned engine source rather than assumed. Not verified in a live client: this environment has no engine fetched and no RA content installed, so the tier-inversion and production-dispatch findings are read from rules plus engine source, not observed in a match. Each follow-up above lands as its own scoped PR.

---

### 78. Building-system fix pass: make every building's tech gate, production site and bot support match what it's for

**Follow-up to issue #77**, implementing every finding of that survey except T6. Requested by the
project owner as "implement changes you have suggested. Goal is that every building has a function
and it's balanced out within and outside the faction." The per-building narrative lives in
`docs/BUILDINGS.md` (each roster entry carries a **Revised (issue #77, tech-tree audit follow-up)**
note, and the audit section gained a "Fixes applied" index table); this entry is the engineering record.

**The drone chain (T1, T2, T12) — the question that started #77.** Three separate problems compounded:

1. The bays declared `Produces: Aircraft, Helicopter`, the same production type `HPAD` and `AFLD`
   declare. `ClassicProductionQueue.BuildUnit` dispatches to *any* owned `Production` actor whose
   `Produces` list contains the requested type, so Strike Drones rolled out of the Helipad and Recon
   Drones out of the Airfield — the bay was a prerequisite token with a rally point, destructible
   without interrupting a single drone. Both bays now produce a dedicated `Drone` type that nothing
   else in the mod declares, and `SGDRO`/`SGDRS` set `BuildAtProductionType: Drone`. This is what
   `docs/ENERGY_BALANCE.md`'s "Drone Bay parity" section always claimed; the original change moved the
   prerequisite but not the production site.
2. The bays are `~techlevel.medium`; the drones were `~techlevel.high` *and* gated on `sgdai`, itself
   high-tier. Both drones are now `~techlevel.medium` and gated on the bay alone. `sgdai` keeps gating
   `PDOX`/`IRON`/`MSLO`, which is all issue #22 required of it. Of the three options #77 offered, this
   is the middle one — it makes the building's name true, and it is the only one that also fixes the
   Medium-tech lobby where a bay could produce literally nothing.
3. Drone prerequisites `sgdrn`/`sgdra` → `~sgdrn`/`~sgdra`, matching how every other unit in the mod
   hides behind its producer (`~hpad`, `~afld`, `~barr`, `~tent`, `~spen`, `~syrd`, `~kenn`).

Side effect accepted deliberately: the bays lose their accidental second job as Helipads, including
the undocumented build-time bonus they gave helicopters via the queues' `SpeedUp: True` and
`ClassicProductionQueue.GetBuildTime`. That incentive was never described anywhere and was the only
pre-drone reason to build one, which is precisely the confusion #77 was reported about.

**Tech gates (T4, T7).** `techcenter` added to `SGCRY`, `SGDAI` and `SGSHL` — the gate
`docs/BUILDINGS.md` entries #4/#5/#9 have claimed since Phase 5 and that was never in the rules.
`SGSHL` also loses its `fact` prerequisite, which is a no-op (a player without a Construction Yard
cannot build anything at all). The balance reason is T4's: `proc` → `dome` → `SGCRY` reached a
permanent, in-base, un-raidable ~1,350 cr/min with **no military structure built**, in a mode whose
victory condition is banking Credits.

`SGSNS` went the other way, and it is the one place the docs were changed to match the rules rather
than the reverse. It and `SGDAI` were both exactly `dome, ~techlevel.high`, and `SGDAI` — which you
build anyway for superweapons — already carried `DetectCloaked` 6 plus vision 9, so the Sensor Array's
800 Credits bought +2 detection range over a building the same tech path already required. `SGDAI`
loses `DetectCloaked` entirely (keeping vision and its power-scaled income), making `SGSNS` the mod's
only structure that detects cloaked units outside a base defense's own footprint; and `SGSNS` drops to
`~techlevel.medium`, because gating the only field detector behind a Tech Center would leave cloaked
units unanswerable for most of a match. Entry #10's "Tech Center-equivalent" was never true either.

**Economy separation (T8).** `Refinery.AcceptResources` filters on nothing but
`PlayerResources.ResourceValues`, so `RCYD`'s bare `Refinery:` + `DockHost: Type: Unload` made a
600-Credit Depot a valid Ore Truck drop-off undercutting the 1400-Credit `PROC`, while also adding
1000 to shared ore storage. `RCYD`'s `DockHost` and `SGHAU`'s `Harvester` both move to a dedicated
`UnloadScrap` dock type (`Harvester.Type` defaults to `Unload`, which is what `HARV`/`PROC` use), so
Scrap goes to the Depot and Ore goes to the Refinery. The `StoresPlayerResources: Capacity: 1000` is
unchanged.

**Consistency (T5, T9, T10, T11).** `SGREL` provides `anypower` — it was the only power building that
didn't, so a base kept alive on Relays alone could not rebuild a Refinery, Barracks, Naval Yard,
Recycling Depot, Grid Defense Turret, or another Relay. `SGTUR` moves from Defense palette order 145
(past all three superweapons) to 105, between `SAM` and `GAP`. `SGDRA` moves from Building order 206
to 202, matching `SGDRN`, so the two factions' tabs are exact mirrors — the convention `SGWND` 111 /
`SGHYD` 112 already followed. `SGDAI` inherits `^ScienceBuilding`, joining `SGCRY`/`SGSHL` and matching
stock RA, which applies it to every top-tier building (`ATEK`/`STEK`/`GAP`/`PDOX`/`IRON`/`MSLO`).
`SILO` was left at order 35: walls, then the Vault, then the turret block is already legible.

**Bots (T3), the largest part.** `ai.yaml` had zero occurrences of any Sungrid building. Now:
`BuildingFractions`/`BuildingLimits`/`BuildingDelays` entries in all five `BaseBuilderBotModule`
instances, scaled per personality; `sgwnd`/`sghyd`/`sgrel` in `PowerTypes`; `sgtur` in `DefenseTypes`;
`sgdai`/`sgcry` in `TechTypes` where those are built; the roster in `EnemyBaseBuildingTypes` and all
six `ProtectionTypes`; `sgdro`/`sgdrs` in all six `AirUnitsTypes` and in four `UnitsToBuild`/`UnitLimits`.

One thing this pass broke and then fixed, worth recording because the failure mode is not obvious:
`SquadManagerBotModule.FindNewUnits` recruits **every** `IPositionable` actor a bot owns that is not
listed in `ExcludeFromSquadsTypes` (which is why `harv` and `mcv` are there). Bots had never built a
Recycling Depot before, so they never owned the `SGHAU` Hauler Drone its `FreeActor` hands out —
teaching them to build Depots meant every bot would immediately walk an unarmed Scrap hauler into an
attack squad. `sghau` is now excluded alongside `harv` in all six squad managers. Note it is
deliberately **not** added to `HarvesterBotModule.HarvesterTypes` either: that list drives harvester
*replacement* ("if harvester count drops below refinery count, build a new one"), so a Hauler counted
there would be substituted for an Ore Truck — the same category of mistake as `rcyd` in `RefineryTypes`.

Two deliberate departures from #77's own suggestion list:

- **`rcyd` was not added to `RefineryTypes`.** That list drives the ore-economy adequacy check
  (`HasAdequateRefineryCount`) and refinery-near-resources placement, and a Depot refines Scrap, not
  Ore — adding it would have let a bot count Depots toward its refinery quota and stop building
  `PROC`s. It is a normal `BuildingFractions` entry instead.
- **Easy Grid Broker gets only `rcyd`, `sgwnd`, `sgrel`, `sgtur`, `sgsns`** — no bays, no
  Cryptominer/Datacenter/Shelter/Hydrogen Plant. Four of those five are unreachable for it *by
  construction* now that T4 is in place, since it deliberately never builds `atek`/`stek` and they
  need `techcenter` (`sghyd` needs `atek` directly); the bays are the one reachable omission, and
  they are left out to keep its existing framing intact ("no air, no naval, no Tesla/mammoth tech").

Every other personality — Rush, Normal, Grid Broker, Turtle, Naval — carries all eleven Sungrid
buildings and both drones.

**A bug this surfaced that #77 didn't record:** since issue #22 made all three superweapons require
`sgdai`, and no bot ever built `sgdai`, the `mslo: 1` entry that four of the five personalities carry
has been dead — **no bot could finish a superweapon in any match since**. Adding `sgdai` to their
build lists is what makes it live again.

**Fluent text** updated for `sgdai`, `sgdrn`, `sgdra`, `sgdro`, `sgdrs`, `sgrel`, `sgsns`, `rcyd` and
`sghau` so no description still promises the old behaviour (the Datacenter no longer claims cloak
detection or drone gating; the bays say they are the only place drones are built; the Depot and Hauler
say deliveries are Scrap-only). Names and ids untouched, per the fluent-text-only rename convention.

**Scope:** `mods/sungrid/rules/structures.yaml`, `mods/sungrid/rules/aircraft.yaml`,
`mods/sungrid/rules/vehicles.yaml`, `mods/sungrid/rules/ai.yaml`, `mods/sungrid/fluent/rules.ftl`,
`docs/BUILDINGS.md`, `docs/ENERGY_BALANCE.md`, `docs/BACKLOG.md`, `CHANGELOG.md`. No C#, no art, no
sequence changes, and no Grid Reserve tuning constants touched.

**Labels:** `type:bug`, `type:balance`, `area:rules`, `area:ai`, `needs:playtest`

**Phase:** 5 follow-up / 4 (AI).

**Definition of done:** `./utility.sh --check-yaml` exits 0 across the mod and all 75 maps (it does),
and every changed prerequisite, dock type, production type and `SpawnActorsOnSell` list was read back
with `--resolved-rules` rather than assumed from source YAML (they were) — including a check that no
actor other than the two bays declares `Produces: … Drone`. **Not verified in a live client**, per the
standing blocker in `CLAUDE.md`. Two things in particular need a playtest before they can be called
settled: whether medium-tier drones are correctly priced against the 1500-Credit `MH60`/`HIND` they
now share a tier with, and whether the T3 bot fractions produce a sensible build order — those numbers
are reasoned from each personality's existing values and each building's cost/power, not measured
against an observed bot match. Both fold naturally into issue #31's playtest list.

---

### 79. The Smart Grid Relay's actual selling points are invisible — undocumented, untooltipped, and possibly unintentional

**Raised by the project owner asking "what is the point exactly of the Smart Grid Relay?" and, on being
shown the answer, "I did not know about it."** When the person who designed the roster cannot state why
a building exists, the building does not effectively exist.

**What the rules say.** `SGREL` is 400 Credits for `+60 Power` — 6.67 cr/power, more than double a
Solar Array's 3.00 and the worst ratio in the game. Against that it carries four properties no other
power building has:

| Property | `SGREL` | `POWR` / `APWR` / `SGWND` / `SGHYD` |
|---|---|---|
| Footprint | 1 cell | 4–6 cells |
| HP per cell | 50000 | 7500–15000 |
| Armour | Heavy | Wood (except `SGHYD`) |
| `ScalePowerWithHealth` | **absent** | present on all four |
| `^DisabledByPowerOutage` | **absent** | present on all four |

So a Relay at 5% health still delivers its full +60 where a Solar Array at 25% delivers ~+25, and a
Spy infiltration that blacks out every other power building on the map leaves Relays running
(`InfiltrateForPowerOutage` + `AffectedByPowerOutage` both live in the `^DisabledByPowerOutage`
fragment that `SGREL` does not inherit). Since issue #78 it also provides `anypower`.

**Why this is an issue and not just a doc gap.** The in-game description reads "A grid-balancing relay
station providing a modest secondary supply of power. Counts as a power source for the tech tree." A
player comparing build options sees the worst power deal in the game and no reason to take it. This is
the same failure mode as issue #77's finding T1 — a genuine incentive that exists only in the rules,
with nothing in the fluent text or the docs pointing at it. `docs/ENERGY_BALANCE.md` did not mention
`SGREL` at all before this issue, and no document anywhere mentioned power outage.

**The open decision, which needs the owner and probably a playtest.** The two absent `Inherits` lines
are equally consistent with a deliberate survivability niche and with an oversight from when the
building was scoped down from its descoped cluster-pooling fantasy to a flat power source. Nothing
records which. Two coherent resolutions:

- **Keep them and say so.** The Relay becomes the explicit "power that can't be raided down or blacked
  out" pick — bulk supply from Solar Arrays, a floor under it from Relays. Needs the fluent
  description rewritten to state the trade, and arguably the cr/power premium re-examined against how
  much the survivability is actually worth. Fits design pillar #4 (pressure never disappears).
- **Remove them.** Add `ScalePowerWithHealth` and `Inherits@POWER_OUTAGE: ^DisabledByPowerOutage` to
  match the other four. This makes the roster uniform — and leaves the Relay with only its 1×1
  footprint to justify a 2.2× price premium, which reopens roster survey gap G4's question of whether
  it earns a slot at all.

**Scope of this issue:** documentation only — `docs/ENERGY_BALANCE.md` (new section), `docs/BUILDINGS.md`
(entry #8), `docs/BACKLOG.md`. **No rules changed**, deliberately: which way this goes is a design call,
and the repo's standing convention is survey first, fixes in a scoped follow-up.

**Labels:** `type:docs`, `type:design-question`, `area:rules`, `needs:playtest`

**Phase:** 5 follow-up.

**Definition of done:** The properties are written down with their engine mechanism, the intent is
explicitly marked as unrecorded rather than asserted either way, and the decision above is captured for
the owner. Numbers read from `--resolved-rules`, not source YAML. **Correction worth keeping:** an
earlier verbal claim that `SGREL` has the highest HP-per-cell of any building in the mod was wrong —
`FIX` is 80000/cell and `MSLO`/`IRON`/`GAP` also reach 50000. The accurate claim is that it leads all
*power* buildings by 3.3×.

**Follow-up: the in-game tooltip was still the pre-issue text.** The docs pass above (this issue, shipped
in PR #104, alpha27) wrote the trade-off down in `docs/ENERGY_BALANCE.md` and `docs/BUILDINGS.md` but
left `mods/sungrid/fluent/rules.ftl`'s `actor-sgrel.description` untouched — it still just said "providing
a modest secondary supply of power. Counts as a power source for the tech tree," the exact text quoted
above as the problem. Caught by the project owner checking the actual in-game build menu after reading
the new docs. Fixed: the description now states both properties (holds steady under damage, immune to
infiltration blackout) in-client, acting on the "keep them and say so" resolution above. The broader
roster-slot/pricing question (the other resolution branch, and G4) is still open for playtest — this
follow-up only closes the "untooltipped" part of this issue's title.

---

### 80. Four owner-reported art reads: drone scale, the Hauler as an appliance, the Depot as a second battery, the Aerial Fab as a bunker — DONE

**Request (project owner, verbatim):** "drones are too big, make them much smaller both / recycling bay
looks too much like a battery make it more like a bay / hauler drone looks like a vacuum cleaner. Make it
look more like a harvester but full of trash and more like the graphic we made in 3d / Areal fab does not
look good enough."

Four separate reads, and none of them is a *rendering* fault — every one of these sprites came out of
issue #73's volumetric pass and #74's state pass and is shaded, outlined and stated correctly. They are
faults in what is depicted: wrong size, wrong subject, wrong composition, wrong building.

**1. Both drones were ~1.8× too big (`sgdro.png`, `sgdrs.png`).** `SGDRO` spanned 26×20 px of its 32×30
frame and `SGDRS` 28×22 of 36×32, against the Disruptor Trooper's ~14 px and the Hauler's 24 px — a
350-credit, 3000 hp scout rendered at gunship scale. Both airframes are now ~15 px (Strike deliberately
still the larger). The detail was **redrawn rather than scaled**: single-pixel booms, one lit facet
instead of a three-facet ramp, and a new `_small_rotor()` that draws an opaque swept *ring* with one
bright leading quadrant. `rotor_blur()`'s dashes-plus-trailing-streak recipe is built for a 3–4 px disc;
at 2 px the dashes and the streak land on the same handful of pixels and the 1 px readability outline
welds them into a spike whose direction changes frame to frame across the 32 image-plane rotations — the
drone read as a caltrop. `rotor_blur()` itself is unchanged and still used by the two bays' parked
airframes.

**2. The shrink exposed a second bug: both drones wore two sets of blades.** `SGDRO` mounted stock
`lrotor.shp`/`rrotor.shp` and `SGDRS` `yrotorlg.shp` as `WithIdleOverlay` on top of the four rotors their
own sprites already bake (a known-open item in `CLAUDE.md`). Those discs are 32–37 px — Chinook and Black
Hawk scale — so after the shrink the overlay was wider than the airframe carrying it. Both actors' rotor
overlays, both husks' (`SGDRO.Husk`, `SGDRS.Husk` render the intact image), and the four now-unreferenced
`rotor:`/`rotor2:`/`slow-rotor:`/`slow-rotor2:` sequences are removed. `Selectable.DecorationBounds` came
down with the art: 1706,1536 → 939,939 and 1621,1365 → 1024,1024, measured off the widest facing's actual
bbox (22 px and 24 px at 1024 world units per 24 px cell). Consequence to accept: the drones no longer
animate in flight. The alternative — generating a bespoke small rotor sheet — buys a spin cue on a 15 px
sprite that already has four baked rings, and stock RA's own fixed-wing aircraft animate nothing either.

**3. The Hauler Drone (`sghau*.png`).** Issue #34's follow-up moved `SGHAU` off `HARV`'s sprite by going
deliberately far from a truck — a hex sled on skids, cargo shown as a level bar. That satisfied "not
`HARV`" and lost "is a harvester": a domed grey body with a green rectangle on it, i.e. an appliance.
Redrawn from the concept render the owner pointed at (`docs/concept-art/cameo-sources/desert_base2.png`,
the same six-wheel scrap rover its photographic cameo is already cut from): plated chassis, ploughed prow,
three road wheels a side standing clear of the hull with transparent gaps between them so the readability
outline wraps each tyre separately, and an open bed. **The load is the readout** — real scrap filled from
the tailgate forward, on the Recycling Depot's own material palette (`_rcyd_scrap_col`, re-hashed because
that function's 7-step cycle lines up into stripes across a 7 px bed where it reads as texture across the
Depot's 20 px heap), overtopping the rim with loose pipe and plate ends at full. Laden/empty now reads
from the silhouette while the rover is driving away. The wreck sheets (`sghauhusk.png`,
`sghauhuskfull.png`) were redrawn to match: a husk that is a burnt hex sled left by a six-wheeled rover is
another unit's husk, which is exactly the failure issue #74 fixed the first time.

**4. The Recycling Depot (`rcyd.png`).** It shared the Battery Bank's composition — a closed box with a
lit segment gauge across its face — so it read as another battery regardless of theme or colour. Now an
open **bay**: a wide flat canopy on slim posts, open at the front and both ends, the heap on the apron
underneath, daylight between roof and pile, and the machinery (shredder jaw with teeth, feed chute, stack)
pushed to one end so the outline stays posts-and-air rather than wall. The gauge moved to the canopy
fascia. The nine fill stages, `WithResourceLevelSpriteBody` wiring, `_rcyd_col_height()` mound profile and
native-resolution accent re-stamping (`_rcyd_accents`) are all unchanged; damage still lands in the
silhouette — the near canopy corner comes off its post and the roof sags.

**5. The Aerial Fabrication Bay (`sgdra.png`).** Issue #73 gave it a genuine barrel vault, which was well
drawn and the wrong building: a windowless masonry tunnel with a black arched mouth reads as a bunker or a
kiln, said nothing about aircraft, and put the darkest mass in the roster next to the second darkest
(`SGDAI`). Rebuilt from the same concept render as a pale space-frame hangar — zigzag truss band along the
front eave, six slim columns with daylight between them, a collector-panel field on the roof plane tying
it to the Solar Array family, a rear workshop module, and a half-built airframe on the apron on its
assembly trestle (a *fabrication* bay, not a landing pad). The truss web is drawn as filled triangles, not
diagonals: a 5 px-deep band of 0.9 px lines comes back from the 4× downscale as a chain of soft loops,
where solid triangles hold their edges and leave the inverted triangles between them as real holes.
Against `SGDRN` — two heavy masts and a beam — the difference is now a roof: this is a building, that is a
rig.

**Collateral, deliberate:** `SGDRN`'s *parked* drone was shrunk to the flyable drones' new span. A service
pad whose model is bigger than the drone that lands on it reads as a different, larger aircraft.

**Verified in this environment** (engine fetched and built): `./utility.sh --check-yaml` exits 0 across all
maps; `--png-sheet-export` confirms the engine's own PNG reader parses every regenerated sheet at its
**unchanged** `FrameSize`/`FrameAmount` (32,30 ×32; 36,32 ×32; 34,28 ×55 ×3; 34,28 ×32 ×2; 40,36 ×18;
66,54 ×2 ×2; and the three build-ups at 40,36 ×9 and 66,54 ×9 ×2), so no sequence layout changed and only
the four dead rotor sequence nodes were edited; `--check-missing-sprites` reports zero missing mod-owned sprites (its remaining output
is stock `.shp`/`.des` assets absent because no RA content is installed here). A `git status` after
re-running **both** generators shows exactly the 12 sheets touched plus the script — every other sprite
and every cameo in `mods/sungrid/bits` is byte-identical, cameos included because `gen_photo_cameos.py`
still overwrites the programmatic ones.

**Not verified:** no live client render — this environment has no RA game content installed, so none of
this has been seen in an actual match, and the drones' new size has not been checked against a moving
battlefield.

**Scope:** `mods/sungrid/bits/gen_concept_art.py`; regenerated `sgdro.png`, `sgdrs.png`, `sghau.png`,
`sghauhalf.png`, `sghauempty.png`, `sghauhusk.png`, `sghauhuskfull.png`, `rcyd.png`, `rcydmake.png`,
`sgdra.png`, `sgdramake.png`, `sgdrn.png`, `sgdrnmake.png`; `mods/sungrid/rules/aircraft.yaml`,
`mods/sungrid/rules/husks.yaml`, `mods/sungrid/sequences/aircraft.yaml`; `docs/ART_DIRECTION.md`,
`docs/concept-art/issue80-units-buildings-pass.png` (new), `CHANGELOG.md`, `CLAUDE.md`. No cameo, palette,
balance or Grid Reserve changes.

**Labels:** `type:art`, `type:bug`, `area:mod-content`, `phase:6`

**Phase:** 6/7 — programmatic art, quality iteration.

**Definition of done:** Each of the four reported reads is answered by a change to what the sprite depicts
(size, subject, composition, building type), not by shading; the Hauler's cargo state and the Depot's fill
state still read at nine/three levels respectively; and no frame layout, sequence offset or cameo changed.

---

### 81. Drones fly with dead rotors — spin baked into the body sheet, and the ground shadow confirmed — DONE

**Request (project owner):** "Drones: Could you try to give them animated rotors and shadows (all flying
units do have shadows that match their shape)."

**Rotors.** Issue #80 removed the stock helicopter rotor discs both drones wore as `WithIdleOverlay` —
correctly, since after the shrink a 32-37px `lrotor`/`yrotorlg` disc was wider than the 15px airframe
carrying it — and accepted the resulting loss of any flight animation as the cost. This closes that gap
without putting a generic overlay back.

The spin lives in the body sheet: `sgdro.png`/`sgdrs.png` are now 128 frames each, laid out
**facing-major** as `Facings: 32` x `Length: 4`, and `_small_rotor()` takes the phase so each rotor's
blade and its bright leading tip advance 90° per frame. Three reasons this beats a separate rotor
overlay, which was the obvious first design:

1. **Registration.** An overlay is positioned by a `WVec` the engine rotates through
   `BodyOrientation.LocalToWorld`, which (with `UseClassicPerspectiveFudge`, on by default) shears the
   y axis by sin(40°). Our drone facings are made by rotating one top-down drawing *in the image plane*
   — a circle, not that ellipse. Working the offsets through both transforms, a rotor pinned at the
   north-facing boom tip lands about 2px off it by the time the drone faces west, on a 15px sprite.
   Rotating the rotors *with* the airframe is exact at all 32 facings by construction.
2. **The shadow gets it for free.** `WithShadow` clones the body renderable, so a turning rotor drawn in
   the body sheet turns in the ground shadow too.
3. It keeps issue #80's own rule: an actor with bespoke art doesn't wear a generic overlay for a part
   its own sprite draws.

Cost, accepted: no separate slow-rotor state when a drone is landed (stock helicopters switch to
`slow-rotor` on `!airborne`). Doing that here means a second 128-frame sheet and a pair of conditional
`WithFacingSpriteBody` traits, for a state a 15px drone spends almost no time in. The sheets grew from
5.4KB/6.6KB to 12KB/14KB.

**Shadows: already there, and now verified rather than assumed.** Both drones inherit `WithShadow` from
`^NeutralPlane` (`Offset: 43,128,0`, `ZOffset: -129`) — the same trait, with the same values, that every
other aircraft in the mod gets; `--resolved-rules SGDRO` confirms it on the resolved actor, and nothing
in `mods/sungrid/` removes or conditions it. `WithShadow` clones every non-decoration renderable, tints
it black at alpha 140 and offsets it to ground level, so the shadow *is* the sprite's own silhouette by
construction — it matches the shape because it is the shape. At the engine default `CruiseAltitude`
(1280, no override on either drone) that puts the shadow 1px right and 33px below the airframe, which is
what `docs/concept-art/issue81-drone-rotor-shadow.png`'s bottom row composites.

So there was no missing-shadow bug to fix. What did change is how much shadow there is to see: before
issue #80 the silhouette included a 26px body and two 32-37px stock rotor discs, and it now includes a
15px airframe whose rotor rings are rings. That is a consequence of the size fix the same request asked
for, and the rotors are back inside it.

**Verified in this environment** (engine fetched and built): `--check-yaml` exits 0 across all maps.
`--check-missing-sprites` is the real test here, because it runs `SpriteCache.LoadReservations` — the
exact code path that threw issue #35's `does not contain frames` crash — and it reports no frame error
and no missing mod-owned sprite. Confirmed by negative control: setting `Length: 5` on `sgdro`'s `idle`
makes it fail with `sgdro.png does not contain frames: 128,...,159`, and `Length: 4` is silent, so
`Facings x Length` is checked against the real 128-frame sheet by the engine rather than by inspection.
Re-running both generators leaves every other sprite and every cameo byte-identical.

**Not verified:** no live client — this environment has no RA game content installed. The spin has been
checked frame by frame and as a 40ms/frame animation preview, but not on a moving battlefield, and the
shadow argument above is read off the traits and the engine source rather than off a screenshot.

**Scope:** `mods/sungrid/bits/gen_concept_art.py` (new `rotated_anim_frames()`, `DRONE_SPIN_FRAMES`,
`spin=` on both drone bodies, moving blade in `_small_rotor()`), regenerated `sgdro.png`/`sgdrs.png`,
`mods/sungrid/sequences/aircraft.yaml` (`Length: 4` on both `idle:` blocks),
`docs/concept-art/issue81-drone-rotor-shadow.png` (new), `docs/ART_DIRECTION.md`, `CHANGELOG.md`,
`CLAUDE.md`. No rules changes — the shadow needed none.

**Labels:** `type:art`, `area:units`, `phase:6`

**Phase:** 6/7 — programmatic art, quality iteration.

**Definition of done:** Both drones' rotors turn while the airframe is drawn, at every facing, with the
turning rotors inside the ground shadow; the sheet's frame count is proven against the sequence math by
the engine's own reservation check; and the shadow's presence is established from the resolved actor
rather than assumed.

---

### 82. Easy Grid Broker AI's ground war still overwhelmed a new player — the base never expanded, but its first push arrived at full strength before the player's first War Factory — FIXED

**Player report:** "I cant even beat easy grid mode ai. When Iam about to build the weapons factory they seem to be opening their second base already... I think it should be easier." Confirmed against the lobby: the personality really was Easy Grid Broker AI, not the full-strength Grid Broker or Normal AI.

**Not a bug in `McvExpansionManagerBotModule@easygridbroker` — it never expands, as designed.** Issue #69 set `MinimumConstructionYardCount: 1` / `AdditionalConstructionYardCount: 0` specifically so this personality "deploys its opening MCV and then stays on one base." That part of the config was already doing its job; there was no second Construction Yard to find.

**The real gap: nothing in the base builder or squad manager slowed this bot's *first* push relative to a player still finishing their opening build order.** Two contributing settings, both reasoned rather than measured (same caveat every prior tuning pass on this personality carries):

- `BaseBuilderBotModule@easygridbroker.BuildingDelays` had no entry for `weap` — every other production-relevant delay in the file (`pbox`, `gun`, `arct`, `sgtur`, `dome`, `fix`) exists precisely to stagger *when* a bot reaches a building, but the War Factory itself was undelayed, so this bot reached first-War-Factory parity with a human on the same clock a Normal AI would. A bot doesn't pause to scroll the map or second-guess a placement, so "the same clock" in practice means *first*.
- `SquadManagerBotModule@easygridbroker.SquadSize: 25` against a ~43-unit total army cap (`UnitBuilderBotModule@easygridbroker.UnitLimits` summed) meant a single attack wave was well over half this bot's entire standing force — the first push a new player saw was close to everything the bot owned, not a probing fraction of a larger reserve, which reads as "overwhelming" rather than "learnable."

**Fix, all in `mods/sungrid/rules/ai.yaml`:**

- `BaseBuilderBotModule@easygridbroker.BuildingDelays`: added `weap: 3000`, in the same range as this bot's other delays.
- `SquadManagerBotModule@easygridbroker`: `SquadSize` 25 → 16, `MinimumAttackForceDelay` 1500 → 2500 (bigger rebuilding gap between smaller pushes).
- `UnitBuilderBotModule@easygridbroker.UnitLimits`: tightened in step with the smaller squad size (`e1` 12→8, `e3` 5→3, `1tnk`/`2tnk` 6→4 each, `3tnk` 4→2, `arty` 2→1; `harv`/`jeep`/`apc` unchanged), dropping the total army cap from ~43 to ~30.

Deliberately untouched: `HarvesterBotModule@easygridbroker.InitialHarvesters` (already halved by issue #69, and issue #69's own definition of done warned against over-nerfing this personality into "never threatens... not a teaching opponent either"), `AdditionalMinimumRefineryCount`, and every `GridReserveBotModule@easygridbroker` economy field — issue #75 already retuned the banking-speed side of this same personality, and this pass is scoped to the ground-war side only.

**Scope:** `mods/sungrid/rules/ai.yaml`, `docs/GAME_MODES.md` (Easy Grid Broker AI opponents bullet), `docs/BACKLOG.md`, `CHANGELOG.md`, `CLAUDE.md`.

**Labels:** `type:balance`, `area:ai`, `needs:playtest`

**Phase:** 4 follow-up.

**Definition of done:** The reasoning above is internally consistent with the existing config (checked by reading `mods/sungrid/rules/ai.yaml` and `docs/BACKLOG.md` issue #69, not by a build — no engine is fetched in this environment). Not verified in a live client or a real skirmish, same caveat as every prior tuning pass on this bot: a follow-up playtest should confirm the eased first push is actually beatable by a new player without swinging the other way into feeling passive, and that a single ~16-unit push with a 2500-tick rebuilding gap still gives the Easy Grid Broker's Reserve economy (issue #75) enough breathing room to reach Lockdown eventually — it is still meant to be a real, if late, economic threat.

---

### 83. Easy Grid Broker AI had no anti-air structure at all on the Consortium side — `DefenseTypes` listed `sam` but not `agun` — FIXED

**Follow-up question from the player, after issue #82:** whether the AI knows about the Sungrid drones (`SGDRO`/`SGDRS`) and can defend against them. Traced through `mods/sungrid/rules/ai.yaml` and the actors' own traits rather than a live match (same environment limitation as every other AI-tuning entry here).

**Findings, not a bug:**

- Every `SquadManagerBotModule` (all six personalities) lists `sgdro, sgdrs` in `AirUnitsTypes` and sets `AircraftTargetType: AirborneActor`, so a bot's squads actively hunt airborne targets, drones included. `SGDRO`/`SGDRS` only become `Targetable` as `AirborneActor` while flying (`^Helicopter` → `^Plane` → `^NeutralPlane`'s `Targetable@AIRBORNE`), same as any other aircraft.
- Only two structures can actually hit an airborne target: `AGUN` (Consortium, `ZSU-23`) and `SAM` (Assembly, `Nike`), both `Inherits@AUTOTARGET: ^AutoTargetAir`. The two other defenses every personality builds, `ARCT` and `SGTUR`, are `^AutoTargetGround` and can never engage a drone regardless of personality or tuning.
- **Easy Grid Broker AI does not build the Drone Bay or either drone at all** — deliberately, per issue #78's roster pass and CLAUDE.md's "Easy Grid Broker deliberately gets only the low-tech subset" note. This is by design, not an oversight: it stays on a simple ground-only roster to teach the mode.

**Bug found in the process:** `BaseBuilderBotModule@easygridbroker.DefenseTypes` was `pbox,gun,sam,arct,sgtur` — `sam` but no `agun`. `SAM` requires `~structures.soviet` (Assembly), so a **Consortium-side** Easy Grid Broker had zero anti-air *structure* options — its only counter to an enemy drone or aircraft was whatever `e3` Rocket Soldiers it happened to have standing (its `RedEye` weapon inherits from the same `Nike`/`^AntiAirMissile` lineage as `SAM`, so it is a real, if thin, mobile answer). Every other personality's `DefenseTypes` list includes both `agun` and `sam` — a bot only ever builds the one its own faction's prerequisites allow, so listing both costs nothing and this asymmetry looks like a simple omission from issue #69's original Easy Grid Broker config rather than a deliberate one.

**Fix, in `mods/sungrid/rules/ai.yaml`:** added `agun` to `BaseBuilderBotModule@easygridbroker.DefenseTypes` and `agun: 1` to its `BuildingFractions`, mirroring `sam: 1`. No `BuildingLimits` entry needed — no personality caps `agun`/`sam` by count, only by fraction. `AGUN`'s own prerequisite (`dome`) was already in this bot's `TechTypes`, so no further changes were needed for it to become buildable.

**Scope:** `mods/sungrid/rules/ai.yaml`, `docs/BACKLOG.md`, `CHANGELOG.md`.

**Labels:** `type:bug`, `type:balance`, `area:ai`, `needs:playtest`

**Phase:** 4 follow-up.

**Definition of done:** A Consortium-side Easy Grid Broker can now build `AGUN` on the same terms every other personality already could. Not verified in a live client or a real skirmish — no engine is fetched in this environment, same caveat as issue #82. A follow-up playtest should confirm a Consortium-side Easy Grid Broker actually builds and uses the anti-air it can now queue, and that this alone doesn't make the Assembly/Consortium matchups feel asymmetric in the other direction.

---

### 84. Swapped which side builds `AGUN` vs `SAM` — the heavier gun now fits Assembly, the guided missile now fits Consortium — DONE

**Player feedback, right after issue #83:** "tbh i feel that AGUN fits more into assembly(soviet) and SAM more into consortium (west), could we switch it without much hassle?" Reversing stock RA's original Allied-AAGun/Soviet-SAM pairing, which this mod had inherited unexamined until issue #83 traced through it.

**Why it's a clean swap.** Neither `AGUN` nor `SAM` carries any other faction-specific coupling — no faction-flavored fluent text (`SAM` has no custom fluent entry at all; `AGUN`'s is generic, "AA Gun" / "Anti-Air base defense"), no dedicated Sungrid art (both are still stock sprites, unlike `ARCT`/`SGTUR` which got a real reskin), and `ai.yaml` already lists both `agun` and `sam` in every personality's `DefenseTypes`/`BuildingFractions` (a bot only ever builds the one its own faction's prerequisites allow, so listing the "wrong" one for a given faction was always a no-op). The only thing tying each actor to a faction is its own `Prerequisites` line.

**Fix:** in `mods/sungrid/rules/structures.yaml`, swapped `AGUN`'s `~structures.allies` → `~structures.soviet` and `SAM`'s `~structures.soviet` → `~structures.allies`. Nothing else on either actor changed — cost, HP, armor, weapon (`ZSU-23`/`Nike`), and `BuildPaletteOrder` all stay attached to the same actor id they always were.

**Docs updated to match:** `docs/BUILDINGS.md`'s roster table (`Faction` column swapped for both rows), `docs/ENERGY_BALANCE.md`'s Consortium/Assembly power-drain comparison (was citing `SAM` as "Assembly's closest analog" to `GAP`; now correctly cites `AGUN`, which also happens to match `GAP`'s 800-cost tier exactly where the old `SAM` comparison was 700 vs 800), and `CLAUDE.md`. Issue #83's own text is left as a historical record of the bug at the time it was found (the pairing it describes was accurate when written) rather than retroactively rewritten.

**Scope:** `mods/sungrid/rules/structures.yaml`, `docs/BUILDINGS.md`, `docs/ENERGY_BALANCE.md`, `docs/BACKLOG.md`, `CHANGELOG.md`, `CLAUDE.md`. No AI (`ai.yaml`), art, or fluent-text changes needed.

**Labels:** `type:balance`, `area:rules`, `needs:playtest`

**Phase:** 6 follow-up (faction identity).

**Definition of done:** `AGUN` requires the Assembly (Soviet-derived) tech tree and `SAM` requires the Consortium (Allied-derived) tech tree; every doc that named either building's faction agrees. Not verified in a live client — no engine is fetched in this environment, same caveat as every other AI/rules tuning entry here. A follow-up playtest should confirm the swap doesn't read as arbitrary in an actual match (the art is still stock and faction-agnostic, so nothing should look wrong), and that `docs/ENERGY_BALANCE.md`'s updated comparison still holds up as a description of the live power ledger.

---

### 85. Easy Grid Broker AI's War Factory and first Battery Bank still arrived too soon after issue #82 - FIXED

**Player feedback, after issue #82's ground-war ease:** the War Factory delay and attack-force cuts helped, but the bot should be eased further still — specifically calling out the War Factory and Battery Bank timing.

**Fix, both in `mods/sungrid/rules/ai.yaml`:**

- `BaseBuilderBotModule@easygridbroker.BuildingDelays.weap`: 3000 → 5000 ticks, pushing the War Factory further behind the pace issue #82 already delayed it to.
- `GridReserveBotModule@easygridbroker.StartDelayTicks`: 15000 → 18000, pushing back when this personality's Battery Banks start banking Credits at all (already the latest of any personality - Grid Broker AI's own `StartDelayTicks` is 9000 - and now later still).

Deliberately untouched: every other `BuildingDelays` entry, `CoveragePercent`/`ContestedCoveragePercent`/`BuildIntervalTicks` on `GridReserveBotModule@easygridbroker`, and the `SquadManagerBotModule@easygridbroker`/`UnitBuilderBotModule@easygridbroker` changes from issue #82 - this pass only pushes back *when* the War Factory and Battery Banks start, not the army-size or banking-rate tuning already done.

**Scope:** `mods/sungrid/rules/ai.yaml`, `docs/GAME_MODES.md`, `docs/BACKLOG.md`, `CHANGELOG.md`, `CLAUDE.md`.

**Labels:** `type:balance`, `area:ai`, `needs:playtest`

**Phase:** 4 follow-up.

**Definition of done:** Reasoning checked against the existing config and issue #82/#75's prior tuning by reading `mods/sungrid/rules/ai.yaml`, not by a build - no engine is fetched in this environment, same caveat as every other AI-tuning entry here. A follow-up playtest should confirm the further-delayed War Factory and Battery Bank actually land where a new player wants them, without leaving this personality's Reserve economy (issue #75) too little time to reach Lockdown at all.

---

### 86. Hauler Drone art polish, wreck-triggered Scrap ("death-triggered wreck salvage"), and a speed buff — direct player feedback

**Problem, three separate requests against `SGHAU`:** (1) its art still reads a little muddy at native scale; (2) it doesn't automatically collect Scrap from destroyed units the way the Recycling Depot's own fantasy text ("reclaimed litter and industrial waste scattered across the map") implies it should, only from map-painted `Scrap` terrain; (3) it dies too easily while out collecting, because its speed was never re-tuned after issue #5's roster survey matched it to `HARV`'s 72.

**(1) Art, `mods/sungrid/bits/gen_concept_art.py` (`sghau_draw`/`_sghau_wheel`):** the bed-rim team-colour trim was two short corner nubs (issue #34/#80's design) that a full, overtopping load could visually swallow — extended into full flank-length rails so ownership reads at a glance under any load state. Wheel outer-shoulder highlight and hub brightened, and the hull's port-side highlight lines brightened, for a bit more contrast against the load's dither. Only `sghau.png`/`sghauempty.png`/`sghauhalf.png`/`sghauicon.png` changed — the husk sheets (`sghau_husk_draw`) are a separate function and untouched, matching the "re-running must leave every other sprite byte-identical" rule (verified: re-running the full generator with no code changes is *not* actually byte-identical for unrelated build-menu icons — a pre-existing non-determinism in `make_icon`'s output encoding, confirmed pixel-identical via `ImageChops.difference` returning an empty bbox across repeated runs of unmodified code, so it's an encoding-only artifact, not a rendering bug. Reverted those unrelated icon file diffs before committing to keep this change scoped to `SGHAU`.).

**(2) Wreck-triggered Scrap — new C# trait, `OpenRA.Mods.Sungrid/Economy/SpawnsResourceOnDeath.cs`:** this is exactly the idea issue #5 investigated and shelved ("death-triggered wreck salvage has no existing trait support in this ruleset and would need new custom C#, contradicting the data-driven-first preference") — revisited now against direct player request rather than reopened unprompted. `IResourceLayer.AddResource`/`CanAddResource` (confirmed against the actual pinned `ENGINE_VERSION` source, `461c7c73`, fetched via the GitHub API rather than assumed from memory) is the missing piece: a small `INotifyKilled` trait that, on death, random-walks outward from the actor's cell (mirroring the stock `SeedsResource` trait's own search pattern) until it finds a cell that can hold the configured resource type, then adds a configured amount. Wired onto the shared `^Vehicle` (`Amount: 2`) and `^Infantry` (`Amount: 1`) fragments in `mods/sungrid/rules/defaults.yaml`, both `ResourceType: Scrap` — so it applies mod-wide to ground units on both factions, not just Sungrid-original ones, since a battlefield's wreckage doesn't care who built it. Deliberately **not** added to `^Ship`/`^Plane`/`^Helicopter`: `Scrap`'s `AllowedTerrainTypes` is `Clear, Road` only, so a sinking ship could never place any, and air-unit wreckage is a separate, later call. At `Scrap`'s `MaxDensity: 6` and `ResourceValues.Scrap: 15`, this is a modest 15-30 credits per kill (a few percent of most units' build cost) - a battlefield-control bonus on top of the Recycling Depot's existing `RCYD` baseline trickle, not a replacement economy.

**Unverified — flagged, not hidden:** this environment has no `dotnet`/fetched engine to compile against (same standing limitation as every other C# change in this repo's history). The trait was written directly against the real engine source at the pinned commit rather than from memory, and mirrors an already-shipped stock trait's exact API usage (`SeedsResource`) rather than inventing a new pattern, but it has not been built, run, or played. Needs a real local build (`docs/PLAYTESTING.md`) before this is trusted the way issue #67/#77's C#-adjacent work is.

**(3) Speed, `mods/sungrid/rules/vehicles.yaml` (`SGHAU.Mobile`):** `Speed: 72` (matching `HARV`) → **100**. `SGHAU` has under half `HARV`'s HP (22000 vs 60000) on Light rather than Heavy armor, so matching `HARV`'s speed left it unable to outrun anything that could already catch `HARV`. Left below dedicated raiders (`JEEP` 164, `APC` 128) on purpose — building #3's own "Likely counters" line in `docs/BUILDINGS.md` calls harassing this unit while it's out collecting an intended part of the mode's map-pressure design (Pillar 4, `docs/VISION.md`), so this is a partial fix for "dies too easily," not immunity from the intended counterplay.

**Scope:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/sghau*.png` (the four listed above only), `OpenRA.Mods.Sungrid/Economy/SpawnsResourceOnDeath.cs` (new), `mods/sungrid/rules/defaults.yaml` (`^Vehicle`, `^Infantry`), `mods/sungrid/rules/vehicles.yaml` (`SGHAU.Mobile`), `docs/BACKLOG.md`.

**Verification:** Art changes rendered and visually compared before/after at 10x scale (crops sent to the player). Rules changes checked for YAML structural correctness and indentation consistency by hand — no `--check-yaml` available in this environment. C# trait cross-checked line-by-line against the real `IResourceLayer`/`INotifyKilled`/`SeedsResource` source at the pinned `ENGINE_VERSION` commit rather than assumed; not compiled.

**Labels:** `type:art`, `type:content`, `type:balance`, `area:units`, `needs:build-verification`

**Phase:** Not tied to a specific roadmap phase — direct player-reported feedback on a Phase 5 unit.

**Definition of done:** Art and speed changes are done and match this description. The C# trait compiles, the mod loads with `--check-yaml`/`--check-missing-sprites` passing, and a real skirmish confirms Scrap actually appears and gets collected after a unit dies — **not yet met**, pending a real local build per `docs/PLAYTESTING.md`.

---

### 87. Issue #86's unverified caveat came true: `SpawnsResourceOnDeath` crashed a real alpha30 match — FIXED, plus a decay timer on the drop

**Problem:** Reported from an actual Windows alpha30 playtest on Climax (by Wippie), with a full crash log:

```
Exception of type `System.IO.InvalidDataException`: Tileset 'TEMPERAT' lacks terrain type 'Scrap'
   at OpenRA.Mods.Common.Terrain.DefaultTerrain.GetTerrainIndex(String type)
   at OpenRA.Mods.Common.Traits.ResourceLayer.CreateResourceCell(String resourceType, CPos cell, Int32 density)
   at OpenRA.Mods.Common.Traits.ResourceLayer.AddResource(String resourceType, CPos cell, Byte amount)
   at OpenRA.Mods.Sungrid.Economy.SpawnsResourceOnDeath.OpenRA.Mods.Common.Traits.INotifyKilled.Killed(Actor self, AttackInfo e)
```

**Root cause — pre-existing, latent, and older than issue #86.** `mods/sungrid/rules/world.yaml`'s `ResourceLayer.ResourceTypes.Scrap` (and `EditorResourceLayer`'s matching copy) has always declared `TerrainType: Scrap`, but **no tileset ever defined a `TerrainType@Scrap` block** — `temperat.yaml`/`desert.yaml`/`snow.yaml`/`interior.yaml` only ever had `TerrainType@Ore`/`TerrainType@Gems`. `ResourceLayer.CreateResourceCell` calls `Map.Rules.TerrainInfo.GetTerrainIndex(resourceInfo.TerrainType)`, which throws if the name isn't registered for the map's tileset. This path is only exercised when a Scrap resource cell is actually *created* — at world-load (for a map with Scrap already painted) or via `IResourceLayer.AddResource`. Per issue #5, **no shipped map has ever had Scrap painted**, so this path had literally never run in this mod's history until issue #86's `SpawnsResourceOnDeath` became the first thing to ever call `AddResource("Scrap", ...)` in a live game. `CanAddResource` (which the trait checks first) doesn't call `GetTerrainIndex` at all — it only reads the cell's *existing* terrain — so it happily returned true and let the doomed `AddResource` call through. Not a bug in the new trait's logic; the trait was the first code path exercising a gap that had existed since issue #5.

**Fix:** Added `TerrainType@Scrap` to all four tilesets (`mods/sungrid/tilesets/{temperat,desert,snow,interior}.yaml`), mirroring the existing `TerrainType@Ore`/`TerrainType@Gems` blocks exactly (`TargetTypes: Ground`, `AcceptsSmudgeType: Crater, Scorch`, `RestrictPlayerColor: true`), with a new minimap `Color: 705A4A` — a rust-tinted gray distinct from Ore's tan (`948060`) and Gems' purple (`8470FF`), matching the `LEGACY_GRAY`/`RUST` tones the Scrap sprite art already uses (`mods/sungrid/bits/gen_concept_art.py`). This also unblocks issue #5's still-open "hand-paint Scrap in the map editor" follow-up, which depended on the exact same terrain type and would have hit the identical crash from the Editor.

**Also requested in the same report: dropped Scrap needs a lifetime.** `SpawnsResourceOnDeath` as shipped in issue #86 had no decay at all — a drop sat forever exactly like map-painted Scrap, which on reflection is a real balance problem the crash report caught in passing: repeated fighting at one chokepoint would otherwise slowly build a permanent, ever-growing resource patch out of battle debris, which was never the intent (a *temporary* battlefield bonus, not a new farmable node). Added `OpenRA.Mods.Sungrid/Economy/ResourceDecayManager.cs`, a small `ITick` trait on the `World` actor (registered in `mods/sungrid/rules/world.yaml` alongside `GridReserveController`) that tracks pending decays and calls `IResourceLayer.RemoveResource` once each one's timer elapses; `SpawnsResourceOnDeath` now calls `ResourceDecayManager.ScheduleDecay` right after adding its resource. Decay removes only that specific drop's own `Amount` — `RemoveResource` clamps at zero, so if a Hauler already collected some (or all) of it, the scheduled decay just no-ops down to whatever is left rather than double-subtracting. New `SpawnsResourceOnDeathInfo.DecayDelay` field, default **3750 ticks (150 seconds at Normal speed)** — reasoned from a 750-tick/30-second "just long enough for a nearby idle Hauler to notice and path over" baseline, times 5 per the player's explicit request, rather than a measured number. Set to 0 to disable decay entirely.

**Unverified, same standing caveat as issue #86:** no `dotnet`/engine build available in this sandbox. The tileset fix is a direct, mechanical copy of the already-working `Ore`/`Gems` pattern (low risk), but the new `ResourceDecayManager` trait is fresh C# in the same boat as `SpawnsResourceOnDeath` itself — written against the real pinned-engine `World.WorldTick`/`IResourceLayer` API, not compiled or run. Needs a real build and a real match (ideally one with actual combat deaths, not just a fresh boot) before this is trusted.

**Scope:** `mods/sungrid/tilesets/temperat.yaml`, `mods/sungrid/tilesets/desert.yaml`, `mods/sungrid/tilesets/snow.yaml`, `mods/sungrid/tilesets/interior.yaml`, `OpenRA.Mods.Sungrid/Economy/ResourceDecayManager.cs` (new), `OpenRA.Mods.Sungrid/Economy/SpawnsResourceOnDeath.cs`, `mods/sungrid/rules/world.yaml`, `docs/BACKLOG.md`.

**Verification:** Root cause confirmed directly from the reported stack trace and by reading `ResourceLayer.CreateResourceCell`/`DefaultTerrain.GetTerrainIndex` at the pinned `ENGINE_VERSION` commit — not guessed. Tileset fix cross-checked byte-for-byte against the existing `Ore`/`Gems` blocks in the same files. `ResourceDecayManager` cross-checked against `World.cs`'s real `WorldTick` property and the `ITick`/`TraitLocation`/`SystemActors` usage already proven to compile in this same project's own `GridReserveController`. No `--check-yaml`, no build, no live match — same limitation as issue #86.

**Labels:** `type:bug`, `type:balance`, `area:units`, `needs:build-verification`

**Phase:** Not tied to a specific roadmap phase — hotfix for a live-reported crash, follow-up to issue #86.

**Definition of done:** The crash no longer reproduces, and dropped Scrap disappears after `DecayDelay` if uncollected — **not yet met**, pending a real local build and a match with actual unit deaths, same as issue #86.

---

### 88. Issue #86's art regen silently regressed the Hauler Drone's build-menu cameo — FIXED

**Problem:** Player feedback after issue #86 shipped: "bring back the menu item graphic we had before, it was much nicer." Comparing the shipped `sghauicon.png` against its pre-#86 committed version showed a real regression — the rich photographic cameo (a cropped, cover-fitted photo of the six-wheel scrap rover from `docs/concept-art/cameo-sources/desert_base2.png`, issue #45) had been replaced by the flat, procedurally-drawn top-down icon `gen_concept_art.py`'s `make_icon(sghau_draw, ...)` produces.

**Root cause:** `gen_concept_art.py` still contains its own `make_icon(sghau_draw, ...)` call writing `sghauicon.png` — a leftover from before issue #45 gave `sghau` (along with the rest of the roster in `gen_photo_cameos.py`'s `CROPS` table) a photographic cameo instead. `gen_photo_cameos.py`'s own module docstring says as much: it overrides only the `*icon.png` files for the actors in `CROPS`, and is meant to run *after* `gen_concept_art.py` each time. Issue #86 only re-ran `gen_concept_art.py` (to pick up the `sghau_draw`/`_sghau_wheel` highlight and bed-rim edits) and never re-ran `gen_photo_cameos.py` afterward, so the stale procedural icon call clobbered the photographic cameo on disk. Not a bug in either generator's own logic — a missed step in the two-script regen order that has no automated check.

**Fix:** Re-ran `gen_photo_cameos.py`. Confirmed its output is otherwise fully deterministic — all 18 other actors in `CROPS` regenerated byte-identical, only `sghauicon.png` changed, and the restored file hashes identical to the version committed before issue #86. Added a comment directly above the `make_icon(sghau_draw, ...)` call in `gen_concept_art.py` naming `gen_photo_cameos.py` as the actual source of truth for this file and calling out that this exact mistake already happened once, so a future `sghau_draw` edit doesn't repeat it.

**Scope:** `mods/sungrid/bits/sghauicon.png` (reverted to its pre-#86 bytes), `mods/sungrid/bits/gen_concept_art.py` (comment only), `docs/BACKLOG.md`.

**Verification:** Diffed old vs. regressed cameo visually (10x nearest-neighbour scale, side by side) to confirm the player's report before touching anything. Confirmed the fix via SHA-256: the re-generated `sghauicon.png` is byte-identical to the pre-#86 committed version. No engine/build involved — this is a pure asset-pipeline fix, nothing C#-related, so none of the standing "unverified" caveats apply.

**Labels:** `type:art`, `area:units`, `area:tooling`

**Phase:** Not tied to a specific roadmap phase — direct follow-up to issue #86's player feedback.

**Definition of done:** Met — the shipped cameo is confirmed byte-identical to the version the player said was nicer, and the regen-order footgun is now commented at the call site that caused it.

---

### 89. Hauler Drone still not collecting wreck-triggered Scrap — root cause found, fixed; a second reported symptom (units firing on Scrap) still open

**Problem:** Direct player feedback after issues #86/#87 shipped: dropped Scrap still isn't being collected by the Hauler Drone, and the player also reports their own units "won't stop attacking" Scrap piles.

**(1) Collection — root cause found and fixed.** `SGHAU`'s `Harvester.SearchFromProcRadius` was `15`, copy-pasted from `HARV`'s own Ore tuning in `mods/sungrid/rules/vehicles.yaml`. Read `FindAndDeliverResources.ClosestHarvestablePos` and `Harvester.cs` directly from the pinned `ENGINE_VERSION` source to confirm what this field actually means: whenever a Hauler has no `lastHarvestedCell` yet (fresh off a delivery, or has never harvested), its search is centered on **the Depot's dock position**, not on the Hauler itself, within `SearchFromProcRadius` cells. That's the right assumption for Ore, which is deliberately placed near a Refinery — but `SpawnsResourceOnDeath` (issue #86) drops Scrap wherever a unit dies, which on any real match is routinely far outside 15 cells of the Recycling Depot. `ClosestHarvestablePos` simply never looked there: `LastSearchFailed` came back true and the Hauler sat idle, exactly matching the report. Fixed by raising `SGHAU.Harvester.SearchFromProcRadius` 15 → **50**, reasoned from typical competitive OpenRA map base-to-frontline distances (not measured against this mod's own 75 maps). `SearchFromHarvesterRadius` (8, the smaller radius used once a Hauler already has a `lastHarvestedCell`) is unchanged — that governs mopping up a local cluster once it's already out collecting, which isn't what was broken.

**(2) "My units won't stop attacking them" — investigated, no code-level cause found yet.** Checked the mechanisms that could make this literally true: resource-layer cells (`Scrap`, `Ore`, `Gems` alike) are terrain, not actors, and have no `Targetable`/`Health` — the game engine has no path for a weapon to "attack" one directly. The obvious other suspect, the dead unit's own husk sitting where it dropped Scrap, is explicitly `^Husk`/`^HelicopterHusk`/`^PlaneHusk: Targetable: TargetTypes: ..., NoAutoTarget` plus (for ground husks) `RequiresForceFire: true` in `mods/sungrid/rules/defaults.yaml` — `AutoTarget` is supposed to skip these entirely; nothing in issue #86/#87's changes touched husk `Targetable`/`Health`. `HarvestResource.cs` (the Hauler's actual pickup activity) is fully generic over resource type, so nothing Scrap-specific there either. Without a live client to reproduce what's actually being clicked/targeted, this remains unconfirmed — asked the player for specifics (what exactly gets attacked: the wreck, a nearby enemy unit, or the bare ground) rather than guess at a fix blind.

**Unverified, same standing caveat as issues #86/#87:** no `dotnet`/engine build in this sandbox. The `SearchFromProcRadius` change is a single YAML value with a well-understood, documented effect (cross-checked against the real `HarvesterInfo`/`FindAndDeliverResources` source), so it's lower-risk than the C# in #86/#87, but still not run.

**Scope:** `mods/sungrid/rules/vehicles.yaml` (`SGHAU.Harvester.SearchFromProcRadius`), `docs/BACKLOG.md`.

**Verification:** Root cause for (1) confirmed by reading `Harvester.cs` and `FindAndDeliverResources.cs` at the pinned `ENGINE_VERSION` commit rather than assumed — `SearchFromProcRadius`'s doc comment ("Initial search radius (in cells) from the refinery that created us") and `ClosestHarvestablePos`'s actual search-origin logic (`dockPos` when `lastHarvestedCell` is null) both directly support the diagnosis. (2) investigated against the real `Targetable`/husk rules in this repo and ruled out the mechanisms checked; not yet confirmed against a live report of what's actually happening.

**Labels:** `type:bug`, `type:balance`, `area:units`, `needs:build-verification`, `needs:info`

**Phase:** Not tied to a specific roadmap phase — hotfix/follow-up to issue #86.

**Definition of done:** (1) Met for the radius fix, pending a real build/match to confirm distant Scrap now actually gets collected. (2) Not met — needs the player's account of what's being attacked before a fix can be targeted.

---

### 90. Root cause found for issue #89's second symptom: drones kept firing on a wreck for several seconds after killing it — engine-level fix, not a mod-rules fix

**Problem:** Follow-up detail on issue #89's "units won't stop attacking Scrap" report, gathered over several rounds of clarification: it was specifically **airborne drones** (SGDRO/SGDRS), **in clear sight** of the target the whole time, that kept landing **real projectile hits** on an enemy tank's wreck for **several seconds** after killing it — not heavily-damaged-but-alive units (confirmed separately as expected/intended), not just the wreck's own decorative burning VFX (confirmed real incoming fire), and not a fog-of-war/stale-`FrozenActor` case (confirmed clear sight throughout, which ruled out my first theory).

**Investigation.** Read the real engine source at the pinned `ENGINE_VERSION` commit end-to-end for every layer that could let this happen: `AutoTarget.ChooseTarget` (target *acquisition* — correctly excludes `NoAutoTarget`/`RequiresForceFire` targets via `AutoTargetPriority.InvalidTargets` and `ChooseArmamentsForTarget`), `AttackBase.ChooseArmamentsForTarget` (re-checks `Target.RequiresForceFire` on every call, not just at acquisition), `Attack.cs` and `AttackFollow.cs`'s `Tick()` methods (both re-validate `target.IsValidFor(self)` every tick for non-aircraft units), and `Target.cs`/`TargetExtensions.Recalculate` (a dead actor's `Target.Type` correctly becomes `Invalid`, and confirmed via a real `ReplacedByActor` search across `OpenRA/OpenRA` that this is *not* a capture/transform-in-place case — husk spawning creates a genuinely new, unrelated actor, so that mechanism doesn't apply here). All of this held up and does not explain the report for ground-based `AttackFollow` attackers.

The drones use a different trait, `AttackAircraft` (`AttackType: Hover`, `mods/sungrid/rules/aircraft.yaml`), whose activity is `FlyAttack` (`OpenRA.Mods.Common/Activities/Air/FlyAttack.cs`), not the plain `Attack`/`AttackFollow.AttackActivity` used by ground units. `FlyAttack.Tick()` calls `target.Recalculate(...)`, which correctly returns `TargetType.Invalid` once the target actually dies (as opposed to `targetIsHiddenActor = true` for a merely-fogged target) — but the method's *only* early-exit for a dead/gone target is `if (useLastVisibleTarget && !lastVisibleTarget.IsValidFor(self)) return true;`, and `lastVisibleTarget` is captured as a `Target.FromTargetPositions(...)` — a **Terrain-type** `Target`. `Target.IsValidFor` for `TargetType.Terrain` unconditionally returns `true` (see `Target.cs`), regardless of whether anything is actually still at that position. So this early-exit never fires, and the activity falls through into its movement/orbit logic treating the dead target's last cell as a legitimate place to keep closing on and hovering over. For the two other `AttackType`s (`Strafe`/`Default`), that logic hands off to `StrafeAttackRun`/`FlyAttackRun`, which *do* each carry their own "target died, cancel" check — but `AttackType: Hover` (what both drones use) never reaches either of those, so nothing in the Hover path stops it.

**Fix — `engine-patch/461c7c7-flyattack-dead-target-pursuit`** (built on the currently-pinned commit, per this repo's engine-patch workflow — see `CLAUDE.md`'s "Engine version pinning" section): added an explicit bail-out in `FlyAttack.Tick()` immediately after `Recalculate()`, before `lastVisibleTarget` or any movement logic is touched — `if (target.Type == TargetType.Invalid && !targetIsHiddenActor) return true;`. This mirrors the exact same "target died while visible, cancel" idiom `FlyAttackRun.Tick()` and `StrafeAttackRun.Tick()` already use elsewhere in this same file, just applied to the one attack type (Hover) that was missing it. `mod.config`'s `ENGINE_VERSION`/`AUTOMATIC_ENGINE_SOURCE` re-pinned to this new patch commit (`a15f0804bc3050dc14cc6c74ea7bfc370d778f75`) in the same PR as this backlog entry, following the documented process (an `engine-patch/*` branch carrying the fix, never merged into `main`; only the `mod.config` bump goes through normal review).

**What this does *not* explain, and is flagged rather than asserted as complete:** the confirmed mechanism stops the aircraft from continuing to *approach and hover over* a dead target's position. It doesn't, by itself, prove exactly why weapons kept *firing* during that lingering hover — the most likely account is that hovering directly over/near an active kill site, a drone's normal `OpportunityFire` (`AttackFollow.Info.OpportunityFire`) legitimately re-acquires some *other*, still-alive nearby enemy through the ordinary (correctly-filtered) `AutoTarget.ScanForTarget` path, and the resulting shots land close enough to the wreck to look like the wreck itself is still being hit in a chaotic firefight. This is consistent with everything confirmed above (no separate bug needed to explain the "real projectiles" detail) but is reasoned, not proven by a live repro.

**Unverified — same standing caveat as issues #86/#87/#89, doubled:** this is now an *engine* patch, not mod YAML/rules, and this sandbox cannot compile or run either. Needs a real local build (`docs/PLAYTESTING.md`) with a drone killing a ground unit in clear sight to confirm both that the pursuit stops and that this actually resolves the reported sustained fire.

**Scope:** `mod.config` (`ENGINE_VERSION`), `docs/BACKLOG.md`, `CHANGELOG.md`. The actual code change lives on `engine-patch/461c7c7-flyattack-dead-target-pursuit` (`OpenRA.Mods.Common/Activities/Air/FlyAttack.cs`), per this repo's engine-patch convention — not in this PR's own diff.

**Verification:** Root cause traced through real engine source at the pinned commit across seven files (`AutoTarget.cs`, `AttackBase.cs`, `Attack.cs`, `AttackFollow.cs`, `Target.cs`, `TargetExtensions.cs`, `FlyAttack.cs`), cross-referencing against `OpenRA/OpenRA`'s upstream history (not just this fork) to rule out the `ReplacedByActor` capture/transform mechanism. The fix's shape is directly modeled on this same file's own established pattern for the other two attack types. Not compiled; no engine build in this environment.

**Labels:** `type:bug`, `area:engine`, `needs:build-verification`

**Phase:** Not tied to a specific roadmap phase — hotfix, follow-up to issue #89.

**Definition of done:** Not yet met — pending a real local build confirming a Hover-type drone disengages immediately on a kill instead of lingering and firing for several more seconds.

---

### 91. Scrap has always visually rendered as Ore — placeholder sequence aliasing, never noticed until Scrap started actually appearing in matches

**Problem:** Player feedback while chasing issue #89: "it looks like a destroyed enemy tank now turns into ore." Correct observation — `mods/sungrid/sequences/misc.yaml`'s `scrap01`..`scrap04` sequence entries (referenced by `world.yaml`'s `ResourceRenderer.ResourceTypes.Scrap.Sequences`) were literally aliased to `gold01.tem`..`gold04.tem`, i.e. Ore's own stock sprite files, `TilesetFilenames` and all. A Scrap pile has never had its own art — it has rendered as ordinary gold nuggets since the day Scrap was first defined (issue #5).

**Root cause, and why nobody caught it sooner:** same story as issue #87's tileset gap — per issue #5/#87, **no map has ever had Scrap painted on it**, so this placeholder had zero live exposure until issue #86's `SpawnsResourceOnDeath` became the first thing to ever place Scrap on a real map. The moment it started actually appearing, it was immediately, correctly recognized as "that's just ore." This does **not** affect which unit can actually collect it — `Harvester.CanHarvestCell` matches on the resource's internal type string ("Scrap"), not its sprite, and `HARV`'s `Harvester.Resources: Ore, Gems` still doesn't list Scrap — but the visual identity gap made that mechanical distinction impossible to see and reasonably led to "why do we even need a separate Hauler Drone if this is just Ore."

**Fix:** New `scrap_pile_draw()` in `mods/sungrid/bits/gen_concept_art.py` — four escalating density tiers (matching Ore/Gems' own low-to-high sequence progression) of a flat, top-down heap of salvaged plate metal, a pipe, and a gear, native 24×24 to match the classic RA resource-tile footprint. Indexed on the stock player palette per this repo's in-world-sprite convention, deliberately avoiding gold/amber tones so nothing lands on the team-color remap ramp by mistake (a resource pile has no owner). Wrote real `scrap01.png`..`scrap04.png` PngSheets and repointed `misc.yaml`'s `scrap01`..`scrap04` entries at them instead of `gold01`..`04.tem`, dropping the now-unneeded `TilesetFilenames` overrides (one generated image works across every tileset, unlike the classic per-tileset stock assets it replaced).

**Verification:** Re-ran the full `gen_concept_art.py`; the only unexpected diff was the pre-existing `make_icon` cameo-encoding non-determinism already documented in issue #86 (confirmed again here: every changed `*icon.png` belongs to an actor in `gen_photo_cameos.py`'s `CROPS` table, so none of them are what actually ships — reverted those and re-ran `gen_photo_cameos.py`, which reproduced the committed photographic cameos byte-for-byte). Final diff scoped to `gen_concept_art.py`, `misc.yaml`, and the four new `scrap0N.png` files. Rendered and visually compared all four density tiers at 10x scale — reads as a distinct metal-scrap silhouette (gear, plates, pipe) at every tier, nothing resembling Ore's nuggets or Gems' crystals. No engine build available to confirm in a live client (`--check-yaml`/`--png-sheet-export` would normally verify a resource sequence resolves correctly, per the "What can and can't be verified" section of `CLAUDE.md`).

**Scope:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/scrap01.png` (new), `mods/sungrid/bits/scrap02.png` (new), `mods/sungrid/bits/scrap03.png` (new), `mods/sungrid/bits/scrap04.png` (new), `mods/sungrid/sequences/misc.yaml`, `docs/BACKLOG.md`.

**Labels:** `type:art`, `area:units`, `needs:build-verification`

**Phase:** Not tied to a specific roadmap phase — direct follow-up to issue #89's player feedback.

**Definition of done:** Art and sequence rewiring done and scoped as described — **not yet fully met**, pending `--check-yaml`/`--png-sheet-export` or a live client confirming the new sequences actually load and render (same standing limitation as every other asset pass in this repo's history).

---

### 92. Grid Lockdown countdown missing from the observer standings HUD - FIXED

**Player feedback:** "grid mode timer does not show up in hud (final timer)."

**Root cause.** Issue #76 added `GridReserveController.LockdownTicksRemaining(player)` and wired it into `GridReserveHudLogic` so the *local player's own* Reserve bar swaps to a "GRID LOCKDOWN — Ns" countdown once that player is holding Lockdown. It was never wired into the other consumer of the same controller, `GridReserveStandingsLogic` (`Container@GRID_RESERVE_STANDINGS` in `ingame-observer.yaml`) — the per-row `AMOUNT` label there kept formatting `TotalReserve / Target` unconditionally, even for a player actively holding the countdown. An observer, or a player who dropped to spectating via `MissionObjectives.EarlyGameOver`, had no on-screen way to see the one timer that actually decides the match - exactly the scenario `GridReserveStandingsLogic`'s own `[Desc]` calls out as its purpose ("end-of-match Reserve scoreboard regardless of which victory condition ended the game").

**Fix, in `OpenRA.Mods.Sungrid/GridReserve/GridReserveStandingsLogic.cs`:** added the same `[FluentReference("seconds")] const string LockdownText = "label-grid-reserve-hud-lockdown.text"` and a local `SecondsRemaining` helper `GridReserveHudLogic` already uses, and changed each row's `AMOUNT` label to check `controller.LockdownTicksRemaining(player)` first, falling back to the current/target format only when that player isn't holding Lockdown. Also colors the row `LimeGreen` while `manager.LockdownEligible`, matching the player HUD's own label color. No fluent strings or chrome YAML changed - both widgets now share the exact same countdown text.

**Deliberately untouched:** `GridReserveHudLogic` itself (already correct since issue #76), the `NAME`/`BAR` columns in the standings rows, and the Lockdown state machine in `GridReserveController` - this is a display-only fix consuming an already-correct value.

**Scope:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveStandingsLogic.cs`, `docs/GAME_MODES.md`, `CLAUDE.md`, `docs/BACKLOG.md`, `CHANGELOG.md`.

**Labels:** `type:bug`, `area:ui`, `needs:build-verification`

**Phase:** 4 follow-up.

**Definition of done:** Fix mirrors `GridReserveHudLogic`'s already-shipped, structurally identical pattern line-for-line, so the risk profile is low, but this repo cannot run a live client (see `CLAUDE.md`'s "What can and can't be verified" section) - a real match confirming the standings row actually swaps to the countdown text when a player reaches Lockdown is still outstanding.

---

### 93. AI opponents were reaching Grid Lockdown too soon - `BaseTargetPerPlayer` raised 15000 → 20000

**Player feedback:** "ai advances to grid victory too soon, increase grid mode limit."

**Fix, in `OpenRA.Mods.Sungrid/GridReserve/GridReserveManager.cs`:** `GridReserveManagerInfo.BaseTargetPerPlayer` raised from 15000 to 20000 (+33%). This is the one constant every player and bot's Reserve target is computed from (`Target = BaseTargetPerPlayer * activePlayers * (1000 - discount) / 1000`, see `docs/GAME_MODES.md`), and every stock/Grid Broker/Easy Grid Broker personality already sizes its Vault count off `GridReserveManager.Target` (issue #67) - so raising it is a global "the race takes longer" lever, not an AI-specific one. A 2-player Target moves from 30000 to 40000; the multi-Vault requirement noted in `docs/GAME_MODES.md` ("a single Vault can never reach even the cheapest Target") still holds at the new baseline.

**Deliberately untouched:** `TargetDiscountPerMillePerExtraPlayer`, `MinimapRevealPercent`, every `GridReserveVaultInfo`/`GridReserveControllerInfo` constant, and all AI `CoveragePercent`/`StartDelayTicks` tuning from issues #67-#85 - this pass only moves the target every one of those numbers is measured against, not any of the numbers themselves.

**Scope:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveManager.cs`, `docs/GAME_MODES.md`, `CLAUDE.md`, `docs/BACKLOG.md`, `CHANGELOG.md`.

**Labels:** `type:balance`, `area:economy`, `needs:playtest`

**Phase:** 4 follow-up.

**Definition of done:** Reasoning checked against `docs/GAME_MODES.md`'s own documented target formula and the "current shipped defaults" table (both updated to match) - not verified by a build, no engine is fetched in this environment, same caveat as every other Grid Reserve constant in this backlog. A follow-up playtest should confirm the new baseline actually slows an AI-vs-human race to a comfortable pace without making Grid Reserve feel unreachable in shorter matches.

---

### 94. Easy Grid Broker AI still never opened a second base - allowed one, kept it late

**Player feedback:** "let him additional bases later" - a follow-up to issue #85's further easing, asking that Easy Grid Broker AI be allowed to expand rather than staying permanently single-base, provided it still happens well after a new player would have finished their own opening.

**Fix, in `mods/sungrid/rules/ai.yaml`'s `McvExpansionManagerBotModule@easygridbroker`:**

- `AdditionalConstructionYardCount`: 0 → 1, so the personality can opportunistically build a second Construction Yard instead of never expanding at all (issue #69's original restriction). `MinimumConstructionYardCount` stays at 1 - a second base is now optional/opportunistic, not a maintained floor the way the other four personalities' `MinimumConstructionYardCount: 2` is.
- `BuildAdditionalMCVCashAmount`: added at 12000 (the engine default is 5000, which every other personality already uses unmodified, and is itself below the 7000-8000 `NewProductionCashThreshold` other personalities gate their own next-building decisions on - see issue #68). Setting this well above every other personality's comparable cash threshold means the expansion MCV only gets built once this bot is sitting on real spare cash, which its already-delayed War Factory (issue #82/#85) and late-starting, capped Reserve economy (issue #75/#85) push out well past when any other personality would expand.

**Deliberately untouched:** every `BuildingDelays`/`StartDelayTicks`/army-size constant from issues #69, #75, #82, #83, #85 - this pass only changes whether and how expensively a second base can happen, not this personality's existing pacing on everything else.

**Scope:** `mods/sungrid/rules/ai.yaml`, `docs/GAME_MODES.md`, `CLAUDE.md`, `docs/BACKLOG.md`, `CHANGELOG.md`.

**Labels:** `type:balance`, `area:ai`, `needs:playtest`

**Phase:** 4 follow-up.

**Definition of done:** Reasoning checked against `McvExpansionManagerBotModule`'s real engine fields (`AdditionalConstructionYardCount`, `BuildAdditionalMCVCashAmount`) read from the pinned `ENGINE_VERSION` commit's own source, and against this personality's existing tuning in `mods/sungrid/rules/ai.yaml` - not by a build, no engine is fetched in this environment, same caveat as every other AI-tuning entry here. A follow-up playtest should confirm the second base actually lands late enough to keep this personality easy, and that `BuildAdditionalMCVCashAmount: 12000` doesn't simply never trigger given this personality's already-capped economy.

---

### 95. Grid Lockdown countdown still invisible to an actively-playing local player - FIXED (third widget, same underlying gap as #92)

**Player feedback, after issue #92 merged:** "still no grid counter visible" - repeated verbatim after the observer-standings fix shipped, meaning the fix that landed didn't address what this player was actually looking at.

**Root cause.** Issue #92 fixed `GridReserveStandingsLogic` (the *observer* scoreboard). But `GridReserveHudLogic` (the *local player's own* HUD bar, wired correctly since issue #76) only ever reads `world.LocalPlayer`'s own `GridReserveManager`/`LockdownTicksRemaining` - never any opponent's. A player who is actively fighting (not spectating, and not tabbing to the observer standings screen mid-match) gets the local Lockdown countdown only when *they themselves* reach target. If it's the AI opponent racing to Lockdown instead - exactly the scenario in this player's other, related report ("ai advances to grid victory too soon") - the human player's own HUD keeps showing their own ordinary current/target numbers, with no on-screen sign at all that an opponent's countdown is running. The only signal was the one-time start/cancel broadcast (system text line + `Speech` cue), which issue #76's own reasoning already flagged as "easy to miss mid-match" - and here, it's the *only* signal, not just an easy-to-miss supplement to an on-screen countdown, because there is no on-screen countdown for anyone else's Lockdown on the HUD a fighting player is actually looking at.

**Fix, in `OpenRA.Mods.Sungrid/GridReserve/GridReserveHudLogic.cs`:** added an `EnemyInLockdown()` helper that scans every non-local, playable, non-NonCombatant player and returns whichever one is soonest to complete Lockdown (lowest `LockdownTicksRemaining`), or null. When the local player isn't themselves Lockdown-eligible, the HUD label now swaps to an "ENEMY LOCKDOWN — Ns" warning in `Color.OrangeRed` instead of the plain current/target readout, with a tooltip naming the opponent. Local-player-eligible still takes priority and displays exactly as before (issue #76) - this only fills the gap where nobody's countdown was shown at all. Two new fluent strings (`label-grid-reserve-hud-enemy-lockdown.text`/`.tooltip`) added alongside the existing ones in `mods/sungrid/fluent/chrome.ftl`.

**Why this leaks nothing new:** the initial Lockdown start/cancel broadcast is already unconditionally sent to every player regardless of visibility or distance (see `docs/GAME_MODES.md`'s Core Rule 4 and the "unconditionally visible/audible to every player, not just the affected one" note on `GridReserveController.Broadcast`) - this fix just makes that same already-shared information checkable at a glance on the HUD instead of a one-time line a player mid-fight can easily miss, exactly like issues #76 and #92 already did for the affected player's own bar and the observer scoreboard respectively.

**Deliberately untouched:** `GridReserveStandingsLogic` (already correct since #92), the Lockdown state machine itself, and the priority given to the local player's own countdown when they are the one eligible.

**Scope:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveHudLogic.cs`, `mods/sungrid/fluent/chrome.ftl`, `docs/GAME_MODES.md`, `CLAUDE.md`, `docs/BACKLOG.md`, `CHANGELOG.md`.

**Labels:** `type:bug`, `area:ui`, `needs:build-verification`

**Phase:** 4 follow-up.

**Definition of done:** Fix follows the exact same shape as the already-shipped #76/#92 countdown swaps, just scanning every opponent instead of one fixed player - not verified by a live client, same standing limitation as every UI change in this backlog. A follow-up playtest should confirm the warning actually appears when an AI opponent reaches Lockdown while the human is still playing (not spectating), and that it clears correctly once that opponent's Lockdown cancels or completes.

---

### 96. Easy Grid Broker AI's second base and War Factory still arrived too fast after issues #85/#94

**Player feedback, after issue #94 merged:** "easy grid mode AI builds additional bases way too fast still, delay weapons factory (for tanks) even more."

**Fix, both in `mods/sungrid/rules/ai.yaml`'s `easygridbroker` personality:**

- `BaseBuilderBotModule@easygridbroker.BuildingDelays.weap`: 5000 → 7000 (issue #85's value wasn't enough on its own, per this report).
- `McvExpansionManagerBotModule@easygridbroker.BuildAdditionalMCVCashAmount`: 12000 → 25000 (issue #94's value let the second base arrive too quickly once this personality's capped economy started piling up spare cash).

**Deliberately untouched:** `AdditionalConstructionYardCount` stays at 1 (issue #94 already established that a second base should be *possible*, just late - this pass only pushes the timing further, not the permission itself), and every other `BuildingDelays`/`StartDelayTicks`/army-size constant from issues #69, #75, #82, #83, #85.

**Scope:** `mods/sungrid/rules/ai.yaml`, `docs/GAME_MODES.md`, `CLAUDE.md`, `docs/BACKLOG.md`, `CHANGELOG.md`.

**Labels:** `type:balance`, `area:ai`, `needs:playtest`

**Phase:** 4 follow-up.

**Definition of done:** Reasoning checked against this personality's existing tuning history (issues #69, #82, #85, #94) for consistent magnitude - not by a build, no engine is fetched in this environment, same caveat as every other AI-tuning entry here. Given this is the second round of "still too fast" feedback on the same two knobs, a follow-up playtest confirming the actual real-time arrival of the War Factory and second base matters more here than for most entries in this backlog - if it's still too fast, the next fix should probably measure real games rather than reason from these constants again.

### 97. Hauler Drone still walks into live combat and dies - speed re-tune, a delayed Scrap spawn, and self-repair

**Player feedback:** "Make hauler drone even faster - I can see it working but its always coming directly into
combat and gets destroyed too quickly. Maybe there is a chance we delay it going after scraps too?"

Second round of the same report issue #86 already answered with `Speed` 72 -> 100, so speed alone was clearly
not the whole problem. The "walks into combat" half is structural rather than a tuning slip, and worth stating
plainly because the two previous fixes each made it worse without anyone noticing:

- `SpawnsResourceOnDeath` (issue #86) drops Scrap **at the cell where something died** - which is, by
  definition, wherever the fighting is.
- Issue #89 then raised `SearchFromProcRadius` 15 -> 50 because drops were sitting uncollected. That was the
  right fix for collection, but it simultaneously handed an idle Hauler a 50-cell leash running straight to
  the front line.

So the mode was, in effect, paying the player to send an unarmed 22000-HP Light-armor unit into every
engagement the moment it ended - or, more often, before it ended.

**Fix, three parts:**

- **`mods/sungrid/rules/vehicles.yaml`, `SGHAU.Mobile.Speed`: 100 -> 128.** APC/`STNK` parity - nothing with a
  turret and treads catches it now. Left below `JEEP` (164) on purpose, for the same reason issue #86 did:
  building #3's "Likely counters" line in `docs/BUILDINGS.md` makes harassing this unit while it's out
  collecting an intended part of the mode's map pressure (Pillar 4, `docs/VISION.md`). `^Vehicle`'s
  `SpeedMultiplier@DRONEBAY` takes it to 147 near a Drone Bay - in its own territory only, and still short of
  a JEEP.
- **`ChangesHealth` added to `SGHAU`**, copied verbatim from `HARV` (`Step: 100`, `Delay: 25`,
  `StartIfBelow: 50`, `DamageCooldown: 500`). `SGHAU` had no self-repair at all, which reads as an asymmetry
  rather than a decision - the frailer of the two collectors was the one that couldn't heal. The
  `StartIfBelow`/`DamageCooldown` gates mean this recovers a unit *between* trips and does nothing whatsoever
  for one currently being shot at, so it doesn't touch the harassment counter either.
- **New `SpawnsResourceOnDeath.SpawnDelay`, default 750 ticks (30s).** The drop does not exist during this
  window, so the stock `Harvester` search cannot see it and cannot path to it. Same 750-tick "long enough for
  a nearby idle Hauler to notice and path over" unit issue #87 reasoned its decay timer from.

**Why the delay is mod-side and not an engine patch:** the alternative - teaching the Hauler to skip drops
near known enemies - lives in `Harvester`/`FindAndDeliverResources` target selection, which is engine code.
Per `CLAUDE.md`, an `engine-patch/*` branch is the expensive last resort, and withholding the resource gets
the same outcome from the mod side.

**Implementation:** reuses `ResourceDecayManager` rather than adding a trait. It was already a
`[TraitLocation(SystemActors.World)]` `ITick` carrying a pending-list-with-expiry-tick pattern and was already
registered in `rules/world.yaml`, so it grew a second list (`PendingSpawn` / `ScheduleSpawn`) beside the decay
one. Three details that are easy to get wrong:

- **The cell is chosen when the timer fires, not at death.** A cell that could take the drop 30 seconds ago
  may since be full or holding a different resource. The `Util.RandomWalk` selection was extracted into
  `SpawnsResourceOnDeath.ChooseCell` so the immediate and delayed paths cannot drift apart.
- **The decay clock starts at spawn, not at death**, so the hold-back isn't taken out of the 150s collection
  window. Total lifetime is now 30s + 150s.
- **`Killed()` falls through to the old immediate path if the world actor has no `ResourceDecayManager`**, so
  an unregistered trait degrades to pre-#97 behaviour instead of silently swallowing every drop. Decays are
  also walked before spawns in `Tick`, so a drop appearing this tick doesn't get its own freshly scheduled
  decay re-examined in the same pass.

**Deliberately not done:** `SearchFromProcRadius` stays at 50. Lowering it would resurrect issue #89 (drops
never collected at all). The 50-cell leash is the right answer for *collection*; the spawn delay is the right
answer for *timing*, and they're separate problems.

**Known limitation, recorded so the next report isn't a surprise:** a 30s delay decouples the Hauler from
short skirmishes. It does **not** help during a sustained multi-minute push at a fixed front - there, the
Scrap lands while the fight is still going and the Hauler will still drive into it. If that's the remaining
complaint after a playtest, the next lever really is engine-side target selection ("don't path within N cells
of a known enemy"), and it should be scoped as such rather than tuned for a third time.

**Scope:** `mods/sungrid/rules/vehicles.yaml`, `mods/sungrid/rules/defaults.yaml`,
`OpenRA.Mods.Sungrid/Economy/SpawnsResourceOnDeath.cs`, `OpenRA.Mods.Sungrid/Economy/ResourceDecayManager.cs`,
`docs/BUILDINGS.md`, `docs/BACKLOG.md`, `CHANGELOG.md`, `CLAUDE.md`.

**Labels:** `type:balance`, `area:units`, `area:economy`, `needs:playtest`

**Phase:** 4 follow-up.

**Definition of done:** Not met. Same standing caveat as issues #86/#87/#89 - no engine is fetched and there is
no `dotnet` in this environment, so neither C# file has ever been compiled, let alone played. The 128 and the
750 are reasoned from the engine's own constants and this mod's existing tuning, not measured. A playtest needs
to watch two specific things: (a) whether 30 seconds of invisible Scrap reads as "the feature stopped working"
rather than as deliberate cooling-off, and (b) whether the Hauler still arrives mid-fight during a sustained
push, which is the limitation above rather than a bug in this change.

### 98. Datacenter for AI: tooltip and two design docs describe behaviour it doesn't have

Found while answering a player's plain question - "AI data center: what is it actually capable of?" - which
turned out to be hard to answer from the docs because three separate places describe a building that no longer
exists. Text only; no rules change, no gameplay change.

- **`mods/sungrid/fluent/rules.ftl`, `actor-sgdai.description`:** claimed its income "stops outright under
  critical power". The rules disagree - `GrantConditionOnPowerState@STRAINED` has
  `ValidPowerStates: Low, Critical`, so it keeps paying 8/tick at Critical and never stops. Reworded to
  describe the real 20 -> 8 degradation. Note this is the *inverse* of the `SGCRY` fix the energy pass made
  deliberately: there, the silent Critical cliff to zero was the bug. Here the rules are right and the text was
  wrong, so the text moved.
- **`docs/BUILDINGS.md` entry #5:** the energy-rebalance sentence still asserted "its `DetectCloaked` cuts out
  entirely below Normal power", and the "Implementation complexity" bullet still listed `DetectCloaked` among
  the traits it composes. Detection moved to `SGSNS` in issue #77 - which the *later* sentence in the same
  paragraph already recorded, so the entry was contradicting itself. Both corrected, with a pointer to #77 so
  the history stays legible.
- **`docs/ENERGY_BALANCE.md`, the `SGDAI` table row:** same stale `DetectCloaked` claim, with no correction
  anywhere below it. Corrected the same way.

**Left alone deliberately:** the `DetectCloaked` mentions in `docs/BUILDINGS.md`'s audit-findings section
(T7 and the gap analysis around it) are a historical record of what was true *at the time of the audit*, and
reads correctly in that context.

**Also noted, not fixed here:** `SGDAI`'s `Targetable` list includes `SpyInfiltrate`, but the actor carries no
`InfiltrateFor*` trait, so a spy that reaches it accomplishes nothing. `SGCRY` has the same dead entry. That's
either a missing feature or two stale target types, and it wants a decision rather than a silent edit - left
open. Also still open from the earlier list: the `grid-normal`/`grid-strained` tiers have no visual cue, so a
player cannot tell the Datacenter has degraded.

**Scope:** `mods/sungrid/fluent/rules.ftl`, `docs/BUILDINGS.md`, `docs/ENERGY_BALANCE.md`, `docs/BACKLOG.md`,
`CHANGELOG.md`.

**Labels:** `type:docs`, `type:bug`, `area:ui`

**Phase:** 6 follow-up.

**Definition of done:** Met for the text itself - each claim was checked against the actual trait definition in
`mods/sungrid/rules/structures.yaml` rather than against the other docs. `./utility.sh --check-yaml` should
still pass (the fluent change touches no `FluentReference` key, only a description body).

### 99. alpha34 shipped without a Windows installer - `fetch-engine.sh` reported success on a failed download

**Reported as:** "last feature seemed to have broken the win workflow" (the alpha34 release page carries only
`SungridProtocol-alpha34-x86_64.AppImage` and `SungridProtocol-alpha34.dmg`; the Windows installer is absent).

**Not what happened.** Issue #97/#98's merge (`d241ca0`) touched ten files - two `Economy/` C# traits, two rules
YAML files, `fluent/rules.ftl`, and five docs - and **none** of `fetch-engine.sh`, `mod.config`, `Makefile`,
`packaging/`, or `.github/workflows/`. `ENGINE_VERSION` is unchanged. The gameplay change is not implicated, and
reverting it would not have fixed the release. Recorded explicitly because the coincidence is a convincing one:
the release immediately following a feature merge is missing an artifact, and the obvious inference is wrong.

**What actually happened.** Run 33250850873's `Windows Installers` job failed in `make engine`:

```
Downloading engine...
[engine.zip]
  End-of-central-directory signature not found.  Either this file is not
  a zipfile, or it constitutes one disk of a multi-part archive.
rmdir: failed to remove './engine_temp': No such file or directory
rm: cannot remove './engine/OpenRA.Mods.Common/Lint/CheckFluentReferences.cs': No such file or directory
Compiling engine...
make[1]: *** No rule to make target 'version'.  Stop.
```

The engine archive download returned something that was not a zip. The Linux and macOS jobs, which fetch the
same URL at the same moment, both succeeded - so the download itself was a transient failure (three parallel
GitHub archive-by-SHA fetches of the same ~50MB zip; a rate-limit or error page is the likely body).

**The real defect is that `fetch-engine.sh` had no error handling at all downstream of the download**, which
turned a retryable blip into a failed release and a misleading log:

- `curl -s -L -o ... -O "${SOURCE}" || exit 3` - **no `-f`**. Without it curl writes the HTTP *error body* into
  `engine.zip` and exits **0**, so `|| exit 3` never fires. (The `-O` alongside `-o` is also contradictory and
  was inherited from the upstream Mod SDK.)
- `unzip -qql`, `unzip -qq`, `mv`, `rmdir` and the `rm` of the lint hack were all unchecked, so each failed in
  turn and execution continued.
- The script ended in an unconditional `exit 0`, so **`Makefile`'s own
  `@./fetch-engine.sh || (printf "Unable to continue without engine files\n"; exit 1)` guard was dead code.**
  The failure only surfaced one line later, as the engine's own make failing to find a `version` target.
- `rm "${ARCHIVE}"` deleted the evidence, so the CI log never showed what had been downloaded.
- The `wget` fallback used `-cq`; `-c` *resumes* a partial file, so a corrupt `engine.zip` left by an earlier
  failed run would be appended to rather than replaced, and could never recover on its own.

Reproduced locally by pointing `AUTOMATIC_ENGINE_SOURCE` at a 404: the pre-fix script emits the identical error
sequence, line for line, and **exits 0**.

**Fix, all in `fetch-engine.sh`:**

- `curl -sSfL` (drop the stray `-O`): `-f` makes HTTP errors real failures, `-S` keeps the error visible while
  `-s` still suppresses the progress meter. `wget` loses `-c`, and the archive is deleted before each attempt.
- Up to 4 attempts with a 5s/10s/15s backoff, since the failure this is written for is transient by nature.
  A genuinely wrong `ENGINE_VERSION` costs 30s before it reports - deliberate, and the message says to check it.
- `unzip -qqt` verifies the archive before anything trusts it: a 2xx response is not proof of a usable zip.
- Every extraction step (`REFNAME` non-empty, `mkdir`, `unzip`, `mv`) is checked and fails with a message naming
  what went wrong, cleaning up after itself so no half-made `engine/` is left behind.
- `make version` propagates its exit code instead of the unconditional `exit 0`; on failure `VERSION` is never
  written, and claiming success would leave the caller building against an engine due to be re-downloaded.
- The lint-hack `rm` becomes `rm -f`, since its absence was always tolerated and now needs saying out loud.

**Deliberately not done:** the three packaging jobs still fetch the archive concurrently. Staggering them, or
caching the engine between jobs, would reduce the chance of the transient recurring - but that is a workflow
change with its own failure modes, and the retry addresses the observed problem. Worth revisiting only if this
recurs after the retry is in place.

**Scope:** `fetch-engine.sh`, `docs/BACKLOG.md`, `CHANGELOG.md`, `CLAUDE.md`.

**Labels:** `type:bug`, `area:packaging`, `area:ci`

**Phase:** 4 follow-up.

**Definition of done:** Met, and unusually for this backlog it was verified by execution rather than reasoning.
Failure path: `make engine` against an unreachable archive now prints the 404, retries 4 times, and trips the
Makefile's `Unable to continue without engine files` guard (exit 2) instead of `No rule to make target 'version'`.
Happy path: a clean `make` fetches the real pinned engine and builds with 0 warnings / 0 errors; `make test`
(including CI's `TREAT_WARNINGS_AS_ERRORS=true`), `./utility.sh --check-yaml`, `make check-sdk-scripts` and
`make check-packaging-scripts` all pass. Both the `curl` and `wget` branches were exercised on both paths, as was
the poisoned-leftover-archive case. **Still unverified: that the alpha34 Windows job succeeds on a re-run** - that
needs the job actually re-run, and a re-run uses the `alpha34` tag, i.e. the *old* script; it should succeed
because the download failure was transient, but this fix only protects releases from `alpha35` onward.

### 100. Wind Turbine Array occupied as much base space as a Solar Array - footprint 2x2 → 1x1, sprite redrawn

**Reported as:** "make wind turbines smaller in space usage (otherwise they are too close to what solar panels
deliver already)."

**Confirmed, and the space was the only axis nobody had touched.** `SGWND` and `POWR` had the *same*
`Building` block - `Footprint: xx xx ==`, `Dimensions: 2,3` (a 2x2 building plus a bib row) - so a turbine cost
exactly as much base real estate as a Solar Array while supplying less power:

| | Cost | Power | Cells | power/cell | cr/power | HP | Armour |
|---|---|---|---|---|---|---|---|
| `POWR` Solar Array | 300 | +100 | 4 | 25 | 3.00 | 40000 | Wood |
| `SGWND` before | 250 | +70 | 4 | 17.5 | 3.57 | 30000 | Wood |
| `SGWND` after | 250 | +70 | **1** | **70** | 3.57 | 30000 | Wood |

The building's whole stated purpose (`docs/ENERGY_BALANCE.md`, `docs/BUILDINGS.md` #11) is "spread power out
instead of turtling one plant" - and every previous attempt to make that real moved *price* (400 → 250 in the
roster survey) or HP, i.e. axes where a Solar Array simply beats it. On the only axis that expresses
decentralisation in an RTS - how much of your base a thing eats - the two buildings were identical. Hence
"too close to what solar panels deliver already": correct, and price was never going to fix it.

**Fix, three coupled parts.** Cost and output are deliberately unchanged, so this is a straight buff; what pays
for the density is what already paid for it - 30000 HP (the lowest of any power building), Wood armour,
`ScalePowerWithHealth`, and `^DisabledByPowerOutage`.

1. `mods/sungrid/rules/structures.yaml`: `Building` → `Footprint: x` / `Dimensions: 1,1` (the
   `LocalCenterOffset: 0,-512,0` that compensated for the bib row goes with it), `Inherits@shape` →
   `^1x1Shape`, `Selectable.Bounds` 2048x2048 → 1024x1024 with `DecorationBounds: 1024, 2048, 0, -512` (the
   tower is much taller than its cell, so health bars clear the rotor - same split `SGREL` uses), and
   `WithBuildingBib` → `HasMinibib: True`.
2. `mods/sungrid/sequences/structures.yaml`: the `bib` sequence moves off `bib3.tem` (a 2-cell-wide apron)
   onto the `mbSILO` minibib tiles, which is what the mod's other 1x1 buildings (`SGVLT`, `SGSNS`,
   `RCYD`) already use.
3. `mods/sungrid/bits/gen_concept_art.py`: `sgwnd_draw` moves from the 2x3 art family (`FAM23`, 66x54) to the
   1x1 family (`SG1x1`, 40x36) and draws **one** turbine instead of two. Per CLAUDE.md's rule 10, this is a
   redraw and not a rescale - but because the frame lost half its *content* along with its size, every mark
   (cylindrical mast ramp, nacelle pod, foreshortened swept disc, per-blade streaks) stays at the pixel scale
   it was already drawn for. The mast is proportionally longer, since a lone tower needs it to read as a
   turbine rather than a radio mast, and the ground strip is kept inside one 24px cell rather than running the
   full 40px frame.

**No other file needed changing.** `mods/sungrid/rules/ai.yaml` references `sgwnd` in five `PowerTypes`, five
`BuildingFractions` and the `EnemyBaseBuildingTypes`/`ProtectionTypes` lists, all of which are actor-id lists
that say nothing about size; `BaseBuilderQueueManager` places by the actor's own footprint. No shipped map
places an `SGWND`, so nothing needed re-laying-out.

**Verification.** Re-running `gen_concept_art.py` then `gen_photo_cameos.py` leaves every other sprite in
`mods/sungrid/bits/` byte-identical (the standing regression check) - only `sgwnd.png` and `sgwndmake.png`
change. `sgwnd.png` is 2 frames of 40x36 and `sgwndmake.png` 9, matching `sgrel.png`'s layout exactly, and the
build-up derives from the new idle frame as `make_frames()` always did. Review render:
`docs/concept-art/issue100-wind-turbine-1x1.png` (before/after over a 24px cell grid, Solar Array for scale,
idle/damaged beside the Relay, both build-ups). **Not verified in a live client** - no engine build is
available in this environment, so `./utility.sh --check-yaml` / `--check-missing-sprites` could not be run
here; CI runs them.

**Raised in the same conversation, deliberately not acted on: is `SGREL` redundant now that it is not the only
1x1 power building?** Answered in `docs/ENERGY_BALANCE.md` ("Is the Relay redundant now?"). Short version: not
for the Consortium, which cannot build turbines at all and for which the Relay remains its only compact power
and its only blackout-proof power; genuinely narrower for the Assembly, which can now get more power per cell,
cheaper and a tech tier earlier, and buys durability rather than density with the extra 150 Credits. The two
open options if playtest shows the Assembly never reaching for one are to gate the Relay `~structures.allies`
(mirroring the turbine's Assembly gate, one 1x1 power building per faction) or to leave both. Deleting it is
the option not worth taking.

### 101. Smart Grid Relay gated to the Consortium - one 1x1 power building per faction

**Raised as:** "so both sides now got an exclusive 1x1 energy building (wind vs smart grid relay) is that
correct?" - a question about issue #100's result, and the answer was **no**.

**What was actually true.** `SGWND` is `anypower, ~structures.soviet, ~techlevel.low`; `SGREL` was
`anypower, ~techlevel.medium`, with **no faction gate at all**. So after issue #100 shrank the turbine to one
cell, the Assembly had *two* 1x1 power buildings and the Consortium had *one* - and the Assembly's second one
was cheaper (250 vs 400), higher-output (+70 vs +60) and a tech tier earlier. The Relay's remaining case for
an Assembly player was durability alone: 50000 HP behind Heavy armour against 30000 behind Wood, full output
at any health where a damaged turbine bleeds it, and immunity to the infiltration blackout.

This overlap was an accident of ordering, not a design. `SGREL` shipped in Phase 5 as a both-sides building;
the faction power lines (`SGWND` Assembly / `SGHYD` Consortium) arrived later in the energy rebalance pass,
and nobody revisited the Relay's prerequisites when they did.

**Fix.** `SGREL` gains `~structures.allies`, mirroring `SGWND`'s `~structures.soviet`. Each faction now owns
exactly one 1x1 power building, and each expresses that faction's declared power identity:

| | 1x1 power building | Cost | Power | Tier | HP / armour | Output under damage | Spy blackout |
|---|---|---|---|---|---|---|---|
| Assembly | `SGWND` Wind Turbine Array | 250 | +70 | low | 30000 / Wood | scales down | vulnerable |
| Consortium | `SGREL` Smart Grid Relay | 400 | +60 | medium | 50000 / Heavy | holds at full | immune |

Same shape as the pairing already at the large end of the roster (`SGWND` decentralised-and-fragile against
`SGHYD` hardened-and-central), which is the argument for doing it this way rather than, say, equalising the
two buildings' stats.

**What this costs the Assembly, stated plainly.** It is a nerf, not just tidying. They lose the only power
source in the mod that a Spy infiltration cannot black out and that keeps full output while burning; their
answer to power denial is now quantity and rebuild speed (250 Credits at `~techlevel.low`) rather than a
hardened supply. Whether that trade is right is a playtest question - how often blackouts and sustained power
raids actually land. **The reversal is one token on one line** if it plays badly.

**Fluent.** `actor-sgrel`'s description gains the "Consortium power infrastructure." opener that `SGWND` and
`SGHYD` already use, and names the single-cell footprint, since a faction gate the player can't see is the
same legibility failure issue #79 recorded against this building's other hidden properties.

**No AI changes needed**, for the same reason issue #84's `AGUN`/`SAM` faction swap needed none: every
`BaseBuilderBotModule` personality's `PowerTypes` already lists `sgwnd` and `sgrel` together, and a bot only
builds what its own faction's prerequisites allow. Checked the same way for maps - no shipped map places an
`SGREL`.

**Not verified in a live client** (no engine build in this environment); CI runs `--check-yaml`. Shipped in
the same PR as issue #100, since it is the same design decision seen from the other side.

### 102. Shot-down drones released a pilot - and three more inherited-from-stock mismatches on the same actors

**Raised as:** "shot down drones release a pilot ground soldier. please make sure that drones release no
soldier, they are supposed to operate without a pilot sitting in there" - direct alpha35 playtest feedback,
in the same report that confirmed the mode plays end-to-end and that a win against Easy Grid Broker AI is
achievable.

**Root cause.** `SGDRO` (`rules/aircraft.yaml`) and `SGDRS` both `Inherits: ^Helicopter`, which chains
`^Helicopter` -> `^Plane` -> `^NeutralPlane`. `^NeutralPlane` (`rules/defaults.yaml:637`) carries:

```
EjectOnDeath:
    PilotActor: E1
    SuccessRate: 50
    EjectOnGround: false
    EjectInAir: true
    ChuteSound: chute1.aud
```

Neither drone removed it, so half of all airborne drone deaths parachuted a free `E1` rifleman onto the map.
That is a fiction break first - every fluent string for `SGDRO`, `SGDRS`, `SGDRN` and `SGDRA` describes
*autonomous* aircraft, and unmanned logistics is the Drone Bay's entire premise - and a small free-unit
economy leak second (a 350-Credit drone paying out infantry on a coin flip).

The fix is `-EjectOnDeath:`, not `SuccessRate: 0`. The precedent is eleven lines into the same file: `BADR`
already drops the trait exactly this way, and every other descendant that *keeps* it (`TRAN`, `HELI`,
`HIND`, `MH60`, `U2`, `MIG`, `YAK`) is crewed, which is why the trait stays on those and is untouched here.

**The husks were already clean** and needed no change: `SGDRO.Husk`/`SGDRS.Husk` inherit `^HelicopterHusk`
-> `^BasicHusk`, which carries no `EjectOnDeath`. There was never a second pilot from the crash. Both drones
also keep their `SpawnActorOnDeath` - a downed drone should still visibly fall and explode.

**Auditing the rest of that inheritance chain found three more of the same class.** The general bug is *a
Sungrid-original actor sitting on a stock RA `^` template that was written for Red Alert's units, not this
mod's* - either inheriting something that contradicts the actor, or silently missing something every stock
analogue has. Both directions were present:

1. **Both drones inherit `Voiced: VoiceSet: GenericVoice`** from `^NeutralPlane:653`. `GenericVoice`
   (`mods/sungrid/audio/voices.yaml`) is stock human crew - `await1, ready, report1, yessir1` on select,
   `ackno, affirm1, roger, ugotit` on order. Selecting an uncrewed drone answered "Yes sir!" in a soldier's
   voice. Same tell as the ejection: `BADR` and `U2` both already carry `-Voiced:`.
2. **`SGHAU` inherits `Voiced: VoiceSet: VehicleVoice`** from `^Vehicle:298` - a human driver reporting in,
   from something the fiction calls a Hauler Drone.
3. **Neither drone had *any* `AutoTarget` inherit.** Every other armed aircraft in the file does (`MIG`,
   `YAK`, `HELI`, `HIND`, `MH60`). Consequence: armed drones never returned fire, ignored attack-move and
   guard, and had no stance buttons - they only ever shot on an explicit order. Issue #24 armed both drones
   and its writeup never mentions `AutoTarget`, so this is an oversight, not a design decision.
4. **Neither Drone Bay had `^PrimaryBuilding`.** All eight other production buildings have it (`SPEN`,
   `SYRD`, `WEAP`, `HPAD`, `AFLD`, `BARR`, `KENN`, `TENT`), so a player with two Drone Bays had no way to
   choose which one produced.

**Fix.** `-EjectOnDeath:` and `-Voiced:` plus `Inherits@AUTOTARGET: ^AutoTargetGroundAssaultMove` on both
drones; `-Voiced:` on `SGHAU`; `Inherits@PRIMARY: ^PrimaryBuilding` on `SGDRN` and `SGDRA`. The ground
autotarget variant is deliberate - `DroneRocket` and `DroneRocket.Strike` both inherit `^AntiGroundMissile`,
so an air-capable inherit would promise targets the armament cannot engage.

**Accepted cost of the voice removal, stated plainly.** The drones and the Hauler now make no sound at all
on select or order. There is no drone voiceset in the mod to switch them to; authoring one is Phase 7 audio
work and is named as an explicit non-blocker in the new Beta gate (issue #104). Muting now was the owner's
call over waiting: a wrong voice is worse than no voice.

**One finding was rejected rather than fixed.** The same audit flagged `SGREL` as missing
`^DisabledByPowerOutage` and `ScalePowerWithHealth`, which every other power building in the mod carries.
That gap is **deliberate and already documented** - issue #79 raised it and issue #101 locked it into
`docs/ENERGY_BALANCE.md`'s comparison table ("Output under damage: holds at full", "Spy blackout: immune")
as the Consortium's declared power identity against the Assembly's cheap-and-fragile `SGWND`. Adding either
trait would have silently reversed a balance decision already made. Recorded here so the next sweep doesn't
re-raise it: **not every asymmetry with a stock analogue is a defect.**

**Flagged for playtest, not asserted:** the `AutoTarget` addition is the only change here with real balance
weight - drones become materially more active and will now engage on their own. If it plays badly, the
dial-back is one token: `^AutoTargetGroundAssaultMove` -> `^AutoTargetGround` drops assault-move engagement
while keeping return fire.

**Scope:** `mods/sungrid/rules/aircraft.yaml`, `mods/sungrid/rules/vehicles.yaml`,
`mods/sungrid/rules/structures.yaml`, plus docs.

**Labels:** `type:bug`, `type:content`, `area:units`

**Phase:** Not tied to a phase - correctness follow-up to issue #24.

**Definition of done:** Met for the rules. Verified locally by grep accounting (`EjectOnDeath` now appears
exactly four times across `rules/`: the `^NeutralPlane` definition and three removals) and by re-reading each
inheritance chain in `defaults.yaml` rather than trusting the audit that surfaced them - which is how the
`SGREL` false positive above was caught. **Not verified in a live client**: no engine build and no `dotnet`
in this environment, so `--check-yaml` could not run locally; CI's `make test` is the real check. The
player-side confirmation still wanted: shoot down several drones (no chute, no `E1`, husk still falls), shoot
down a `HELI`/`HIND` (a pilot *still* ejects, proving the removal didn't leak into the shared template),
select a drone and the Hauler (silence), leave a drone near an enemy (it returns fire), build two Drone Bays
(the primary toggle appears).

### 103. A Spy could infiltrate three Sungrid buildings for no effect whatsoever

**Raised as:** a follow-on finding from issue #102's inheritance audit, and the resolution of a call issue
#98 deliberately left open ("that's either a missing feature or two stale target types, and it wants a
decision rather than a silent edit - left open").

**Problem.** `SGCRY` (Cryptominer), `SGDAI` (Datacenter for AI) and `SGSHL` (Resilience Shelter) each listed
`SpyInfiltrate` in `Targetable.TargetTypes` while carrying **no `InfiltrateFor*` trait anywhere in the
block**, and inheriting none from `^Building`/`^ScienceBuilding`. A Spy that reached one was consumed and
accomplished nothing - the unit is spent, the player gets no effect and no feedback explaining why. Every
one of the fourteen stock buildings advertising `SpyInfiltrate` has a real effect behind it (`MSLO`, `SPEN`,
`SYRD`, `IRON`, `PDOX`, `DOME`, `ATEK`, `WEAP`, `PROC`, `HPAD`, `AFLD`, `BARR`, `TENT`, plus the power
buildings via `^DisabledByPowerOutage`). These three were the only exceptions in the mod.

This is the same bug class as issue #102 wearing different clothes: a capability advertised in the rules
with nothing behind it.

**Fix, decided per building rather than uniformly.**

- **`SGCRY`** gets `InfiltrateForCash` on `PROC`'s exact numbers (`Percentage: 50`, `PlayerExperience: 5`,
  `PlayerExperiencePercentage: 1`, `CreditsStolen` notification), `Types: SpyInfiltrate` only. It mines
  Credits; robbing it needs no explaining to a player. This also gives issue #77's complaint about the
  Cryptominer - a permanent, in-base, un-raidable income stream - an infiltration answer alongside the
  demolition one.
- **`SGDAI`** gets `InfiltrateForExploration` on `DOME`'s numbers instead. It is *also* a `CashTrickler`, so
  the same cash steal would have worked mechanically, but two identical effects waste the only real choice
  here; and stealing what a datacenter *knows* is the more obvious read. It also matches how the building
  was already thought of - issue #98 found both design docs wrongly claiming it had `DetectCloaked`, i.e.
  everyone had been treating it as an intel building. Note this is a small real buff to Spy play: the mod
  now has a second map-reveal target besides the Radar Dome.
- **`SGSHL` loses the target type entirely.** Unlike the other two it trickles no cash and holds no support
  power; its only asset is the `resilience-shelter` proximity aura, and no stock trait expresses "suppress
  an aura for N seconds". A bespoke `InfiltrateForCondition` trait in `OpenRA.Mods.Sungrid` would do it and
  was **considered and rejected** against `docs/ARCHITECTURE.md`'s data-driven-first rule - one building
  does not justify new C#, particularly C# that cannot be compiled in this environment. A Spy now correctly
  declines the target rather than walking in and dying for nothing. If the Shelter later warrants a real
  infiltration effect, that trait is the way to add it.

**Also found, deliberately not changed:** `RCYD` is the one storage building a Thief cannot rob. `PROC` and
`SILO` both carry `ThiefInfiltrate` in their `TargetTypes` alongside an `InfiltrateForCash`; `RCYD` carries
neither, despite `StoresPlayerResources: Capacity: 1000`. Kept as-is on the owner's call and written into
`docs/BUILDINGS.md` as a design property rather than left as an open finding: theft immunity offsets the fact
that Scrap income already depends on map control and on a fragile, unarmed Hauler in a way Ore income does
not. Reversing it is two lines against `SILO`'s template if a playtest disagrees.

**Scope:** `mods/sungrid/rules/structures.yaml`, `docs/BUILDINGS.md`.

**Labels:** `type:bug`, `type:balance`, `area:buildings`

**Phase:** 5 follow-up; resolves the open call in issue #98.

**Definition of done:** Met. Verified locally with a script that parses every top-level actor block in
`structures.yaml` and reports any `TargetTypes` containing `SpyInfiltrate` with no `InfiltrateFor*` in the
same block - it now reports none. **Not verified in a live client** (no engine build or `dotnet` here); CI's
`make test` is the check. Player-side confirmation wanted: a Spy into a Cryptominer steals credits, a Spy
into a Datacenter reveals the map, and a Spy no longer targets the Resilience Shelter.

### 104. "Beta ready" was never defined anywhere in the repo

**Raised as:** "this session aims to make sungrid protocol beta status ready" - which turned out to be
unanswerable as stated. Nothing in the repo said what beta *is*. `docs/ROADMAP.md` thinks in phases,
releases are numbered `alpha1`...`alpha35` with no stated finish line, and `CLAUDE.md`'s status table
describes progress without ever naming a bar. "Is it beta yet?" could only be answered by opinion, which
means it could never be answered the same way twice.

**Fix.** A new **Beta gate** section in `docs/ROADMAP.md`, sitting deliberately *outside* the phase plan,
cross-referenced from `CLAUDE.md`'s phase-status table.

**The key decision: beta is not "Phase 7 is done".** Phase 7 (unit sprites, voices, announcer, in-game
music) is by the roadmap's own admission the highest-volume item in the plan with no natural stopping point.
Gating a wider public test on it would mean never running one - and the whole point of beta is to get the
thing in front of people. So the bar is *feature-complete for the scope this project has actually declared,
stable, and validated by people who are not the author*, with phase-completeness explicitly not required.

Seven criteria, B1-B7, drawn from the repo's own recorded status rather than invented: no open crash or
match-breaking backlog entry; feature-complete roster and both victory paths; no actor whose rules
contradict its fiction (which issues #102/#103 just established); `make test` green across all 75 maps on
both CI platforms; all three platform packages building together; the first-run content install verified
from a clean machine; and one full multiplayer match with 3+ external testers and no desyncs.

**Five are met. B6 and B7 are open, and B7 is the actual gate** - this project has never been played by
anyone but its author, and no amount of further solo auditing substitutes for that. Both are realistically
one session's work (recruit testers, hand them a package, watch a match), not a research project, and the
section says so to keep them from being treated as open-ended.

**The section also lists explicit non-blockers**, which is half its value - a bar with no stated ceiling
drifts upward every time someone looks at it. Named as *not* blocking beta: all of Phase 7 (including the
drone voiceset issue #102 deliberately left silent), terrain scenery, issue #60's faction consolidation,
issue #31's drone-cost skew, a human-designer art pass, and the headless black-battlefield blocker from
issue #49. That last one carries a caveat rather than a clean pass: it is an automation-environment problem
*as far as anyone knows*, nobody has confirmed it doesn't reproduce in a normal client, and **determining
that** is a beta item - if it turns out to affect real play it becomes a B1 blocker immediately.

**Scope:** `docs/ROADMAP.md`, `CLAUDE.md`. Documentation only, no rules change.

**Labels:** `type:docs`, `type:process`

**Phase:** Cross-cutting.

**Definition of done:** Met. The criteria are checkable rather than aspirational, and each one's current
status is stated. The gate's own honesty test is B7: it cannot be satisfied from inside this repo by any
amount of engineering, which is the point.

### 105. Bots never raided Vaults, so nothing ever threatened an economic win - engine patch, and a build environment that actually works

**Raised as:** "Sie sollte auf jeden Fall vaults im speziellen angreifen bei grid mode" - following on from a
question about why an army stood idle beside an enemy building. Two separate things came out of that.

**First, the idling is not a bug.** `^AutoTargetGround`'s `AutoTargetPriority@DEFAULT` lists
`Infantry, Vehicle, Ship, Underwater, Defense, Mine` - **`Structure` is absent**, and appears only in the
`@ATTACKANYTHING` variant gated on `stance-attackanything` or `assault-move`. So units never open fire on an
ordinary building of their own accord; only `Defense`-typed buildings (`GUN`, `TSLA`, `SAM`, `AGUN`, `PBOX`,
`HBOX`, `ARCT`, `SGTUR`, all via `^Defense`) get engaged automatically. That is stock Red Alert behaviour and
exists so armies don't stop to shoot walls. Left intact. Audited alongside it: after issue #102 there is now
**no armed actor in the mod without an `AutoTarget` inherit** - checked across `vehicles`, `infantry`,
`aircraft`, `ships` and `structures`; the drones were the only gap. The six actors on the non-assault-move
templates are all static defences, which cannot assault-move anyway.

**Second, the real gap: bots built Vaults but never attacked one on purpose.** Squad target selection is
purely distance-based. Every squad state (`GroundUnitsIdleState`, `AttackMoveState`, `AttackState`) routes
through `SquadManagerBotModule.FindClosestEnemy`, which is `WorldUtils.ClosestToIgnoringPath` over
`FindEnemies`. There is no weighting, no priority, no preference. The only configurable steering is
`IgnoredEnemyTargetTypes`, an **exclusion** list - and exclusion semantics cannot express "prefer X", because
the Vault carries `Structure`/`GroundActor` exactly like every other building. `EnemyBaseBuildingTypes` looks
relevant and is not: it belongs to `ResourceMapBotModule` and only scores resource-field safety.

So a bot squad walked to whichever enemy structure was nearest and stopped there. The raid window Core Rule 4
is built on was effectively human-only, and a bot could break an opponent's Lockdown only by coincidence.
Issue #67 predicted this needed an engine-level change; that was correct.

**Fix - engine patch `engine-patch/a15f080-squad-preferred-targets`**, built on the previously pinned
`a15f0804` so it carries the CryptoUtil and FlyAttack fixes too. Three opt-in fields on
`SquadManagerBotModuleInfo`:

| Field | Purpose |
|---|---|
| `PreferredTargetTypes` | Actor types to attack ahead of a closer target. Empty by default. |
| `PreferredTargetScanRadius` | Cells to look for one before falling back to closest-of-any-type. `0` = no limit. |
| `PreferredTargetCondition` | `BooleanExpression` gating the preference, via `IObservesVariables`. |

`FindClosestEnemy` now materialises `FindEnemies` once - it runs pathfinding probes per candidate and must not
be enumerated twice - picks the closest preferred candidate in range, and falls back to the old behaviour when
there is none. **Entirely opt-in:** an empty `PreferredTargetTypes` leaves targeting byte-for-byte as before,
so no other mod is affected.

**Wiring (`ai.yaml`).** `PreferredTargetTypes: silo`, `PreferredTargetScanRadius: 30`,
`PreferredTargetCondition: enemy-banking` on the Rush, Normal, Turtle, Naval and Grid Broker squad managers,
with `EnemyBankingCondition: enemy-banking` added to both applicable `GridReserveBotModule` instances. That
hook has existed unused since issue #67 built it for exactly this purpose; the engine side able to read it did
not exist until now. **Easy Grid Broker deliberately excluded** - per `docs/GAME_MODES.md` it is the
learn-the-mode opponent and its Reserve win should stay a clock a new player can beat.

Three decisions were the owner's, not defaults: raid **only while an opponent is actually banking** (not
always, which would send squads past a Construction Yard to kill an ore silo in destruction matches); **limit
by radius** rather than let a squad cross the map; and **exclude Easy Grid Broker**.

**The 30-cell radius is reasoned, not measured** - an enemy base plus its approaches, against `MaxBaseRadius`
20 and `AttackScanRadius` 12. It is the first number to tune if raids feel too eager or too rare.

**Also fixed, and bigger than this issue: this environment can build and verify.** Every session since Phase 6
recorded "no engine build / no `dotnet` here" and shipped unverified on that basis. The actual problem was a
stale apt index - `apt-get update` first, then `dotnet-sdk-8.0` installs fine, `fetch-engine.sh` compiles the
engine and `make` builds the mod. `CLAUDE.md`'s "What can and can't be verified" section now carries the
recipe and two caveats: `make check` reports 1840 `IDE0055` + 2 `IDE0301` errors in 14 *engine* files under
Ubuntu's SDK (8.0.130), **verified identical on the old pin with no local changes**, so it is an SDK-patch-
version artifact of the same family as issue #20's `CS0121` and not a regression; and a negative control
should be run before believing any silent pass.

**A second real bug, caught by CI after the first push - worth recording because the local signal was
misleading.** The first version of the patch implemented `IObservesVariables.GetVariableObservers()`
explicitly. `SquadManagerBotModule` is a `ConditionalTrait`, whose base class **already** implements that
interface to drive `RequiresCondition` through the same method - so an explicit implementation *shadows* the
base instead of extending it, and would have silently stopped `RequiresCondition` working on every squad
manager in every mod. No bot personality's squad manager would have enabled or disabled correctly. The engine
has a dedicated check for this exact mistake (`--check-conditional-trait-interface-overrides`), and
`ConditionalTrait`'s own source carries the warning in a comment on the virtual method. Fixed by overriding
`GetVariableObservers` and chaining to `base`.

**Why local verification missed it, and the lesson:** `make check` compiles Debug with `-warnaserror` *before*
running the interface checks, and that compile fails locally with the 1840 `IDE0055` SDK artifact described
above - so the target bailed at Makefile:187 and never reached the check at Makefile:193. **The pre-existing
noise masked a real failure.** Run the individual utility commands directly rather than relying on `make
check`'s exit code, and judge the Debug build by whether *your own files* appear in its error list:

```
./utility.sh --check-explicit-interfaces
./utility.sh --check-conditional-trait-interface-overrides
./utility.sh --check-yaml
make check-scripts                      # needs lua5.1 for luac
dotnet build -c Debug -warnaserror      # then grep the log for your own filenames
```

**Verification - the first engine patch in this project's history that was compiled before being pinned:**

1. Patch compiles standalone: `dotnet build OpenRA.Mods.Common` - **0 warnings, 0 errors**. (It did not on the
   first attempt: `BooleanExpression` needed `using OpenRA.Support`. That is precisely the error class that
   would have shipped invisibly under the old workflow and taken CI and all three platform installers with it.)
   Second commit on the branch fixes the `ConditionalTrait` override described above; both interface checks
   now pass locally, and the Debug `-warnaserror` build reports **zero** errors in the patched file.
2. `mod.config` re-pinned, `engine/` deleted, `./fetch-engine.sh` re-run from scratch: downloads the new SHA,
   compiles, and the freshly downloaded source contains the new fields. The full pin -> fetch -> build chain is
   proven, not assumed.
3. `make` against the genuinely fetched engine: **0 errors**.
4. `./utility.sh --check-yaml`: **0 errors, 0 warnings, 75/75 maps**.
5. **Negative control 1:** `PreferredTargetTypes: notanactor` -> `Error: player.SquadManagerBotModuleInfo.PreferredTargetTypes: Missing actor 'notanactor'`. The actor reference is really validated.
6. **Negative control 2:** `PreferredTargetCondition: nobody-grants-this` -> `Error: Actor type 'player' consumes conditions that are not granted` **and** `Warning: Actor type 'player' grants conditions that are not consumed: enemy-banking`. This proves the grant/consume pair is genuinely connected in the passing configuration, rather than merely syntactically accepted.

**Not verified in a live client.** Nothing here proves a bot *actually diverts* mid-match - that needs a real
game, and the issue #49 black-battlefield blocker still stands. What is proven is that the code compiles, the
pin resolves, the fields parse, and the condition is wired. Behaviour is for a playtest.

**Scope:** `engine-patch/a15f080-squad-preferred-targets` (engine, one file), `mod.config`,
`mods/sungrid/rules/ai.yaml`, `CLAUDE.md`, `docs/GAME_MODES.md`, `CHANGELOG.md`.

**Labels:** `type:feature`, `type:engine`, `area:ai`

**Phase:** 4 follow-up; closes the raiding half of issue #67's deferral.

**Definition of done:** Met for the mechanism. Open for the tuning - whether 30 cells and "only while banking"
produce raids that feel right is a playtest question, and `EnemyLockdownCondition` is still unused, so Turtle
AI dropping its turtling against an imminent economic win remains deferred.

### 106. The buildings looked 2D - the whole roster rebuilt as solids at the stock camera's 45° yaw, plus a Sungrid Construction Yard

**Raised as:** "Please rework some of the buildings graphics ... I think esp buildings like hydrogen plant and
drone bay still look too 2d ... Pay attention to the original 3d-feel ... consider redrawing some of the
original buildings such as the base." Drafts were shown first (`docs/concept-art/drafts/`, PR #126) and the
answer was to do the whole roster so everything matches, with bigger solar panels.

**Diagnosis.** Decoding `fact.shp` and `weap3.shp` against `temperat.pal` (decoder in
`docs/concept-art/drafts/shp.py`) shows the stock convention: a building is a solid rotated 45° on the ground -
a 2:1 diamond footprint, a visible roof plane, two walls meeting at the near corner, the left one lit. Every
Sungrid building was a front elevation on a flat horizontal pad, the conduit band a horizontal bar in front
of it. No amount of shading on the elevation changes that read; the projection was the problem.

**Change.** `gen_concept_art.py`: the thirteen flat `*_draw` functions (and the helpers only they used:
`capped_box`, `Roof`, `tilted_collector`, `vcyl`, `contact_shadow`, `draw_gold_band`, `dome3d`,
`_rubble_bed`) are gone. In their place each building is a `*_mesh()` built from `Mesh` boxes, prisms, struts
and quads, drawn at `BUILDING_YAW` on a diamond `plinth()` sized to its cell footprint (`FAM` table), through
one `mesh_frame()` pipeline. New: `sgfact` - a Sungrid Construction Yard on stock `fact.shp`'s exact 52-frame
layout, with `build` frames animating the crane trolley; `FACT` and the fake `FACF` render it via
`RenderSprites.Image` (stock `fact:` node left intact, same split as `silo:`/`sgvlt`). Rubble for the four
buildings that have it is a diamond too. The Battery Bank and Recycling Depot keep their 9+9 stage sheets,
now read off a vertical gauge on the cabinet's lit face plus (Depot) a heap that grows in footprint and height.

**Two mechanisms worth recording.** (1) `Mesh` faces take `accent=True`, and `mesh_frame()` re-stamps them at
native resolution from an occlusion-correct coverage mask pass and an accent-only colour pass, snapped onto
`_GOLD_REFS`, replacing the per-building `_vlt_accents`/`_sgrel_accents`/`_rcyd_accents` pixel tables; the
fixed-yellow pixel count is 0 on every sheet (it was ~50% of the band on the drafts). (2) A prism's top cap is a
full disc, so an `order` override on a band prism paints over what stands above it - the first draft's gold
tank crowns. Both are in `docs/ART_DIRECTION.md` and `CLAUDE.md`.

**Verified:** engine built locally per issue #105's recipe; `./utility.sh --check-yaml` exit 0 across all 75
maps; `--check-missing-sprites` names none of the new sheets (its remaining errors are the uninstalled
tileset `.des`/`.sno` files, identical before the change); negative control - `sgfact` `damaged-build`
`Length` 25 -> 26 fails with `sgfact.png does not contain frames: 52`. Regeneration regression check: after
`gen_concept_art.py` + `gen_photo_cameos.py`, `git status` lists only the intended sheets - `arct*`,
`sgtur*`, `sghau*`, `disr`, the drones, the scrap piles and every photographic cameo are byte-identical.
Not verified in a live client (the standing issue #35 blocker).

**Not done, deliberately:** the other ported stock buildings (War Factory, Refinery, Barracks, Radar, Tech
Centers, Helipad, Airfield, Repair Bay, defences) still ship stock `.shp` art. They already sit in the stock
projection, so they match the new roster geometrically; giving them Sungrid-original *content* is a separate,
larger pass (several carry door/radar/harvester-dock animations). Also untouched: the turrets (already
meshes) and terrain scenery.

**Follow-up after the owner reviewed the merged pass:** "adv solar plant should carry much more panels, get rid
of that huge radar. make panels bigger for both arrays." `sgapwr_mesh` is now nine collectors in three rows
with the storage/switchgear cabinet at the near-right corner (the dish read as a radar and took a third of
the plot); `sgpwr_mesh` is four 17.5x14 collectors with the inverter at the near-left corner, in front of
the panels rather than behind them where the panels' raised rear edge hid it. One thing that cost a render:
`Mesh` snaps illumination to `MESH_SHADE_STEPS` = 6, so the Solar Array's slightly flatter panel tilt landed
one step brighter than the Advanced Array's and came out pale grey beside it; both arrays now use the same
rise-to-depth ratio. `sgapwr_dead_draw` lost its face-down dish for a third collapsed collector. Note the
photographic `sgapwr` cameo still shows the concentrator dish it was cropped around - the build-menu cameo
question is open with the owner (see the session), and this is now the one cameo that depicts something
the building no longer has.

**Phase:** 6 follow-up (building art), touches 7's "the base" ask via the Construction Yard only.

**Definition of done:** Met for the roster. Open: the owner's read of the shipped sheets in a live client,
the build-menu cameo question, and the stock-building pass above if wanted.

### 107. Build-menu cameos after the volumetric pass: assessed, kept; the Construction Yard keeps its stock cameo

**Raised as:** "what do you think should we do with the menu sprites? can they stay as they are? will people
recognize the buildings?" - and, after the assessment, "keep the original cameo of the main building" and
"keep cameos all like they were before please (3d renderings)".

**Assessment.** Every cameo laid beside the building it now buys (`docs/concept-art/issue107-cameos.png`).
The photographic cameos (issue #45) are crops of the same concept renders the meshes were built from, so
most match on subject, and every one carries the building's name - stock RA's own safety net, and enough
for a player who has bought a building once to find it again. Weaker matches after issue #106: the
Resilience Shelter (a bunker-door close-up for a dome), the Datacenter (module stacks for a chiller-topped
hall), the Battery Bank (cylindrical cells for two containers), the Cryptominer (a wall of dark racks), and
the Advanced Solar Array, whose crop still shows the concentrator dish the #106 follow-up removed.

**Decision (owner):** the photographic set stays exactly as it is - those cameos are the concept renders,
and the owner prefers them to a render of the pixel model even where the subject drifted. A first
implementation that replaced the five with mesh-rendered cameos was pushed and then withdrawn on that
answer (branch history reset; nothing of it remains). The one change kept, asked for explicitly: the
**Construction Yard keeps stock `facticon.shp`** - `sgfact:`'s `icon` points there, `sgfacticon.png` is
deleted and no longer generated, `ICON_LABELS` loses its entry. Only the in-world art is Sungrid's.

**Verified:** after the change, regenerating with both scripts leaves every sheet and every cameo
byte-identical (only `sgfacticon.png` is gone). `--check-yaml` exit 0. `facticon.shp` is stock content
from the RA `.mix` files, resolved the same way every ported stock cameo is and the same way the
untouched `fact:` node always resolved it; `--check-missing-sprites` cannot see `.mix` content in this
environment, so it lists it alongside `ss.shp` and the rest - not a mod error.

**Recorded for later, not done:** if the Advanced Solar Array's dish-showing cameo ever bothers a
playtester, the fix is a re-crop in `gen_photo_cameos.py`'s `CROPS`, not a mesh render.

**Phase:** 6 follow-up (UI/art identity).

**Definition of done:** Met.

### 108. The buildings sat on bare concrete - greenery on every building, in a palette that works in a desert and a European climate

**Raised as:** "I looked at the buildings again and I came to the conclusion they should be more solar punk,
add a little greenery. In our vision eg solar plants wouldn't sit on bare concrete. Also add plants that would
work both in desert and European climate."

**Problem.** Issue #106 rebuilt the roster as solids on a concrete plinth, and the only green on any of them
was `plinth()`'s pair of corner blocks - at the far corners, behind the building mass, invisible on most.
`docs/VISION.md` says "lush eco-industrial" and `docs/ART_DIRECTION.md`'s palette line says "foliage
reclaiming industrial space"; fourteen buildings on bare slabs said the opposite.

**Drafts first.** Four buildings drafted (`docs/concept-art/drafts/greenery-review.png`,
`gen_greenery_drafts.py`) with two plot treatments for the arrays: **A**, a planted bed inside the concrete
rim; **B**, the whole plot a meadow behind a low kerb. Owner chose A for the arrays and the Wind Turbine, all
four hall elements (sedum roof on flat roofs, ivy on the lit wall, one tree per hall, shrubs and grasses on the
front strip), the sage/olive palette, and the whole roster.

**Change (`mods/sungrid/bits/gen_concept_art.py`).** A planting vocabulary after `plinth()`: `bed()`,
`shrub()`, `tuft()`, `tree()`, `vines()`, `green_roof()`, on palette-exact foliage tones (`LEAF_PALE` ..
`LEAF_DEEP` = `temperat.pal` 145-152, `SOIL` = 32, `BARK`), every position from `_scatter()`, a pure integer
hash. `plinth()` loses its `grass` corner blocks. Every `*_mesh()` plants its own plot:

- Solar Array / Advanced Solar Array: bed inside the rim, the panels raised 0.6 onto it, `lowcap` keeping the
  groundcover under the panels' low edge, shrubs and tufts on the front strip. No tree: it would shade the panels.
- Wind Turbine: bed with the mast footing standing in it.
- Datacenter: sedum roof around the chillers (which take `order=1` so they draw over the mat), ivy below the
  window band, tree at the near-right corner, shrubs only at the ends of the front strip so the green data line
  stays readable.
- Cryptominer: moss on the tallest rack, ivy up its lit face, weeds in the front strip, tree.
- Drone Bay: ivy on the cabin's lit wall, tree and shrubs in the plot corners outside the pad octagon.
- Aerial Fab Bay: an open hangar has no wall and no room for a tree under its eaves, so: ivy-clad near-left
  column, a bed along the open left side, shrubs along the front.
- Shelter: the berm is a planted ring (28 hashed positions, clear of the entry throat and sandbags), tree, shrub.
- Sensor Array: sedum on the cabinet roof, shrub, tufts. Relay: ivy on the tank's lit face, shrub, tufts.
- Hydrogen Plant: bed along the near-left of the plot, ivy on the electrolyser skid, tree at the near-right.
- Battery Bank: sedum on the front cabinet's roof clear of its cooling unit, shrub and tufts in the yard (same
  on all nine stages). Recycling Depot: sedum on the canopy roof clear of the stack (only the standing half in
  the damaged state), weeds outside the posts.
- Construction Yard: ivy on the hall's lit wall below the PV strip, a bed at the near-left corner replacing the
  two flat grass boxes, tree at the near-right corner.

Frame sizes and counts unchanged, no sequence YAML touched, build-ups derive as before.

**Two things learned.** Small marks vanish: the first draft scattered ~1-unit clumps at 0.4-0.9 height and the
bed came back as grey-green speckle; the shipped `bed()` uses 1.5-2.8-unit clumps in three tones at step 4,
and reads. And the trees had to be bigger than felt right at mesh scale (h 8, r 5) to survive as a tree in a
66 px frame.

**Verified:** `gen_concept_art.py` then `gen_photo_cameos.py`: `git status` lists exactly the fourteen sheets
and their fourteen `*make.png`; every cameo and every rubble sheet byte-identical. `--check-yaml` exit 0 (75
maps). `--check-missing-sprites` reports nothing for any Sungrid sheet (the usual stock `.mix` noise only).
Fixed-yellow audit (pixels on the palette's true yellows - indices 5, 157-159, 202, 211-214 - outside the
remap ramp) identical before and after on every sheet: 0 on eleven of them, and the pre-existing 5 / 2 / 20
on Cryptominer / Wind Turbine / Depot are their amber status pips, not accent leaks. Remap counts drop only
where a tree or shrub now stands in front of the band (Datacenter 324 -> 284, Drone Bay 565 -> 551, Yard
20528 -> 20268), which is the coverage mask doing its job. Reviewed on temperate, desert and snow grounds at
3x and native (`docs/concept-art/issue108-greenery-roster.png`). Not verified in a live client (the standing
blocker).

**Recorded for later, not done:** the greenery does not move (batch 5, no building has an idle animation).
Rubble sprites are unchanged - a dead building's bed would read as a green patch under debris, so the rubble
stays on concrete.

**Phase:** 6 follow-up (world/art identity).

**Definition of done:** Met.

### 109. No Sungrid building moved - idle animations: the turbine turns, the dish sweeps, lights blink, and grid-strained is finally visible

**Raised as:** "well i think some buildings, esp wind turbines dont work without animations."

**Problem.** Issue #74's audit recorded it as "batch 5" and every pass since deferred it: no Sungrid-original
building had an idle animation. A static turbine reads as broken, a static radar reads as decorative, and the
`grid-strained` power tier on `SGCRY`/`SGDAI`/`SGTUR` changed their output with no on-screen sign at all.

**Scope (owner's choices):** the turbine's rotor and the Sensor Array's dish (real motion); a set of small signs
of life (beacons, pips, pad lights, the Relay's arc, the Depot's stack); the power-state cue - all in one pass;
a stately turbine (~3 s per blade cycle); damaged buildings keep moving, degraded.

**Two mechanisms, and when each applies.**

- *Body frames* (`WithSpriteBody` playing a multi-frame `idle:`): the whole building re-rendered per frame from
  its `*_mesh()` with a new keyword (`spin`, `sweep`, `beacon`, `chase`, `flicker`, `arc`), listed per building
  in `ANIM` in `gen_concept_art.py`. Exact occlusion (the dish passes behind its own mast, the rotor turns in
  front of the nacelle), no offset to get wrong, and the damaged state is just another frame list. Used for the
  Wind Turbine (24 idle + 24 damaged frames), Sensor Array (16 + 1), Datacenter, Shelter, Drone Bay and
  Cryptominer (8 + 1 each), Relay (6 + 1), and the Construction Yard - idle 8, then the 25 build frames, damaged
  idle, 25 damaged build frames, 59 in all, so its node no longer mirrors stock `fact:`'s starts.
- *`WithIdleOverlay`* with its own sheet at the body's frame size, so no offset is needed: for where the body
  cannot animate - the Depot's is `WithResourceLevelSpriteBody`'s fill-level strip, so its stack puffs are
  `rcydsmoke.png` - and for animation that exists only under a condition: the grid-strained lamps
  (`sgdaistrained.png`, `sgcrystrained.png`, `sgturstrained.png`) are overlays gated on
  `RequiresCondition: grid-strained && !build-incomplete`, drawn over the body's own lights (the overlay sorts
  above the body). `RenderSprites.NormalizeSequence` applies the `damaged-` prefix to overlays too and falls
  back to the plain sequence when the prefixed one is missing, so `damaged-strained` exists only where the
  damaged body differs (the Datacenter's broken mast has no beacon; the Cryptominer's toppled rack has no pip).

**Speeds.** Turbine: three blades, so 120 degrees is one visual cycle - 24 frames x 5 degrees at Tick 100 =
2.4 s per cycle, 7.2 s per revolution; the two-blade damaged rotor needs a full turn per cycle, 24 x 15
degrees at Tick 400, a quarter slower. Dish: 16 x 22.5 degrees at Tick 250, a 4 s sweep; the fallen dish is
still. Beacons on 5 of 8 frames at Tick 200; pad chase lights and pips at Tick 150; the arc at Tick 120;
smoke and strained lamps at Tick 200 / 250. `^Building`'s `WithSpriteBody: PauseOnCondition: disabled`
still applies, so a powered-down building freezes, which is the right cue.

**Three things learned.** The mesh renderer culls by winding, so a dish that sweeps away from the camera
vanished for half a turn until `tilted_disc()` grew a back face. The Depot overlay could not carry
`PauseOnCondition: disabled`: `--check-yaml` counts a `PauseOnCondition` as a consumed condition, and `rcyd`
grants no `disabled` (`^Building`'s `WithSpriteBody` is removed on it). And a *dark amber* is a team colour:
`dim(AMBER, 0.6)` for an unlit lamp lies inside `_index_for`'s gold radius and closer to the gold ramp than
to any body tone, so the first render of the strained overlays put 57 remap-ramp pixels into a sheet that must
have none - an off lamp would have lit up in the owner's colour. Unlit is now a plain dark grey and the steady
strained line is the palette's own darker amber (entry 214); the overlay sheets carry zero remap pixels.

**Verified:** `--check-yaml` exit 0 (75 maps). `--check-missing-sprites` reports nothing for any Sungrid
sheet; negative control: `damaged-idle` Length 24 -> 25 on `sgwnd` fails with `sgwnd.png does not contain
frames: 48`, so the frame math is checked, not assumed. Regeneration: only the seven animated body sheets, the
Yard, the two make sheets whose idle frame 0 changed (Drone Bay: chase frame 0; Cryptominer: flicker frame 0)
and the four new overlay sheets differ; every other sheet, cameo and rubble sprite is byte-identical, the make
sheets of the turbine, dish, Datacenter, Shelter, Relay and Yard included, because their idle frame 0 *is* the
old idle. Per-frame remap-ramp counts on every animated body sheet match the old idle frame; the fixed-yellow
audit is unchanged (the Cryptominer's amber pips are fixed-palette by design). Reviewed as GIFs at the real
per-frame timing (`docs/concept-art/issue109-sgwnd.gif`, `issue109-sgsns.gif`) and a contact sheet of every
animated state (`docs/concept-art/issue109-idle-animations.png`). Not verified in a live client.

**Recorded for later, not done:** the arrays, Hydrogen Plant, Fab Bay, Battery Bank and the greenery are
still static (deliberately - panels and tanks do not move, and swaying grass on a 1-bit-alpha sprite is
noise); the Arc Turret still fires with no muzzle flash; the drones have no landed slow-rotor state.

**Phase:** 6/7 follow-up (art identity).

**Definition of done:** Met.

---

### 110. The Arc Turret and Disruptor Trooper fired tank shells - with a machine-gun report, or in silence: an arc projectile, original discharge sounds, a sweeping head, a retimed trooper

**Raised as:** "Please fix the animations and sounds of arc tower and arc trooper." Owner's choices on the
clarifying questions: the engine's lightning projectile with a Sungrid-coloured sheet (not the stock blue
`litning`, not a spark-spray bullet); generated original sounds (not `tesla1.aud`); the head should sweep,
but no firing-flash state on the head for this pass.

**Problem.** Issue #14 turned the Flame Tower / Flame Infantry into `ARCT` / `DISR` by swapping the
weapons, and #36/#64/#65/#66 later gave both dedicated art. The weapons were never re-themed beyond their
damage types, so months after the "no flame weapons" call both actors still fired like something else:

- `ArcDischarge` and `Disruptor` were still `Projectile: Bullet` with `Image: 120MM` - the tank cannon's
  shell - where the stock fireballs (`FB1`, `fb3`) had been. A turret whose sprite draws an arc between its
  electrodes fired shells at infantry.
- The stock flame weapons made their noise through `^FireWeapon`'s napalm `CreateEffect`
  (`ImpactSounds: firebl3.aud`), which #14 removed along with the fire. So `Disruptor` has been **silent**
  since #14, and `ArcDischarge` had been given `turret1.aud`, the gun turret's report.
- `ARCT`'s `TurnSpeed: 512` snaps the head to its target within a tick; #66 named it as the knob left over
  when it gave the head a sprite.
- `DISR`'s 16-frame shoot animation and its 15-shot burst were never in step (below).

**Change.**

- **Projectile.** Both weapons are `Projectile: TeslaZap` now - the engine's instant-hit lightning, the
  projectile type the Tesla Coil and Shock Trooper use - drawing a new `arczap` image:
  `mods/sungrid/bits/arczap.png`, 12x12 x8, generated by `gen_concept_art.py` (`arczap_frames`), in the
  trooper's own pale-green/white (`ARC`/`ARC_LIT`) so the bolt at the electrode and the bolt across the
  field are one discharge, and stay distinct from the Tesla Coil's blue. How the sheet has to be built,
  from `TeslaZapRenderable.cs`: the renderer walks from muzzle to target in 8px screen steps and stamps one
  sprite per step, centred on the step's midpoint, picking the frame by the step's direction (0 `\`, 1
  horizontal, 2 vertical, 3 `/`); two `dim` wandering paths are laid first and one `bright` over them. So
  each frame is an 8px segment through the frame centre and consecutive stamps butt up end to end. The
  first draft - a straight 1px core with a dotted halo - read as a dashed rail in the review render; the
  shipped frames zigzag inside the segment (with both ends on the centre line so stamps still join), the
  diagonals bulge into a staircase instead since a diagonal cannot shift a pixel sideways and stay
  8-connected, and the bright path carries a continuous second pixel of width so it reads as a 2px bolt at
  1x. The `effect` palette's `ShadowIndex` is 4, so the bright green at index 4 is off limits; the sheet
  uses 15/144/145/147 only, nothing on 80-95.
  `ArcDischarge`: `Burst: 2` / `BurstDelays: 20` unchanged, `Duration: 3`, 1 bright + 2 dim.
  `Disruptor`: `Burst: 15` / `BurstDelays: 1` unchanged, `Duration: 2`, 1 bright + 1 dim, so the fifteen
  one-tick zaps overlap into a sustained crackling stream rather than a wall of light.
- **Sounds.** New `mods/sungrid/bits/gen_arc_sounds.py` (numpy, fixed seeds, byte-identical regeneration -
  the `gen_intro_music.py` posture, no sampled or stock material) writes `arcfire.wav` (0.45 s: an
  instantaneous broadband crack, a crackle that thins out, a buzzing hum sliding down in pitch, a brief
  hiss, a low thump - one heavy discharge, fully decayed before the second zap 20 ticks later) and
  `disrfire.wav` (0.75 s: a sputtering sizzle gated by a random flicker over a lighter buzz with sparse
  pops, held for the 0.6 s burst and released after it). `ArcDischarge` plays `Report: arcfire.wav` per
  zap; `Disruptor` plays `StartBurstReport: disrfire.wav` once per burst, because `Report` fires on every
  shot and would stack fifteen copies a tick apart. `tesla1.aud` - the only electric sound in the RA
  content - was considered and rejected: three actors would sound identical. The engine resolves a
  `Report` by file name including its extension (`Sound.LoadSound` opens the name as given), so the `.wav`
  is part of the reference; `mod.yaml`'s `SoundFormats` already lists `Wav` and `sungrid|bits` loads after
  the content packages.
- **Turret.** `TurnSpeed` 512 -> 120 (`SGTUR`/`SAM`'s value) so the head sweeps to its target.
  `Armament.LocalOffset` 512,0,0 -> 64,0,470: the old muzzle was 12px in front of the head at pedestal
  height, so the bolt would have left the ground in front of the turret; the new one is the electrode gap,
  measured from the mesh (`mesh_screen` of the two rod tips at facing 0 lands 11px above the turret frame
  centre; 11px at 24px per 1024 units is 470).
- **Trooper timing.** `WithInfantryBody` restarts the shoot sequence on every `PreparingAttack`, and
  `Armament.FireBarrel` raises that on every burst shot, so with `Burst: 15` / `BurstDelays: 1` the
  animation is restarted at ticks 0-14 and only really plays from the last call at tick 14; each shot lands
  `FireDelay` ticks after its own call. With the inherited `FireDelay: 8` the zaps ran at ticks 8-22 while
  the sprite's bolt frames (phases 2-8) showed at ticks 16-22. Now `FireDelay: 16` (shots at 16-30) and the
  regenerated sheet keeps the bolt lit through phases 2-14 (`_disr_spark_level`, upright and prone), i.e.
  ticks 16-28. Sustained DPS is unchanged - the reload counts from the burst's calls, so `FireDelay` shifts
  every shot uniformly - and first-shot latency grows by 8 ticks (0.32 s). The trooper's baked bolt (`ARC`)
  moves from electric blue (192) to the projectile's pale green (144); the electrocution flicker in
  `die3`-`die5` follows. Frame size and the 437-frame layout are unchanged, so `sequences/infantry.yaml`
  is untouched.

**Balance note, flagged for playtest rather than pre-compensated:** damage, spread, `Versus`, reload and
range are all as before, but a `TeslaZap` hits its target position on the tick, is not blocked by walls,
and `Disruptor` loses the flamer's `Inaccuracy: 853` / `LaunchAngle: 62`. Same numbers, somewhat more
reliable hits.

**Not done (owner's choice):** a firing-flash state on the turret head, offered as extra head frames driven
by `WithTurretAttackAnimation` and declined for this pass. With the bolt now originating at the electrodes,
the "fires with no flash" item from #74/#109 is mostly covered by the projectile itself.

**Verified:** `--check-yaml` exits 0 across all maps; `--check-missing-sprites` reports exactly the same
set before and after (the report is the uninstalled stock content), with `arczap.png` loading clean;
negative control passed (`dim` `Length: 5` -> `arczap.png does not contain frames: 8`); running
`gen_concept_art.py` then `gen_photo_cameos.py` leaves every sheet but `disr.png` byte-identical; both
WAVs regenerate byte-identically and were checked by spectrum and envelope. Review render:
`docs/concept-art/issue110-arc-discharge.png` - the eight frames, both firing scenes laid by a Python
transcription of the engine's zap walk, and the trooper's shoot frames before/after. **Not verified in a
live client, and the sounds have not been auditioned** - there is no audio output in this environment.
They are the one part of this pass that genuinely needs ears; falling back is a one-line change per weapon
(`Report: tesla1.aud`).

**Files:** `mods/sungrid/weapons/other.yaml`, `mods/sungrid/sequences/misc.yaml`,
`mods/sungrid/rules/structures.yaml`, `mods/sungrid/rules/infantry.yaml`,
`mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/arczap.png` (new), `mods/sungrid/bits/disr.png`,
`mods/sungrid/bits/gen_arc_sounds.py` (new), `mods/sungrid/bits/arcfire.wav` (new),
`mods/sungrid/bits/disrfire.wav` (new), `docs/concept-art/issue110-arc-discharge.png`.

**Phase:** 7 (unit & audio identity) - the first original weapon effects and sounds.

**Definition of done:** Met, pending an in-game listen.

---

### 111. The two defence pedestals were still flat - the Arc Turret's and the Grid Defense Turret's fixed bases rebuilt as solids, with a grass fringe

**Raised as:** "Also improve the design of the arc turret too. Make it a bit more 3d, add a little greenery around
it's edges too." Owner's choices on the clarifying questions: keep the current design but refine it with more
detail (not the roster's diamond plinth); a narrow grass ring rather than planted beds; do the Grid Defense
Turret in the same pass; keep the stock minibib.

**Problem.** Issue #106 rebuilt every roster building as a `Mesh` solid and #108 planted every one of them,
but both defence structures were left out on the grounds that their rotating head "carries the 3D read":
`arct.png` was still a stack of flat ellipses on the old grey ground strip (the "cutout on a shelf" #106
diagnosed everywhere else), `sgturpad.png` a flat octagon with a 1.6px rim, and neither had any greenery -
the only two Sungrid buildings standing on bare ground.

**Change (`mods/sungrid/bits/gen_concept_art.py`).**

- **Arc Turret pedestal** (`arct_pedestal_mesh`): a gravel hardstand, the concrete drum with a chamfered
  upper step, the dark mount race the head turns in, eight anchor bolts on the drum's top edge, the
  team-coloured feed lug plus cable trench on the camera side, an access hatch on the lit flank and vent
  slots on the shaded one, and a fringe of grass around the hardstand (`grass_ring`: tufts and low
  clumps at `_scatter` positions, the front sector kept clear of the trench). The old ground strip is
  gone - the pedestal stands on the terrain like every other building now. Same round, centred footprint,
  so the head sits on it at every facing exactly as before; only the elevation gained volume. Damaged:
  scorch-tinted materials, two sheared bolts, a cracked wedge off the drum's top edge, rust lug, decals.
- **Arc Turret head** (`arct_mesh`, both sheets): a turntable collar under the hull so the join to the
  race reads as a bearing, heat-sink fins on both flanks (symmetric - the head turns through every
  facing), a lit vent cap on the cooling stack, and two pale insulator discs on each discharge rod - the
  one mark that says "high voltage" at this size. The rods are one unit shorter (20.5 -> 19.5): the
  pedestal's race top rose ~3px (`ARCT_PEDESTAL_DY` 9 -> 6.5, now derived from `ARCT_GROUND_DY` and
  `ARCT_RACE_TOP`), and the arc's apex was touching row 0 of the 36px turret frame.
- **Grid Defense Turret pad** (`sgtur_pad_mesh`): the octagonal slab as a 2.4-unit prism with a raised
  16-gon turntable seat whose radius matches the ring drawn in the turret sheet, four anchor bolts on
  the corner flats, the cable trench as an accent box, two expansion-joint grooves, and the same grass
  ring. `SGTUR_PIVOT_DY` is unchanged and the slab's top-face centre is the pivot, so the station and
  the `grid-strained` lamp overlay (issue #109, which sits on the slab's near-left rim) line up as before.
- **Accent re-stamp for both:** `_mesh_frame`'s native re-stamp (coverage mask + accent colour pass,
  issue #106) is factored into `_mesh_render(mesh, w, h, ox, oy, yaw)`, which the two pedestals call at
  their own origins and yaw 0 (`arct_body_frame`, `sgtur_pad_frame`); the build-up strips still use the
  plain draw functions, as the roster does. `draw_ground_strip` (the last of the flat-elevation
  vocabulary) and the `GRASS` constant it alone used are deleted.
- **Rules:** `ARCT`'s `Armament.LocalOffset` z 470 -> 547, re-measured from the mesh: the electrode gap is
  now 12.8px above the turret frame's centre (was 11.3).

**Verified:** `--check-yaml` exits 0 across all maps; `--check-missing-sprites` reports the same set as before
the change (the report is the uninstalled stock content); frame sizes and counts are unchanged, so no
sequence YAML moved (`arct.png` 40x36 x2, `arctturret.png` x64, `arctmake.png`, `sgturpad.png` 48x44 x1,
`sgturmake.png`); running `gen_concept_art.py` then `gen_photo_cameos.py` changes only those five sheets
(the two cameos are photographic and come back unchanged). Review render:
`docs/concept-art/issue111-defence-pedestals.png` (before/after with the heads composited at several
facings, the damaged Arc Turret, and the Grid Defense Turret pad alone and under its station). Not verified
in a live client.

**Files:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/arct.png`,
`mods/sungrid/bits/arctmake.png`, `mods/sungrid/bits/arctturret.png`, `mods/sungrid/bits/sgturpad.png`,
`mods/sungrid/bits/sgturmake.png`, `mods/sungrid/rules/structures.yaml`,
`docs/concept-art/issue111-defence-pedestals.png`.

**Phase:** 6/7 follow-up (art identity).

**Definition of done:** Met.

---

### 112. The Grid Defense Turret read as flat and basic - the station rebuilt on the cameo's silhouette as a pale bevelled block

**Raised as:** "The grid defense turret design is the weakest right now. I love the concept but it feels 2d and
basic still." Owner's choices on the clarifying questions: pale material like the photographic cameo; drop the
black outline; the cameo's silhouette built plastically rather than the old shapes with fasen.

**Problem.** Three things made the station (`sgturturret.png`, issue #65's rebuild) read as a cutout however
carefully it was shaded. Its hull was blue-black (`_TUR_HULL`), so the six-step flat shading had no value room
between a lit and a shaded face; it was the only `Mesh` actor wearing `outline_sprite`'s 1px black contour,
which turns a solid into a sticker; and its base was a stack of 2D ellipses (`_sgtur_mount`) under a plain
box with a thin bar for a gun. The photographic cameo it ships with shows something else entirely: a pale
armoured block, a dark recessed weapon port, and a short, thick gun.

**Change (`mods/sungrid/bits/gen_concept_art.py`).**

- **Station** (`sgtur_mesh`): `PALE_STEEL` hull in two tiers - a wide lower hull, a bevel ring of four
  sloped quads, a narrower upper hull - so every face lands on a different shade step; the team-coloured
  conduit band wraps the lower tier; a dark recessed weapon port on the front-right; the gun as a recoil
  sleeve, a thick square-section barrel and a muzzle ring with a black bore, the team-colour tally under
  the muzzle; sensor block with its status pip and a thin mast; a roof hatch; two capacitor drums with
  team-coloured end caps on the lit flank (the grid-fed part of a grid turret). The turntable is a
  32-gon collar: 32 facings x 11.25 degrees map it onto itself, so it is pixel-identical under every
  facing - sam2.shp's fixed-mount rule - without having to be an ellipse. Damaged: scorch-tinted hull,
  shortened barrel with no muzzle ring, snapped mast, dim pip, plus the blown roof panel and a rust
  streak as fixed-orientation 2D decals (now composited by `_mesh_render`'s new `decals` argument, so
  the frames also get the native accent re-stamp; the black outline is gone).
- **Pad** (`sgtur_pad_mesh`): the seat is a dark race ring with a lighter bearing plate inside it, both
  32-gons; its top is `SGTUR_SEAT_TOP`, and `_sgtur_station_origin` puts the station's collar exactly
  there. `SGTUR_PIVOT_DY` and the pad footprint are unchanged, so the `grid-strained` lamp overlay still
  sits on the slab's rim.
- **Rules:** `SGTUR`'s `Armament.LocalOffset` 0,0,320 -> 384,128,270. The muzzle flash used to spawn at
  the hull's centre; it now spawns at the drawn barrel tip at facing north (16.6 units forward and 8.8 up
  at the mesh's 2:1 camera, which the engine's flat camera cannot reproduce at every facing - the values
  are the compromise that is exact at north and within a few pixels at east and south).

**Verified:** `--check-yaml` exits 0 across all maps; `--check-missing-sprites` reports the same set as before
the change; `sgturturret.png` keeps its 48x44 x64 layout and `sgturpad.png`/`sgturmake.png` theirs, so no
sequence YAML moved; regeneration changes only those three sheets. Review render
`docs/concept-art/issue112-grid-turret.png` (the cameo, eight facings idle, five damaged, before at 2x and
after at 1x). Not verified in a live client.

**Files:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/sgturturret.png`,
`mods/sungrid/bits/sgturpad.png`, `mods/sungrid/bits/sgturmake.png`, `mods/sungrid/rules/structures.yaml`,
`docs/concept-art/issue112-grid-turret.png`.

**Phase:** 6/7 follow-up (art identity).

**Definition of done:** Met.

---

### 113. Idle animations for both defences: the arc flickers, the Grid Defense Turret scans, both pedestals blink

**Raised as:** "Give all of them idle animations. The grid defense turret could just turn around a bit." Owner's
choices on the clarifying questions: both heads and both pedestals (the Disruptor Trooper already carries two
idle loops); the Arc Turret's arc flickers rather than the head sweeping; the Grid Defense Turret scans a
subtle +-15 degrees in about four seconds.

**Problem.** After #111/#112 both defences were solids, and still the only Sungrid buildings that never moved:
issue #109 animated the roster but left the turrets out because their body sheets were flat pads and their
heads single-frame-per-facing sheets.

**Change.**

- **Arc Turret head** (`arctturret.png`, `arct_turret_draw(phase=)`): six arc-flicker phases per facing,
  facing-major - `ARCT_ARC_FLICKER` moves the zigzag's two knees along and across the tip-to-tip line, drops a
  white core pixel on some phases and forks a short branch on others, the Smart Grid Relay's jitter grammar.
  `turret:` is `Facings: 32, Length: 6, Tick: 120` (0.72 s cycle); `damaged-turret:` keeps one frame per
  facing (no arc) and starts at 192. The sheet is 224 frames; `Armament.LocalOffset` is unchanged since
  the rods do not move.
- **Arc Turret pedestal** (`arct.png`): a status lamp above the access hatch, fixed-palette green when lit and
  plain dark grey when not (a dark green or amber would land on the remap ramp - issue #109's lamp lesson).
  Eight idle frames, on five / off three, `idle: Length: 8, Tick: 200`; `damaged-idle:` at 8, lamp dead.
  `main()`'s generic flat-building loop and its three single-entry dicts are gone; the Arc Turret has its own
  block like the other multi-state sheets, and the build-up still ends on idle frame 0.
- **Grid Defense Turret station** (`sgturturret.png`, `sgtur_frames(sweep=True)`): sixteen frames per facing
  in which the station is rendered at the facing +-15 degrees on a sine (`SGTUR_SWEEP_DEG`,
  `SGTUR_SWEEP_FRAMES`), `turret: Length: 16, Tick: 250` (4 s per scan). A baked sweep would swing the gun
  past its target while firing, so the rules now carry **two** `WithSpriteTurret`s: `@IDLE` (`turret`,
  `RequiresCondition: !build-incomplete && !aiming`) and `@AIM` (`Sequence: aim`, static one-frame-per-facing
  frames at 544, `&& aiming`), flipped by `GrantConditionWhileAiming: Condition: aiming`. Damaged is static
  (`damaged-turret` at 512, `damaged-aim` at 576) - a damaged drive does not scan. 608 frames in all.
  `WithTurretAimAnimation` was considered and rejected: it swaps sequence names raw, without the damage
  prefix, so a damaged turret that aimed once would show undamaged art until its next damage-state change.
- **Grid Defense Turret pad** (`sgturpad.png`): a green status lamp on the slab's near-right rim, mirroring
  the grid-strained fault lamp's spot on the near-left (issue #109's overlay, untouched). Eight frames, on
  five / off three, `idle: Length: 8, Tick: 200`; the build-up ends on frame 0.

**Verified:** `--check-yaml` exits 0 across all maps (which also proves `aiming` is both granted and consumed);
`--check-missing-sprites` reports the same set as before; negative controls on both turret sheets (`Length: 2` on
the *last* block of each - `sgtur`'s `damaged-aim:` and `arct`'s `damaged-turret:`) each fail with `does not
contain frames`. A first attempt bumped the animated `turret:` block's Length instead and passed silently: 32 x 17
still fits inside a 608-frame sheet, so the control has to overflow the sheet, not the block - and the per-block
math (32 x 16 = 512 = `damaged-turret`'s Start, 32 x 6 = 192) is checked by construction;
regeneration changes only `arct.png`, `arctmake.png`, `arctturret.png`, `sgturpad.png`, `sgturmake.png`,
`sgturturret.png`. Reviewed as GIFs at the real per-frame timing (`docs/concept-art/issue113-arct.gif`,
`issue113-sgtur.gif`) and a contact sheet (`issue113-idle-animations.png`). Not verified in a live client -
the idle/aim hand-over in particular is worth watching in a match.

**Files:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/arct.png`, `mods/sungrid/bits/arctmake.png`,
`mods/sungrid/bits/arctturret.png`, `mods/sungrid/bits/sgturpad.png`, `mods/sungrid/bits/sgturmake.png`,
`mods/sungrid/bits/sgturturret.png`, `mods/sungrid/sequences/structures.yaml`, `mods/sungrid/rules/structures.yaml`,
`docs/concept-art/issue113-idle-animations.png`, `docs/concept-art/issue113-arct.gif`,
`docs/concept-art/issue113-sgtur.gif`.

**Phase:** 6/7 follow-up (art identity).

**Definition of done:** Met.

### 114. The installers still shipped the Mod SDK's "Ex" icon and "OpenRA Example Mod" disk image, and the Grid Reserve briefing overflowed its box

**Raised as:** "icon of the file to start the game in windows is reading 'EX' but it should be our logo icon; grid
mode info box has an overlap (screenshot); find more issues and fix them too."

**Problem.** Three separate cosmetic leftovers, all user-visible at first contact with the game.

- **The application icon was the SDK placeholder.** `packaging/artwork/icon_*.png` (16 to 1024) were still the
  OpenRA Mod SDK's example-mod icon - a black "Ex" glyph on white - and every platform package consumes them:
  `packaging/windows/buildpackage.sh` converts five of them into the `.ico` that `rcedit --set-icon` stamps onto
  the launcher `.exe` (and the installer registers it as the uninstall / URL-scheme icon), the macOS script
  builds the `.icns` from them, the Linux script installs them as the AppImage's hicolor icon set. Only the
  *in-game* icon (`mods/sungrid/icon*.png`, the window/taskbar/mod-chooser one) had ever been replaced (issue
  #41), so the desktop shortcut and the `.exe` in Explorer showed "Ex" while the running window showed the
  emblem. `packaging/artwork/macos-background*.png`, the Finder window backdrop for the DMG, was likewise
  stock: a dashed box and the title **"OpenRA Example Mod"**.
- **The briefing popup's fourth line was wider than the popup.** `label-grid-reserve-briefing-line4` measured
  ~531 px in `Regular` (FreeSans 14) inside a 480 px label in a 520 px dialog, so the centred text crossed the
  dialog border on both sides - the "overlap" in the screenshot. The line was long because issue #40's wording
  hand-broke one sentence across lines 3 and 4 ("... to win via" / "Grid Lockdown. Destroying ...") and then
  appended a second sentence to line 4. `LabelWidget` has no per-line centring for `WordWrap` text (wrapped
  lines are drawn left-aligned inside a centred block), so a wrapped paragraph would not keep the popup's look.
- **Windows file metadata said OpenRA, not Sungrid Protocol.** `rcedit` stamped `ProductName` "OpenRA",
  `CompanyName` "The OpenRA team" and `FileDescription` "SungridProtocol mod for OpenRA" onto the launcher -
  `FileDescription` is the name Task Manager and Explorer's Properties dialog show for the running game - and the
  NSIS script's default Start Menu folder was "OpenRA" (with the "Sungrid Protocol" shortcut inside it).

**Change.**

- `gen_chrome.py` now also generates `packaging/artwork/` (`gen_app_icons()`, `gen_macos_background()`), so the
  packaging artwork obeys the same rule as the rest of the chrome: output depends only on the script. The app
  icon is the emblem on its own rounded grid-glass tile with a green frame (an app icon sits on an arbitrary
  desktop or Finder background, unlike the in-game icon, which is drawn over the mod chooser's own panel);
  below 48 px `emblem(simple=True)` drops the ring, filaments and vertex nodes - sub-pixel at 16-32 px - and
  thickens the hexagon, the sprite pipeline's "draw less, not smaller" rule. Every existing `emblem()` caller
  is unchanged, so the regeneration diff is exactly the nine icon files and the two backgrounds. The DMG
  background carries the badge and title in `ZoodRangmah`, an arrow between mod.config's two icon positions
  (`190, 210` / `410, 210`, 72 px icons - Finder draws the icons and names themselves) and a drag-to-install hint.
- The briefing is five lines that each fit with margin: line 3 keeps its whole sentence ("... to win via Grid
  Lockdown."), line 4 is the Bank-loss sentence on its own ("Destroying a Bank drains part of its Reserve.
  Selling one forfeits it entirely."), line 5 reads "your Banks are revealed". Widest line ~466 px; the dialog
  is 560 wide (labels 520) for headroom against font-measure differences. Height, label rows and the button are
  as before. The same hyphen-as-dash in the enemy-Lockdown HUD tooltip became a full stop.
- `buildpackage.sh` stamps `ProductName` = `PACKAGING_DISPLAY_NAME`, `CompanyName` = `PACKAGING_AUTHORS`,
  `FileDescription` = "Sungrid Protocol (OpenRA mod)"; `LegalCopyright` still credits the OpenRA developers,
  since the launcher binary is theirs. `buildpackage.nsi`'s default Start Menu folder is
  `PACKAGING_DISPLAY_NAME`; the uninstaller only removes that folder when it is empty, as before.

**Not changed here:** the Windows desktop shortcut and the macOS bundle were still named
"OpenRA - Sungrid Protocol" (`.lnk` / `.app`), the SDK's convention. Dropped by issue #115 on the owner's call.

**Verified:** `--check-yaml` exits 0 across all maps; regenerating `gen_chrome.py` changes only the eleven
`packaging/artwork/` files (every in-mod sheet byte-identical); the five briefing lines measured against the
real `FreeSans.ttf` at 14 px, and a composited mock at the widget's geometry
(`docs/concept-art/issue114-packaging-artwork-and-briefing.png`, alongside the icons at every size on light
and dark backgrounds and the DMG background). Not verified: the installers themselves - the icon/`.ico`/`.icns`
paths only run in the release workflow - and the popup in a live client.

**Files:** `mods/sungrid/uibits/gen_chrome.py`, `packaging/artwork/icon_*.png` (nine sizes),
`packaging/artwork/macos-background.png`, `packaging/artwork/macos-background-2x.png`,
`packaging/windows/buildpackage.sh`, `packaging/windows/buildpackage.nsi`, `mods/sungrid/fluent/chrome.ftl`,
`mods/sungrid/chrome/ingame-player.yaml`, `mods/sungrid/uibits/PLACEHOLDER_ART.md`,
`docs/concept-art/issue114-packaging-artwork-and-briefing.png`.

**Phase:** 4 (release packaging) / 6 (UI identity) follow-up.

**Definition of done:** Met, pending a look at the next release's installers.

### 115. The desktop shortcut, macOS bundle and Linux menu entry were named "OpenRA - Sungrid Protocol"

**Raised as:** "drop the 'OpenRA - ' prefix from the shortcut and app name" - the decision issue #114 left open.

**Problem.** The Mod SDK names the things a player double-clicks with an "OpenRA - " prefix: the NSIS desktop
shortcut (`OpenRA - ${PACKAGING_DISPLAY_NAME}.lnk`), the macOS bundle (`PACKAGING_OSX_APP_NAME`), and - via the
engine's `packaging/linux/openra.desktop.in` template, `Name=OpenRA - {MODNAME}` - the AppImage's application
menu entry. Every other visible name (installer title, Start Menu shortcut, window title, `.desktop` `Name`'s
neighbours, the DMG volume) was already the plain display name.

**Change.** Windows: the shortcut is `${PACKAGING_DISPLAY_NAME}.lnk`; the uninstaller deletes both the new and the
old name, so upgrading over an alpha36-or-earlier install does not strand the old shortcut. macOS:
`PACKAGING_OSX_APP_NAME="${PACKAGING_DISPLAY_NAME}.app"` - the DMG layout uses that variable for the icon
position and the staple step, so nothing else moves, and the background's hint already said "Drag Sungrid
Protocol into Applications". Linux: the engine template is not editable here (`engine/` is fetched), so the
mod-side `sed` pipeline that already substitutes `{MODNAME}` strips the prefix from the `Name=` line; `Exec`,
`Icon`, `StartupWMClass` and the mime handler keep their `openra-sungrid` ids, which is what the launcher scripts
and URL scheme key on.

**Verified:** `bash -n` on both shell scripts; the Linux `sed` pipeline run against the engine's actual template
produces `Name=Sungrid Protocol` with every other line unchanged. Not verified: the built packages - the
packaging workflow only runs on a release tag.

**Files:** `packaging/windows/buildpackage.nsi`, `packaging/macos/buildpackage.sh`, `packaging/linux/buildpackage.sh`.

**Phase:** 4 (release packaging) follow-up.

**Definition of done:** Met, pending a look at the next release's packages.

### 116. Nothing let a tester who isn't the author install, get help or report - beta groundwork

**Raised as:** "what would you see necessary for a first beta release? list before you implement." Owner's
answers to the follow-up questions set the scope: beta is distributed as GitHub Release downloads, feedback comes
back as GitHub Issues, the alpha38 multiplayer test only established that a LAN game is *visible* from a second
machine, and internet play has never worked - the game did not appear in the server list and a direct connect
failed, cause unknown.

**Finding.** Issue #104's Beta gate names B6 (clean-machine install) and B7 (3+ external testers, one match) as
the open items, but everything *around* those two sessions was missing, so running them would have meant the
author walking each tester through it - which is exactly what B6 says must not happen:

- **No reporting channel.** GitHub Issues is disabled, and `.github/ISSUE_TEMPLATE/` still held the Mod SDK's
  copies of OpenRA's own templates ("Report ... issues you experienced in OpenRA", contact links to OpenRA's FAQ,
  forum, Discord and IRC). Switching Issues on as-is would have routed Sungrid testers to the OpenRA community.
- **The crash dialog's "View FAQ" opened `docs/BLUEPRINT.md`.** `PACKAGING_FAQ_URL` feeds the crash dialog on all
  three platforms (Windows launcher assembly metadata, the macOS `Info.plist`, the Linux AppImage wrapper).
- **`docs/PLAYTESTING.md` gave wrong crash-log instructions.** It said an exception only reaches the terminal. Read
  at the pinned `ENGINE_VERSION`: both launchers hook `AppDomain.UnhandledException` and catch around
  `Game.InitializeAndRun`, routing to `ExceptionHandler.HandleFatalError`, which opens a new
  `exception-<UTC timestamp>.log` channel in `Platform.SupportDir + "Logs"` (no per-mod subfolder) and writes the
  engine version, mod version, map, OS and runtime before the stack trace. A packaged-build player has no
  terminal, so the doc's advice was unusable exactly where it mattered. Desyncs write
  `syncreport-<timestamp>-<client>.log` beside it; replays go to `Replays/<mod>/<version>/`.
- **No tester-facing guide.** Install warnings (the packages are unsigned on Windows; macOS signing only happens if
  the release workflow's `MACOS_DEVELOPER_*` secrets are set), the content installer, version matching, hosting,
  known issues - scattered across `README.md` and a source-build guide, or not written down.

**Online play, what the engine says.** Read in `MasterServerPinger` at the pinned commit: the host POSTs to the
master server, and the first response is logged verbatim as `Master server: ...` in `Logs/server.log`; error code 1
("Server port is not accessible from the internet.") and a following "Game has not been advertised online." are
also printed into the host's lobby chat. A positive code means the game is *not listed*. So the failed test's two
symptoms - not in the list, direct connect refused - are both what an unreachable host port produces (no forward,
host firewall, or CGNAT), and one `server.log` from a host settles it. Two more facts worth having:
`Server.DiscoverNatDevices` (UPnP/NAT-PMP) defaults to **off**, and a LAN game's discovery is a broadcast beacon,
which Tailscale does not carry - over a VPN, Direct IP is the reliable way in. Not established: whether anything
mod-side contributes. Nothing found suggests it (`mod.yaml` has no `WebServices` override, `MasterServerPinger` is
stock), but that is absence of evidence, not a diagnosis.

**Change.**

- `docs/BETA_TESTING.md` (new): download table per platform, the SmartScreen/Gatekeeper steps, the content
  installer, same-version rule, LAN hosting, **LAN/VPN + Direct IP as the supported way to play across homes**,
  the port-forward/UPnP route framed as a diagnostic ("send us `server.log`"), how to report, crash/desync/replay
  file locations per OS, what feedback is wanted, and a known-issues list mirroring the Beta gate's non-blockers.
- `.github/ISSUE_TEMPLATE/`: the three OpenRA markdown templates replaced by four issue forms - bug, crash
  (asks for the `exception-*.log`, says where it is), multiplayer/connection (connection method, host's
  `server.log`, every player's `syncreport-*.log`), playtest feedback (match setup, first-install experience,
  Lockdown reached/raided/won, hiding-to-win, balance, clarity, fun). `config.yml`'s contact links point at the
  guide and its known-issues list instead of OpenRA's channels. Labels: `bug`, `crash`, `multiplayer`,
  `playtest-feedback`, `beta-feedback`.
- `mod.config`: `PACKAGING_FAQ_URL` → `docs/BETA_TESTING.md`. Deliberately no `#fragment` - the value passes
  through `sed` on Linux/macOS and an msbuild `-p:` property on Windows, and the plain URL is the form all three
  are known to carry.
- `docs/PLAYTESTING.md`: crash-log section corrected; UPnP added as the first fix to try; the multiplayer section
  records the alpha38 result and points testers at the VPN route.
- `docs/ROADMAP.md` Beta gate: B6/B7 statuses updated with the alpha38 result; **B8** added (a non-author can
  install, find help and report unassisted - met once Issues is enabled); "How B7 gets run" (LAN/VPN, internet
  play a known issue rather than a gate - unless the VPN route fails too); the issue #49 caveat closed (desktop
  clients render normally - the alpha35 screenshot); a `beta1` cutting checklist.
- `README.md`, `CHANGELOG.md` (release history mapped through alpha39, entry for this issue), `docs/CONTRIBUTING.md`
  (tag naming through alpha39 and `betaN`, where tester reports go), `CLAUDE.md`.

**Owner actions this cannot do from the repo:** enable Issues (Settings → General → Features) and create the five
labels (an issue form silently skips a missing label).

**Open decision:** whether `beta1` is cut after B6/B7 - as the gate reads - or before them, as the build handed
to testers for B6/B7. Recorded in the gate's `beta1` checklist.

**Verified:** the four forms and `config.yml` parse as YAML; every engine claim above read from the pinned
commit's source (`ExceptionHandler.cs`, `Log.cs`, `Platform.cs`, `SyncReport.cs`, `ReplayRecorder.cs`,
`MasterServerPinger.cs`, `Settings.cs`, `OpenRA.WindowsLauncher/Program.cs`, `mods/common/fluent/*.ftl` for the UI
labels the guide quotes). Not verified: the forms as rendered by GitHub (Issues is off), the guide's
SmartScreen/Gatekeeper steps on real machines, and the VPN route itself - which is precisely what B6/B7 test.

**Files:** `docs/BETA_TESTING.md`, `.github/ISSUE_TEMPLATE/*`, `mod.config`, `docs/PLAYTESTING.md`,
`docs/ROADMAP.md`, `docs/CONTRIBUTING.md`, `README.md`, `CHANGELOG.md`, `CLAUDE.md`.

**Phase:** 4 (playtest hardening / release packaging); Beta gate B6-B8.

**Definition of done:** Met for the repo side. The gate itself still waits on B6 and B7, which only testers can run.

### 117. The window and Windows taskbar read "OpenRA" while the game loads

**Raised as:** "when opening sungrid on windows, the app tooltip still reads 'openra'" (beta01). Confirmed with the
owner: the taskbar button says "OpenRA" for the first seconds of loading, then changes to "Sungrid Protocol".
Owner's call: mod-side fixes only, no engine patch.

**Cause.** Not the file metadata issue #114 fixed. At the pinned engine, `Sdl2PlatformWindow` creates the window with
the hard-coded title `"OpenRA"`, and `Game.InitializeMod` only calls `SetWindowTitle(metadata.WindowTitleTranslated)`
at its very end - after `LoadScreen.BeforeLoad`, the loaders, the fonts and `MapCache.LoadMaps` (75 maps). The
window title is what the Windows taskbar button shows, so the whole load reads "OpenRA". When game content is
missing, `BeforeLoad` switches to the content-installer mod and returns before that line, so the first-launch
installer ran entirely under "OpenRA" too.

**Fix, mod-side.** `ModData`'s constructor initializes the mod's fluent strings (`FluentProvider.Initialize`)
immediately before it creates and `Init`s the load screen, so a load screen's `Init` is the earliest point the
translated title exists - long before the maps load. `OpenRA.Mods.Sungrid/LoadScreens/SungridLoadScreen.cs` sets
the title there, and `mods/sungrid/mod.yaml` uses it instead of `LogoStripeLoadScreen`. Two engine constraints
shaped it:

- `LogoStripeLoadScreen` is `sealed`, so the new screen derives from `SheetLoadScreen` and **wraps** a
  `LogoStripeLoadScreen` for `DisplayInner` - the drawing is the stock code, not a copy of it.
- `Renderer.Window` is `internal`. `IPlatformWindow` and its `SetWindowTitle` are public, so the screen reads the
  property by reflection (the engine does the same elsewhere, e.g. `ActorInitializer`) and calls the engine's own
  `SetWindowTitle`, keeping its `VerifyThreadAffinity` check rather than calling SDL directly. If the property
  ever disappears in an engine upgrade the lookup yields null and the title is simply set late again - no crash.

Still "OpenRA": the moments between window creation and the load screen's `Init` (engine start-up and the mod's
filesystem mount - fractions of a second). Only the engine can close that gap (the title passed into
`SDL_CreateWindow`); the owner declined an engine patch for it.

**Verified** against the pinned engine, built here: `make`; `dotnet build OpenRA.Mods.Sungrid -c Debug -warnaserror
-p:BuildProjectReferences=false` clean (negative control: a deliberate whitespace error in the new file fails it with
`IDE0055`, so the style analyzers really run - the full `make check` still dies on the known SDK-version noise in
engine files first); `--check-explicit-interfaces`, `--check-conditional-trait-interface-overrides` and
`--check-yaml` all exit 0. **Live, under Xvfb**, logging the X window title every 50 ms from launch:

| Launch | Stock `LogoStripeLoadScreen` | `SungridLoadScreen` |
|---|---|---|
| RA content installed (normal start) | "OpenRA" 0.54 s → 2.74 s | "OpenRA" 0.54 s → 1.06 s |
| No content (first-launch installer) | "OpenRA" for the whole 20 s trace | "OpenRA" 0.53 s → 0.88 s, then "Sungrid Protocol" throughout the installer |

The ~0.4 s left is window creation to `LoadScreen.Init` - the engine-only gap. A mid-load screenshot shows the load
screen unchanged (stripe, emblem, rotating loading message). The headless machine loads fast; on a slower Windows
disk the stock window spends proportionally longer as "OpenRA", which is why it was noticeable there. Not verified:
a real Windows taskbar - the next packaged release is that test.

**Files:** `OpenRA.Mods.Sungrid/LoadScreens/SungridLoadScreen.cs` (new), `mods/sungrid/mod.yaml`.

**Phase:** 4 (release packaging) follow-up to issue #114.

**Definition of done:** Met in code, pending a look at the next Windows package.

### 118. Visual survey across UI, units, world and buildings - a proposals doc, and the four cheapest fixes shipped

**Raised as:** "suggest more visual fixes and improvements. this should include the user interface, menu, buildings,
units of the game." Owner's scoping (asked before starting): a backlog-style proposal doc *plus* implement the top
items; priorities first impression / beta polish, then units (a Phase 7 start), then terrain and world; human-artist
and engine-patch items in scope as long as they are marked.

**Survey.** Two full passes over the shipped state - UI/menu (`gen_chrome.py`, every `chrome/*.yaml` versus
`common|chrome`, `mod.chrome.yaml` fonts, `metrics.yaml`, the shellmap, fluent leftovers) and in-world art (every
Sungrid actor's sheets and states, every stock actor still buildable, which stock effects Sungrid actors still fire,
the open items in issues #74/#80/#81/#107/#109/#110/#113). The findings and the resulting proposals are
**`docs/VISUAL_PROPOSALS.md`** (new): ~30 entries in six groups (A first impression, B units, C terrain and world,
D buildings, E engine-patch items, F artist briefs), each with the file that proves the current state, a concrete
proposal in this repo's vocabulary, cost, kind, and what verifies it. When one is picked up it gets its own issue here.

**Four fixes shipped in the same pass** - each a real defect the survey turned up, each S-sized, none needing a live
client to verify:

1. **The game's name was nowhere on the load screen or the main menu.** The 256x256 `logo` region of
   `uibits/loadscreen.png` (what `LogoStripeLoadScreen` centres while loading, and what `chrome/mainmenu.yaml`'s
   `Image@LOGO` shows top-right) held the bare `emblem_panel`; the only "Sungrid Protocol" on either screen was the 14px
   Bold label inside the menu panel. `gen_chrome.py` gains `wordmark_badge()`: the emblem over SUNGRID / PROTOCOL in
   ZoodRangmah (the mod's `Title` face, already used on the DMG background) with a 1px shadow and a living-green rule,
   drawn per scale so `-2x`/`-3x` stay true upscales. Only the three loadscreen sheets changed; every other
   `gen_chrome.py` output (dialog, sidebar, glyph flags, packaging artwork) regenerated byte-identical.
2. **The two fake Solar Arrays rendered stock Red Alert power plants.** `rules/fakes.yaml` `FPWR`/`FAPW` still had
   `Image: POWR`/`APWR` from the fork, while the real `POWR`/`APWR` render `sgpwr`/`sgapwr` (issue #12). So the fakes were
   the only place `powr.shp`/`apwr.shp` appeared in the game - and a decoy that looks nothing like the real building
   marks itself to any scout. Now `Image: sgpwr`/`sgapwr`, with `fake-icon:` sequences on both images pointing at
   `sgpwrfakeicon.png`/`sgapwrfakeicon.png`, which `gen_photo_cameos.py` now writes (the real photo cameo with a tilted
   sun-gold FAKE band, the convention stock RA's fake cameos use so the owner can tell them apart in the build menu).
   `FAPW`'s fake-icon carries the same `Offset: 0,0` override as `sgapwr`'s icon (issue #63).
3. **A laden Hauler Drone's wreck spilled Ore.** `SGHAU`'s `FireWarheadsOnDeath` was `OreExplosion`, copied from
   `HARV`; the Hauler only ever carries Scrap. New `ScrapExplosion` in `weapons/explosions.yaml` inherits it and sets
   `AddsResourceType: Scrap`. (The *death-triggered* drop of issues #86/#97 is a separate mechanic and was already Scrap;
   this is the cargo spill on top of it.)
4. **The Disruptor Trooper died in a napalm fireball.** `DISR` was written over the stock flamethrower (issue #14) and
   kept its `FireWarheadsOnDeath: VisualExplode` at 50% - the flamethrower's fuel tank going up. A capacitor pack
   doesn't burn, and it was the last fire effect left on a roster that has no fire weapons. Removed. Same class of bug
   as issues #102/#103 (wrongly inherited from the stock template), missed then because that audit covered `^`
   templates, not the actor an actor was *copied from*.

**Verified** against the pinned engine, built fresh (`apt-get install dotnet-sdk-8.0`, `fetch-engine.sh`, `make`):
`--check-yaml` exits 0 across all 75 maps before and after; `--check-missing-sprites` output is identical before and
after apart from the shifted line numbers of its 2317 content-missing lines (no RA content is reachable from this
container's network, so every stock `.shp` reports "not found" in both runs - that noise is the baseline, not a
regression); **negative control:** pointing `sgpwr`'s `fake-icon` at a bogus file name makes the same run report it
four times, so the new sequence really is exercised. `gen_photo_cameos.py` regenerated all 19 shipped cameos
byte-identical plus the two new fake ones; `git status` after both generators lists only the intended files.
Review render: `docs/concept-art/issue118-wordmark-and-fakes.png`.

**Not verified:** a live client. The wordmark's on-screen size in the main menu's top-right slot, the fake cameos in
the sidebar, and the Scrap spill on a map all need a desktop run (the freeware content package's mirrors are not
reachable through this environment's proxy).

**Files:** `docs/VISUAL_PROPOSALS.md` (new), `mods/sungrid/uibits/gen_chrome.py` + `loadscreen*.png`,
`mods/sungrid/bits/gen_photo_cameos.py` + `sgpwrfakeicon.png`/`sgapwrfakeicon.png`, `mods/sungrid/rules/fakes.yaml`,
`mods/sungrid/sequences/structures.yaml`, `mods/sungrid/weapons/explosions.yaml`, `mods/sungrid/rules/vehicles.yaml`,
`mods/sungrid/rules/infantry.yaml`, `docs/concept-art/issue118-wordmark-and-fakes.png`, `docs/ART_DIRECTION.md`
(stale "chrome and cursors are still stock" paragraph corrected), `CHANGELOG.md`, `CLAUDE.md`.

**Phase:** 6 (UI identity) for the wordmark; 7 (units) for the trooper; 5/world for the fakes and the spill.

**Definition of done:** the proposals doc exists and the four fixes pass the utility checks - met. Live look at the
wordmark in the menu is the next desktop-session check.

### 119. The first-impression pass: installer chrome, main menu, a Sungrid shellmap battle, Grid Reserve HUD chrome, loading tips, map previews and titles, lobby header, emblem refinement

**Raised as:** "implement A1, A2, A3, A5 and A6, A7, A8 and A9" from `docs/VISUAL_PROPOSALS.md` (issue #118). Owner's
calls, asked before starting: rework the existing desert shellmap in place rather than author a new map; rename only
the explicitly Cold-War map titles; and for A9 (an artist item) improve the emblem and wordmark by generator as far
as that goes, keeping it tagged for a designer. Every item is marked `[shipped, issue #119]` in the proposals doc;
A4 (the glyph atlas) is the one section-A item left.

**A1 - the content installer on Sungrid chrome.** `mods/sungrid-content/mod.yaml` mounts `$sungrid`, `sungrid|uibits`
and `sungrid|bits`, merges `sungrid|chrome.yaml` with a small `sungridcontent|chrome.yaml` that maps the installer's
own collection names (`background`, `panel-bg`, `panel-rule`, `panel-thinborder`, `button-highlighted-thin*`,
`modcontent/cdicon`) onto the game's grid-glass sheets, uses the game's cursor sheets (`cursors.yaml` copied with the
palette token stripped - the sheets are truecolor and the installer mod has no world rules to provide a palette), and
a new `uibits/content-bg.png` as `ModContentLoadScreen`'s image. `content.yaml` is a copy of the stock layout with the
emblem and a `TitleSmall` title on its two main panels. **Live-verified under Xvfb** - the installer is the one first-run
screen that needs no game content, so `launch-game.sh Game.Mod=sungrid` with an empty `<SupportDir>/Content` shows it
- and that run caught a real crash: the first `content-bg.png` was 1024x480 and `Texture.SetData` refuses any
non-power-of-two sheet (`Non-power-of-two array 1024x480`). Now 1024x512 with the top 1024x480 used, like the stock
1024x1024 `chrome.png`. Recorded as art rule 21 in `CLAUDE.md`.

**A2 - main menu.** The logo slot (the issue #118 wordmark badge), the tagline (now `WordWrap` under the badge) and the
version label read as one top-right block; the version label no longer overlaps the badge's lower rows. The menu
panel's title is "Main Menu" in the mod's `Title` face (ZoodRangmah 48 - 160px wide, fits the 200px panel), which no
Sungrid layout had used; a new `TitleSmall` cut (28px) carries the Grid Reserve briefing title, the lobby header and
the installer titles, where 48px would overflow the row.

**A3 - the shellmap.** Scott_NZ's desert terrain, camera path and player setup are kept; the roster is swapped by a
footprint-aware transform (same cell, same or smaller footprint, occupancy-checked where a replacement is wider):
Tesla Coils, gun turrets and AA guns → Arc Turrets / Grid Defense Turrets (2x1 where the east cell was free),
pillboxes likewise, oil derricks → Wind Turbines, both Refineries → Recycling Depots, Chronosphere and Soviet Tech
Center → Datacenters, Allied Tech Center → Cryptominer, Iron Curtain and a Service Depot → Resilience Shelters, War
Factories → Hydrogen Plants, Helipads → Drone Bays, Airfields and Forward Commands → Aerial Fabs, Radar Domes → Sensor
Array + Smart Grid Relay, Kennels → Relays, each Gap Generator → a row of three Battery Banks; every stock vehicle and
ship (tanks, jeeps, artillery, cruisers, PT boat, MRJ, MGG, naval yard) deleted; every rifle/rocket soldier → Disruptor
Trooper; plus two Hauler Drones beside the Consortium Depot, one beside the Assembly's, a Recon Drone and two Strike
Drones beside their bays. The Lua is rewritten: barracks and the five Drone Bays produce Disruptor Troopers and drones,
Assembly waves from the seven entry points are troopers plus a Strike Drone, Recon Drones fly the old MiG paths, Haulers
`FindResources()` whenever idle (the battle's dead drop Scrap along the defence line, after `SpawnsResourceOnDeath`'s
30 s hold - so the Haulers end up running to the front, which is the mode), and the Chinook/LST/paradrop/Chronosphere/
MiG/Halloween-ant machinery is gone with its `rules.yaml` overrides. 389 actors (was 401). `--check-yaml` and `make
check-scripts` pass; the placement was reviewed on a schematic over the refreshed preview (`issue119-first-impression-
pass.png`), **not in a live client** - the shellmap needs game content, which is unreachable here.

**A5 - Grid Reserve HUD and standings.** `gen_chrome.py`'s `grid_reserve_chrome()` draws, in `dialog.png`'s free
126x126 block at (897,385): a 3-slice `grid-reserve-panel`, a 16px battery glyph, 24/32px emblems, the installer's disc
icon and four 64x12 bars (`grid-reserve-bar-bg` / `-thumb` green / `-lockdown` gold / `-enemy` red); `chrome.yaml` names
each rect. Both widgets lose their `ColorBlock 00000090` for the panel; the HUD carries three bars in one slot
(banking progress, the local player's own hold *draining* in gold, an opponent's hold draining in red), the standings
two per row, and a `TitleSmall` header with the glyph. The C# reads its colours from `metrics.yaml`
(`GridReserveTextColor`, `GridReserveEligibleColor`, `GridReserveLockdownColor`, `GridReserveEnemyLockdownColor`) via
`ChromeMetrics.Get<Color>` instead of `Color.LimeGreen`/`OrangeRed`, and `GridReserveController` exposes
`LockdownDurationTicks` for the draining bars. `dotnet build OpenRA.Mods.Sungrid -c Debug -warnaserror` clean (the
engine's own Debug assemblies had to be built first - `dotnet build engine/OpenRA.Mods.Common -c Debug` - which `make`
does not do). Widgets themselves only seen live.

**A6 - fluent.** Loading tips are the grid's now ("Balancing the Grid…", "Composting Scrap…", "Calibrating Arrays…",
"Routing Surplus…", "Reclaiming Pavement…", "Topping Up the Reserve…", "Waking the Drones…", "Trimming the
Turbines…"); the command-bar tooltips no longer mention Chrono Tanks and name drones; the observer headers read
"Collectors" / "Derricks".

**A7 - previews and titles.** The real finding: a map's `map.png` and the radar minimap are drawn from
`tilesets/*.yaml`'s terrain-type `Color:` entries, not from the palette (`DefaultTerrain` falls a tile back to its
terrain type's colour), so issue #18's palette reskin never reached them. New `bits/reskin_tileset_colors.py` applies
the palette script's own `recolor_red_to_green` to those entries (temperate 5, snow 4, desert 2 with the same 0.5
bright-sand cutoff as the palette pass), and a new utility command `--refresh-map-previews` (`OpenRA.Mods.Sungrid/
UtilityCommands/RefreshMapPreviewsCommand.cs`) re-saves each map package so `Map.Save` rewrites `map.png`. Run across
all 75 maps; checked on A Path Beyond (tan 10% → 0%, green 42% → 53% of the preview, water and gems untouched).
Seven titles renamed, in the packages: Chernobyl → Reclaimed Zone, A Nuclear Winter → A Long Winter, Siberian Pass →
Northern Pass, Dual Cold Front → Dual Front, Operation: Goldmine → Operation: Salvage, Ore Lord → Grid Lord, Ore
Gardens → Solar Gardens. Caveat: a re-save rewrites the whole `.oramap` and normalises `map.yaml`, so every map's UID
changed - old replays and the server's map cache won't match these.

**A8 - lobby.** `sungrid|chrome/lobby.yaml` is the stock layout with the 32px emblem and the server name in
`TitleSmall` as a header; `metrics.yaml`'s `TextfieldColorHighlight` is living green instead of stock maroon.

**A9 - emblem and wordmark.** `emblem()`: the hexagon is filled panel-dark (so the mark holds on any background) with a
slightly heavier stroke, the sun is drawn as a limb-darkened disc with the highlight drifting up-left, the three stroked
rays are five tapered wedges, and three small panel cells sit on the horizon; the `simple` cut keeps dropping the
sub-pixel parts. The wordmark is letter-spaced with a deeper shadow. Regenerated everywhere the emblem appears (load
screen badge, mod icons, all nine app icons, the DMG background, the new HUD/lobby emblems); the sidebar's faction
marks are untouched. **Still tagged for a designer** in `PLACEHOLDER_ART.md`.

**Verified:** `--check-yaml` exits 0 across all 75 maps including the rewritten shellmap; `--check-missing-sprites`
output identical to the post-#118 run apart from the content-missing noise; `make check-scripts` (lua5.1) passes;
Release and Debug `-warnaserror` builds of `OpenRA.Mods.Sungrid` clean; the content installer screenshotted live under
Xvfb (both panels); every generator re-run leaves the untouched sheets byte-identical. **Not verified live:** the main
menu, lobby, HUD and shellmap - all need game content.

**Files:** `mods/sungrid-content/{mod,chrome,cursors,content}.yaml`, `mods/sungrid/uibits/{gen_chrome.py,dialog.png,
content-bg.png,loadscreen*.png,PLACEHOLDER_ART.md}`, `mods/sungrid/{icon*.png,chrome.yaml,metrics.yaml,
mod.chrome.yaml}`, `mods/sungrid/chrome/{mainmenu,lobby,ingame-player,ingame-observer}.yaml`,
`mods/sungrid/fluent/{chrome,mod}.ftl`, `mods/sungrid/tilesets/*.yaml`, `mods/sungrid/bits/reskin_tileset_colors.py`,
`mods/sungrid/maps/*` (75 packages re-saved; the shellmap's `map.yaml`, `desert-shellmap.lua`, `rules.yaml` rewritten),
`OpenRA.Mods.Sungrid/GridReserve/{GridReserveController,GridReserveHudLogic,GridReserveStandingsLogic}.cs`,
`OpenRA.Mods.Sungrid/UtilityCommands/RefreshMapPreviewsCommand.cs`, `packaging/artwork/*`,
`docs/concept-art/issue119-first-impression-pass.png`, `docs/VISUAL_PROPOSALS.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Phase:** 6 (UI identity); the shellmap is the first Phase 7-adjacent piece of world content.

**Definition of done:** the eight proposals implemented and checked as above - met, with the live checks of the
menu/lobby/HUD/shellmap left to the next desktop session.

### 120. Section B of the visual proposals, short of the roster: the turret's bolt, drone rockets, uplink pips, drone and Hauler wrecks, the discharge death, and cameos for the renamed stock actors

**Raised as:** "alright now do all B items" from `docs/VISUAL_PROPOSALS.md` (issue #118). Owner's calls, asked before
starting: cap B7 at its first tier (MCV, HARV, E1 - issue #121, a second PR); the wreckage-fire decision is "electrical
wrecks don't burn, buildings may"; B2 uses photo crops where the concept scenes have a subject and programmatic cameos
tagged for a designer where they don't; B2-B6 and B8 land as one PR ahead of B7. Every one of those six is marked
`[shipped, issue #120]` in the proposals doc.

Everything new is drawn by one new generator, `mods/sungrid/bits/gen_unit_effects.py`, on `gen_concept_art.py`'s
vocabulary (SD/PC/Mesh, `rotated_frames`, `save_pngsheet`), plus two new sounds in `gen_arc_sounds.py` and four crops
in `gen_photo_cameos.py`. Effect sheets render on the `effect` palette, which is the same `temperat.pal` file as
`player` but is not remapped, so they are indexed on the fixed entries only (`fx_index()`, no gold routing, no index
4); the husks and the smoke overlay render on `player` and go through `to_indexed()` like any unit sheet.

**B3 - Grid Defense Turret.** `GridPulseCannon` still inherited `^Cannon`'s 120mm shell sprite, `small_explosion`
fireball and `kaboom12.aud`, with `turret1.aud` (the machine-gun turret's) as its report, and its muzzle flash was stock
`samfire.shp`. Now: `sgpulse.png` (a `Bullet` sheet, 16 facings x 3 shimmer frames, a gold-sheathed green slug with a
white nose and a short green contrail), `sgturfire.png` (`WithMuzzleOverlay`'s `muzzle`, 8 facings x 3: gold-white
bloom, green ring, motes), `pulse_hit` in the `explosion` image (`sgpulsehit.png`, 6 frames: flash, spark ring,
scorch), a `Scorch` smudge, and `sgpulse.wav` / `sgpulsehit.wav` - a capacitor click-and-chirp and an earthing crackle,
synthesized the way issue #110's two were. `Bullet` takes a facing function, so a facings sheet works for it the same
way `Missile`'s DRAGON does.

**B4 - drone rockets.** `DroneRocket` / `.Strike` used the stock DRAGON with the `smokey` trail. Now `sgmissile.png`
(32 facings, a slim white rocket with a dark nose and a green fin band) and `sgexhaust.png` as `TrailImage` (one puff's
three-frame life: blue-white core, grey ring, motes); `med_explosion` stays.

**B5 - uplink pips.** `GrantConditionOnPowerState` switches the drones' armament through `drone-uplink` /
`drone-uplink-degraded` with nothing on screen. Three `WithDecoration`s per drone now show a 7px lamp over the
selection box: green while uplinked, amber while degraded, and red (`!drone-uplink && !drone-uplink-degraded`) for the
state neither condition covers - power Critical, armament disabled - which is the one a player most needs. Decorations
are screen-space, so art rule 13's overlay drift across image-plane facings does not apply. Negative control run: an
ungranted condition name is reported by `--check-yaml`.

**B6 - wrecks.** Both drone husks rendered the live sheet (rotors turning on the way down) and exploded in
`UnitExplodeHeli`'s napalm; the Hauler husks carried `^Husk`'s burning overlay. Now `sgdrohusk.png` / `sgdrshusk.png`
(32 facings of one wreck drawing each - rotors stopped, a boom snapped or folded, hull scorched, owner's mark kept;
`FallsToEarth` spins the facing, which is the tumble), a `DroneCrash` weapon whose effect is `drone_crash`
(`sgdronecrash.png`, 8 frames of sparks and dust, no flame; stock `kaboom25.aud`), a smoke trail on the Recon Drone's
husk to match the Strike Drone's, and `sghausmoke.png` as the Hauler husks' `WithIdleOverlay@Burns` (an 8-frame grey
plume with an ember). The decision is recorded in `docs/ART_DIRECTION.md`: electrical wrecks don't burn; buildings
keep their fireball (`BuildingExplode` untouched).

**B8 - discharge death.** `sgdischarge.png` (14 frames at the Disruptor Trooper's 20x26: a generic lit figure
flickering white and green with arcs over it, then collapsing and dissolving into motes over a scorch) replaces
`electro.tem` in every infantry `die6` - 19 sequence blocks, all the same shape, replaced by one exact-match
substitution; the SNOW tileset filename goes with it since a PNG is tileset-independent.

**B2 - cameos.** `TENT`/`BARR` crop the hero scene's crew modules (SECTOR 7 / GRID ONLINE), `ATEK`/`STEK` the Novaya
Zarya tower's glass top and its plinth, labelled BARRACKS / TECH CENTER like the stock cameos they replace (a player
only ever sees their own faction's, and 8px beats 5px). `V2RL`, `QTNK`, `PROC` are `Mesh` solids at three-quarter
view through `make_icon` (a launcher with its rail raised, a seismic hammer on a tracked hull, a sawtooth hall with two
hoppers), labelled SURGE ROCKET / TREMOR TANK / REFINERY. **Those three are tagged for a designer or a fourth source
render** in the proposals doc and `docs/ART_DIRECTION.md`. The six `icon:` sequences now point at the PNGs.

**Verified:** `--check-yaml` exits 0 across all 75 maps; `--check-missing-sprites` names none of the new sheets and
both negative controls fail as they should (`sgpulse` `Length: 4` -> "does not contain frames: 48..63"; `drone-uplinkx`
-> "consumes conditions that are not granted"); `make check-scripts` passes; `gen_photo_cameos.py` and
`gen_arc_sounds.py` re-run leave every previously shipped cameo and both arc sounds byte-identical;
`docs/concept-art/issue120-unit-effects.png` is the review render. **Not verified live** (no game content here): the
bolt and bloom in flight, the pips' placement over the selection box, the fall and crash, the discharge at e1's
frame size next to a 50x39 stock sheet.

**Files:** `mods/sungrid/bits/gen_unit_effects.py` (new), `mods/sungrid/bits/{gen_arc_sounds,gen_photo_cameos}.py`,
`mods/sungrid/bits/{sgpulse,sgturfire,sgpulsehit,sgmissile,sgexhaust,sgpips,sgdrohusk,sgdrshusk,sgdronecrash,
sghausmoke,sgdischarge}.png`, `mods/sungrid/bits/{tent,barr,atek,stek,v2rl,qtnk,proc}icon.png`,
`mods/sungrid/bits/{sgpulse,sgpulsehit}.wav`, `mods/sungrid/sequences/{misc,structures,vehicles,aircraft,infantry}.yaml`,
`mods/sungrid/weapons/{ballistics,missiles,explosions}.yaml`, `mods/sungrid/rules/{aircraft,husks}.yaml`,
`docs/concept-art/issue120-unit-effects.png`, `docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Phase:** 7 (unit identity), the effects half; the roster itself starts with issue #121.

**Definition of done:** B2, B3, B4, B5, B6 and B8 implemented and checked as above - met, with the live checks left to
the next desktop session.

---

### 121. The core roster, tier 1: the MCV, the Ore Truck and the rifleman as Sungrid art

**Raised as:** the B7 half of "alright now do all B items" (`docs/VISUAL_PROPOSALS.md`), capped at its first tier by the
owner's call before issue #120 started: MCV, HARV and E1 - the three stock sprites on screen in every match of either
faction - then stop and playtest. Shipped as its own PR behind #120 so the unit-sprite review stays separate from the
effects and YAML changes.

**What ships.** One new generator, `mods/sungrid/bits/gen_core_units.py`, on `gen_concept_art.py`'s vocabulary:

- **MCV** - `mcv.png` (32 facings, 48x40), `mcvhusk.png` (32), `mcvicon.png`. A six-wheel flatbed (track pods with a hub
  plate per axle) carrying the folded Construction Yard: crane mast along the bed on two cradles, a hook block aft,
  two array crates with panel-blue tops, a pale-steel cab with a dark windscreen band and an amber beacon, tail lamps,
  and the roster's gold conduit band along both flanks as the team-colour mark. The husk is the same model scorched,
  cab roof caved, mast thrown off and lying beside it, crates burnt down to one, with fixed-orientation decals.
- **HARV** - `harv.png` / `harvhalf.png` / `harvempty.png` (111 frames each: idle 32, harvest 8 facings x 8, dock 8,
  dock-loop 7 - the stock `harv.shp` layout, so `WithHarvesterSpriteBody`'s three images and every Start offset are
  unchanged), `hhusk.png` / `hhusk2.png` (laden / empty wreck, 32 each), `harvicon.png`. A tracked collector with an
  intake drum across the front, a covered conveyor up into an open rear hopper, an unmanned sensor cab with a beacon.
  The heap in the hopper is the fullness (none / low / mounded, in a rust-brown deliberately far from the gold ramp);
  the harvest frames cycle the drum's teeth and throw material up the conveyor mouth; the dock frames swing the
  tailgate open about its hinge and the dock-loop pours a stream out behind the truck. Dock frames are drawn at yaw 90
  (west) because that is the Refinery's `DockAngle: 256` and a single-facing animation is shown at the facing the
  engine will put the unit at.
- **E1** - `e1.png` (378 frames, 20x26, `e1.shp`'s exact layout: stand/stand2, run 8x6, shoot 8x8, liedown, prone-run,
  standup, prone-shoot, idle1/idle2, die1-5, 35 unreferenced blanks, parachute at 377), `e1icon.png`. Built from the
  Disruptor Trooper's own part drawers (`_disr_shadow`, `_disr_legs`, `_disr_torso`) so the two infantrymen are one
  army, plus a plain helmet with a dark visor (no gold - the trooper's visor is his), no discharge cell, and a carbine
  on the trooper's per-facing weapon tables with a white-gold two-pixel muzzle flash on shoot phases 1-2. Deaths are
  the articulated collapse without the electrocution flicker (that is `die6`, issue #120's discharge sheet).

**The conventions this locks (CLAUDE.md art rule 24).** Vehicles: `Mesh` solids at 32 genuine yaws, frame 0 north
(+y in model space, where the turret's gun points), yaw advancing counter-clockwise by 360/32 - the engine's own
sense (`WVec.Yaw`: 0 north, 256 west); ground origin at the frame centre plus a few rows; cast shadow from the mesh's
`draw_shadow` through `render_shadow_mask` into `indexed_strip`'s stencil, like the pedestals; no outline (rule 19);
team colour as `accent=True` faces; sub-animations facing-major; a single-facing animation drawn at the facing the
engine shows it at. Infantry: the `PC` track at 20x26, boots on the centre row, eight viewpoints, body on the remap
ramp, sharing the trooper's parts. Sheets mirror the stock `.shp` layouts frame for frame so sequences change by
Filename only.

**Verified:** `--check-yaml` exits 0 across all 75 maps; `--check-missing-sprites` names none of the eleven sheets, and
the negative control (dock-loop `Length: 8`) reports `harv.png does not contain frames: 111`;
`docs/concept-art/issue121-core-units.png` is the review render. **Not verified live** - the first live match with
the new MCV is the proposal's own verification step and the next desktop session's first job: check the MCV's
deploy into `sgfact` doesn't pop in size, the Truck's dock lines up with the Refinery, and that the rifleman reads at
RTS zoom next to the stock E2/E3 sheets it now stands beside.

**Files:** `mods/sungrid/bits/gen_core_units.py` (new), `mods/sungrid/bits/{mcv,mcvhusk,mcvicon,harv,harvhalf,
harvempty,hhusk,hhusk2,harvicon,e1,e1icon}.png`, `mods/sungrid/sequences/{vehicles,infantry}.yaml` (Filenames only),
`docs/concept-art/issue121-core-units.png`, `docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Phase:** 7 (unit identity) - the roster proper, started.

**Definition of done:** the three units drawn on locked conventions and checked as above - met; the playtest the
proposal asks for before tier 2 is the open half.

---

### 122. Section C of the visual proposals: scenery on three maps, the Scrap retune and a painted field, the civilian tech buildings

**Raised as:** "now do all C items" from `docs/VISUAL_PROPOSALS.md` (issue #118). Owner's calls, asked before
starting: the three maps are the desert shellmap, Crossfire (4p temperate) and Doubles (4p snow), one per tileset;
the civilian names are Legacy Derrick / Field Clinic / Seed Vault; only the Salvage Pile feeds the economy; all of
section C ships as one PR. C2, C3 and C4 are marked `[shipped, issue #122]` in the proposals doc, C5
`[checked, issue #122]`; C6 was A7.

Everything new is drawn by one new generator, `mods/sungrid/bits/gen_world_scenery.py`, on `gen_concept_art.py`'s
`Mesh`/greenery vocabulary; the Scrap retune is in `gen_concept_art.py` itself.

**C2 - Scrap.** The composite of the four tiers on the three reskinned ground colours
(`docs/concept-art/issue122-terrain-and-world.png`) showed the proposal's fear was right: tiers 1-2 were one small
grey plate that disappeared on the temperate ground, and the gear that carried tiers 3-4 was `LEGACY_GRAY_DARK`, a
near-black blob. `scrap_pile_draw` is rebuilt around a shared eleven-plate scatter (`_SCRAP_PLATES`) of which tier n
draws the first 3/5/8/11 - so a denser cell is the same cell with more in it, the way `gold01-04` grow, and the whole
24x24 tile fills rather than one corner - with a brighter lit edge on every plate (`lit(tone, 0.55)`), a mid-grey gear
with a dark hub, and a severed cable in its green jacket on every tier: a hue no ground has, and the one tell that
this is grid salvage rather than a rock. The shellmap carries the first hand-placed Scrap field (issue #5 asked for
one): 34 cells of `ResourceIndex 3` around (90,64), the nearest all-Clear 7x7 to the eastern Recycling Depot, density
falling off outward, so the menu's Haulers collect something before the first wreck. Regenerating `gen_concept_art.py`
then `gen_photo_cameos.py` changes `scrap01-04.png` and nothing else.

**C3 - scenery.** Six neutral 1x1 decorations in `rules/decoration.yaml`, on a `^SungridScenery` template that
inherits `^Box` (player palette, Decoration category) and adds `Crushable: CrushClasses: wall` - so anything that
crushes a sandbag rolls over them - and `Health 20000`: `SGPAN` Ground Array (three collectors on a gravel strip),
`SGSLV` Salvage Pile (`HP 10000`, `SpawnsResourceOnDeath: Scrap, Amount 3, SpawnDelay 0`, so crushing it leaves the
Scrap it was made of, immediately - the wreck timer in issue #97 is about not luring a Hauler into a fight, which a
pile in the open is not), `SGPYL` Pylon Stump (`HP 40000`, ivy up the lit leg), `SGTNK` Rain Tank, `SGRAK` Bike Shelter
(PV canopy, four hoops, a bench, one bike), `SGPLN` Planter (groundcover, shrub, sapling, ivy). The four metal ones
drop `^Tree`'s three burn overlays; the stump and the planter keep them. Each is idle + damaged (two frames), at the
1x1 roster frame and origin, no plinth and no conduit band because nothing here is grid-connected, stencil shadow
via `silhouette_shadow`. They render through `player`, not the reskinned `terrain` palette a stock tree uses: `player`
is the same stock `temperat.pal` on every tileset, so a rust plate stays rust on snow instead of being hue-shifted
with the ground (and nothing on a neutral actor is gold, so the remap ramp is never involved). Placement is by a
deterministic script (hash-ordered scan over Clear cells whose whole 3x3 ring is Clear, empty and resource-free,
seven cells from any spawn, five to seven from each other, inside the shellmap's camera oval): 14 on the shellmap,
18 on Crossfire, 12 on Doubles, as `ScnNN` actors owned by Neutral. The three maps were then re-saved with
`--refresh-map-previews` so the previews carry the new tree-coloured dots and the Scrap.

**C4 - civilian tech.** `OILB` is the Legacy Derrick: stock `oilb.shp` on purpose (old-world tech under the rust
guardrail) through `RenderSprites: PlayerPalette: legacy`, where `PaletteFromFile@legacy` loads
`bits/sungrid-legacy.pal` - every entry but 0, 4 and the remap ramp pulled 45% toward a rust hue at its own
luminance - and `PlayerColorPalette@LEGACY` remaps 80-95, so a captured derrick still shows its captor. `HOSP` is the
Field Clinic (a ward hall under a sedum roof, glazed entrance under a canvas awning, a green plus on the lit wall, a
mast lamp that blinks across the four idle frames, a collector and a rain tank in the yard) and `BIO` the Seed Vault
(a half-buried vault under a meadow roof with two vent stacks, a steel-rimmed vault door in an entrance portal, a
cold-storage plant), both 2x2 roster solids on the plinth without the band, each with a damaged state (awning down /
door blown, scorch decals through `_mesh_render(decals=)`) and a `_rubble_diamond` dead frame, on stock `hosp.shp`'s
layout (idle 0-3, damaged-idle 4-7, dead 8) and `bio.shp`'s (0, 1, 2), so `sequences/structures.yaml` changed by
Filename only; `hospmake`/`biomake` are `make_frames` build-ups for completeness. Fluent: the three names and the
derrick's and vault's descriptions; the vault still gates the same two units (`~bio` on the Blighted and the
Swarmling). The village houses stay stock, as the proposal said.

**C5 - Ore and Gems.** Established, not just assumed: `ResourceRenderer` draws both through `Palette: player`, the
stock `temperat.pal` on every tileset, so the terrain reskin never touched them (that is why Ore "kept its glint").
The Gem composite needs `gem01-04.tem` from the game content; the environment's network policy denies
`www.openra.net`, so it is a one-look desktop item, recorded in the proposals doc.

**Verified:** `--check-yaml` exits 0 across all 75 maps after the re-save; `--check-missing-sprites` names none of
the twelve new sheets, and the negative controls fire (`sgpln` `damaged-idle: Start: 2` reports
`sgpln.png does not contain frames: 2`; `PlayerPalette: legacyx` reports `Undefined player palette reference`);
`--check-yaml` also caught a round-trip mismatch in the first cut of `sequences/decorations.yaml` (a doubled
trailing newline, `CheckRunningUpdateRule`) - the lint reads files with whitespace. Regenerating both generators
leaves every other sheet byte-identical. `docs/concept-art/issue122-terrain-and-world.png` is the review render.
**Not verified live:** a crush actually dropping Scrap, the derrick under its palette, the clinic lamp's blink, and
how the scenery sits on the real tiles rather than the flat ground swatches used here.

**Files:** `mods/sungrid/bits/gen_world_scenery.py` (new), `mods/sungrid/bits/{sgpan,sgslv,sgpyl,sgtnk,sgrak,sgpln,
hosp,hospmake,bio,biomake}.png`, `mods/sungrid/bits/sungrid-legacy.pal`, `mods/sungrid/bits/gen_concept_art.py` and
`scrap01-04.png`, `mods/sungrid/rules/{decoration,civilian,palettes}.yaml`, `mods/sungrid/sequences/{decorations,
structures}.yaml`, `mods/sungrid/fluent/rules.ftl`, `mods/sungrid/maps/desert-shellmap/`, `crossfire.oramap`,
`doubles.oramap`, `docs/concept-art/issue122-terrain-and-world.png`, `docs/{VISUAL_PROPOSALS,ART_DIRECTION,
ROADMAP}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Phase:** 6 (world identity) - the scenery remainder, on the three maps testers will play; the other 72 maps are a
map-by-map placement job, not a pass.

**Definition of done:** C2-C4 shipped and checked as above - met; C5's Gem look and the live checks are the next
desktop session's.

---

### 123. Four reversals after a live look: the rifleman, the renamed-actor cameos and the turret's shell back to stock, the derrick palette dropped; scene cameos for the MCV and the Ore Truck

**Raised as:** "please bring back the original infantry unit sprites", "the barracks cameo should only be changed
when the actual building is also changed", "ore miner cameo: background looks bland. leave it original or come up
with a rendering", and a screenshot of a temperate match where the derricks "seem to be the desert version".
Owner's calls, asked before starting: the rifleman only (the Disruptor Trooper has no stock original and the
discharge death stays); all seven of issue #120's renamed-actor cameos, not just the Barracks; a scene render for
both #121 vehicle cameos rather than the stock `.shp`.

**Rifleman.** `sequences/infantry.yaml`'s `e1` is back on `e1.shp`; `e1.png` and the unwired `e1icon.png` are
deleted and the whole E1 section (figure, rifle, shoot, prone, die, parachute, the 378-frame sheet) is removed
from `gen_core_units.py`, so regenerating cannot bring the file back. The drawing is in git history at the #121
commit for a later tier. Art rule 24's infantry half is now a recorded convention without a shipped instance.

**Cameos.** The rule the owner stated - *a cameo changes only when its actor's in-world art does* - is now art
rule 1's last sentence. `TENT`/`BARR`/`ATEK`/`STEK`/`V2RL`/`QTNK` point back at their stock `.shp` cameos (`PROC`'s
`procicon.png` was never wired; deleted with the rest), the four crops are gone from `gen_photo_cameos.py`'s
`CROPS` and the three meshes and `mesh_cameo` from `gen_unit_effects.py`. Proposal B2 is marked withdrawn and
reopens with each actor's own art pass.

**Ore Truck and MCV cameos.** `scene_cameo()` in `gen_core_units.py` replaces the `make_icon` panel for the two
vehicles: a sky ramp into a warm haze at the horizon, a lit verge, a ground plane in the terrain green with a
hard-standing under the vehicle, the mesh at three-quarter view scaled 1.75x with its cast shadow, under the
same border and label strip as every other cameo. It is the photographic cameos' tonal range (dark sky, lit
subject, dark foot) without pretending to be a photograph.

**Grid Defense Turret.** A fourth call in the same session: "the grid turret was better before as a heavy anti
tank defense". Its numbers never changed in #120 (6000 damage, 30-tick reload, the same armour table); the shell,
fireball and cannon report became a bolt, a flash-ring and a capacitor chirp, and that read as a lighter weapon.
All of B3 is back to stock: `GridPulseCannon` is `^Cannon`'s 120mm shell with `turret1.aud`, `sgtur`'s `muzzle`
is `samfire.shp` again, the `sgpulse` image and the `pulse_hit` explosion are gone from `sequences/misc.yaml`,
the three sheets and two sounds are deleted and their drawers removed from `gen_unit_effects.py` and
`gen_arc_sounds.py` (`arcfire.wav` / `disrfire.wav` are byte-identical after the re-run).

**Derrick.** The screenshot showed what the `--check-yaml` pass could not: the 45% rust pull on every palette
entry turned the whole `oilb.shp` tan, i.e. the desert tileset's look, on temperate ground. Rather than tune a
palette blind, `RenderSprites: PlayerPalette: legacy` is gone from `OILB`, `PaletteFromFile@legacy` and
`PlayerColorPalette@LEGACY` from `rules/palettes.yaml`, `sungrid-legacy.pal` and its writer from
`gen_world_scenery.py`. The Legacy Derrick keeps its name on the stock colours. If a rust look is wanted later,
the fix is a shift on the derrick's own grey/brown entries only, checked live, not a whole-palette pull.

**Verified:** `--check-yaml` exits 0 across all 75 maps; `--check-missing-sprites` reports nothing new (its
remaining lines are stock content files absent in this environment); `make check-scripts` passes; re-running all
six generators changes only `harvicon.png` and `mcvicon.png`. `docs/concept-art/issue123-cameos.png` shows the
two new cameos beside photographic ones. **Not verified live:** the cameos in the sidebar.

**Files:** `mods/sungrid/bits/{gen_core_units,gen_unit_effects,gen_photo_cameos,gen_world_scenery,gen_arc_sounds}.py`,
`mods/sungrid/bits/{harvicon,mcvicon}.png` (regenerated), deleted `mods/sungrid/bits/{e1,e1icon,tenticon,barricon,
atekicon,stekicon,v2rlicon,qtnkicon,procicon,sgpulse,sgturfire,sgpulsehit}.png`, `{sgpulse,sgpulsehit}.wav` and
`sungrid-legacy.pal`, `mods/sungrid/sequences/{infantry,structures,vehicles,misc}.yaml`,
`mods/sungrid/weapons/ballistics.yaml`, `mods/sungrid/rules/{civilian,palettes}.yaml`, `docs/concept-art/issue123-cameos.png`,
`docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Phase:** 7 (unit identity) and 6 (world) - corrections from the first live look at #120-#122.

**Definition of done:** the four reversals and the two cameos as above - met.

---

### 124. The glyph atlas: stock-yellow highlights to sun gold, Random lobby plaques in the faction plaque style

**Raised as:** "alright do the glyph atlas too" - proposal A4 of `docs/VISUAL_PROPOSALS.md`, the one section-A item
issue #119 left open.

**What the atlas is.** `uibits/glyphs*.png` is the sheet every `^Glyphs` collection in `chrome.yaml` draws from:
the production tab icons and their disabled / alert rows, the order and stance buttons, the command bar, the cash /
power / clock tooltip icons, checkmarks, the lobby bits and the `flags` column. All of it was still the stock Red
Alert sheet except the two faction-logo plaques `gen_flags()` patched in (issue #41) and the sub-faction flag
corrections. The 2x and 3x sheets are stock's own redrawn, anti-aliased art, not upscales of the 1x one.

**Fix.** `gen_flags()` is now `gen_glyphs()` in `uibits/gen_chrome.py`, still a patch over the stock sheet rather
than a regeneration (the rest of the atlas is stock content that is not being replaced), with two additions:

- `regold_icons()` recolours RA's brand yellow (255,192,0) wherever it appears in the icon area - the production
  tabs' alert row, the selected-stance row and the two admin crowns - to the locked `SUN_GOLD`, per pixel, keeping
  the alpha and the lightness offset of stock's lighter variants. It matches the stock hue at full saturation, which
  `SUN_GOLD` (s = 0.74) is not, so a second run finds nothing: the three sheets are byte-identical across re-runs.
  The flag column is excluded (Spain and China have yellows of their own).
- The three Random plaques (`RandomSoviet`, `RandomAllies`, `Random`) are `flag_plaque()` with a new `question_mark()`
  mark - a white hook, stem and dot drawn supersampled like the emblems, since the mod's Title face renders a "?"
  too small at 15px - framed in the Assembly green, the Consortium gold and a neutral grey, instead of stock's red,
  blue and grey boxes.

**Deliberately not done: the red cash / power / clock "critical" icons stay stock red.** A4 proposed moving them
to amber, but `docs/ART_DIRECTION.md`'s guardrail and its palette table keep the RTS alert colour language
unchanged from stock, and a red low-cash icon is that language. The locked doc wins over the survey.

**Verified:** only the intended cells changed - a per-cell diff of the 1x sheet against the committed one lists
exactly the twenty cells that held stock yellow and the three Random rows, nothing else; `chrome.yaml` is untouched;
re-running `gen_chrome.py` changes only the three glyph sheets, and running it twice leaves them byte-identical;
`./utility.sh --check-yaml` exits 0 across all 75 maps. `docs/concept-art/issue124-glyphs.png` is the before /
after strip at all three scales. **Not verified live:** the atlas in the sidebar and the lobby dropdown.

**Files:** `mods/sungrid/uibits/gen_chrome.py`, `mods/sungrid/uibits/glyphs{,-2x,-3x}.png` (regenerated),
`docs/concept-art/issue124-glyphs.png`, `docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Phase:** 6 (UI identity) - the last section-A item of the visual survey.

**Definition of done:** A4 as proposed, minus the alert reds - met.

---

### 125. Section D of the visual proposals, short of the stock buildings: team rings on the defences, derived rubble for twelve actors, paver aprons, production and docking cues

**Raised as:** "alright implement all the Ds too", after the proposals for D2-D6 were put to the owner with a
recommendation per item (D2 narrowed to the defences; D5 as its own pass, Refinery first). Shipped here: D2, D3,
D4 and D6. D5 follows as issue #126.

**D2 - team colour on the defences (narrowed).** The survey counted raw remap pixels, which penalises small
sprites for being small; as a share of the sprite, the Sensor Array, Wind Turbine and Relay sit at 13-20%, above
the Construction Yard, and issue #108's plinth band carries every roster building's owner at half zoom
(`docs/concept-art/issue125-buildings-finish.png`'s predecessor composite, reviewed before this pass). The two
real gaps were the defence pedestals, which have no plinth: ~5% on the Arc Turret, with the feed lug its only
tell. Now the Arc Turret's chamfer step between drum and race and the Grid Defense Turret pad's outer race ring
are `accent=True` faces - a full ring, visible around the head at every facing (the Arc Turret's remap share
goes 5% -> 16%, the pad's 7% -> 19%). Nothing else in D2 was done; the roster did not need it.

**D3 - rubble, derived.** `dead:` existed only on the two arrays, the Hydrogen Plant and the Yard; ten roster
buildings and both defences popped out of existence. Rather than twelve more hand-drawn piles, `wreck_mesh()`
derives the wreck from the building's own damaged mesh the way `make_frames()` derives the build-up: every face
flattened to about a fifth of its height (varied per face), charred toward `DAMAGE_SCORCH`, nudged apart so the
solids crack open; most of the plinth band's accent faces are dropped (an intact band read as an undamaged
plinth) and the survivors are the conduit stubs that say whose wreck it was. `wreck_frame()` composes that over
`_rubble_diamond()` with slabs, chips, a conduit stub and embers placed by `_scatter()`, then the usual stencil
shadow. The two pedestals go through the same path at their own origins and yaw 0, with a smaller pile. Twelve
`*dead.png` sheets, `WithDeathAnimation: DeathSequence: dead` on each actor (the Battery Bank is `SILO`), `Tick:
800` like the existing four. Every wreck keeps 60-190 remap pixels.

**D4 - paver aprons.** Every Sungrid building stood on stock `bib2.tem` / `bib3.tem` / `mb*.tem`: tan Red Alert
concrete, per tileset. `WithBuildingBib` (the Cnc trait the mod uses) lays `Dimensions.X` x 2 one-cell frames
over the bottom two rows of the building's dimensions, row-major, or one row for `HasMinibib`, through the
*terrain* palette. `bib_tile()` draws one 24x24 cell of a continuous paver grid at native resolution - three
pavers per cell, grass joints on the foliage ramp, a dark kerb and a ragged, hash-thinned rim on the three outer
edges - and four sheets cover every Sungrid footprint: `sgbib2` (3x2), `sgbib3` (2x2), `sgmbib1` (1x1),
`sgmbib2` (2x1). **The finding that cost a render:** the desert terrain palette is a different palette, not a hue
shift of the temperate one - the same index that is concrete grey on temperate is red on desert, so one sheet
came out red and teal there. Each sheet is therefore indexed once per tileset against that tileset's own
`sungrid-*-terrain.pal` (never index 0, never the ShadowIndex 3-4) and the sequences list `-snow` / `-desert`
variants exactly as the stock bibs did; interior gets the temperate sheet by default. Fourteen `bib:` nodes
changed; `arct`'s and `sgshl`'s offsets are kept.

**D6 - production and docking cues.** The Drone Bays had `Production` but no `WithProductionOverlay`; the Depot
had a `DockHost` but no `WithDockedOverlay`. Both engine traits exist in the pinned build and both are plain
overlays at the body's frame size: `sgdrnprod.png` runs a fast two-light chase over the Drone Bay's eight pad
markers (the same boxes at the same positions, so the overlay replaces the idle ring's slow blink while a queue
builds), `sgdraprod.png` adds a row of work lights under the Aerial Fab's front eave that the body does not have,
and `rcyddock.png` arcs three scrap plates from the bay's near edge into the heap while a Hauler unloads. All
three sheets are asserted to carry zero remap-ramp pixels (`overlay_sheet()`), the production overlays are gated
`!build-incomplete`, and the dock overlay loops through the engine's `PlayThen` while docked.

**Verified:** `--check-yaml` exits 0 across all 75 maps; `--check-missing-sprites` is clean and each of four
negative controls fails by name (a `dead` block lengthened to 2, `production-overlay` to 9, `docking-overlay` to
7, a bib's `Length: *` set to 7 - the last reported on the `-snow` variant first, which shows the per-tileset
sheets are read); `make check-scripts` passes; re-running `gen_concept_art.py` then `gen_photo_cameos.py` a second
time leaves every sheet byte-identical, and the first run changed only the four D2 sheets plus the new files.
`docs/concept-art/issue125-buildings-finish.png` is the composite: each wreck beside its building, the aprons on
all three terrain palettes with a building standing on each size, the overlay frames over their bodies. **Not
verified live:** any of it - a death, a bib under a placed building, a production run, a docking.

**Files:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/{arct,arctmake,sgturpad,sgturmake}.png`
(regenerated), new `mods/sungrid/bits/{sgcry,sgdai,sgdrn,sgdra,sgrel,sgshl,sgsns,sgwnd,sgvlt,rcyd,arct,sgtur}dead.png`,
`{sgbib2,sgbib3,sgmbib1,sgmbib2}{,-snow,-desert}.png`, `{sgdrnprod,sgdraprod,rcyddock}.png`,
`mods/sungrid/sequences/structures.yaml`, `mods/sungrid/rules/structures.yaml`,
`docs/concept-art/issue125-buildings-finish.png`, `docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`,
`CHANGELOG.md`.

**Phase:** 6 (world identity) - the roster's finish.

**Definition of done:** D2 (defences), D3, D4 and D6 as proposed - met. D5 is issue #126.

---

### 126. D5, first building: the Materials Refinery as Sungrid art

**Raised as:** the D5 half of "alright implement all the Ds too", on the recommendation put to the owner with the
D proposals: the Refinery alone first (in every base, already renamed, the Depot beside it is a Sungrid solid),
then a live look before the War Factory, the two barracks and the Tesla Coil.

**The building.** `sgproc_mesh()` in `gen_concept_art.py`, a new `"proc"` frame family (90x72, plinth half 27: a
3x3 plinth under `PROC`'s 3x4-dimension footprint `_X_ xxx X== ===`, one row taller than the Hydrogen Plant's
frame so the tower has headroom). A processing hall under a sawtooth PV roof along the left flank with a loading
door framed in the team colour; a sorting tower on the top cell (the footprint's lone `X`) with a PV cap, a team
band and a short stack; an open intake hopper on the near edge, right of the bottom corner, which is where the
Ore Truck docks (`DockOffset` one cell south, `DockAngle` 256, pouring east - the geometry was read off the
rules, not guessed); a conveyor climbing from the hopper to the tower whose cleats move in the idle animation
(8 frames, Tick 100, `ANIM`); two storage silos hooped in the team colour at the right corner; a bed, a tree
and shrubs in the near-left quadrant, clear of the PV roof. Damaged: the conveyor broken, a roof tooth burnt
through, the stack down, a silo's dome gone, the team parts rust. The wreck is `wreck_mesh()`'s (issue #125),
the build-up `make_frames()`'s, the apron `sgbib2`. `PROC` now carries `RenderSprites: Image: sgproc` (the
`FACT` -> `sgfact` pattern) and loses its `WithIdleOverlay@TOP`: the stock `proctop` was the refinery's own
motion, and here the motion is in the body. The stock `proc:` sequence block stays, unreferenced, like `fact:`.

**The cameo.** No photographic source holds a refinery, and issue #123 found a flat panel beside the photographic
set reads as unfinished, so the cameo is a `scene_cameo()` render like the MCV's and the Ore Truck's. That
function and its five sky and ground constants moved from `gen_core_units.py` into `gen_concept_art.py` (which
`gen_core_units.py` already imports from) with a `canvas` parameter: a vehicle fits 56x44 at 1.75x, a building
needs 110x90 at 0.8x. `mcvicon.png` and `harvicon.png` are byte-identical after the move.

**One rendering rule confirmed the other way round.** Art rule 15 says a band *prism* must stay at `order=0`
because its top cap is a full disc; the tower's band is a *box* with `top_face=False`, and at order 0 the tower's
own walls sorted over it and it vanished. A box band with no top face takes an `order` override safely, and
needs one.

**Verified:** `--check-yaml` exits 0 across all 75 maps; `--check-missing-sprites` is clean and the negative
control (`damaged-idle` lengthened to 2) fails naming `sgproc.png`; all three generators are byte-identical on
a second run, and the first run changed only the four `sgproc*` sheets. `docs/concept-art/issue126-refinery.png`:
two idle frames, damaged, the wreck, two build-up frames, the Hydrogen Plant for scale, the cameo. **Not verified
live:** the sprite over its footprint and hit shapes, the Ore Truck docking against the hopper, the cameo.

**Still open in D5:** `WEAP`, `BARR`/`TENT`, `TSLA` (as an Arc Pylon), in that order, each its own pass after the
owner's look at this one.

**Files:** `mods/sungrid/bits/{gen_concept_art,gen_core_units}.py`, new
`mods/sungrid/bits/{sgproc,sgprocmake,sgprocdead,sgprocicon}.png`, `mods/sungrid/sequences/structures.yaml`,
`mods/sungrid/rules/structures.yaml`, `docs/concept-art/issue126-refinery.png`,
`docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Phase:** 6 (world identity): the first stock building replaced since the roster itself.

**Definition of done:** the Refinery as above, on the roster's conventions, with wreck, build-up, apron and
cameo - met.

---

### 127. D4 taken back: the paver aprons withdrawn, stock bibs under every Sungrid building again

**Type:** art / live-look correction · **Phase:** 6 · **Status:** done

**Why.** The first live look at issue #125's pass. The owner's screenshot (temperate, an early Assembly base: the
Construction Yard, a Solar Array, the Drone Bay and a barracks) showed every Sungrid building standing on a grey
grid of pavers that read as tiled flooring laid under the base rather than as ground, and the verdict was "go back
to stock OpenRA / RA". Same posture as issue #123: a live look wins over a composite, and the correction is
total, not a retune — the pattern, pitch and tones are not the problem, the second ground texture is.

**What changed.**

1. `mods/sungrid/sequences/structures.yaml`: all sixteen `bib:` nodes that pointed at `sgbib2` / `sgbib3` /
   `sgmbib1` / `sgmbib2` are back on the stock bibs they carried before issue #125, node for node: `bib2.tem`
   (`.sno` / `.des`) under the 3-wide buildings, `bib3.tem` under the 2-wide ones, `mbSILO` / `mbSAM` / `mbGAP` /
   `mbIRON` / `mbFTUR` minibibs on the 1x1 and 2x1 actors — the Wind Turbine keeps `mbSILO` from issue #100. The
   Materials Refinery (`sgproc`, issue #126, which never had a stock node) takes stock `proc:`'s `bib2`.
2. `mods/sungrid/bits/gen_concept_art.py`: the D4 section (`bib_tile()`, `bib_frames()`, `BIBS`, `BIB_TILESETS`,
   `_load_pal()`, `_nearest_in()`, the paver tones) and its twelve-sheet write loop are removed, so the generator
   writes exactly the sheets the mod ships. The twelve `sgbib*` / `sgmbib*` sheets are deleted.
3. Nothing else from issue #125 moves: the defence rings (D2), the twelve wrecks (D3) and the production and
   docking overlays (D6) stand, and so does the per-tileset terrain-palette finding (CLAUDE.md art rule 26) — it
   is still true for the next thing rendered through `terrain`, there just is no such thing shipped now.

**Verification.** `./utility.sh --check-yaml` exits 0 across all 75 maps; `--check-missing-sprites` reports exactly
32 more misses than `main` does in this container, all of them `bib2`/`bib3` `.tem`/`.sno`/`.des` — the RA
content is not installed here, so every stock sprite is "not found", the same way `bib3.sno` already was for
the three stock-bib actors on `main`; every mod PNG resolves; `make check-scripts` passes; `gen_concept_art.py` then `gen_photo_cameos.py` then `gen_core_units.py`
leave every committed sheet byte-identical and write no `sgbib*` file. Not verified live: the owner's own
screenshot is the before; the after is the stock look every pre-#125 build already had.

**Files:** `mods/sungrid/sequences/structures.yaml`, `mods/sungrid/bits/gen_concept_art.py`, twelve deleted
`mods/sungrid/bits/{sgbib2,sgbib3,sgmbib1,sgmbib2}{,-snow,-desert}.png`,
`docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Definition of done:** every Sungrid building on the stock bibs again, no apron sheet or generator code left,
validation as above - met.

---

### 128. The Construction Yard and the Materials Refinery off white: stock-concrete grey, with surface detail

**Type:** art / live-look correction · **Phase:** 6 · **Status:** done

**Why.** The owner's first live look at a base (the same screenshot as issue #127): the Construction Yard (`sgfact`)
and the Materials Refinery (`sgproc`) were `PALE_STEEL` white and did not sit with the stock buildings next to them,
nor with the roster's own buildings. Both halls were the concept renders' hangar white; on the ground, next to a stock
barracks and a Solar Array, the two largest buildings in the base read as a different mod. A second note from the
same look: both wanted a little more detail.

**What changed.**

1. **Material.** Four candidates were rendered through the real pipeline (`to_indexed`, the player palette, a
   team colour) in a row beside the shipped Hydrogen Plant, Drone Bay, Cryptominer and Solar Array on the
   screenshot's ground colour: the current `PALE_STEEL`, `LEGACY_GRAY` (stock Red Alert's concrete value, the
   Cryptominer's body), `dim(PALE_STEEL, 0.4)` and `STEEL` (the Drone Bay's body). The owner chose `LEGACY_GRAY`
   for the two buildings only; the Hydrogen Plant's tanks, the Aerial Fab Bay, the Wind Turbine, the Sensor Array
   and the Relay keep pale steel until seen live. In `sgfact_mesh()` and `sgproc_mesh()` every `PALE_STEEL` is
   `LEGACY_GRAY` (the hall, the hopper, the silos, the conveyor cleats, the Yard's unlit beacon); the darker
   `STEEL` frame members, the PV roofs and the gold accents are unchanged.
2. **Detail, Refinery.** A ribbon window with a sill along the hall's left flank, a louvre set left of the door,
   a seam at sill height; on the tower a walkway band at mid height, a window band under the PV cap and a ladder
   up its near face; the process pipe from the hall to the tower with a riser; a two-bar grate across the hopper
   mouth; a control cabin with a window beside the hopper; a catwalk between the two silos.
3. **Detail, Yard.** A window strip with a sill left of the door and a louvre set right of it, a seam at sill
   height along the near wall, a hexagonal vent stack on the vault's right shoulder, a parts stack (steel crate,
   rust crate) and two drums in the yard, a work light on each front gantry post (`WORK_LIGHT`, the fixed tone
   from the production overlays, so nothing new goes near the gold radius).
4. Every mark is a `top_face=False` box at `order=1`/`2` on a wall the camera sees (the -x and -y faces at
   `BUILDING_YAW`), at least 0.6-0.9 units thick so it survives the 4x downscale (rule 10), on `dim(hall, ...)`,
   `PANEL_BLUEBLACK` or `WORK_LIGHT` so none of it lands on the remap ramp. Regenerated: `sgfact.png`,
   `sgfactmake.png`, `sgproc.png`, `sgprocmake.png`, `sgprocdead.png` (the derived wreck follows its mesh) and
   `sgprocicon.png` (the scene cameo follows the actor's art, rule 1); `sgfactdead.png` is not derived and is
   unchanged, as is `FACT`'s stock cameo. Frame sizes and counts are unchanged, so no sequence YAML moves.

**Verification.** Remap-ramp count of frame 0: `sgfact` 389 before and after, `sgproc` 311 to 305 (the new pipe
occludes six pixels of the tower band) - the grey never routes onto the ramp. `./utility.sh --check-yaml` exits 0
across all 75 maps; `--check-missing-sprites` reports exactly the same set as the issue #127 run; `make
check-scripts` passes; the three generators are byte-identical on a second run and the first run changed only the
six sheets above. `docs/concept-art/issue128-yard-refinery.png`: both buildings on `main` beside the Hydrogen Plant
and the Cryptominer, then the new idle and damaged frames, at 3x. **Not verified live:** the marks at 1x on the
battlefield; the owner's look is the test, as it was for the material.

**Files:** `mods/sungrid/bits/gen_concept_art.py`, `mods/sungrid/bits/{sgfact,sgfactmake,sgproc,sgprocmake,sgprocdead,sgprocicon}.png`,
`docs/concept-art/issue128-yard-refinery.png`, `docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`,
`CHANGELOG.md`.

**Definition of done:** both buildings on the chosen grey with the detail above, the rest of the roster untouched,
validation as above - met.

---

### 129. Photographic cameos from the owner's renders for the seven actors that had none

**Type:** art · **Phase:** 6/7 · **Status:** done

**Why.** The owner did not like the cameos made in Claude: the three `scene_cameo()` renders (MCV, Ore Truck,
Materials Refinery) sat beside nineteen photographic crops and read as a different kind of image, and the four
stock buildings still in the tree carried stock Red Alert cameos. The owner asked for an Ideogram prompt for a 3D
render of everything missing.

**What happened.**

1. **Prompt.** Written to match the existing sources (`desert_base2.png`): photorealistic 3D, spec-sheet layout,
   elevated three-quarter view, golden-hour desert, one subject per concrete slab with clear ground between, no
   text. Subjects described in the mod's fiction: Refinery (hopper, conveyor, sorting tower, silos, sawtooth PV
   roof), War Factory (open-fronted PV-roofed hall, gantry crane, tracked chassis inside), Assembly Barracks
   (hardened block, sandbags, red flag), Consortium Barracks (modular, solar canopy, gold flag), Arc Pylon
   (lattice pylon, electrode ring, violet discharge), MCV (six-wheel truck, folded crane, container), Ore Truck
   (six-wheel hauler, tipping bed of ore). A second prompt covers the B7 vehicles and infantry for later. The
   owner generated four renders at 2000x1125.
2. **Choosing crops.** A scratch script cut every subject from every render through the real cameo recipe
   (`make_photo_icon`: cover-fit to 64x48, vignette, label, border) into a 7x4 contact sheet at 4x, and the owner
   chose: Refinery from render 4, MCV and Ore Truck from 1, War Factory from 3 (the hangar with tanks reads as
   a factory), both barracks from 1, Tesla Coil from 2 (ring and discharge on clean sky). The owner also chose
   to put all seven live now, the four stock buildings ahead of their sprites — an exception to issue #123's rule,
   recorded in `CLAUDE.md` art rule 1, and a reasoned one: the renders are the D5 design reference.
3. **Wiring.** `gen_photo_cameos.py`: seven `CROPS` entries on `ideogram-base-{1..4}.jpg`, `LABEL_OVERRIDES` for
   the seven (`Materials Ref`, `MCV`, `Ore Truck`, `War Factory`, `Asm Barracks`, `Con Barracks`, `Tesla Coil` -
   the actor's in-game name, not the planned Arc Pylon), `FAKES` gains `weap` and `tent` so the fake War Factory
   and fake Consortium Barracks get the stamped variant. `gen_concept_art.py` no longer special-cases the
   Refinery's icon (the generic programmatic fallback, overwritten by the photographic pass like every other
   building); `gen_core_units.py` no longer writes `mcvicon`/`harvicon` and no longer imports `scene_cameo`,
   which stays in `gen_concept_art.py` unused. `sequences/structures.yaml`: `weap`, `barr`, `tent`, `tsla`
   `icon:` (and the two `fake-icon:`) nodes point at the new PNGs. New sheets: `weapicon`, `weapfakeicon`,
   `barricon`, `tenticon`, `tentfakeicon`, `tslaicon`; rewritten: `sgprocicon`, `mcvicon`, `harvicon`.

**Verification.** `./utility.sh --check-yaml` exits 0 across all 75 maps; `--check-missing-sprites` loses exactly
five entries against the issue #128 run (`weapicon.shp`, `weaficon.shp`, `barricon.shp`, `tenticon.shp`,
`tslaicon.shp`, which the RA content is not installed here to serve) and gains none, so every new PNG resolves;
`make check-scripts` passes; the three generators change only the nine cameos and are byte-identical on a second
run. `docs/concept-art/issue129-cameos.png` is the nine at 4x. Not verified live.

**Files:** `docs/concept-art/cameo-sources/{ideogram-base-1,2,3,4}.jpg` and its `README.md`,
`mods/sungrid/bits/{gen_photo_cameos,gen_concept_art,gen_core_units}.py`, nine `mods/sungrid/bits/*icon.png`,
`mods/sungrid/sequences/structures.yaml`, `docs/concept-art/issue129-cameos.png`,
`docs/{VISUAL_PROPOSALS,ART_DIRECTION}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Definition of done:** every actor in the build menu on a photographic cameo except `FACT` (stock by the owner's
choice, issue #107) and the stock units B7 has not reached - met.

---

### 130. D5 closed: the War Factory, both barracks and the Tesla Coil as the Arc Pylon, drawn to the owner's renders, animated

**Type:** art · **Phase:** 6 · **Status:** done

**Why.** Issue #129 put photographic cameos from the owner's Ideogram renders on four buildings whose sprites were
still stock Red Alert, and the owner asked for in-world art to match, animated, all four in one PR (the
one-per-PR, live-look-between rule of issue #126 set aside at the owner's call) and the Tesla Coil renamed
Arc Pylon with the art. Each building is drawn to the render its cameo was cut from (`ideogram-base-1..4.jpg`),
on the roster's conventions: `LEGACY_GRAY` concrete (issue #128), PV roofs, gold accents on the remap ramp, its
own plot, build-up and wreck derived.

**The four.**

1. **War Factory, `sgweap`** (3x3 family, 90x60). A PV-roofed assembly hangar: the near-left half an open bay
   under the roof with two tracked hulls on the floor and three pillars on the open edge, the near-right half
   the solid workshop block with a window strip, louvres, a sill seam and a beacon mast; four PV sawteeth along
   the roof (the Refinery's tooth, run along x; the panel quads lifted to `lit(PANEL_BLUEBLACK, 0.3)` because
   plain blue-black on a slope reads grey at 1x). **Idle, 8 frames at Tick 150:** a loading gantry on the apron
   outside the bay, where it is in view - two posts, a beam, a gold trolley running out and back with its hook
   line - and the beacon on five of eight. The first draft put the crane inside the bay with an `order`
   override on the trolley, which drew it over the roof (an override is a layer, not a depth); outside, at
   order 0, it sorts itself. **Door:** the roller door the vehicles leave through is a dark opening in a gold
   frame on the body and the `WithProductionDoorOverlay` sheet `sgweapdoor.png` on top - `sgweap_door_mesh`,
   the panel rising into its drum over ten frames, then the same ten damaged (`build-top` / `damaged-build-top`).
   The engine scrubs that sequence toward its last frame while the produced unit stands on the exit cell and
   back after. The door is steel, not gold, because an overlay sheet carries no remap pixels (`overlay_sheet`
   asserts it). **Damaged:** a roof tooth burnt through, a bay pillar gone, the gantry beam down with its
   trolley on the apron, the door frame dead, scorch. `WEAF`, the fake, renders the same image, as `FACF`
   already rendered `sgfact`. `place:` is the last build-up frame, for `SequencePlaceBuildingPreview`.
2. **Assembly Barracks, `sgbarr`** (2x3 family, 66x54). A squat hardened concrete block under a raised parapet
   and a flat PV field, a recessed doorway in a gold frame on the near-right face with a sunken sandbagged
   approach out to the plinth edge, slit windows on the near-left face, a window strip, a seam, a vent stack
   and an antenna. **Idle, 10 frames at Tick 100** like the stock barracks: the owner's flag waving on a pole
   at the near-right corner (`flag()`: a three-strip pennant toward -y, each strip an `accent` poly in both
   windings because the renderer culls by winding, so it takes team colour exactly as stock RA's flags do).
   **Damaged:** the flag torn to one dim strip, the roof panel burnt, sandbags scattered, the doorway scorched.
3. **Consortium Barracks, `sgtent`** (2x3). Two light modular crew containers (`lit(LEGACY_GRAY, 0.3)`, the
   Consortium's lighter grey) with window strips, doors with gold jambs and seam lines, a deck in front where
   the squads form up, a PV canopy on four slim pale-steel posts over everything, planters on the deck, the
   same waving flag. **Damaged:** the canopy's near half dropped on its posts, one container scorched, the
   flag torn. `TENF` renders the same image.
4. **Arc Pylon, `sgtsla`** (new `pylon` family, 40x62, `Offset: 0,-13` on every body sequence like the stock
   Tesla Coil's). A steel lattice tower on the 1x1 pad: four legs converging through four tiers of X bracing
   on concrete feet, a transformer with bushings and radiator fins at the foot (the Relay's vocabulary), a
   cable trench to the tower, an electrode ring of twelve struts with six gold-tipped rods and a spire, a
   reclaimed grass fringe. **Idle, 6 frames at Tick 120:** a violet corona hopping between neighbouring rods
   (`_bolt()`: a hashed zigzag of struts with a white core, `VIOLET` palette 1 / `VIOLET_PALE` 63 / `ARC_CORE`,
   none near the gold radius). **Charge, 9 frames at Tick 100:** the `active` sequence `WithTeslaChargeAnimation`
   plays through `PlayCustomAnimation` on every charge - a bolt climbs from the transformer to the spire, the
   ring arcs from frame 5 and the spire flares from 7. Sheet order idle / active / damaged-idle / damaged-active,
   Starts 0 / 6 / 15 / 16. **Damaged:** the ring dropped to one side with two rods gone, the spire snapped, the
   discharge pale. **Rename:** `actor-tsla` is Arc Pylon (fluent and the cameo label; id, prerequisites, weapon
   and AI untouched), `docs/BUILDINGS.md` says so.

**Second pass, the owner's review of the first render:** the solar panels on all four read the same grey as
the walls, the walls wanted detail, and the animation had to be unmistakable. (1) **Panels.** The flat
`PANEL_BLUEBLACK` slabs were the problem twice over: the colour is near-black, and the renderer lifts every top
face about 30% toward white before indexing (`_shaded` at shade 0.86), so any navy comes out teal-grey. `Flat`,
a tuple subclass the renderer paints unshaded, fixes the second; `pv_field()` fixes the first, drawing a
photovoltaic field the way `pv_panel()` draws the Solar Array's collectors - a `PV_CELL` face (palette 172,
dark blue), `PV_CELL_DARK` mullions between the cells, a pale aluminium frame on two edges. The War Factory's
sawteeth, both barracks' roofs and the Consortium canopy are cell fields now (6x2, 4x3, 5x2 per field). The
bolts are `Flat` too: a discharge is a light source. (2) **Walls.** `wall_ribs()` puts cladding joints on the
factory and formwork joints on the Assembly block, corrugation on the containers; windows are framed (a pale
frame box under a `PV_CELL_DARK` glass box, a mullion); the factory gains a ladder beside the door, hazard
chevrons on the apron (gold ones on the remap ramp), a wall fan, a pipe run, a roof vent, a tyre stack and
pillar feet; the Assembly Barracks a sign band, a drainpipe, a cable duct, a rooftop air handler, a dish on
the antenna, stepped approach treads and two-tone sandbags; the Consortium Barracks door jambs both sides, a
corner post strip, an air handler per container, deck planking, a bench and an inverter cabinet with a gold
tell, a canopy edge beam; the pylon ribbed bushings with gold caps, cooling fins, a hazard plate, a cable drum,
a ladder up the near leg and insulator collars on the rods. (3) **Animation.** Each building now carries two
moving things: the factory's gantry trolley and a welding flash in the bay on frames 2 and 5 (`flash`, a white
block on the near hull with its glow on the floor), the barracks' flag and a lamp over the door on six of ten
frames (`lamp`, via `wall_lamp()`), the pylon's corona and the transformer's status lamp on three of six.
Remap counts after the pass: `sgweap` 292, `sgbarr` 206, `sgtent` 219, `sgtsla` 122 on frame 0; the door sheet
still 0 and byte-identical to the first pass.

**Third pass, at the owner's request:** the same cell fields on the rest of the roster's photovoltaics, so one
material reads across the base. The Construction Yard's three vault ribs and its wall panel on the near-left
face, the Materials Refinery's three roof teeth and its tower cap, and both Solar Arrays, whose `pv_panel()`
collectors now take `PV_CELL` as the face and `PV_CELL_DARK` for the mullions (their frame is unchanged).
Regeneration changed nine sheets (`sgfact`, `sgfactmake`, `sgproc`, `sgprocmake`, `sgprocdead`, `sgpwr`,
`sgpwrmake`, `sgapwr`, `sgapwrmake`) and nothing else; `docs/concept-art/issue130-cell-fields.png` is the
before/after. `PANEL_BLUEBLACK` stays for what is glass, not cells: the window strips and the drones' airframes.

**Verification.** `./utility.sh --check-yaml` exits 0 across all 75 maps; `--check-missing-sprites` reports exactly
the issue #129 set (every new PNG resolves) and the negative control - `damaged-active` Length 10 - fails with
`sgtsla.png does not contain frames: 25`; `make check-scripts` passes; the door sheet has zero remap pixels,
the four body sheets 114-290 on frame 0; the three generators change only the fourteen new sheets and
`tslaicon.png` (its label) and are byte-identical on a second run. `docs/concept-art/issue130-four-buildings.png`:
every state of each building beside its cameo, at 3x. **Not verified live:** the door overlay's fit over the
body's opening while a vehicle exits, the charge animation's timing against the bolt, the pylon's height on a
busy base.

**Files:** `mods/sungrid/bits/gen_concept_art.py` (meshes, `Flat`, `pv_field()`, `wall_ribs()`, `wall_lamp()`,
`ac_unit()`, `flag()`, `_bolt()`, `sgweap_door_mesh`, the `pylon` family, tables, main), `mods/sungrid/bits/gen_photo_cameos.py` (label), fourteen new
`mods/sungrid/bits/{sgweap,sgweapdoor,sgweapmake,sgweapdead,sgbarr,sgbarrmake,sgbarrdead,sgtent,sgtentmake,sgtentdead,sgtsla,sgtslamake,sgtsladead}.png`
and `tslaicon.png`, `mods/sungrid/sequences/structures.yaml`, `mods/sungrid/rules/{structures,fakes}.yaml`,
`mods/sungrid/fluent/rules.ftl`, `docs/concept-art/issue130-four-buildings.png`,
`docs/{VISUAL_PROPOSALS,ART_DIRECTION,BUILDINGS}.md`, `CLAUDE.md`, `CHANGELOG.md`.

**Definition of done:** the four buildings as above, animated, on the roster's conventions, D5 closed - met.

---

### 131. Villages and towns on the 22 four-to-six-player maps with the fewest houses

**Type:** world · **Phase:** 6 · **Status:** done

**Why.** The owner asked for "more villages / towns on 30% of the maps" when offered the scenery remainder, and
chose the larger maps (four to six players, the ones the economic mode targets) over the maps with no houses at all.
A scan of the 75 maps showed where the civilian world stood: 23 maps had no village house at all, ten of them in
the four-to-six-player set, and the six Sungrid scenery pieces of issue #122 were on three maps and had not been
seen live. The kit is therefore the stock Red Alert civilian set - houses, wooden fences, utility poles and crop
fields - which reads fine on the reskinned ground and carries no risk the owner has not looked at; the Sungrid
pieces stay off these villages until a live look (the owner's call in the same exchange).

**Which maps.** The 30 maps with four to six spawns, sorted by how many village houses they already had, first 22:
Asymmetric Battle, Bombardment Islands, Crossfire, Doubles, Minor Pressure, Pie of Animosity, Shuriken Island,
Synergy, Vegetation, X-Lake (none before); Maelstrom, Tournament Island (4); Doughnut (6); Fortified, Sudden Death
(8); Jungle Law (10); Collaboration (11); Doublestep (12); Progress, Temperal (16); Dusttown Battle, Union Sacrée
(20). Three snow, two desert, seventeen temperate.

**How.** `mods/sungrid/bits/place_villages.py`, committed this time (issue #122's placement helper was a scratch
script; this one is reused across 22 maps and will be again for new maps). It reads a map package directly - a
directory or an `.oramap` - and derives everything it needs without the engine: the terrain type of every cell from
`map.bin` (format 2) through the tileset's `Templates` (`Id` -> tile index -> type), the resource layer, the bounds,
the spawns, and the footprint of every existing actor from `rules/*.yaml` (`Building: Footprint`/`Dimensions`,
following `Inherits` chains, `OccupiesSpace: false` for the spawn markers). Sites are candidate centres on a 3-cell
lattice visited in `crc32` order - the same deterministic-hash discipline as `_scatter()` - and accepted by tiers:
16 cells from any spawn, 36 between sites, 82% free Clear ground in a 17x17 box, falling back to 14/30/72% and
12/24/62% so a busy map (trees and ore everywhere, or Doubles' 112x54 with four spawns) still gets a village rather
than none. Every site also keeps 14 cells from any house the map already had.

The first site becomes a **town**: two parallel lanes six cells apart with a double row of houses back to back
between them, 10-16 houses. The rest are **hamlets**: one lane, houses alternating sides, 4-8. A lane is two cells
wide and is never built on, every house keeps a one-cell ring free of other placed actors *and* of existing ones
(trees, rocks), so no placement closes a path; houses sit only on free Clear cells, never on resources. Each lane
gets a wooden fence run (`wood`; chain-link `fenc` on desert) on its outer side, a utility pole at either end, and on
temperate and snow a 3x2 block of crop fields (`v14`-`v18`) past one end on 60% of lanes, or a haystack. The desert
kit is `v20`-`v36`; the temperate/snow kit `v01`-`v11` with the fields. Actors are written as `VilNNN` owned by
Neutral; `Map.Save` keeps the names, so a map that already carries them is skipped unless `--replace` strips and
re-places. `--render DIR` writes a schematic per map (terrain by type, resources, existing actors dark, new actors
highlighted, sites ringed), which is how the placements were reviewed and what the review sheet is cut from.

Totals across the 22 maps: 501 houses, 374 fence segments, 125 poles, 140 field and haystack cells, 1140 actors.

**Two things learned.** The crop fields never landed on the first run: the block went past the lane end, where the
end pole had just been placed, and the one-cell ring rule rejected it - order matters within a hamlet, so fields go
down first, then the fence, then the poles. And a fence run per lane in a town cut across the house band between
the lanes; a town's lanes fence their outer sides only.

**Verified.** `--check-yaml` exits 0 across all 75 maps after the re-save (twice: once per placement run). Each map
was re-saved with `--refresh-map-previews` so `map.png` follows (the previews gain the house dots; too small to
judge a village by, so the review sheet is the schematic crops). `docs/concept-art/issue131-villages.png`: the town
and the first hamlet of every map, 42x42 cells each. **Not verified live:** how a town reads on the real tiles, and
whether any lane sits where a player would rather build - a village 12 cells from a spawn (the loosest tier, used on
Doubles and Pie of Animosity) is the one to watch.

**Files:** `mods/sungrid/bits/place_villages.py` (new), the 22 map packages above (`map.yaml`, `map.png`;
`map.bin` unchanged), `docs/concept-art/issue131-villages.png`, `docs/{VISUAL_PROPOSALS,ART_DIRECTION,ROADMAP}.md`,
`CLAUDE.md`, `CHANGELOG.md`.

**Phase:** 6 (world identity) - the civilian world on the maps the economic mode is played on.

**Definition of done:** 22 four-to-six-player maps with a town and one or two hamlets each, deterministic and
re-runnable, previews refreshed, `--check-yaml` clean - met.

---

### 132. Bots never used drones or aircraft - an inverted air-squad check in the engine, and a pair of late drones for Easy Grid Broker

**Type:** AI · **Phase:** 4 · **Status:** done (not verified in a live client)

**Raised as:** "When playing with ai I realize it never seems to use drones or other air units. I've mostly tested
easy grid mode so not sure if all modes are affected."

**Two causes, one per half of the report.**

*Easy Grid Broker built no air on purpose.* Issue #78 kept it ground-only to teach the mode (the note in this file's
issue #83 entry, and CLAUDE.md, said so), so for the personality the owner mostly played this was intended. The
owner's call this time: keep it easy, but not air-free. It now builds one bay, late, and at most two drones of its
faction's own type - Recon Drones (`sgdro`) from an Assembly Drone Bay, Strike Drones (`sgdrs`) from a Consortium
Aerial Fab. Both had to be listed: each faction can build only its own, so a list with `sgdro` alone would have given
a Consortium bot a bay and nothing to build in it. `BuildingDelays` 12000 (~8 minutes, after its War Factory at 7000
and before its banking starts at 18000), `BuildingLimits` and `BuildingFractions` 1, `UnitLimits` 2 each, share 10.
Its squad manager already listed both drones in `AirUnitsTypes`.

*Every other personality built air and then never flew it.* Rush, Normal, Grid Broker, Turtle and Naval all list
drones (and, except Rush, helicopters and planes) in `UnitsToBuild`, and nothing in `UnitBuilderBotModule` blocks
them: drones carry no `Rearmable`, so `HasAdequateAirUnitReloadBuildings` passes, and the Aircraft queue is in the
default `UnitQueues`. The units were built and joined the air squad. The air squad is where it stopped:
`AirIdleState.FindDefenselessTarget` samples candidate cells across the map, and its first check was

```
if (CountAntiAirUnits(owner, FindActorsOnLine(position, wpos, dangerRadius)) * MissileUnitMultiplier < owner.Units.Count)
    continue;
```

- skip the candidate when the flight path has *little* anti-air. A path with none at all was always skipped. It also
counted every actor on the line, not only enemies. In stock Red Alert the bot's own flak and SAM sites standing
within `DangerScanRadius` (10 cells) of the squad satisfied it by accident, so stock air squads did launch. Here
they mostly could not: both anti-air sites need Radar, which every personality delays (`dome` 3000-7000 ticks);
both are `^DisableOnLowPowerOrPowerDown`, which pauses their `AttackBase` and drops them out of
`CountAntiAirUnits`; and `PowerDownBotModule` lists them in `PowerDownTypes`, so a bot short of power - common
under docs/ENERGY_BALANCE.md's scarcity pass - switches them off first. The check is identical on upstream OpenRA
`bleed` as of this issue, so it is an upstream bug, not a Sungrid regression.

**Engine patch.** `engine-patch/67f4063-air-squad-defenseless-target` (commit `bded548`), built on the pinned
`67f4063` so it carries all three earlier patches: the path check now counts only `IsPreferredEnemyUnit`s, the same
filter `NearToPosSafely` already applies at the destination, and skips the candidate when that enemy anti-air is
enough to threaten the squad (`>=`, the mirror of `NearToPosSafely`'s threshold). A drone squad now strikes where the
enemy's anti-air is thin, which is what the method's name always said. Re-pinned in `mod.config`.

**YAML tuning.** Rush's Drone Bay delay 4000 -> 3000 and Normal/Grid Broker's 4500 -> 3000. Modest on purpose: the
bay also waits on a Recycling Depot, which is one random pick among ~30 `BuildingFractions` entries, so the delay was
never the main gate. Drone shares were left alone; `UnitsToBuild` shares are a ceiling on army fraction, a count of
zero always passes, and the Aircraft queue does not compete with the ground queues - `UnitLimits` (4-8 per drone) are
what cap them.

**Verified.** The patch compiled before pinning: `dotnet build OpenRA.Mods.Common` Release with `-warnaserror`,
0 warnings, 0 errors; the Debug analyzer pass reports only the known SDK-version `IDE0055` artifacts, none in
`AirStates.cs`. Then re-pinned, `engine/` deleted, `fetch-engine.sh` fetched the archive by SHA (`engine/VERSION`
reads `bded548...`, the fetched `AirStates.cs` carries the change), `make` clean, `--check-yaml` exit 0 across all
maps, `--check-explicit-interfaces` and `--check-conditional-trait-interface-overrides` exit 0, `make check-scripts`
exit 0. **Negative control, and what it showed:** a bogus id in `UnitsToBuild@easygridbroker` (`sgdrsx`) also passes
`--check-yaml` - unit-builder keys are not validated as actor references - so the actor ids were checked by hand
against `rules/aircraft.yaml` and `rules/structures.yaml`. **Not verified live:** no bot match has been watched
(the black-battlefield blocker stands), so whether drones now launch, and whether two late drones still read as
"easy", is for the next playtest.

**Still open.** Air units that hover over a target they cannot hit: the air squad's `AirAttackState` keeps a target
while it is valid and the approach is safe, and gives no order when `CanAttackTarget` fails (for example while a drone's weapons are offline at
critical power), so the squad waits rather than retargeting. Not seen, not changed.

**Files:** `mod.config`, `mods/sungrid/rules/ai.yaml`, `CLAUDE.md`, `CHANGELOG.md`, `docs/BACKLOG.md`; the engine
change lives on its `engine-patch/*` branch.

**Phase:** 4 (balance / AI).

**Definition of done:** the air-squad check fixed in a compiled, pinned engine patch; Easy Grid Broker fields a pair
of late drones on both factions; validation clean - met, live behaviour unverified.

---

### 133. Four new large maps from the engine's generator, hand-finished: Reclaimed Grid, Salt Flats Array, Thaw Line, The Commons

**Type:** world · **Phase:** 6 · **Status:** done

**Why.** The owner asked for "4 new maps that fit the sungrid idea most (large 4 or 6 player ones)" in the same
exchange as issue #131, and chose two 4-player and two 6-player maps across the three tilesets. The 75 ported maps
are community Red Alert maps; none was made for this mod's economy, and none but the shellmap had a Scrap field.

**How the maps were made.** The pinned engine ships OpenRA's classic random map generator, and the mod already
wired it in (`rules/map-generators.yaml`, `Inherits@MapGenerators` on the world actor) for the in-game editor. A
new utility command, `OpenRA.Mods.Sungrid/UtilityCommands/GenerateMapCommand.cs`, runs it headlessly:
`./utility.sh --generate-map /abs/OUT.oramap Tileset=.. Size=W,H Title=.. Author=.. Option=Value ...`, where every
`Option` is an id from the generator's settings panel (`Seed`, `Players`, `TerrainType`, `Shape`, `Symmetry`,
`Resources`, `Buildings`, `Density`, `CivilianDensity`). It resolves the generator by `Type`, sets the options as
the editor's panel would, `Compile`s them for the tileset and size, `Generate`s, sets the title and author (the
generator leaves both at their fluent defaults) and saves to a zip or a folder. About five seconds a map, so a
batch of seeds per concept is a script, not an afternoon in the editor. Paths are resolved from `engine/`, so they
must be absolute, as for `--refresh-map-previews`.

Four concepts, one per theme, 8 seeds each (a few seeds fail generation outright, which the generator reports as
an exception and the batch skips): a temperate lake-and-river city, a desert of flats between mesas, a mirrored
snow river valley, a temperate woodland. The first temperate batch on `NarrowWetlands` came out as water mazes;
`Lakes`, `Puddles` and `Plots` were tried instead. Candidates were scored from the saved `map.bin` by the
`place_villages.py` grid: smallest spawn-to-spawn distance, spread of spawn distances to the centre, free Clear
fraction, and the three best per concept were rendered as terrain schematics and put to the owner, who chose:

| Map | Tileset, players, size | Generator settings | Owner's pick |
|---|---|---|---|
| **Reclaimed Grid** | temperate, 6, 144x144 | `TerrainType=Lakes Symmetry=3Rotations Resources=High Buildings=Standard Seed=66` | A1 |
| **Salt Flats Array** | desert, 4, 128x128 | `TerrainType=Rocky Symmetry=4Rotations Resources=Medium Buildings=Standard Seed=33` | B2 (the central gem field) |
| **Thaw Line** | snow, 4, 128x128 | `TerrainType=Wetlands Symmetry=LeftMatchesRight Resources=High Buildings=Standard Seed=55` | C1 (the wide central lake) |
| **The Commons** | temperate, 6, 144x144 | `TerrainType=Woodlands Symmetry=3Rotations Resources=High Buildings=Standard Seed=11` | D3 |

Generation is deterministic: the shipped `map.bin` is byte-identical to the candidate's. Author is "Sungrid
Protocol".

**Hand-finishing.** Two script passes on each, then the engine re-save:

1. `bits/place_villages.py` (issue #131): a town and two hamlets of the stock civilian kit on each, on top of the
   handful of civilian buildings the generator's `Buildings=Standard` already places.
2. `bits/paint_scrap.py` (new): Scrap fields, `ResourceIndex 3`, one per two players (three on a 6-player map, two
   on a 4-player one), each a jittered disc of 24 to 30 cells on free Clear ground with density 5 at the centre
   falling to 2 at the rim (the shellmap's hand-painted field uses 2..5 of `MaxDensity 6`). Sites are 16 cells from
   any spawn, clear of ore and gems by 4 cells, in the central 60% of the playable area where possible, 30 cells
   apart - and spread: every field at about the same distance from the map centre as the first and the angles
   between them close to an even split of the circle, because the first cut put all three of The Commons' fields in
   one corner of a three-way rotationally symmetric map. Only `map.bin`'s resource layer changes. `--replace` clears
   the in-bounds Scrap first; a stray resource byte in the out-of-bounds border (the generator leaves a few, as the
   stock maps do) is ignored, which is what made the first run skip The Commons.
3. `--refresh-map-previews` on all four so `map.png` and the normalised `map.yaml` are the engine's.

**Verified.** `--check-yaml` exits 0 across all 79 maps. The four `map.bin`s match the chosen candidates.
`docs/concept-art/issue133-four-maps.png`: each map as a terrain schematic (villages red, Scrap teal, ore gold,
gems purple, spawns ringed) beside its lobby preview. **Not verified live:** none of the four has been played; the
generator's own balance (spawn fairness, ore per player, chokes) is its own, and the 6-player maps' spawns sit
closer together than a hand-made map's would (37 to 47 cells apart) - a playtest item, and `--generate-map` makes
a reroll cheap.

**Files:** `OpenRA.Mods.Sungrid/UtilityCommands/GenerateMapCommand.cs` (new), `mods/sungrid/bits/paint_scrap.py`
(new), `mods/sungrid/maps/{reclaimed-grid,salt-flats-array,thaw-line,the-commons}.oramap` (new),
`docs/concept-art/issue133-four-maps.png`, `docs/{VISUAL_PROPOSALS,ART_DIRECTION,ROADMAP}.md`, `CLAUDE.md`,
`CHANGELOG.md`.

**Phase:** 6 (world identity) - the first maps made for the mod rather than ported to it.

**Definition of done:** four large maps, two per player count, three tilesets, with villages and Scrap, generated
reproducibly from recorded settings, validated - met; playtest open.

---

### 134. AI opponents built too fast after beta10, even Easy Grid Broker - the base builder's own pace

**Type:** AI · **Phase:** 4 · **Status:** done (not verified in a live client)

**Raised as:** "ai opponent is now much more powerful, even in easy grid broker mode. slow down base building even
more" - the first playtest of beta10, the release that made bot drones and aircraft attack (issue #132). Asked
before changing anything: every personality slower with Easy Grid Broker slowed most, about ten seconds a building
for Easy Grid Broker, and its drones kept but later.

**Why every earlier pass missed it.** Issues #82, #85, #94 and #96 slowed Easy Grid Broker through `BuildingDelays`
and cash gates. `BuildingDelays` only says when a building may *first* be considered. The pace between buildings is
`BaseBuilderBotModule.StructureProductionActiveDelay`: `BaseBuilderQueueManager.Tick` waits that many ticks (plus up
to `StructureProductionRandomBonusDelay`, 10) after queueing a building, after placing one, and between checks while
one is under construction; `StructureProductionInactiveDelay` (125) applies only when it found nothing to build. No
personality set it, so all of them ran on the engine default 25, about one second: a finished building went down
within a second and the next was queued a second later, for the whole match.

**Change.** `StructureProductionActiveDelay` 175 (~7s at the default 25 ticks a second) on Easy Grid Broker - on
average about 3.5s before a finished building is placed and up to 7s before the next is queued, so about ten seconds
added per building on top of its own build time, which is noticeably slower but not a measured fraction. 75 (~3s, about four seconds
a building) on the other four base builders (Rush; Normal, shared with Grid Broker; Turtle; Naval). Easy Grid
Broker's `BuildingDelays` were pushed out with it: `weap` 7000 -> 9000, `dome` 9000 -> 11000, `fix` 6000 -> 8000, and
the drone bay (`sgdrn`/`sgdra`) 12000 -> 18000, about twelve minutes, at the owner's choice to keep its two drones
but later. Defences run on their own queue manager and get the same delay.

**Verified.** `--check-yaml` exit 0 across all 79 maps. Negative control: a misspelled
`StructureProductionActiveDelayX` fails `--check-yaml` with "refers to a trait field ... that does not exist on
`BaseBuilderBotModule`", so the real field is read (unlike issue #132's `UnitsToBuild` keys, which are not
validated). **Not verified live:** the numbers are reasoned from the engine's queue logic, not measured; whether
Easy Grid Broker now reads as beatable, and whether the others still feel too fast, is for the next playtest. If
they still overpower, the next levers are unit production (no equivalent delay exists in `UnitBuilderBotModule`;
`UnitLimits` and `ProductionMinCashRequirement` are what bound it) and the drones' share.

**Files:** `mods/sungrid/rules/ai.yaml`, `CLAUDE.md`, `CHANGELOG.md`, `docs/BACKLOG.md`.

**Phase:** 4 (balance / AI).

**Definition of done:** every base builder paced by an explicit `StructureProductionActiveDelay`, Easy Grid Broker the
slowest, its milestones and drones later; validation clean - met, live behaviour unverified.

---

### 135. Saboteur AI - a seventh bot personality that hunts the power grid, not the army

**Type:** AI · **Phase:** 4 · **Status:** done (not verified in a live client)

**Raised as:** a new personality agreed with the owner: a bot that barely fights your army, goes for your power grid
(Solar Array `powr`, Advanced Solar Array `apwr`, Wind Turbine `sgwnd`, Hydrogen Plant `sghyd`, Smart Grid Relay
`sgrel`) and your Battery Banks (`silo`), uses drones and Spies for blackouts where the engine allows, and holds its
main force back until your grid collapses. Both an unusual opponent and a teaching tool: it makes the player defend
the grid, which is Pillar 4 (pressure never disappears) and Pillar 2 (the solarpunk lens changes play) at once.

**What the engine could already express.** Issue #105's `SquadManagerBotModule.PreferredTargetTypes` matches enemy
*actor names* (it is an `[ActorReference]` list compared against `Actor.Info.Name`), not `TargetTypes`, so no shared
`GridTarget` target type was needed and no weapon's `ValidTargets` was touched. `PreferredTargetCondition` is optional
- unset means always on. `PreferredTargetScanRadius` is measured from the squad leader, which is at home when an
assault squad first picks its target, so the 30 cells the Vault raiders use would let a far enemy grid fall back to
the nearest building of any kind; 0 means no limit, which is what this bot wants. In flight a ground squad re-picks
inside `AttackScanRadius` (12 by default), preferred types first.

**What it could not.** Two gaps, both recorded rather than worked around:

- **Spies.** No engine bot module orders a Spy to infiltrate anything (`CaptureManagerBotModule` captures with
  Engineers; nothing else issues an infiltrate order), even though every power building carries
  `InfiltrateForPowerOutage` through `^DisabledByPowerOutage`. A bot Spy would just walk into the enemy base with an
  assault squad. So the Saboteur builds none. A small `SpyBotModule` (send idle Spies at the nearest enemy power
  building) is the follow-up if the owner wants it; it is new C# either way.
- **"Waits for the grid to collapse."** Nothing in the engine or the mod gave a bot a condition for the *enemy's*
  power state. `GridReserveBotModule` grants `enemy-banking` / `enemy-lockdown` from enemy state, but only while Grid
  Reserve is on, and the Saboteur should work in destruction matches too. Hence the one piece of C#.

**Change.**

- `OpenRA.Mods.Sungrid/BotModules/EnemyGridStateBotModule.cs` (new, ~100 lines): a `ConditionalTrait` bot module that
  grants `EnemyGridDownCondition` on the player actor while any living opponent's `PowerManager` reports low or
  critical power or an outage, held for `HoldTicks` (1500, 60s) after the last sighting so one rebuilt Solar Array
  doesn't call the push straight back off, and ignored before `StartDelayTicks` (6000, 4 min) because an opening
  base dips into low power as a matter of course. It observes no extra conditions, so no `GetVariableObservers`
  override. Bots run on the host only, so the condition may only feed other bot modules, never a synced trait - the
  same footing as `GridReserveBotModule`'s conditions.
- `rules/ai.yaml`: `ModularBot@SaboteurAI` (`Type: saboteur`, condition `enable-saboteur-ai`), its own
  `BaseBuilderBotModule@saboteur` (the Normal AI's base without the navy: Drone Bay delay 2000 against everyone
  else's 3000, Radar 4000 against 6000, defences at about two thirds of the Normal AI's weights),
  `UnitBuilderBotModule@saboteur`, two squad managers and `EnemyGridStateBotModule@saboteur`. It shares the Normal
  AI's harvesters and `McvExpansionManagerBotModule@normal` (which deploys its starting MCV), and the stock
  `ResourceMap`, `SupportPower`, `PowerDown`, `BuildingRepair` and `GridReserveBotModule` instances.
- **The army is two halves, split by which squad manager may take them.** `SquadManagerBotModule@saboteur-raid`
  (`enable-saboteur-ai && !enemy-grid-down`) sends squads of 5-8 at the grid and Vaults with no radius limit, rushes
  disabled (`RushInterval` 100000, as the Turtle AI does - a rush aims at the Construction Yard) and
  `AttackScanRadius` 6 so fewer things it passes pull it off a plant. Its `ExcludeFromSquadsTypes` adds the heavy
  reserve (`2tnk`, `3tnk`, `4tnk`, `ttnk`, `arty`, `v2rl`), which therefore gathers at home. `@saboteur-push`
  (`enable-saboteur-ai && enemy-grid-down`) takes everything, reserve included, in squads of 14-20, preferring the
  Construction Yard, what is left of the grid and the Vaults. The two are mutually exclusive by condition; a
  disabled manager doesn't tick, so its squads stop being updated, its units keep their last order, and the other
  manager picks them up as new units.
- Drones (`sgdro` *and* `sgdrs` - each faction builds only its own) carry the largest weights, limit 10 each.
- `fluent/rules.ftl`: `bot-saboteur-ai` = "Saboteur AI".

**Verified.** `make` builds the mod; `dotnet build -c Debug -warnaserror` reports nothing in any Sungrid file (the
1842 errors are the known SDK-patch IDE0055/IDE0301 noise, all in `engine/OpenRA.Game` and `engine/OpenRA.Mods.Common`,
and `OpenRA.Mods.Sungrid.dll` still builds); `--check-explicit-interfaces` and
`--check-conditional-trait-interface-overrides` exit 0; `--check-yaml` exits 0 across all 79 maps. Negative controls,
each run against the full check and reverted: the raid manager's condition misspelled (`consumes conditions that are
not granted`); the C# module's condition renamed (`grants conditions that are not consumed` plus the consumers'
error - which proves `--check-yaml` sees the new trait's `GrantedConditionReference`); `PreferredTargetScanRadiu`
(`refers to a trait field ... that does not exist`); a bogus actor in `PreferredTargetTypes` and in
`ExcludeFromSquadsTypes` (`Missing actor`); and the required `EnemyGridDownCondition` removed (a loader exception).
`UnitsToBuild` keys are not validated by `--check-yaml` (issue #132), so all 21 were checked by hand against actor
definitions with a `Buildable` trait.

A gotcha found on the way: **`make` exits 0 when the mod's own C# fails to compile.** The `all` target runs
`find ... -exec dotnet build ... \;`, and `find` does not propagate a command's exit status with `\;`. The first
build of this module failed on a missing `using OpenRA.Mods.Common;` and `make` still returned 0. Read the build
output, not the exit code.

**Reasoned, not measured.** Every number: squad sizes, the reserve split, unit weights, `HoldTicks`,
`StartDelayTicks`, the halved `AttackScanRadius`. Not seen in a live client - no match can be played in this
environment.

**Known limits.**

- Units on attack-move still return fire and engage whatever is in weapon range; the preference only steers where a
  squad *goes*. "Barely fights your army" is as close as squad targeting gets.
- Air squads launch through `AirIdleState.FindDefenselessTarget`, which picks a random enemy near an undefended
  map cell, not a preferred type; the preference only applies when they retarget after a kill.
- `enemy-grid-down` is any opponent's grid. In a free-for-all the push goes for the nearest preferred target, which
  may belong to a different opponent from the one in blackout. Exact in 1v1 and in team games against one side.
- Heavy units still out on a push when the condition lapses keep their last order and then idle where they are,
  until the next push picks them up again.
- Fake power plants (`fpwr`, `fapw`) are not on the preferred list, so they do not bait it. Adding them would make
  it fall for decoys - possibly a good teaching beat; the owner's call.

**Open follow-ups.** A `SpyBotModule` for real blackouts by infiltration; a per-opponent push (needs the squad
manager to accept a target player, which is an engine patch); making `make` fail on a mod compile error.

**Files:** `OpenRA.Mods.Sungrid/BotModules/EnemyGridStateBotModule.cs`, `mods/sungrid/rules/ai.yaml`,
`mods/sungrid/fluent/rules.ftl`, `CLAUDE.md`, `CHANGELOG.md`, `README.md`, `docs/BACKLOG.md`, `docs/GAME_MODES.md`,
`docs/BETA_TESTING.md`, `docs/ARCHITECTURE.md`.

**Phase:** 4 (balance / AI).

**Definition of done:** a lobby-selectable Saboteur AI that raids power buildings and Battery Banks with small
squads and drones, holds a heavy reserve until an opponent's grid is down and then pushes with everything;
validation clean with negative controls - met, live behaviour unverified.

#### Revised: plays for the Reserve, sends Spies, raids only as a diversion

**Raised as:** the owner's new direction after the first version: the Saboteur should be *less aggressive* - try to
win on Battery Banks / Grid Reserve, slow the enemy down with Spies, and use its attack units mainly as diversions
that draw the defender's attention while the Spies get in. With Grid Reserve off: the same spy-and-diversion play,
going for a destruction win only after enough blackouts. Nothing above is rewritten; this is what changed.

**Spies, which the first version recorded as impossible.** `OpenRA.Mods.Sungrid/BotModules/SpyBotModule.cs` (new,
~370 lines) is the first bot code in the project that orders an infiltration. How the order is issued:
`Infiltrates` (Cnc) offers an `IOrderTargeter` with `OrderID` "Infiltrate", and a player's click becomes
`new Order("Infiltrate", unit, Target.FromActor(building), queued)`, resolved by `Infiltrates.ResolveOrder` into the
`Infiltrate` enter activity. The module asks the unit's own `IIssueOrder` targeters whether that order ID can target a
given actor (`IOrderTargeter.CanTarget`, exactly what the UI does) and then queues the same `Order` through
`IBot.QueueOrder`. Disguise works the same way: `Disguise.ResolveOrder` on a "Disguise" order targeting a live
actor disguises the unit instantly, so a Spy is sent with a Disguise order (an infantryman of the target's owner,
the closest one) and then the Infiltrate order in the same tick. Going through the targeters means the module never
references `OpenRA.Mods.Cnc` (the mod project only references Game and Common, and `Disguise` is an internal class
anyway), works for any infiltrating unit, and only ever picks targets the unit's own `Infiltrates.Types` accept.

- **Who infiltrates.** Only the Consortium can build a Spy (`spy` / `spy.england`: `~tent, dome`). The Assembly's
  infiltrator is the Thief (`thf`: `~barr, dome`), whose `ThiefInfiltrate` opens only the Refinery and the Battery
  Bank (`InfiltrateForCash`, half the owner's cash). So `InfiltratorTypes: spy, spy.england, thf`, and each unit
  goes only for what its own order accepts: a Spy for a power plant, a Thief for a Refinery.
- **Targets** are `TargetPriorities`, an actor -> cells dictionary: `powr`, `apwr`, `sgwnd` 20, `sghyd` 25 (the four
  power buildings that carry `InfiltrateForPowerOutage` through `^DisabledByPowerOutage`: one infiltration blacks out
  the owner's whole grid for 500 ticks), `proc` 0 (cash theft - the Thief's target, and a Spy's fallback). `sgrel` is
  deliberately absent: the Smart Grid Relay has no `^DisabledByPowerOutage` and no `SpyInfiltrate` (issue #101).
  **Battery Banks became a Spy target once issue #136 let a Spy drain one** - see "Revised again" below: they are
  not in `TargetPriorities` (a Thief can enter `SILO` too and would rob it), but in a sun-cycle-only list.
- **Scoring**, lowest wins, in cells: walking distance as the crow flies, minus the target's priority, plus
  `DefenceCost` (8) per `DefenceTypes` actor within `DefenceScanRadius` (6) - pillboxes, turrets, Tesla Coils, Arc
  Turrets, Grid Defense Turrets and **dogs**, which see through a disguise (`IgnoresDisguise`) - minus up to
  `DiversionSeparation` (12) for distance from where the diversion is expected to land (the enemy
  `DiversionTargetTypes` actor closest to the infiltrator, the same pick the diversion squad will make from home).
  A second infiltrator in the same run pays a `DefenceCost` penalty for a target already chosen, so a pair splits
  across two doors where there is a choice. The cheapest candidate with a terrain path wins.
- **Pacing.** From `StartDelayTicks` (7500, 5 min), every `RunIntervalTicks` (2250, 90s), up to
  `MaximumInfiltratorsPerRun` (2) idle infiltrators are planned. With `IgnoreBlackedOutGrids` a power producer of a
  player already in an outage is skipped - `PowerManager.TriggerPowerOutage` *resets* the timer, it doesn't add,
  so a second Spy during a blackout is mostly wasted. A mission ends when the unit is gone (a completed
  infiltration disposes it) or idle again (the target died); an idle infiltrator joins the next run, disguise and all.
- Deterministic-safe in the same sense as the other bot modules: bots run on the host only, nothing here is synced,
  the condition it grants feeds only bot modules, and there is no randomness (ties break on `ActorID`).

**Diversions: a condition-timed squad manager, not units commanded by the Spy module.** At the start of each run the
module grants `saboteur-diversion` for `DiversionDurationTicks` (1500, 60s) and holds the infiltrators back for
`DiversionLeadTicks` (250, 10s) so the diversion is moving first. `SquadManagerBotModule@saboteur-diversion` is
enabled only while that condition is held; its `PreferredTargetTypes` are the buildings that pull a defender
(Construction Yard, War Factory, barracks, Refinery, Recycling Depot, air and drone production), no radius limit,
squads of 4-6, rushes off, and it excludes the heavy reserve - so the diversion is the light units and drones. The
alternative was to have the Spy module order a handful of units at a cell chosen on the far side of the base from
the Spy's target, which aims better but would have a second commander ordering units a squad manager also owns.
This keeps the invariant from the first version - **exactly one squad manager enabled at a time**:

- `@saboteur-home`: `enable-saboteur-ai && !saboteur-diversion && !enemy-grid-down && !enemy-lockdown`. `SquadSize`
  200 (no capped army reaches it), so it never forms an attack squad and never rushes; it only protects the base.
  Drones are excluded so they wait for the diversion instead of hunting on their own air-squad logic.
- `@saboteur-diversion`: `enable-saboteur-ai && saboteur-diversion && !enemy-grid-down && !enemy-lockdown`.
- `@saboteur-push`: `enable-saboteur-ai && (enemy-grid-down || enemy-lockdown)` - everything but the infiltrators.

When the window closes the diversion manager stops ticking; its squad keeps its last order and fights on where it
is, and the next run's window picks it up again. The aim is approximate by design: the Spy side *predicts* the
diversion's target rather than setting it. Spies, Thieves, harvesters and the MCV are in all three managers'
`ExcludeFromSquadsTypes`.

**The finisher.** `EnemyGridStateBotModule` gains `MinimumOutages` (default 0, the old behaviour): it counts each
outage that begins on any opponent (low power alone does not count) and grants its condition only once that many
have been seen. The Saboteur sets 3, so its own Spies' third blackout arms the push, which then fires whenever an
opponent's grid is down again. With Grid Reserve off that push is how it wins. The push also fires on
`enemy-lockdown` - `GridReserveBotModule@saboteur`'s `EnemyLockdownCondition`, the first consumer of the hook issue
#67 built - because an opponent in Lockdown is about to win the match.

**Grid Reserve.** The Saboteur leaves the shared stock `GridReserveBotModule` for its own `@saboteur` instance with
the Grid Broker's numbers (coverage 125/150%, `StartDelayTicks` 9000, `ExpandAtFillPercent` 65,
`BuildIntervalTicks` 150, races a Lockdown instead of conceding it). Vault raids on `enemy-banking` (issue #105): not
taken. Its answer to an opponent's banking is the Thief's and Spy's cash theft and the blackouts; only the push
prefers Vaults. That keeps it the less aggressive personality the owner asked for.

**Re-tuned (`rules/ai.yaml`).** Base: defence weights above the Normal AI's (and earlier), anti-air early, at most two
barracks and two War Factories, no airfields or helipads, one drone bay, Radar at 3500 (every infiltrator needs it),
Smart Grid Relays weighted up. Army: every type capped (about 45 units in all), Spies/Thieves weight 15 and limit 3,
drones down from 10 to 3 per type, no aircraft. The old `@saboteur-raid` manager is gone.

**Lobby text.** The engine's `ModularBot` has a `Name` and nothing else - there is no lobby description field for a
bot - so `bot-saboteur-ai` keeps its name and the behaviour is described in `README.md`, `docs/BETA_TESTING.md`,
`docs/GAME_MODES.md` and the changelog.

**Verified.** `make` builds the mod (output read, not just the exit code); `dotnet build -c Debug -warnaserror` reports
nothing in any Sungrid file (the 1842 errors are the known engine IDE0055/IDE0301 noise) - with a negative control:
a doubled space in `SpyBotModule.cs` is reported (SA1025, IDE0055), so the analyzers do run on the new file;
`--check-explicit-interfaces` and `--check-conditional-trait-interface-overrides` exit 0; `--check-yaml` exits 0
across all 79 maps. Negative controls, each against the full check and reverted: a bogus actor in `InfiltratorTypes`,
in a `TargetPriorities` key, in `DefenceTypes` and in `DiversionTargetTypes` (`Missing actor` each - the dictionary
keys are linted too); `DiversionCondition` renamed (`grants conditions that are not consumed` plus the consumers'
`not granted`); the diversion manager's condition misspelled (`not granted`); `EnemyLockdownCondition` removed
(`consumes conditions that are not granted: enemy-lockdown`); `MinimumOutage` misspelled (`refers to a trait field
... that does not exist`); `InfiltratorTypes` removed (`Required property missing`); `MaximumInfiltratorsPerRun: 0`
(the module's own `YamlException`). All 20 `UnitsToBuild` keys checked by hand against `Buildable` actors and
their prerequisites.

**Known limits (revised).**

- No live match - the Spy order path is reasoned from the engine source and compiled, not watched.
- The diversion's target is predicted, not set. The squad goes for the preferred building closest to its leader,
  which in a free-for-all may belong to a different opponent from the one the Spies are visiting.
- A diversion that finds fewer than four light units at home does not form; the Spies go anyway.
- The diversion squad and the Spies share the window, not a rendezvous: on a big map the Spies may arrive well after
  the diversion has been beaten off.
- Disguise needs an enemy infantryman to copy; against a player with no infantry the Spy goes undisguised.
- A Thief is cloaked only while still, so it walks in visible. Thieves and Spies cost 500 each; three of each is the
  cap.
- `MinimumOutages` counts every outage any opponent suffers, not only the Saboteur's own.
- Air squads still launch through `AirIdleState.FindDefenselessTarget`, as in the first version.

**Files (revision):** `OpenRA.Mods.Sungrid/BotModules/SpyBotModule.cs` (new),
`OpenRA.Mods.Sungrid/BotModules/EnemyGridStateBotModule.cs`, `mods/sungrid/rules/ai.yaml`, `CLAUDE.md`,
`CHANGELOG.md`, `README.md`, `docs/BACKLOG.md`, `docs/GAME_MODES.md`, `docs/BETA_TESTING.md`, `docs/ARCHITECTURE.md`.

**Definition of done (revision):** the Saboteur banks toward the Reserve, keeps a defensive base and a small army,
sends Spies (Thieves for the Assembly) on paced, disguised runs at enemy power plants covered by a condition-timed
diversion, and pushes only after three blackouts or against a Lockdown; validation clean with negative controls -
met, live behaviour unverified.

---

- **Revised again (Battery Banks, after issue #136):** the owner chose to send the Saboteur's Spies at Battery
  Banks **only while the Sun Cycle lobby option is on**, and to keep the faction asymmetry (the Consortium's Spies
  sabotage, the Assembly's Thieves steal - no Assembly blackout infiltrator). `SpyBotModule` gained
  `SunCycleTargetPriorities` (`silo: 15`, an [actor id]: [cells] map like `TargetPriorities`, consulted only while
  `SunCycleController.Enabled`), `SunCycleInfiltratorTypes` (`spy, spy.england`, so a Thief is never sent in to rob a
  bank by this route) and `MinimumTargetCharge` (1000 power-seconds: a bank that was just drained, or has not charged
  yet, is skipped). With the cycle off a bank holds no charge, so the list is inert. Priority 15 sits between the
  Refinery (0) and the power plants (20): draining a full bank before dusk browns its owner out for the night, which is
  worth a little more walk than robbing a Refinery, less than a blackout of the whole grid now. Verified: `make`,
  `--check-yaml` (79 maps), both interface checks, `dotnet build -c Debug -warnaserror` (no errors in mod files);
  negative controls: a bogus key in `SunCycleTargetPriorities` and a bogus entry in `SunCycleInfiltratorTypes` each
  give `Missing actor`, a misspelt `MinimumTargetCharg` gives `refers to a trait field ... that does not exist`. Not
  verified in a live client; the priority and charge threshold are reasoned, not measured.

### 136. The Sun Cycle: a day/night clock, and Battery Banks that store energy as well as Reserve

**Type:** gameplay · **Phase:** 6/7 (new mechanic behind a lobby option) · **Status:** done, not verified live

**Why.** The owner asked for a solar day: Solar Arrays should mean something different at night, and the Battery Bank
should actually store power. A design proposal (written after reading the pinned engine) offered four ways to fit
storage beside Grid Reserve's Vault and recommended a new storage building beside a renamed Vault. The owner chose
otherwise, and those decisions override it: **one building** (the existing `SILO` Battery Bank stores both, no new
actor, no rename), **one capacity shared at an exchange rate**, **off by default** (`suncycle` checkbox), **30% solar
at night and 65% at dusk/dawn, no daytime bonus**, a faction night identity (the Assembly generates, the Consortium
stores), **Spies drain a bank's charge** and **banks don't discharge in a power outage**, and a cycle length a map can
override (the shellmap's showcase cycle is a later, separate task).

**What shipped.** New C# in `OpenRA.Mods.Sungrid/SunCycle/`:

| File | Role |
|---|---|
| `SunCycleController.cs` | World trait. Owns the `suncycle` lobby option (the one place that reads it - issue #37's lesson); the phase is a pure function of `WorldTick` (no state, nothing to sync, replay- and save-safe); notifies `INotifySunPhaseChanged` actors on a change; system text lines at dusk / night / dawn / day (skipped during a save's fast-forward); mutes the stock low-power nag at Dusk and Night and restores each player's own setting at dawn. Timing fields validated at ruleset load. |
| `GrantConditionOnSunPhase.cs` | Grants a condition in listed phases, on any actor including the Player actor; reads the current phase at `Created`, so a building finished mid-night starts dark. Never grants with the option off. |
| `SunCycleTint.cs` | Its own `tint` post-process pass, so it multiplies with a map's `TintPostProcessEffect` instead of overwriting it; cross-fades through a warm twilight; night ambient 0.74 (floor 0.70). Render-only. |
| `PowerStorage.cs` | On the bank. Charge in power-seconds, `[VerifySync]`; shares the `GridReserveVault`'s `Capacity`; discharges by granting `battery-discharging` (upkeep `Power` off, `Power@DISCHARGE` on) and scaling that 1-power trait to the output as an `IPowerModifier`; charge selection bar; idle-charge rule (below). |
| `PowerStorageMultiplier.cs` | Conditional percentage modifiers on capacity / charge rate / discharge rate - the faction identity hook. |
| `PowerStorageManager.cs` | Player trait. Once a second: the grid as it would stand with every bank idle, then cover a deficit (earliest-built bank first, ActorID order, integer only, nothing during an outage) or charge from a surplus. |
| `InfiltrateForChargeDrain.cs` | A Spy empties the bank's charge; Reserve untouched. Mirrors the engine's `InfiltrateFor*` traits. |
| `PowerStateChangeNotifier.cs` | Player trait: re-notifies power-state listeners on every `PowerState` change (see "engine gap" below). |
| `SunCycleHudLogic.cs` | Time of day, time to the next phase, stored charge bar and tooltip; under the Grid Reserve bar, or in its slot when that mode is off. |
| `SunCycleBotModule.cs` | Bots: storage banks and night-proof power by day, and at dusk/night the idle Building queue before the base builder's low-power override can buy a Solar Array. |
| `CheckSunCycleSolarPercent.cs` | Lint: the YAML night/twilight `PowerMultiplier`s must equal the controller's `NightSolarPercent` / `TwilightSolarPercent`. |

Changed: `GridReserveVault` (banks only into space charge has left free, plus idle charge's space; exposes `Capacity`),
`GridReserveBotModule` (adds the storage banks on top of its Vault count; its fill pacing counts the Vault share only).
YAML: `^SolarPower` in `defaults.yaml` on `POWR`/`APWR`; `SILO`'s storage, discharge wiring, Consortium multiplier and
Spy target in `structures.yaml`; controller and tint in `world.yaml`; manager and notifier in `player.yaml`; two
`SunCycleBotModule` instances in `ai.yaml`; the HUD in `chrome/ingame-player.yaml`; three label colours in
`metrics.yaml`; strings in `fluent/rules.ftl` and `fluent/chrome.ftl`.

**Constants (every one reasoned, not measured):**

| Constant | Value | Reasoning |
|---|---|---|
| `FirstDuskTick` | 7500 (5:00) | Opening build out of the first night; equals Grid Reserve bots' `StartDelayTicks` |
| `DayTicks` / `DuskTicks` / `NightTicks` / `DawnTicks` | 5250 / 750 / 2250 / 750 (6:00 cycle) | Night = `LockdownDurationTicks`; two 30 s steps make the power drop readable |
| Solar at night / twilight | 30% / 65% | The owner's numbers; average 76.7%, no daytime bonus |
| `ChargeExchangePercent` | 100 (1 power-second per credit of space) | One night of a moderate deficit costs about one bank of space - a real fraction of a 40,000 target, not a prohibitive one |
| `ChargeRate` | 40/s | Refills 8000 in 200 s, inside the 210 s day |
| `DischargeRate` | 60/s | A Relay's output; a full bank lasts 133 s at full draw against 150 s of dusk+night+dawn |
| Consortium multiplier | capacity x1.5, discharge x1.5 | "Holds ~50% more and discharges faster" (owner); charge rate unchanged |
| Upkeep while discharging | paid from charge | Engine constraint: the output modifier would scale the upkeep too |
| Idle charge | yields to Reserve after one full cycle unused | Otherwise a base with no night deficit locks itself out of Grid Reserve |
| Spy drain | 100% of the bank's charge | The owner's spec; a Spy's other targets are all-or-nothing too |
| Tint | night R0.84 G0.90 B1.12 x0.74, twilight R1.06 G0.95 B0.84 x0.92 | Ambient floor 0.70 keeps team colours readable |
| Bot `StartTick` / storage cap / night-plant cap | 6000 / 3 / 6 (Easy Grid Broker 15000 / 1 / 2) | A minute before the first dusk; Easy from the second night, small |

**Shared capacity, and why rule 5 exists.** Reserve is never removed for charge; charge only enters space Reserve
left free and only from surplus power; with Grid Reserve off the whole 8000 holds charge; with the Sun Cycle off
nothing changes at all. Working that through turned up a trap the proposal had no reason to see: a base that never
runs short at night (a turbine-heavy Assembly base - the very identity this issue gives them) fills its banks by day,
never draws on them, and would then be unable to bank Reserve for the rest of the match. A bot would stall too, since
its "expand at 80% full" pacing reads Reserve. Hence `PowerStorage.IdleCharge`: charge not drawn on for a whole sun
cycle gives way to Reserve deposits. A bank used every night is never idle (the gap between nights is a 5250-tick day),
so where storage matters the two jobs compete on equal terms - which is the tension the owner asked for: by day charge
slows banking, by night Reserve backfills the drained space (banking runs faster after dark), and over a few cycles
Reserve wins the space unless the player builds banks beyond the target. Worked numbers in `docs/GAME_MODES.md`.

**Engine gap, fixed mod-side.** The proposal found that `PowerManager.UpdatePowerState` only notifies
`INotifyPowerLevelChanged` when excess power changes sign, so Low <-> Critical is never announced and the drones'
`ValidPowerStates: Critical` disarm goes stale. Every night walks a solar grid through exactly that step, so it is
needed for this feature's correctness. No engine patch (the brief said so): `PowerStateChangeNotifier` re-notifies on
every `PowerState` change. The only engine listener is `GrantConditionOnPowerState`, which re-reads the state, so the
duplicate calls are no-ops. It is on the Player actor unconditionally - the gap predates the cycle - which does change
drone behaviour in matches without the cycle, to what `docs/ENERGY_BALANCE.md` always said it was.

**Bots.** The base builder's low-power override buys the plant with the highest *nominal* output, i.e. a Solar Array
running at 30%, again and again through the night. `SunCycleBotModule` gets there first: at dusk and night it checks
every second and, while the grid is under the base builder's own margin (mirrored from `BaseBuilderQueueManager`,
which doesn't expose it), queues the best buildable of `sgwnd`/`sgrel`/`sghyd` on the idle Building queue. By day it
projects the night deficit and buys storage banks and night-proof plants ahead of dusk. `GridReserveBotModule` adds the
storage banks on top of its own Vault count. Best effort, not a guarantee: the modules race for an idle queue, and
past the cap the stock override still runs.

**Verified** (fresh `./fetch-engine.sh` of the current pin, `bded548`, + `make`, in a separate worktree):

- `make` builds. `dotnet build -c Debug -warnaserror` reports nothing in any mod file; its only errors are the known
  1840 `IDE0055` + 2 `IDE0301` in `OpenRA.Game`/`OpenRA.Mods.Common` (the SDK-patch artifact in "What can and can't
  be verified"). The mod project still compiles under it, and the analysers do run on it - negative control: a
  doubled blank line in `SunCycleTint.cs` is reported as `SA1507`. Two real analyser hits (`IDE0032`, `SA1507`) were
  fixed on the way.
- `./utility.sh --check-yaml` exits 0 across every map. `--check-explicit-interfaces` and
  `--check-conditional-trait-interface-overrides` exit 0.
- `--resolved-rules SILO` shows the storage, the discharge wiring, the faction multiplier and the conditional Spy target.
- **Negative controls**, each restored afterwards: night `Modifier: 35` -> the new lint fails on `powr` and `apwr`;
  `RequiresCondition: sun-nite` -> "consumes conditions that are not granted" / "grants conditions that are not
  consumed"; `StorageTypes: sgbat` -> `Missing actor`; `StorageTypes: powr` -> "does not have trait
  `PowerStorageInfo`"; `NightPowerTypes: ... sghyx` -> `Missing actor`; `DischargingCondition` typo and the
  `Targetable@SPY` condition typo -> both condition errors; `NightTicks: 0` and `DuskTicks: -1` -> the ruleset-load
  `YamlException`; twilight `Modifier: 60` -> the lint; `SolarTypes: ... apwrx` -> `Missing actor`; the Consortium
  multiplier's condition typo -> both condition errors; `DuskNotification: NoSuchSpeech` -> `Undefined notification
  reference`; `CheckboxEnabled: sometimes` -> FieldLoader parse error; `GetPowerModifier` made implicit ->
  `--check-explicit-interfaces` reports the violation.
- **Not caught by any check here:** a missing fluent key (renaming `checkbox-suncycle` or `label-sun-cycle-hud-flow`
  still passes `--check-yaml` - this engine has a fluent *syntax* lint, not a reference lint, so the keys were checked
  by hand). Same gap for every existing string.

**Not verified:** anything live. No match has been played with the cycle on; the tint, the HUD layout, the
announcements, the bots' night behaviour and every constant above are unobserved. No RA content is installed here,
and the headless bot-match harness from earlier issues is recorded in `CLAUDE.md` as rendering black; it was not tried.

**Follow-ups.** The bank's nine sprite stages still show ore-storage fill, not charge (needs a sprite body reading
`PowerStorage`; no art this pass); night art states for the arrays (art rule 16); the shellmap's fast showcase cycle
(override the timing fields in its `rules.yaml`); a Sun Cycle column in the observer standings; a "kill the banks
before sunset" squad hook (`GrantConditionOnSunPhase` on the Player actor + `PreferredTargetCondition`, coordinate with
issue #135's Saboteur work, which should be tuned with the cycle off first); Turtle-style bots don't yet power down
non-essentials pre-emptively at dusk. Found in passing, pre-existing and not fixed here: `GridReserveVault` has no
`INotifyOwnerChanged`, so a Battery Bank captured by an Engineer keeps banking its *original* owner's Credits into
the original owner's Reserve (its manager and `PlayerResources` are cached at construction). `PowerStorage` does
follow a capture.

**Doc errors corrected in the same pass:** `docs/BUILDINGS.md` said the Vault deposits "30/tick" in three places
(shipped: 3, issue #75; it was 10 before that, never 30); `docs/GAME_MODES.md` said the Battery Bank's nine charge
stages show the fill the Vault trait drove - they show ore-storage fill (`WithResourceLevelSpriteBody` reads
`PlayerResources`), and still do.

**Files:** `OpenRA.Mods.Sungrid/SunCycle/*` (new), `OpenRA.Mods.Sungrid/GridReserve/{GridReserveVault,GridReserveBotModule}.cs`,
`mods/sungrid/rules/{defaults,structures,world,player,ai}.yaml`, `mods/sungrid/chrome/ingame-player.yaml`,
`mods/sungrid/metrics.yaml`, `mods/sungrid/fluent/{rules,chrome}.ftl`,
`docs/{GAME_MODES,ENERGY_BALANCE,BUILDINGS,BACKLOG}.md`, `CHANGELOG.md`, `CLAUDE.md`.

**Definition of done:** a lobby option, off by default, that runs a deterministic day/night cycle; solar output
follows it; Battery Banks store and release energy in the space they share with Grid Reserve without weakening any of
its guarantees; faction night identity; Spy drain and outage rule; HUD, tint and announcements; bots that cope;
`--check-yaml` clean with negative controls - met, pending a live playtest.

---

- **Revised (first live look, owner feedback: "I have no idea how to store energy"):** nothing in the game said that
  storage is automatic - the Battery Bank's tooltip and the lobby option described *what* a bank does, not that the
  player only has to keep power above zero by day. The owner chose better descriptions only (no HUD or hint changes)
  and kept storage fully automatic (no per-bank toggle). `actor-silo.description` and `checkbox-suncycle.description`
  in `mods/sungrid/fluent/rules.ftl` were rewritten: charges automatically from spare power by day, powers the base
  at night, no orders needed, keep power above zero in daylight, energy and Reserve share the space. Text only.

- **Revised again (second live look, owner feedback: "It's still unclear how much money is stored and how much energy
  saved" and "priority should be to save energy, right?"):** both HUD bars wore the same battery, the energy bar's
  "Storage 11%" was a share of whatever space Reserve had left free, and under the first rules Reserve - which never
  leaves - took over the banks within a few cycles. The owner's decisions, implemented as given:

  **1. Energy first, with a protected third** (`PowerStorage.ReserveRoom`, the only place `GridReserveVault` asks while
  the cycle is on). (a) `ProtectedChargePercent: 33` (new `PowerStorage` field, default 33) of every bank's *space* is
  kept for energy and Reserve never occupies it: 8000 - floor(8000 x 33 / 100) = **5,360 Reserve** at most per bank,
  2,640 space always free for charge. It is a share of the space, so the Consortium's `CapacityModifier: 150` applies
  to it like the rest of the bank: its third holds 3,960 energy, its whole bank 12,000. (b) **Charge first:** a bank
  that absorbed surplus in `PowerStorageManager`'s last once-a-second update (`PowerStorage.IsCharging`, `[VerifySync]`)
  banks no Reserve until it stops - full, or no surplus. Chosen over the literal "Reserve may not take space the bank's
  charge could still fill this day", which needs a per-bank forecast of its share of the surplus until dusk; the flag
  is deterministic, needs no forecast and no stored state beyond one bool, and since surplus is handed out
  earliest-built bank first, the banks surplus is not reaching go on banking normally. A stronger variant ("no Reserve
  in any bank with room while there is any surplus") was rejected: a player with surplus could bank nothing by day,
  and a turbine base nothing at all. (c) Reserve is still never removed for charge; charge only comes from surplus.
  (d) **`IdleCharge` kept, for the unprotected two thirds only** (`YieldableSpace` = charge space beyond the protected
  share, once a bank has given nothing for a whole cycle). Reasoned: charge first means surplus fills every bank it
  reaches, so a base that never runs short (turbines) would otherwise hold its banks full of energy for good and bank
  nothing - the protected third alone does not stop that, because the charge also fills the other two thirds. The
  protected third stays energy whatever happens. Cost, written down: such a base's newest bank holds energy for its
  first cycle (model below). (e) **Cycle off:** `GridReserveVault` uses its original `Capacity - CurrentReserve`, so a
  bank banks 8000 exactly as before; `ProtectedSpace` is 0 and `IsCharging` never set. **Grid Reserve off, cycle on:**
  no Reserve, the whole bank is energy, as before.

  **Target math and bots.** With the cycle on, holding a target takes ceil(Target / 5360) banks: 2 players (40,000) 8
  (was 5), 3 (55,500) 11 (was 7), 4 (68,000) 13 (was 9), 6 (84,000) 16 (was 11). Lockdown stays reachable (banks are
  unlimited); the `MaximumTargetPercent` ceiling, the destruction drain (50% of what the killed bank held, now at most
  5,360) and the 50% minimap reveal all work on Reserve totals and needed no change. New `GridReserveVault.ReserveCapacity`
  and `PowerStorageInfo.ProtectedSpace(space)` (one formula for the trait and the bots, before any bank exists).
  `GridReserveBotModule` sizes against the effective capacity (resolved once in `Created` from the lobby option and
  the actor's `PowerStorageInfo`), paces with charge outside the protected thirds counted as taken
  (`PowerStorageManager.TotalUnprotectedOccupiedSpace`; zero with the cycle off), and `MaximumVaults` now trims only
  redundancy - never below ceil(Target / capacity). That floor also fixes a **pre-existing gap with the cycle off**:
  four players (68,000) needed 9 Vaults of 8,000 and the cap of 8 left every bot 4,000 short of the target for good;
  it changes cycle-off bot behaviour only in matches of four or more players. Every personality, Easy Grid Broker
  included, already has a `SunCycleBotModule` (`rules/ai.yaml`), so nothing else needed wiring.

  **Model** (Python, integer, mirrors the C#: the manager every 25 ticks, deposits every tick; not committed, numbers
  checked by hand against the arithmetic above). 200 Credits/s income, target 40,000:
  - cycle off, 5 banks: 8000 each, target at 3:19 - the old rule;
  - turbine base (+100 day and night), 8 banks from 0:00: Reserve 26,800 by 3:20 in the banks surplus was not
    filling, stalled while the rest held energy, 40,000 at 6:58 once idle charge yielded at 6:00; ends 5,360 + 2,640
    per full bank;
  - solar base (+80 day, -25 twilight, -130 night), 8 banks: 32,160 by dusk, 40,000 at 6:24 during the first night as
    drained space opened; energy 24,000 capacity, refilling every day, never below the 21,120 protected;
  - the same with Consortium banks: 40,000 at 12:02 (bigger charge holds more of the space until drained); protected
    charge 3,960 a bank;
  - Grid Reserve off, 3 banks: 24,000 energy, as before;
  - bots adding one bank at a time from 6:00 at 65% fill: turbine 20:23 / solar 13:15 to the target with pacing that
    counts unprotected charge, 39:09 / 18:29 without it; under the old first-come rules 13:33 / 11:42, with 16,000 of
    56,000 energy left once Reserve had taken the rest.

  **2. HUD.** Grid Reserve bar: a gold coin (`coin`) for the battery, text `Reserve 11,528 / 40,000` (new
  `label-grid-reserve-hud.text`; Lockdown / enemy Lockdown texts unchanged), tooltip adds bank count and the Reserve
  they can hold (`GridReserveManager.VaultCount` / `TotalReserveCapacity`). Energy bar: a blue `bolt` on the left, a
  `sun` / `sun-low` (dusk, dawn) / `moon` on the right switched by `SunCycleHudLogic` through `ImageWidget.GetImageName`,
  a blue fill (`grid-reserve-bar-energy`, the bank's selection-bar blue 5AB4E6), and `Day — dusk in 0:53 · Energy
  1,200 / 10,900 · charging` - stored over what the banks can hold now, absolute; states charging / draining / full /
  empty / blackout / no spare power / no Battery Banks. The tooltip has the solar percentage, banks, stored / held,
  flow, per-bank rates and, with Grid Reserve on, the protected share and the Reserve in the rest. Both bars are 380
  wide (the longest realistic line measures ~307 px in FreeSansBold 10). The observer standings header got the coin
  too. Glyphs: `gen_chrome.py`'s new `hud_icons()` in `dialog.png`'s free corner (963-1015 x 441-488, measured empty
  before drawing); regenerating changes only that rect (`ImageChops` bbox) and only `dialog.png` in `git status`; the
  sheet stays 1024x512 (art rule 21). The `battery` region is unused now but kept. Review render, real size and 3x,
  six states: `docs/concept-art/issue136-hud-bars.png` (composited from the sheet; text through PIL, approximate).
  Texts: `actor-silo.description` and `checkbox-suncycle.description` say energy comes first and a third is kept.

  **3. On by default** (the owner, same pass): `rules/world.yaml`'s `SunCycleController` sets `CheckboxEnabled: true`,
  the C# default stays off (Grid Reserve's pattern), unlocked and visible. No map needed changes: the only map rules
  that touch the World actor are tints and weather (the cycle's tint is its own pass and multiplies with them) and
  the shellmap, which already forces the cycle on.

  **Verified:** `make` (no errors in the output; the mod project builds), `./utility.sh --check-yaml` exit 0 across all
  79 maps, `--check-explicit-interfaces` and `--check-conditional-trait-interface-overrides` exit 0, `dotnet build
  OpenRA.Mods.Sungrid -c Debug -warnaserror -p:BuildProjectReferences=false` clean (negative control: a doubled space
  in `PowerStorageManager.cs` raised SA1025 / IDE0055, so the analyzers do run on the mod; the full-solution Debug
  build still stops on the known engine IDE0055 noise), `--check-missing-sprites` reports RA content files only
  (`*.sno`, `trans.icn`, ...; no RA content here). **Negative controls:** `ProtectedChargePercentt:` is caught (`refers
  to a trait field ... that does not exist`); a bogus `ImageName: coinx` and `Bar: grid-reserve-bar-energyx` pass
  `--check-yaml` silently - **nothing lints chrome image or panel names** (it throws on first draw), so a script
  compared every `sungrid-marks` name the chrome YAML and `SunCycleHudLogic` use against `chrome.yaml`; and a removed
  Fluent attribute or a renamed `$arg` also passes silently - **this engine's lint checks Fluent syntax only** - so a
  script compared every `[FluentReference]` in the mod with `fluent/*.ftl` (24 references, 0 mismatches; the same
  two edits as a negative control were both reported).

  **Not verified:** anything live (no RA content, no client). Open: the protected 33% and the charge-first rule's
  effect on Grid Reserve pace are modelled, not measured; the Saboteur AI was tuned with the cycle off and now meets a
  night in every default match (night makes `EnemyGridStateBotModule` read more opponents as "grid down") - watch its
  push timing; bots now build up to 13 + 3 banks in a four-player match with the cycle on; the bars' fill is a 2px
  stripe because the bar panel's 3px corners leave no centre at the HUD's 6px bar height (unchanged since issue #119).
  **Files:** `OpenRA.Mods.Sungrid/SunCycle/{PowerStorage,PowerStorageManager,SunCycleHudLogic}.cs`,
  `OpenRA.Mods.Sungrid/GridReserve/{GridReserveVault,GridReserveManager,GridReserveBotModule,GridReserveHudLogic}.cs`,
  `mods/sungrid/rules/{world,structures}.yaml` (`ProtectedChargePercent: 33` set explicitly on `SILO`), `mods/sungrid/chrome.yaml`, `mods/sungrid/chrome/ingame-{player,observer}.yaml`,
  `mods/sungrid/fluent/{chrome,rules}.ftl`, `mods/sungrid/uibits/{gen_chrome.py,dialog.png}`,
  `docs/concept-art/issue136-hud-bars.png`, `CLAUDE.md`, `CHANGELOG.md`, `docs/{GAME_MODES,ENERGY_BALANCE,BUILDINGS,BETA_TESTING}.md`.

### 137. The main-menu battle: a sped-up Sun Cycle, more of the roster, and more varied attack scripting

**Type:** world content / scripting · **Phase:** 6 (world identity) · **Status:** done, not verified live

**Why.** The owner asked for three things on the shellmap behind the main menu (`mods/sungrid/maps/desert-shellmap/`,
made a Sungrid battle by issue #119, given scenery by #122): show the Sun Cycle (issue #136) as a fast showcase,
introduce more of the Sungrid-original roster, and give the attack script more variety while keeping it looping so the
battle never stalls. Reading the map against the roster turned up more than missing pieces:

- **No anti-air at all.** Issue #119's transform turned every AA gun into an Arc or Grid Defense Turret, and only
  `AGUN`/`SAM` can hit an airborne target (`CLAUDE.md`). Nothing on the menu could ever shoot a drone down, and since
  the Consortium's map-placed base is unkillable, the Assembly's produced drones attacked it forever and piled up for
  as long as the menu stayed open (three bays producing without limit).
- **Drone buildings and power on the wrong side.** The Consortium's two bays were Drone Bays (`sgdrn`, the Assembly's)
  and the Assembly had five Aerial Fabrication Bays (`sgdra`, the Consortium's); the Assembly held four Smart Grid
  Relays (Consortium-only since issue #101) and a Hydrogen Plant, the Consortium a Wind Turbine. The Lua produced
  Strike Drones for the Assembly and Recon Drones for the Consortium accordingly - backwards since issue #84.
- **Nothing kept the north alive.** The Consortium's produced units `Hunt()` and nothing rebuilt what they destroyed.

**The Sun Cycle, forced on and sped up.** No C# field was needed to force it: a shellmap has no lobby, so
`OptionOrDefault("suncycle", CheckboxEnabled)` returns the map's own `CheckboxEnabled`. The shellmap's `rules.yaml` sets
`CheckboxEnabled: True` / `CheckboxLocked: True` (the pattern its bounty option already used) and the timing:

| Field | Shellmap | Normal | Time on the menu |
|---|---|---|---|
| `FirstDuskTick` | 750 | 7500 | dusk at 0:30 |
| `DuskTicks` / `NightTicks` / `DawnTicks` | 375 / 1000 / 375 | 750 / 2250 / 750 | night 0:45-1:25, dawn to 1:40 |
| `DayTicks` | 1000 | 5250 | 40 s of day, next dusk at 2:20 |
| Cycle | 2750 (1:50) | 9000 (6:00) | |

One C# change: `SunCycleController` never announces a phase change on a `WorldType.Shellmap`. The engine keeps the
shellmap world running behind the lobby (`Game.JoinInner`'s shellmap hack) and `LobbyLogic` handles every
`TextNotification`, so each dusk, night, dawn and day line would have landed in the lobby chat. The infiltration
lines and speech need nothing: transient lines and notifications only reach the local player, and a shellmap has none.
Power at night was worked through so the showcase holds: the Consortium runs about -170 at night after the additions
and its nine Battery Banks (x1.5 capacity and discharge) cover it from charge built up by day, so its SAM sites stay
lit (its storage identity); the Assembly stays at about +570 on its Wind Turbines.

**The roster.** A new committed script, `mods/sungrid/bits/place_shellmap_roster.py`, does both changes on the map
deterministically (rule 29's method: terrain from `map.bin` and the tileset templates, footprints from the rules, each
addition at the nearest valid cell to a fixed anchor - free Clear resource-free footprint, a one-cell passable ring
clear of every other actor - so no path is closed). Re-running it on the previous `map.yaml` reproduces the committed
one byte for byte; on the current one it skips (`--replace` redoes it).

| Change | Actors |
|---|---|
| Retyped to its own faction (same cell, same footprint) | Consortium: 2 Drone Bays -> Aerial Fabrication Bays, Wind Turbine -> Smart Grid Relay, its parked drone -> Strike Drone. Assembly: 5 Aerial Fabs -> Drone Bays, 4 Relays -> Wind Turbines, Hydrogen Plant -> Advanced Solar Array, its two parked drones -> Recon Drones (16 in all; `SovietStrike1/2`, `AlliedRecon1` and `SovietHydrogenPlant` renamed to match) |
| Consortium, added | War Factory (`AlliedWarFactory`), Aerial Fabrication Bay (`AlliedAerialFab`), Materials Refinery by the eastern ore (`AlliedRefinery`, its free Ore Truck), two more Smart Grid Relays, four SAM sites over the Battery Banks and the front |
| Assembly, added | Materials Refinery on the northern ore (`SovietRefinery`, free Ore Truck), four Arc Pylons facing the valley, three flak guns, five Battery Banks, six Wind Turbines |

431 actors (was 403). `docs/concept-art/issue137-shellmap-roster.png` is the review schematic: additions bright and
labelled, retypes white-edged, the camera's oval and what a 1920x1080 menu sees over one orbit. The stock leftovers on
the map (three light tanks, two heavy tanks, a destroyer, a landing craft, Tanya, a Chinook husk) are untouched.

**The script** (`desert-shellmap.lua`), on top of what issue #119 had (seven edge entries, Recon Drones on the MiG
paths, Haulers that search when idle):

- **Assembly ground waves** draw from three mixes (troopers and Recon Drones) and are re-sent 4-16 s after being wiped
  out, so the seven entries fall out of step.
- **Production** on both sides with each side's own drone, and a cap per side (`disr` 12, drones 4) - a factory waits
  while its side is at the cap, so nothing accumulates on a menu left open.
- **Assembly drone raid** every 55 s: three Recon Drones from the north edge attack a random Consortium Battery Bank -
  the Grid Reserve Vault raid - and the SAM sites answer (the issue #120 wrecks, which drop Scrap).
- **The Spy**: a Consortium Spy from alternating barracks, disguised as a Disruptor Trooper, walks into the nearest
  Assembly Battery Bank (empties its stored charge - the Sun Cycle's Spy rule) or, every other round, Solar Array (a
  power outage: the Arc Pylons and flak go dark). `Trigger.OnInfiltrated` on every such target launches the
  **blackout raid**, three Strike Drones from the south edge at a pylon, flak gun or bank. The next Spy follows 45 s
  after the last is gone however it went; a Spy whose target fell retries up to three times, and an infiltration the
  engine refuses is caught with `pcall` and retires the Spy instead of stopping the script.
- Raid survivors **withdraw** after 45 s and leave the map, and no raid launches while that side already flies nine
  of its drone - a raid on an unkillable bank, or one whose anti-air has gone dark, cannot hover there for good.
- **Salvage run** every 40 s: if an Assembly unit fell on the Consortium's half of the valley at least 31 s earlier
  (past `SpawnsResourceOnDeath`'s 30 s hold), the next Consortium Hauler in turn drives to that cell and collects.
- **Collectors kept up**: below two Haulers or one Ore Truck, the Consortium's War Factory builds a replacement (its
  door overlay, issue #130) and the Assembly's arrives from the map edge.
- **The Assembly rebuilds** every structure it loses where it stood, 40 s later, with the build-up art (issues #74,
  #109); units on the footprint are scattered and the check repeats. A rebuilt factory starts a fresh production
  loop and the old one ends (a generation counter), and a rebuilt Refinery or Depot comes without a free collector
  (`FreeActor = false`; the keeper decides). The Consortium's map-placed base stays unkillable, as since issue #119.

**Verified:**

- `make check-scripts` (lua5.1) passes; every global the script reads (`luac -l`) is either engine API or a named actor
  present in `map.yaml`, and every actor id it passes is defined in `rules/` - checked by script, because nothing else
  checks either (below).
- `./utility.sh --check-yaml` exits 0 across all maps. `make` builds; `--check-explicit-interfaces` and
  `--check-conditional-trait-interface-overrides` exit 0; `dotnet build -c Debug -warnaserror` reports nothing in any
  mod file (only the known 1840 `IDE0055` + 2 `IDE0301` in engine files), and the analysers do run on the changed
  file (negative control: a stray space before a parenthesis in `SunCycleController.cs` is reported as `SA1009`/`IDE0055`).
- `--refresh-map-previews` (absolute path) re-saved the map; it left `map.yaml` byte-identical to the script's output,
  and `map.png` / `map.bin` are unchanged (neither terrain nor resources moved).
- A separate check over the final map: all 28 additions sit on Clear, resource-free cells that no other actor shares.
- **Negative controls**, each restored: a map actor typed `tslx` -> `Actor 'tslx' is not defined by any rule`;
  `FirstDuskTik` in the shellmap rules -> `refers to a trait field ... that does not exist on SunCycleController`;
  `DayTicks: 0` -> the controller's ruleset-load `YamlException`; the placer with an anchor in the sea -> `no valid cell`.
- **Not caught by any check here** (also negative-controlled): a Lua `Produce("spx")` and a reference to a named actor
  that does not exist both pass `--check-yaml` and `check-scripts` (runtime errors only); a building moved onto
  another's cell, or into the sea, passes `--check-yaml`. Recorded in `CLAUDE.md` rule 29.

**Not verified:** anything live. No RA content is installed here and the shellmap needs it; nobody has watched this
battle. In particular unobserved: the tint over the menu, whether the raid and spy paths are clear in practice, the
night power balance as it actually plays, how the Spy's disguise holds against the pylons, the rebuild timing, and
whether 431 actors with the extra waves still run smoothly on a slow machine.

**Files:** `mods/sungrid/maps/desert-shellmap/{map.yaml,rules.yaml,desert-shellmap.lua}`,
`mods/sungrid/bits/place_shellmap_roster.py` (new), `OpenRA.Mods.Sungrid/SunCycle/SunCycleController.cs`,
`mods/sungrid/rules/world.yaml` (comment), `docs/concept-art/issue137-shellmap-roster.png`, `docs/GAME_MODES.md`,
`docs/BACKLOG.md`, `CHANGELOG.md`, `CLAUDE.md`.

**Definition of done:** the cycle visibly turns within the first minute on the menu without touching the lobby path or
its chat; both bases carry the roster on their own side of the faction line; the battle loops with raids, a Spy,
salvage runs and rebuilding; checks green with negative controls - met, pending a look at the live menu.

---

### 138. Spies and Thieves vanish at night; Saboteur AI is the default bot

**Status:** Done, not verified in a live client. Two owner requests after the Sun Cycle went on by default.

**Night cloak.** The owner wanted infiltrators to gain an edge after dark, visible only to "the special radar
building" - the Sensor Array (`SGSNS`), whose tooltip already called it the one structure that detects cloaked units
beyond a base defense. Owner's choices: Spies *and* Thieves (both sides' infiltrators), Night phase only (not dusk or
dawn), and close-range detection kept so one undefended gap is not a free win. The Saboteur AI keeps its 90-second
spy rhythm (no night timing).

- `^NightCloak` in `rules/defaults.yaml`: `GrantConditionOnSunPhase@NIGHTCLOAK` (`night-cloak`, `Phases: Night`) and
  `Cloak@NIGHT` (`RequiresCondition: night-cloak`, `InitialDelay: 0`, `CloakDelay: 50`, default `DetectionTypes:
  Cloak` and default `UncloakOn`). Inherited by `SPY` (so `SPY.England` too) and `THF` as `Inherits@NIGHTCLOAK`. With
  the cycle off the condition is never granted, so nothing changes.
- **Who sees them** is the existing `DetectCloaked` (`Cloak`) set, unchanged: Sensor Array 8 cells, Arc Pylon (`TSLA`)
  and Pillbox 6, every infantryman 1.5 (`^Infantry`). Dogs still see through a *disguise*, not a cloak.
- Tooltips: `actor-spy`, `actor-thf` and `actor-sgsns` say so.

**Default bot.** The engine's default bot is the first `IBotInfo` on the Player actor: `SkirmishLogic` adds it to a
fresh skirmish and the bot dropdowns list in that order. `ModularBot@SaboteurAI` moved to the top of `rules/ai.yaml`.
"Add bots" (fill every free slot) stays random - `LobbyLogic` uses `botTypes.Random(...)`, an engine patch to change.
A player's saved skirmish settings still restore their last bot choice.

**Verified:** `make`, `./utility.sh --check-yaml` (79 maps, exit 0); `--resolved-rules SPY`, `SPY.England`, `THF` show
the night cloak, `--resolved-rules Player` lists `ModularBot@SaboteurAI` first. Negative control: a misspelt
`RequiresCondition: night-clok` gives `consumes conditions that are not granted` plus `grants conditions that are
not consumed: night-cloak`. **Not verified live:** whether a night Spy is too strong against a base without a Sensor
Array, and how the Saboteur's Spies fare (they gain the cloak too, and night is in every default match now).

---

### 139. The main-menu battle: overlapping buildings, a production cap that never let go, and a little armour

**Status:** Done, not verified in a live client. Owner report from a screenshot of the menu: Battery Banks "oddly
overlaid" on another building, and next to no infantry or tank activity. The owner asked for the overlaps fixed, more
infantry, and tanks back - fewer of them, since the drones already fill the sky.

**Overlaps.** A footprint check over every actor on `maps/desert-shellmap` found four, none visible to
`--check-yaml` (it checks a map actor's type, not where it stands - CLAUDE.md art rule 29):

- `Actor908`/`Actor909` (Consortium Battery Banks, placed in issue #119) stood on `AlliedDatacenter` (`sgdai` at
  78,91, 2x2 plus its bib row) - the cluster in the screenshot, the Data Center's dish showing through the banks.
- `Actor161` (`powr` at 89,90) sat on `Actor155`'s (`apwr`) bib row; `Actor81` (`rock7`, five cells wide at 53,19) lay
  under the Assembly's Sensor Array and a Wind Turbine. Both from the stock map.

`bits/place_shellmap_roster.py` gains a third step, `RELOCATE`: each named actor that overlaps another footprint is
moved to the nearest valid cell to where it stands, by the same rule as the additions (free Clear cells, a one-cell
ring clear of every other actor), keeping its name and fields. Moves: `Actor908` 78,92 -> 78,96, `Actor909` 79,92 ->
80,88, `Actor161` 89,90 -> 87,90, `Actor81` 53,19 -> 53,21. The script now fails if any two footprints on the map
still share a cell, so a later hand edit can't bring this back unnoticed. Without `--replace` it keeps the issue #137
additions and only relocates (it used to skip the map entirely); `--replace --dry-run` reproduces every addition at
its current cell, so the refactor moved nothing else.

**Why there was so little infantry.** `AtCap` counted *every* actor of a type the side owned. The map places 23
Consortium Disruptor Troopers (unkillable, `Defend` stance), so with a cap of 12 the Consortium's barracks never
produced a single unit; on the Assembly side the seven edge waves filled the same cap, so its barracks rarely did
either. The battle was the waves walking into an unkillable defence line and nothing coming back out. `AtCap` now
counts only what the script itself fielded (`CountFielded`, decremented on `OnRemovedFromWorld`); caps are 10
troopers and 4 drones of each side's type. What the Consortium produces hunts north (`Hunt` on idle, as before -
it simply never had anything to send).

**More infantry.** Edge waves are one trooper larger (5-6, the beach wave 7) and are re-sent 3-10 s after being wiped
out instead of 4-16 s.

**Armour (fewer than the old stock battle).** The Consortium's War Factory adds Light and Medium Tanks (`1tnk`,
`2tnk`) to its production loop with a 45 s pause on top of the build time; every 70 s, while it has fewer than its
cap out, the Assembly sends one Heavy Tank (`3tnk`) with three troopers from the north or the east entry (the ones
its collectors already use). Tanks share one cap per side: **2**. These are the only stock Red Alert units the script
spawns - an exception to issues #119/#137's "no stock unit", the owner's call; their sprites are Phase 7. The tanks
already standing on the map (three Consortium Light Tanks, two Assembly Mammoths) don't count toward it.

**Verified:** `make`, `make check-scripts`, `./utility.sh --check-yaml` (79 maps, exit 0); the map re-saved with
`--refresh-map-previews`; a second run of the placer reports `0 moved` and no overlaps; every engine API the new Lua
calls (`Player.InternalName`, `Trigger.OnRemovedFromWorld`, `Reinforcements.Reinforce`, `Actor.BuildTime`) checked
against the pinned engine source. **Not verified live:** that the waves, production and armour columns actually
read as a busier battle on the menu (Lua runtime errors are not caught by anything here), and whether the extra
units cost frame rate on a menu left open.

---

### 140. The first full online match: Tailscale works with a Windows host, the server list's failure explained, a Mac host still unreachable

**Status:** Done (documentation of a live session, 2026-10-14). The owner and one external player played the first
match across two machines; this records how it was made to work, what failed on the way, and what is still open.
Not a code change.

**The match.** `beta12` build (the main-menu label), The Commons, Conquest with Grid Reserve on. Host: the owner on
Windows; client: an external tester on an Apple-silicon Mac (`apphost-arm64`). Joined with Multiplayer -> Direct IP
to the host's Tailscale address (`100.x`), port 1234, the Mac accepting a Tailscale node share of the host. The match
ran to the end screen: the host "Won" (score 185) with the Grid Reserve objective ticked, the client "Gone" (50).
**Not reported:** whether it ended on a real Lockdown or because the client left (a departed opponent also completes
the remaining player's objectives), how long it ran, and whether there were desyncs or lag - so this is not yet
evidence for B7's "no desyncs" clause, only for the connection path.

**What failed first, and why - the Mac as host.** Everything on the Mac checked out and the connection still failed:

- The game listened on both stacks (`lsof`: `apphost-arm64`, `*:1234 (LISTEN)` IPv4 and IPv6).
- `socketfilterfw --getglobalstate`: firewall disabled; `--getblockall`: disabled. The binary was also added and
  unblocked explicitly - worth knowing: the macOS package runs the game as a separate helper binary,
  `Contents/MacOS/apphost-<arch>` (`packaging/macos/buildpackage.sh`), which the macOS application firewall treats as
  its own unsigned program, so allowing the app bundle may not cover it when the firewall *is* on.
- `tailscale set --shields-up=false`; `tailscale ip -4` matched the address being dialled.
- From the Windows peer: `tailscale ping` answered (`pong ... via <public ip>:41641 in 59ms`, a direct path), but
  `Test-NetConnection 100.x -Port 1234` failed **and its ICMP ping timed out too**.

`tailscale ping` uses Tailscale's own disco protocol and bypasses its access rules; ICMP and TCP go through the
WireGuard tunnel and are filtered. A Mac with its firewall off answers ICMP, so traffic to the Mac was dropped inside
Tailscale, not by the game or macOS. The main suspect is the access-control policy of the tailnet that shared the
Mac (not inspected); `tailscale ping --tsmp` / `--icmp` from the peer and a look at that policy are the next checks.
**Open.** The tester guide tells testers to let a Windows player host meanwhile.

**What worked - Windows as host.** The host shared its machine with the Mac player, `netstat` showed `0.0.0.0:1234` and
`[::]:1234` listening, `nc -vz 100.x 1234` from the Mac succeeded, and the in-game Direct IP join went straight in.
The guide's inbound rule (`New-NetFirewallRule ... -LocalPort 1234 -Profile Any`) is the recommended setup step,
because Windows puts the Tailscale adapter in the Public profile.

**"Unknown error".** The client's Connection Failed dialog says "Unknown error" when `NetworkConnection` gets no TCP
connection within its 5-second wait (`OpenRA.Game/Network/Connection.cs`, `NetworkConnectionConnect`) and no thread
has set an error yet - i.e. the packets were silently dropped. A refused connection sets "Failed to connect", a bad
handshake "Connection failed", and a server-side rejection (version, mod, full game) its own `ServerError`. So
"Unknown error" points at a firewall or a tunnel, never at the game version. The detailed reason lands in the client's
`Logs/client.log` ("Failed to connect to ...") once the OS-level connect gives up.

**Why the public server list never showed a game - settled.** The host's lobby printed, on creating the server:
"Master server communication established.", "Server port is not accessible from the internet.", "Game has not been
advertised online." The master server is reachable and working; it lists only games whose port it can reach, and
the host's port 1234 was not reachable from the internet (no forward, or CGNAT). That is the working hypothesis
`docs/PLAYTESTING.md` and the roadmap recorded, now observed - nothing in the mod is at fault. A host with a working
port forward is still untested.

**Docs:** `docs/BETA_TESTING.md`'s "Over the internet" section rewritten as the route that worked (node share, the
Windows firewall rule, a connection check before joining with `Test-NetConnection` / `nc -vz`, what "Unknown error"
means, the Mac-host known issue), the server-list section and known issues explain the lobby messages;
`docs/ROADMAP.md`'s B7 row and "How B7 gets run" updated; B7 stays **open** - the gate asks for 3+ testers and a
desync-free match, and this was two players with no desync report. Follow-up at the owner's request: `README.md`
no longer calls a cross-machine match the open gate; a short **Multiplayer** section says what was played and what is
still open. No screenshots of the match are published (the owner's call).

---

### 142. Clicks landed left of the mouse pointer's tip

**Status:** Done, not verified in a live client. Report from the external tester of issue #140 (a Mac at a high
resolution): clicking a sidebar icon only worked with the pointer about 10 px to the *right* of it. The owner had
also turned down their own 27" QHD screen's resolution.

**Cause - the mod, not the platform.** `bits/gen_cursor_art.py` (issue #13/#33 follow-up) replaced the stock
`mouse.shp` art with a new pointer and kept `cursors.yaml` byte-identical to stock RA, on the reasoning that the
frame layout was unchanged. But a cursor's `X`/`Y` is its *hotspot*, relative to the frame centre, and the stock
`default` value `-16,-12` puts the click point at frame pixel (-1,0): the corner where the stock arrow's tip is.
`CursorManager` adds the frame with offset `-Hotspot - Size/2` and draws its top-left at the mouse position plus
that offset (software and hardware cursors alike). The generated arrow's tip is at frame pixel (8,1)
(`draw_pointer`: `tip = (cx - 0.35 s, cy - 0.75 s)`, `cx, cy = 12, 8`, `s = 9`), so every click landed ~9 px left
of the tip and a pixel up. The engine doubles the cursor at `NativeWindowScale > 1.5` (high-DPI / Retina) and
with "Increase Cursor Size", which doubles the miss to ~18 px - why the tester at high resolution noticed it first.
The minimap arrow (`default-minimap`, frame 80, tip at (12,7)) had the same fault.

**Fix:** `cursors.yaml` hotspots set to the drawn tips: `default` and `joystick-all` `X: -7, Y: -11`,
`default-minimap` `X: -3, Y: -5`, with a comment; `draw_pointer()` carries a note that its tip and those values move
together. No art changed (regenerating `mouse.shp` is byte-identical). Every other cursor is centred (`X`/`Y` 0, a
reticle drawn at the frame centre) or a scroll arrow shown only at the screen edge, so nothing else depended on the
stock corner.

**Verified:** `./utility.sh --check-yaml` exit 0; the engine's formula applied to the new values lands on frame
pixels (8,1) and (12,7), the arrow tips. **Not verified live:** the click feel on a high-DPI Mac.

---

### 141. Audit fixes: a 3+ player match ended at its first defeat, banks lost half their Reserve, and five bots ignored a Lockdown

**Status:** Done (code, not verified in a live client). Came out of a three-part audit (mechanics, modes and AI,
bugs) run against a real engine build; the first batch, chosen by the owner with the AI as an opponent weighted
first. Every item below passed `make` (0 errors), the mod's own `-warnaserror` Debug compile,
`--check-yaml` on all 79 maps, `--check-explicit-interfaces` and `--check-conditional-trait-interface-overrides`;
the new `enemy-lockdown` wiring was negative-controlled (a misspelled consumer fails `--check-yaml` with
`consumes conditions that are not granted`).

**1. Free-for-all of three or more ended at the first defeat.** `rules/player.yaml` set
`MissionObjectives.EarlyGameOver: true` so a Grid Reserve win would resolve the other players. The engine also
applies it on every *loss*: `OnPlayerLost` marks every enemy of the loser `Won`, so the first player eliminated in a
3+ free-for-all handed every survivor the win and the match ended - in exactly the player count Pillar 8 and beta
gate B7 are about. A Grid Reserve win in a 3-player game could even mark a loser `Won`, depending on player order.
Fix: `EarlyGameOver` off (the engine default; stock RA only uses it in campaigns), and
`GridReserveController.CompleteGridReserveVictory` calls `ForceDefeat` on every non-allied player still undecided;
the winner's allies complete through their own `ConquestVictoryConditions`.

**2. A captured Battery Bank kept banking for its old owner.** `SILO` is capturable (`^Building`). A capture is
`World.Remove` -> owner change -> `World.Add`, and `GridReserveVault` cached its owner's `PlayerResources` and
`GridReserveManager` once, in the constructor: the removal forfeited the bank's Reserve and unregistered it, and from
then on it kept moving the *old* owner's Credits into the old owner's Reserve every tick (an actor out of the world
still ticks), where no raid or Decay could reach it; the captor's bot counted the bank as its own and stopped
building Vaults. Owner's call: a capture transfers the bank cleanly. The Vault now registers on `AddedToWorld`,
unregisters on removal, ticks only while registered, and rebinds on `INotifyOwnerChanged`. The old owner loses
everything the bank held, the captor gets the same 25% reward as for destroying it, and the bank banks for the
captor from then on; the Reserve itself does not change hands (an Engineer swinging up to 5,360 Reserve both ways
would be the strongest Lockdown answer in the game).

**3. Destroying a bank left half its Reserve behind.** `Killed` took `DestructionDrainPercent` (50%) off the total
and zeroed the bank, so the other half stayed in `TotalReserve` with no building holding it - out of reach of raids
and of Grid Decay, which walks the banks. The spec always said it is "lost with the building"; the owner chose the
spec. The whole holding now comes off; `DestructionDrainPercent` is gone and `DestructionRewardPercent` is 25% of the
holding (the attacker's reward is unchanged). Raids hit twice as hard. Also: only an enemy is paid now - an ally's
shell or splash used to pay the ally the reward.

**4. Only the player in Lockdown heard the Lockdown speech.** `Broadcast` passed that player to
`Sound.PlayNotification`, which only plays for the local player; opponents got the text line, against the spec's
"audible to every player". Now `null`, in the listener's faction voice. It also skips while a save loads, like
`SunCycleController`, so a loaded game no longer replays every past start and cancel.

**5. The Assembly's Saboteur never pushed.** Its heavy units wait for `enemy-grid-down`, which needs three blackouts
(`MinimumOutages: 3`); only a Spy causes one, and the Assembly builds Thieves. So the default bot, on three of the
seven factions, never sent its army (and with Grid Reserve off could not win). `EnemyGridStateBotModule` gained
`FallbackTicks` / `FallbackDurationTicks`: after 21000 ticks (14 minutes) without a push - from the start, then from
the end of the last one - it pushes anyway for 3000 ticks. Both factions (the owner's choice); the Consortium's Spies
usually call the push long before.

**6. Only the Saboteur answered an enemy Lockdown.** The other personalities only stopped buying banks; their
squads went for Vaults only if already attacking, and Turtle never attacks, so a human held the 90s untouched.
`GridReserveBotModule` (stock four) and `@gridbroker` now grant `EnemyLockdownCondition: enemy-lockdown`; their squad
managers carry `!enemy-lockdown`, and a new `SquadManagerBotModule@lockdown-response` takes over while it holds -
squads of six, no attack delay, `PreferredTargetTypes: silo` map-wide - so exactly one manager is enabled at a time.
Easy Grid Broker still concedes by design.

**7. The Wasp Gunship (`HIND`) could never rearm.** Built at the Assembly's Airfield since issue #106 but rearmed only
at the Helipad, which is Consortium-only: 24 shots and dead weight. `RearmActors: hpad, afld, afld.ukraine` (the
Airfield's `Reservable` dock is the one the MiG and Yak use). No bot builds any stock aircraft yet, so this is the
human side only.

**8. Drones did almost nothing.** `DroneRocket` 2x700 per ~85 ticks: about a seventh of a Rocket Soldier's damage
per credit, two minutes for a Recon Drone to kill a Medium Tank, while every bot buys them (issue #132). Raised to
2x2000 and `DroneRocket.Strike` to 2x2700 (about 40% / 32% of the Rocket Soldier per credit; still `Light`, still
fragile, still disarmed at Critical power). Reasoned, not measured - the first thing to playtest; the drone bays need
no Radar, so they arrive before either side's anti-air structures.

**9. Bots stopped growing once they banked.** Vaults hold spendable cash at `MinimumOperatingBalance` (3000), below
every bot's `NewProductionCashThreshold` (7000-8000) and `BuildAdditionalMCVCashAmount` (5000), so no new production
or expansion after minute five or six. New Player trait `GridReserveOperatingBalance` (conditional) raises the floor
the manager hands its Vaults; `ai.yaml` sets 8500 for every personality but Easy Grid Broker, through
`GrantConditionOnBotOwner`'s conditions - those resolve alike on every client, which matters because Vaults are
synced (a bot module's condition is host-only and would desync). Playtest it: a bot holds 5,500 more unbanked.

**10. No difficulty ladder.** The lobby names now carry a tag: Easy Grid Broker (beginner), Normal / Naval / Grid
Broker (standard), Turtle (defensive), Rush (aggressive), Saboteur (advanced). The default stays Saboteur (issue
#138). Tags reasoned from the audit, not measured; not seen in the lobby (name width).

**Still open from the same audit** (the second batch; numbers from the audit reports):
- *Lockdown re-banks in seconds* (both done: the re-arm cooldown is issue #143, the bank cap issue #147): after a raid the owner's cash, piled up above the floor during the hold, re-banks
  the loss in ~5s with 8 banks, and bank spam makes it worse. A re-arm cooldown after a cancel and a `BuildLimit` on
  `SILO` (e.g. 16). Playtest.
- *Recycling Depot stacks*: 300/min per Depot, no cap, no risk, no power gate - ten bank a 2-player target alone in
  ~13 minutes. `BuildLimit: 3` and/or a strained rate.
- *Night switches off all anti-air*: `SAM`/`AGUN`/`TSLA`/`DOME` go dark at *Low* power, which a solar base reaches
  every night, while the low-power nag is muted at dusk/night. A Critical-only variant for anti-air, and a briefing line.
- *Team games*: an ally's Lockdown is shown as "ENEMY LOCKDOWN"; the target counts every player rather than opponents.
- *Opponents' Reserve is invisible* to a player (only observers see the standings) and the 50% reveal is silent.
- *Grid Decay* (1%/min per bank) is refilled in seconds and ends no stalemate.
- *Saboteur push timing with the Sun Cycle on* (first push likely in the first night) - playtest.
- Smaller: briefing omits the 3000 floor, the 90s hold and the energy share; tooltips omit night output and the
  Grid Defense Turret's weak-vs-heavy; the Grid Defense Turret detects no cloaked units; the drone bays have no Spy
  veterancy hook; wreck salvage (15-30 credits a kill) is too small to matter; the Advanced Solar Array is dominated
  by the Hydrogen Plant and the Wind Turbine; `PowerStorage`'s capture comment says the captor keeps the charge, but
  `RemovedFromWorld` zeroes it; the main-menu battle over-queues collectors; a Scrap drop on a painted field can decay
  field Scrap away; both lobby checkboxes share `CheckboxDisplayOrder: 6`.

**Files:** `OpenRA.Mods.Sungrid/GridReserve/{GridReserveVault,GridReserveController,GridReserveManager}.cs`, new
`GridReserveOperatingBalance.cs`, `BotModules/EnemyGridStateBotModule.cs`; `rules/{player,ai,aircraft}.yaml`,
`weapons/missiles.yaml`, `fluent/rules.ftl`; `docs/GAME_MODES.md`, `docs/BUILDINGS.md`, `CHANGELOG.md`, `CLAUDE.md`.

---

### 143. Breaking a Lockdown bought five seconds: a 45-second re-arm before it can start again

**Status:** Done (code, not verified in a live client). The first item of issue #141's second batch, the owner's pick.

**The problem.** While a player holds Grid Lockdown, banking stops at the target ceiling, so income piles up as
spendable cash above `MinimumOperatingBalance`. When a raid killed a bank and the total dropped below target, that
cash went straight back in at 75/s per bank - with 8 banks the ~2,700 a kill takes off came back in about five
seconds, and the countdown restarted from 90. A raider had to kill a bank every 90 seconds, forever, and more banks
made it worse. Core Rule 4's raid only reset the clock; it never bought time.

**The fix.** `GridReserveControllerInfo.LockdownRearmTicks` (1125 ticks, 45s - half the hold; the owner chose 45s,
fixed length rather than escalating). When a player's Lockdown is cancelled the controller records
`WorldTick + LockdownRearmTicks`, and a player back at target does not start a new Lockdown until that tick has
passed. Banking itself carries on, so the owner can be at target the moment the re-arm ends. State is a pure function
of the world tick and the cancel, deterministic on every client.

**What players see.** The cancel line now reads "...Grid Lockdown was cancelled. It cannot restart for 45 seconds."
(`notification-grid-lockdown-cancelled` gained `$seconds`). The HUD label, after the existing own/enemy Lockdown
countdowns, shows "LOCKDOWN RE-ARMING — Ns" to the owner and "ENEMY RE-ARMING — Ns" (with a tooltip naming the
player) to everyone else, from `GridReserveController.LockdownRearmTicksRemaining`. The observer standings are
unchanged (they show the Reserve total as before).

**Bots.** No change needed: `GridReserveBotModule` grants `enemy-lockdown` off `LockdownEligible` (at target), not off
the countdown, so the issue #141 Lockdown response keeps attacking the banks through the re-arm window.

**Verification.** `make` (0 errors), the mod's `-warnaserror` Debug compile, `--check-yaml` on all 79 maps, both
interface checks. Fluent keys are not linted (a misspelled HUD key passed `--check-yaml`, negative-controlled here),
so every key the HUD and controller reference was checked against the `.ftl` files by script.

**Files:** `OpenRA.Mods.Sungrid/GridReserve/{GridReserveController,GridReserveHudLogic}.cs`,
`mods/sungrid/fluent/{rules,chrome}.ftl`, `docs/GAME_MODES.md`, `CHANGELOG.md`, `CLAUDE.md`.

---

### 144. The main-menu battle, seen running: Assembly units stood at their barracks, and one-cell buildings drew into each other

**Status:** Done, **verified in a running client** - the first change in this repo checked that way (see "How it was
seen" below). Owner report on `beta13`, the first release carrying issue #139: still no units attacking, and Battery
Banks overlapping (a screenshot with three banks, a Sensor Array and a Relay drawn as one heap).

**No attacks - the cause.** Every Assembly unit's idle trigger attack-moved it to
`AlliedConstructionYard.Location`, the Yard's own cell. A building cell can never be reached, and from most starting
points the move ended the tick it began; the trigger re-issued it every tick, so the unit stood still for good. Every
trooper the Assembly's three barracks produced sat at its rally point all match (five on one cell at 38,29 next to
`SovietBarracks3`), which also held production at its cap. Only the edge waves sometimes found a path, so the valley
stayed nearly empty. Proven step by step in the running game: the trigger fired every tick for the stuck troopers;
`Hunt`, a plain `Move` and an attack-move to a free cell all moved them; an attack-move to the Yard's cell did not;
the ground between the ridge and the Yard is connected (checked with the placer's own map reader). Issue #139's
production fix was correct but could never show, because the units it produced never left.

**Fix.** `AssaultCells`: three free, reachable cells in the Consortium base (its War Factory, its Battery Banks, its
western barracks - each with a free one-cell ring, reachable from the map edge), one picked at random per attack-move.
Measured over two minutes: idle Assembly units fell from 20-28 to a constant 8, which are exactly the eight guards the
map places (six troopers, two Mammoth Tanks; they have no triggers by design), and more of the Assembly now stands
and dies in the south.

**Overlap - the cause.** The one-cell Sungrid buildings are drawn in frames wider than their cell (the Battery Bank's
is 40 px on a 24 px cell), so neighbours draw into each other even though no footprints overlap - which is all issue
#139's check tested. The Consortium had two rows of three banks on adjacent cells (62-64,72 with the Sensor Array and
a Relay right below, and 74-76,77), and a bank against the Data Center and an Arc Turret; the Assembly had Wind
Turbines against two Sensor Arrays and a barracks, and an Arc Turret against the Depot.

**Fix.** `bits/place_shellmap_roster.py` gains a fourth step, `SPREAD`: each named actor that touches another
building is moved to the nearest valid cell by the existing ring rule (11 moves), and the script now fails if any
`WIDE` one-cell building (`silo`, `sgrel`, `sgsns`, `sgwnd`, `rcyd`, `arct`, `sgtur`, `tsla`) touches another
building. Negative-controlled: with an empty move list it fails and names all 17 touching pairs. A second run moves
nothing. Map re-saved with `--refresh-map-previews`.

**How it was seen.** The official freeware Red Alert package (`ra-quickinstall`, SHA1 checked) installed into
`~/.config/openra/Content/ra/v2/` per `docs/PLAYTESTING.md`; then `xvfb-run ./launch-game.sh Game.Mod=sungrid
Game.IntroductionPromptVersion=99 Debug.SystemInformationVersionPrompt=99` runs the main menu with the battle behind
it, `import -window root` captures the screen, and Lua `print()` lands in `~/.config/openra/Logs/lua.log` - so a
temporary diagnostic appended to the map script (not committed) measured the units. The battlefield rendered
normally; the "fully black" blocker recorded for bot skirmishes did not appear on the shellmap.

**Files:** `mods/sungrid/maps/desert-shellmap/{desert-shellmap.lua,map.yaml}`, `mods/sungrid/bits/place_shellmap_roster.py`,
`CHANGELOG.md`, `CLAUDE.md`.

---

### 145. The MCV and the Ore Truck looked alike: the MCV at 1.5x, and a cameo of its own

**Status:** Done (sprite checked with the engine's sprite loader, not yet seen moving in a live match). Owner report
on `beta13`: the MCV and the Ore Truck, unit and cameo both, look too similar - "make the MCV much bigger".

**Why.** Issue #121 drew both as grey `Mesh` vehicles with a gold flank band, in nearly the same frame (MCV 48x40,
Ore Truck 44x36); issue #129 cut both cameos from the same render (`ideogram-base-1.jpg`), two six-wheel trucks.

**Sprite (the owner chose 1.5x).** `gen_core_units.py` builds the same MCV model and scales every vertex by
`MCV_SCALE` 1.5 about the ground origin (`scaled()`), in a frame grown to 72x60 (`MCV_OY` 6); the husk and its
decals follow. The frame size travels in the PNG, so `sequences/vehicles.yaml` is unchanged; the sheet uses
x 17-60, y 12-46 of every frame at all 32 facings. `MCV`'s `Selectable.DecorationBounds` grew 1792,1792 ->
2304,1920 so the selection box and health bar fit it. A deliberate exception to art rule 24's "frame sizes never
change" - the owner's call, and the reason the rule existed (sequence edits) does not apply here.

**Cameo (the owner chose from four 64x48 candidates).** `CROPS["mcv"]` now cuts the olive-green eight-wheel carrier
with a container module from `ideogram-base-3.jpg` - different colour and outline from the grey Ore Truck.

**Verification.** `--check-yaml` exit 0; `--check-missing-sprites` exit 0 with the freeware content installed (no
missing file at all); negative control `Facings: 33` on `mcv.idle` fails. Re-running the generators changed only
the MCV's three files. Note for the next art pass: in this environment `gen_core_units.py` also rewrites `harv*.png`
with no source change (a library-version drift, reproduced on the untouched script), so those were restored from
git rather than committed.

**Files:** `mods/sungrid/bits/{gen_core_units.py,gen_photo_cameos.py,mcv.png,mcvhusk.png,mcvicon.png}`,
`mods/sungrid/rules/vehicles.yaml`, `CHANGELOG.md`, `CLAUDE.md`.

---

### 146. A Grid Reserve win never ended the match: the loser's units could no longer attack anything

**Status:** Done, **reproduced and verified in a running client** with a test map (not committed). Owner report from
`beta13` against Saboteur AI: about thirty minutes in, none of their units would attack the enemy any more - no attack
cursor on any enemy unit or building, for every unit, fire-at-will on; only force-fire worked, and not on moving
targets. A regression from issue #141.

**Cause.** Issue #141 turned `MissionObjectives.EarlyGameOver` off and had `GridReserveController.CompleteGridReserveVictory`
defeat the winner's opponents itself - but it marked the winner's objectives complete *first* and then picked the
opponents with `!p.IsAlliedWith(winner)`. A player with a WinState is spectating, and `Player.RelationshipWith` counts
every player as allied to a spectator ("Observers are considered allies to active combatants"), so no opponent was
ever found: the match never ended. The Saboteur had won on the Reserve; the owner was never defeated and played on, and
from their side every one of the winner's actors was now an ally - hence no attack cursor and no auto-fire, while
force-fire (allowed on allies) still worked.

**Fix.** The opponents are collected before the winner is marked, then force-defeated afterwards.

**Verified live.** A throwaway map (one playable player with two Battery Banks and 20,000 cash, one enemy with a Yard
and a tank; `BaseTargetPerPlayer` 300, `LockdownDurationTicks` 50, Sun Cycle off) launched with `Launch.Map=`, a Lua
log on `Trigger.OnPlayerWon`/`OnPlayerLost` and `IsAlliedWith`: with the old code the player won at tick 101, the enemy
never lost, and the enemy counted the winner as an ally for the rest of the run; with the fix the enemy lost in the same
tick, its tank was destroyed (`OwnerLostAction`) and the match ended. Then `make`, the mod's `-warnaserror` Debug
compile, `--check-yaml`, both interface checks.

**Lesson (CLAUDE.md).** Anything that reads player relationships after a WinState changes reads the spectator rule,
not the teams; decide who is an opponent before anyone wins. A mission-style test map launched with
`Launch.Map=<folder name>` needs an `mpspawn` for each playable player.

**Files:** `OpenRA.Mods.Sungrid/GridReserve/GridReserveController.cs`, `CHANGELOG.md`, `CLAUDE.md`.

---

### 147. Battery Bank spam: a cap of what the Reserve target needs, plus four

**Status:** Done, **verified in a running client** with a throwaway test map (not committed). The second item of issue
#141's second batch, the owner's pick; the owner chose a cap that scales with the target, four spare banks, and no cap
at all with Grid Reserve off.

**The problem.** Nothing limited how many Battery Banks a player could build. Every bank deposits 3 Credits a tick on
its own, so ten more banks meant ten times the banking rate: a Lockdown broken by a raid re-banked the loss in seconds
(issue #143's re-arm now holds the restart for 45s, but the refill itself stayed instant), and spare capacity past the
target was free raid redundancy. A fixed `BuildLimit` could not do it: holding the target takes 8 banks for two players
with the Sun Cycle on and 17 for eight, so any one number is either toothless in a 1v1 or makes Lockdown unreachable in a
big free-for-all.

**Fix.** New Player trait `GridReserveBankLimit` (`OpenRA.Mods.Sungrid/GridReserve/GridReserveBankLimit.cs`). The cap is
`ceil(Target / Reserve one bank can hold) + SpareBanks` (4), with the Sun Cycle's protected energy share taken off a
bank's Reserve when that option is on - the same per-bank figure `GridReserveBotModule` sizes against, now one shared
helper (`GridReserveBankLimitInfo.ReserveCapacityPerBank`). The trait provides the `bankslot` prerequisite while the
player owns fewer banks than the cap, and `SILO` lists it, so at the cap the build button greys out and anything still
queued is cancelled and refunded by the stock queue (`CancelUnbuildableItems`). Banks are not tech-tree actors, so the
trait re-evaluates the tech tree itself, once, whenever the answer changes. Counted: every bank registered with the
player's `GridReserveManager`, under construction included; a captured bank counts and may take a player past the cap
(they just cannot build more). Grid Reserve off: no cap.

| Players | Target | Cap, Sun Cycle on (5,360 a bank) | Cap, Sun Cycle off (8,000 a bank) |
|---|---|---|---|
| 2 | 40,000 | 8 + 4 = **12** | 5 + 4 = **9** |
| 3 | 55,500 | 11 + 4 = **15** | 7 + 4 = **11** |
| 4 | 68,000 | 13 + 4 = **17** | 9 + 4 = **13** |
| 6 | 84,000 | 16 + 4 = **20** | 11 + 4 = **15** |
| 8 | 88,000 | 17 + 4 = **21** | 11 + 4 = **15** |

The tooltip says "Requires: Ore Refinery, Free Bank Slot": `BANKSLOT` in `rules/misc.yaml` exists only to give the
prerequisite a name (the production tooltip looks prerequisite ids up as actors; a placeholder needs `Interactable`
for `Tooltip`, and has no render trait, so the map editor does not list it). The Reserve bar's tooltip reads "Your 9 of
12 Battery Banks ...", and the Battery Bank's description names the cap.

**Bots.** Both bank-buying modules only queue what `BuildableItems()` offers, so they respect the cap with no change;
`GridReserveBotModule` also clamps its wanted count to it, so it stops asking. A standard bot wants at most
`max(MaximumVaults 8, banks the target needs)` plus `MaximumStorageBanks` (3) - 11 in a two-player match, under the 12.

**Verified live.** A test map (one playable player, so target 20,000 and a cap of 4 + 4 = 8; Sun Cycle on) adding banks
with `Actor.Create` and logging `HasPrerequisites({"bankslot"})` each step: free up to 7 banks, closed at 8, 9 and 10,
open again once kills brought it back to 7. With Grid Reserve off: open at 10. Negative control: pointing the trait's
`Prerequisite` at a bogus id makes `--check-yaml` fail with `Buildable actor 'silo' has prereq 'bankslot' not provided
by anything`. Then `make`, the mod's `-warnaserror` Debug compile, `--check-yaml`, both interface checks. Not seen: the
greyed button and its tooltip on screen (no input automation here).

**Reasoned, not measured:** the four spares. With them, losing four banks during a Lockdown still leaves room to rebuild
up to the target; fewer would make the Sun Cycle's storage banks compete with the Reserve for slots.

**Files:** new `OpenRA.Mods.Sungrid/GridReserve/GridReserveBankLimit.cs`, `GridReserveBotModule.cs`,
`GridReserveHudLogic.cs`; `rules/{player,structures,misc}.yaml`, `fluent/{rules,chrome}.ftl`; `docs/GAME_MODES.md`,
`docs/BUILDINGS.md`, `CHANGELOG.md`, `CLAUDE.md`.

---
### 148. A loaded Hauler Drone stuck for good beside its Recycling Depot

**Status:** Done, **reproduced and verified in a running client** with a throwaway test map (not committed). Owner
report from a beta13 playtest: a fully loaded Hauler could no longer return to its Depot and unload, and stayed stuck
at the building. Asked before fixing: the Hauler was waiting *next to* the Depot (not docked), the Ore Truck kept
unloading at the same time (so storage was not full - a full store leaves a harvester docked and waiting, and stops
the Ore Truck too), and it never recovered.

**Cause.** `RCYD` is a 1x1 building (`^BasicBuilding`'s `Footprint: x`) whose `DockOffset` (0, 700, 0) puts the dock
in the cell south of it - outside the footprint. Nothing reserved that cell, so a wall or building placed directly
below the Depot, or the Depot placed with a tree, rock or cliff there, made the dock unreachable. `MoveToDock`
reserves the dock and queues `MoveOntoTarget`; the move ends beside the blocked cell and `MoveCooldownHelper`
(`RetryIfDestinationBlocked`) retries forever, so the Hauler waits there loaded for the rest of the match. Stock
buildings avoid this by putting the dock cells in the footprint as `=` (passable for units, but part of the
building's influence, so `IsCellBuildable` refuses anything else there, and the placement check needs the cell to be
clear `TerrainTypes` ground): `PROC`'s `X== ===` rows, `DOME`'s `==`. Issue #5 had left "DockHost/DockOffset tuning
against a real client" open; this is what that would have found.

**Fix.** `RCYD` gets `Building: Footprint: x =`, `Dimensions: 1,2`, `LocalCenterOffset: 0,-512,0` (the `DOME`/`PROC`
pattern). The offset keeps the centre on the building's own cell, so the sprite, selection bounds, `HitShape` and
`DockOffset` are where they were; the dock is now the footprint's `=` cell. The minibib (`WithBuildingBib` lays it on
the footprint's bottom row) moves onto the dock tile, where the Hauler parks - the same place `PROC`'s bib sits. The
death explosion uses `OccupiedTiles`, which excludes `=`, so it is unchanged. Bots place through the same
`CanPlaceBuilding`, so they now keep the tile free too. The only map that places a Depot is the main-menu battle:
both dock tiles there are clear ground with no actor on them, and `place_shellmap_roster.py --dry-run` (which reads
footprints from the rules) reports no overlap.

**Verified live.** A 40x40 test map, two Depots each with a 5x5 Scrap field south of it, launched with `Launch.Map=`,
logging `Player.Resources` and the Haulers' cells every 100 ticks. Old rules with a wall (`brik`) on depot A's dock
tile: depot B's Hauler docked on 28,11 and delivered 120 a trip (960 by tick 2702); depot A's waited at 10,12, beside
the wall, and delivered 0 for the whole 3000 ticks - the report exactly. New rules (no wall): both Depots' centres are
the same as before to the unit (10752,10752 and 29184,10752), both Haulers dock on the new `=` tiles (10,11 and 28,11)
and deliver at the old rate (600 each by tick 1802). A screenshot (map revealed through the test map's own rules)
shows the Hauler docked under the Depot with the tipping overlay running, and the pad on the dock tile when it is
away. Then `make` and `--check-yaml` across all maps. **Not seen live:** the placement preview refusing a building on
the dock tile (no input automation here, and Lua's `Actor.Create` skips the placement check) - that side is read from
the engine (`BuildingUtils.CanPlaceBuilding` / `IsCellBuildable`), the same mechanism every `PROC` relies on.

**Lesson (CLAUDE.md).** A dock building whose `DockOffset` lands outside its footprint can have its dock built over.
A test-map Lua function must not be called `Tick`: the engine calls a global `Tick()` every game tick.

**Files:** `rules/structures.yaml`; `CHANGELOG.md`, `CLAUDE.md`, `docs/BUILDINGS.md`.

---

### 149. Back to plain Grid Reserve by default: Day/Night Cycle off, Easy Grid Broker AI the default bot

**Status:** Done; `make` and `--check-yaml` run here, not verified in a live client. Ships as **beta14** (beta11-beta13
were already tagged).

**Request.** Testers reported that the Day/Night Cycle (issue #136, on by default since its second revision) and the
Saboteur AI (the default bot since issue #138) should not be the standard setup. The owner's call: keep both as
opt-in choices, make a fresh skirmish plain Grid Reserve against Easy Grid Broker AI.

**Change.**
- `rules/world.yaml`: `SunCycleController.CheckboxEnabled: false` (explicit, the trait's own default; still unlocked).
  The main-menu shellmap sets `CheckboxEnabled: True` / `CheckboxLocked: True` in its own `rules.yaml` and keeps its
  sped-up showcase cycle. Grid Reserve stays on.
- `rules/ai.yaml`: `ModularBot@EasyGridBrokerAI` is first on the Player actor (the engine's default bot and the head
  of every bot dropdown), Grid Broker second, the stock four next, `ModularBot@SaboteurAI` last. "Add bots" is still
  random (engine). A player's saved skirmish settings still restore their last choice.

With the cycle off, a Battery Bank holds its whole 8000 Reserve again and the bank cap (issue #147) drops back to the
cycle-off count, so a default match is the pre-#136 economy byte for byte. Saboteur tuning notes that assumed a night
in every match (issue #138, `docs/GAME_MODES.md`) now apply only when the lobby turns the cycle on.

**CI, same PR.** The first CI run failed on an unchanged engine: GitHub's runner now resolves `8.0.x` to SDK 8.0.428,
whose analyzers report CA1830 at `OpenRA.Game/Support/ExceptionHandler.cs(62)` (`Append(new string(' ', n))`) in the
Debug `-warnaserror` build. At the owner's call this is fixed with a fifth engine patch, not an SDK pin:
`engine-patch/bded548-ca1830-stringbuilder` (`8d76f48`, `Append(' ', n)`, built on the previous pin), re-pinned in
`mod.config`, re-fetched by SHA, then `make`, `--check-yaml` and both interface checks.

**Files:** `rules/world.yaml`, `rules/ai.yaml`, `mod.config`; `CHANGELOG.md`, `CLAUDE.md`, `docs/GAME_MODES.md`,
`docs/BETA_TESTING.md`, `docs/ENERGY_BALANCE.md`, `README.md`.

### 150. Roster redesign package, batch 2 (economy): the Battery Bank as a battery container

**Request.** The owner asked for a second review of every Sungrid-designed building and unit, a redesign package in
batches of five, a question before each redesign starts, and animated previews. The review sorted the 31 actors into
a reference standard that stays (Construction Yard, Refinery, War Factory, both barracks, Arc Pylon, MCV, Ore Truck)
and four batches: B1 drones and their bays (Hauler, Recon, Strike, Drone Bay, Aerial Fab), B2 economy (Battery Bank,
Recycling Depot, Smart Grid Relay, Wind Turbine, Hydrogen Plant), B3 tech (Cryptominer, Datacenter, Sensor Array,
Shelter, Seed Vault), B4 combat (both turrets, Disruptor Trooper, both Solar Arrays). The owner chose B2 first, new
designs rather than touch-ups, review by animated before/after sheet, and photographic cameos kept.

**First round: the Battery Bank only.** All five were drafted; the owner approved the Battery Bank as drawn and not
the other four (Depot as hopper and shredder, Relay as transformer and mast, a taller Wind Turbine on the `pylon`
frame, Hydrogen Plant as hall and spherical tanks). See the second round below.

**Why it changed.** The old sheet was two green-grey cabinets under a sedum roof: at 1x it read as a mossy cube, and
the gauge that carries the Reserve level was a 5-unit strip on a dark-green face. This is the building a Grid Reserve
match is decided on, and opponents need to read how full it is.

**Change.**
- `bits/gen_concept_art.py` `sgvlt_mesh()`: one white grid-scale container standing lengthwise, so its long side is
  the lit face. That face carries the gauge - eight team-colour segments on a dark panel, a third wider than before -
  then door seams and handles; the camera-right end is a louvred grille; the roof has a `pv_field()` solar lid and a
  fan housing. Damaged: scorched shell, burnt lid. Same 40x36 frame, 9 + 9 stages, so `stages:` is untouched, and
  the build-up and derived wreck follow from the mesh.
- `sgvlt_fan_mesh()` / `sgvltfan.png` (new, 8 frames): the fan's blade bar turning 45 degrees a frame and a green
  'online' lamp, on five frames and off three. An overlay because the body is `WithResourceLevelSpriteBody`'s
  fill strip (art rule 16); it goes through `overlay_sheet()`, so zero remap pixels is asserted.
- `sequences/structures.yaml` `sgvlt: fan:` (Length 8, Tick 120); `rules/structures.yaml` `SILO`:
  `WithIdleOverlay@FAN`, `RequiresCondition: !build-incomplete`.
- The cameo stays the photographic one (owner's call, as in issue #107).

**Second round (same issue): Depot, Relay and Hydrogen Plant approved; the Wind Turbine stays.** The owner's notes on
the four first drafts: Depot - try the magnet crane; Relay - the fuel-cell core; Wind Turbine - keep today's; Hydrogen
Plant - keep the cylinders and add life. All three redrafts were approved as drawn.
- **Recycling Depot** (`rcyd_mesh()`): an open scrap bay walled on its two far sides, the heap growing in it by fill
  stage, a control cabin with a solar lid, and a gantry whose team-coloured beam spans the plot left to right. The
  near corner, toward the dock tile (issue #148), stays open. The trolley's cable and magnet are `rcyd_crane_mesh()`
  (8 frames: down empty, up with a plate), which replaces the stack puffs: `rcydsmoke.png` is renamed
  `rcydcrane.png`, the sequence `smoke:` is `crane:` and `RCYD`'s `WithIdleOverlay@SMOKE` is `@CRANE`. The docking
  overlay's plates now land in the bay. The body's gauge is gone; the heap is the readout.
- **Smart Grid Relay** (`sgrel_mesh()`): a squat armoured drum between two collars with three core slits on the
  camera-side faces and a vent ring on the cap, all accent faces, pulsing through four ramp shades over the same six
  `idle:` frames. A core that makes its own power is the picture of what `docs/ENERGY_BALANCE.md` says the Relay does:
  full output at any health, straight through a blackout.
- **Hydrogen Plant** (`sghyd_mesh()`): the two cylinders are unchanged; the small canopy behind them is an
  electrolyser hall under a `pv_field()` roof, and the plant is animated for the first time (`ANIM`, 8 frames, Tick
  120): a slug of light runs down each feed pipe, a flywheel on the skid turns, vapour climbs from the relief vent,
  the skid lamp blinks. `sghyd:` `idle:` is Length 8 and `damaged-idle:` starts at 8. The hand-drawn rubble is kept
  (same tanks).
- Checks: `--check-yaml` exit 0 across all maps; `--check-missing-sprites` clean for mod sheets, negative control
  `crane:` Start 1 -> `rcydcrane.png does not contain frames: 8`; `overlay_sheet()` asserts zero remap pixels in the
  crane sheet. Not verified in a live client.

**Review tooling.** The before/after sheets are animated GIFs composed from the shipped PNG sheets (old side from
`git show HEAD:`), with overlays composited and fill stages cycling; they were sent to the owner and are not committed.

**Files:** `bits/gen_concept_art.py`, `bits/sgvlt*.png`, `bits/rcyd*.png` (`rcydsmoke.png` -> `rcydcrane.png`),
`bits/sgrel*.png`, `bits/sghyd.png`, `bits/sghydmake.png`, `sequences/structures.yaml`, `rules/structures.yaml`; `CHANGELOG.md`, `CLAUDE.md`.

### 151. Battery Bank as one huge battery, with a real Reserve gauge and a blue energy readout

**Status:** done, not verified in a live client. Owner's notes on issue #150's container: no solar panel, make it
look like a huge battery, and show the charge the bank holds with Day/Night on, not only Reserve.

- **Art** (`gen_concept_art.py`, `sgvlt_mesh`): pale ribbed casing, a dark lid with two terminal posts (the near one an
  `accent` face, so it takes the owner's colour) and three cell caps, a team band under the lid; the solar lid and the
  roof fan are gone. `sgvltfan.png` became `sgvltpulse.png` (`sgvlt_pulse_mesh`, 8 frames: a light running along the
  cell caps, the green lamp blinking); `fan:` -> `pulse:`, `WithIdleOverlay@FAN` -> `@PULSE`.
- **The gold gauge showed ore storage, not Reserve.** The body was the stock `WithResourceLevelSpriteBody`, which picks
  its frame from the owner's `PlayerResources` fill. New `GridReserve/WithReserveLevelSpriteBody` reads
  `GridReserveVault.CurrentReserve / ReserveCapacity` while the mode is on (new `GridReserveVault.ModeEnabled`) and falls
  back to the stock fill when it is off. Any holding lights the first segment; only a full bank lights the last.
- **Blue energy column** beside the gauge: dark slots in the body, lit segments in `sgvltenergy.png`
  (`sgvlt_energy_mesh`, 9 frames, exact palette blues 193 / 194 - outside the water rotation 96-102 and off the remap
  ramp). New `SunCycle/WithChargeLevelOverlay` picks the frame from `PowerStorage.Charge / FullCharge` and hides itself
  while the Sun Cycle is off. Both traits are render-only and read no unsynced state into the simulation.
- **Checks:** `make` 0 errors; `--check-yaml` exit 0; both interface checks clean; `--check-missing-sprites` lists no
  mod sheet, and the negative control (`energy:` Length 10) fails with `sgvltenergy.png does not contain frames: 9`.
  Unrelated sheets the generator rewrote by drift were restored from git.

### 152. Solar panels only on buildings that make solar power; green roofs and trees instead

**Status:** done, not verified in a live client. The owner's rule: a panel on a roof reads as "this building makes
power", which was false for most of the roster after issue #130's third pass spread `pv_field()` across it.

- Panels stay on the two Solar Arrays and, at the owner's call, the Hydrogen Plant (a power building, so a panel there
  does not mislead).
- New `planted_roof()` in `gen_concept_art.py`, called like `pv_field()` so a panel converts in place: a flat
  `LEAF_MID` mat (`Flat`, because the key light greys a lit slope) under three layers of irregular, hashed marks -
  dark drifts, clumps with pale crowns, soil gaps and cream flower specks - never in rows. A first draft in graphite
  metal with standing seams read as grey panels to the owner, and plain clumps as too flat; both rejected.
- Planted: the Recycling Depot's cabin lid, the Materials Refinery's three sawteeth and tower cap, the whole
  Construction Yard vault, the War Factory's four sawteeth. The Yard's vertical wall panel became a louvre bank. Both
  barracks have `green_roof()` beds instead of cell fields, denser (`step` 2.0; `green_roof` gained `step`/`lowcap`
  arguments, defaults unchanged so the other callers draw byte-for-byte as before).
- A tall tree beside the Refinery, War Factory and both barracks (left corner) and the Yard (near corner, the vault
  hides the left one); none fits beside the Depot.
- The Field Clinic's (`HOSP`, `gen_world_scenery.py`) ground panel is a herb bed. The neutral Ground Array scenery
  keeps its panels - it is a solar array.
- Photographic cameos unchanged (the owner's renders, some with solar roofs; the owner's call).
- Checks: no frame size, count or sequence changed; team-colour pixel counts per sheet unchanged (Assembly Barracks
  -6, a corner newly behind the tree); unrelated sheets rewritten by drift restored from git.


### 153. Build-ups rise course by course instead of stretching

**Status:** done, not verified in a live client. The owner's note: the build-up looked "like someone is blowing air
into a balloon". Since issue #74 `make_frames()` was a bottom-anchored vertical stretch of the finished sprite (what
stock `fcommake.shp` does), which on the `Mesh` solids read as the building being inflated.

- `make_frames()` now cuts the finished model at a rising horizontal plane: frame 0 is the plinth alone
  (`BUILD_PLINTH_Z` 2.4), each later frame raises the cut, and the last frame is the finished building as before.
  Nothing is scaled; the walls stand at full width from the first frame.
- The cut is in `Mesh.draw` (`BUILD_CLIP`, `_clip_below()`), so every draw function built on a `Mesh` - all of them,
  in both generators - gets it without changes. The open top edge of every cut face is drawn as a pale line of fresh
  concrete (`BUILD_COURSE_LINE`), and is occlusion-correct because nothing above the plane is drawn.
- Scaffolding, at the owner's request after the first draft: `Mesh._scaffold()` stands four corner poles and a top rail
  around every solid the cut is passing through and that is at least `SCAFFOLD_MIN` (5) across; it disappears once that
  part is finished. Trees are excluded (`Mesh.no_scaffold`).
- Still monochrome until the last frame (`construction_tint`), still 9 frames (`MAKE_FRAMES`), so no sequence changed.
- Checks: `--check-missing-sprites` clean; only `*make.png` sheets changed, unrelated sheets rewritten by drift
  restored from git.

### 154. Redesign batch B3: the tech buildings

**Status:** done, not verified in a live client. Third batch of issue #150's package, each design chosen by the owner
before drawing and approved from an animated before/after GIF (with issue #153's build-up).

- **Cryptominer** (`sgcry`, "container rigs"): three stacked, salvaged shipping containers (rust, teal, grey) with
  green tops, status pips and turning fans (`_cry_fan()`, a flat blade bar 45 degrees a frame); the strained sheet
  shows amber fault pips.
- **Datacenter for AI** (`sgdai`, "glass campus"): glass curtain walls on both visible faces (`Flat` glass with dark
  mullions), a green roof with a plant room and an AC unit, a gold canopy over the entrance, an antenna whose lamp
  blinks, and two cooling towers whose vapour puff follows the `beacon` frame; a tree at the left corner.
- **Resilience Shelter** (`sgshl`, "earth-bermed bunker"): a turf berm and dome with a concrete portal box (green roof,
  wing walls, pale blast doors, gold band) and an emitter mast whose ring pulses; `ANIM` gives it 8 idle frames
  (`pulse`), the same count as before.
- **Sensor Array** (`sgsns`, "phased-array mast"): an equipment cabinet with a green roof beside a four-leg lattice mast
  carrying a ribbed flat panel tilted 20 degrees that sweeps (`sweep`), with a back face and a gold beacon; the damaged
  frame drops the panel onto the plinth.
- **Seed Vault** (`bio`, `gen_world_scenery.py`, "vault in a hillside"): a smooth turfed hill with clumps and rocks, a
  concrete entrance wedge with ribs and a door, and a light slit over the door and on the lit side that shimmers
  (`glow`). `sequences/structures.yaml`'s `bio:` is now idle 4 frames (`Tick` 250), damaged idle at 4, dead at 5.
- Photographic cameos unchanged. Panels: none (issue #152's rule).
- Checks: `--check-missing-sprites` and `--check-yaml` clean; frame counts unchanged except the Seed Vault's idle;
  unrelated sheets rewritten by drift restored from git.

### 155. Redesign batch B1: drones and drone bays

**Status:** done, not verified in a live client. Fourth batch of issue #150's package, designs chosen by the owner and
approved from an animated before/after GIF.

- **Recon Drone** (`SGDRO`, "scrappy quadcopter"): `sgdro_mesh()` - a small green body with a riveted salvage plate,
  bare strut arms, a camera ball and two rocket tubes, four rotors in guard rings (`annulus()`), two-blade props
  turning 45 degrees a frame.
- **Strike Drone** (`SGDRS`, "ducted-fan gunship"): `sgdrs_mesh()` - a chamfered grey shell with a team-colour deck
  stripe and nose chevron, a sensor turret, two rocket pods underneath, four four-blade fans inside ring ducts
  (`tube_wall()`).
- Both drones are `Mesh` solids at 32 genuine yaws x 4 spin frames (`drone_sheet()`), the last units on the old
  image-plane-rotation-plus-outline recipe; same frame sizes (32x30, 36x32), so no sequence changed. No shadow stencil
  is baked: an aircraft's shadow is the engine's `WithShadow`. Their husks (`sgdrohusk`, `sgdrshusk`) are the damaged
  meshes at 32 yaws with a cast shadow, written by `gen_concept_art.py`; `gen_unit_effects.py` no longer draws them.
  On screen they are about 15x7 px, flatter than the old outlined top-down drawings - the owner saw this and approved it.
- **Hauler Drone** (`SGHAU`, "six-wheel rover with tipper"): `sghau_mesh()` - six wheels (`wheel_x()`), a sensor nose
  with a plough (lowered, with grab tines, on the harvest frames), and a pale tipping bin with team-colour rims whose
  scrap heap is the fullness (half already shows over the rim; full overtops it with long stock). Same 55-frame layout
  (`sghau_sheet()`); the dock frames are drawn at yaw 90 (the Depot's `DockAngle: 256`) and tip the bin up, the loop
  streams the load out of the tail. Shadow baked like the Ore Truck's. Husks are the damaged mesh.
- **Drone Bay** (`SGDRN`, "pad and workshop"): a landing pad raised on a tube scaffold with a stair, team ring, H
  marking and the eight chase lamps (idle 8 frames as before; `sgdrnprod` relights the same boxes via `_drn_markers()`),
  a Recon Drone parked on it, a patched workshop with a roll door and a planted roof, and a charging mast with its cable.
- **Aerial Fabrication Bay** (`SGDRA`, "hangar and gantry"): a hall with its two roof sections rolled back onto each
  other, a door and glass strip, an apron pad with team-colour corner marks, and a portal gantry whose trolley sweeps
  and whose weld sparks over a parked Strike Drone (`sweep`; `sgdra:` idle is now 8 frames, `Tick` 140, damaged idle at
  8). `sgdraprod`'s work lights moved under the gantry beam.
- The parked drones are the flyable meshes copied in with `add_mesh()`, so they cannot drift from the real size (art
  rule 12); the old `drone_model()` is gone.
- Photographic cameos unchanged. Checks: `--check-missing-sprites` and `--check-yaml` clean; unrelated sheets rewritten
  by drift restored from git.

**Package closed (2026-12-14).** B4 (Arc Turret, Grid Defense Turret, Disruptor Trooper, Solar Array, Advanced Solar
Array) was shown to the owner with design options and kept as it is: "they are fine as they are". Issue #150's package
ends with B1-B3 and the Battery Bank.

### 156. macOS release package missing since beta14

**Status:** fixed (2026-12-14). Type: packaging/CI.

The Release Packaging workflow's macOS job ran on `runs-on: macos-14`, which GitHub no longer serves: the job was
cancelled one second in with the annotation "The configuration 'macos-14-arm64-us-default' is not supported", and
beta14, beta15 and beta16 shipped Linux and Windows packages only (beta13 is the last release with a `.dmg`). Nothing
reported it because a cancelled job does not fail the run loudly and the packaging workflow only runs on tags.
Fix: `runs-on: macos-15` (also Apple Silicon, so the build is otherwise unchanged). A tag builds with the workflow
file at its own commit, so beta16 cannot be repaired after the fact; the next tag carries the fix. When a release is
tagged, check that all three platform jobs succeeded and the release lists the `.dmg`, not only that the run finished.

### 157. Modern tanks and Ranger (VISUAL_PROPOSALS B7, tier 2)

**Status:** Done (2026-12-15), **seen in a running client**. Type: art. Owner-approved from an animated before/after
review (`docs/concept-art/issue157-vehicles.png` is one frame of it).

The four tanks (`1TNK`-`4TNK`) and the Ranger (`JEEP`) were the stock Red Alert sprites. The owner picked "tanks first"
after the building package closed, with a faction split and the Ranger as the fifth unit.

**First draft, rejected (2026-12-14).** The five drawn on `gen_core_units.py`'s path (`vehicle_frame` ->
`_mesh_render`): the owner chose none - "the original ones have way better shading and thus are better visible on all
kinds of bgs". Decoding the stock sheets explained it: stock `2tnk.shp` puts ~90% of its pixels on the remap ramp
across the whole of it, has a black barrel and lower edge and uses ~25 indices; the draft's LANCZOS downscale gave
~150 indices, the remap squeezed into 82-89, and face edges blurred into mid tones.

**Second approach.** A renderer of its own in `mods/sungrid/bits/gen_tanks.py` (CLAUDE.md art rule 31): one face per
pixel from a 4x id buffer, the team colour over hull and turret on the full ramp from a lower key light, the turret two
steps darker, a light speckle, a dark lower contour. A Medium Tank sample of it was shown first on sand, grass, snow and
dark ground. Then the owner asked for "a little more modern touch" and, asked before drawing, chose: angular stealth
facets; a roof gun pod, a sensor mast and lamp strips (smoke launchers not picked); sleek Consortium vs rugged Assembly;
the Ranger as an armoured scout car. After the first look the owner asked for softer, less pixelated edges: a pixel
shared by faces of one material now takes their coverage-weighted tone, the speckle is a third of what it was, the lower
contour is the team colour's dark end (black only under dark parts), and guns and tracks are dark grey. Approved: all
five.

- **Light Tank** (Consortium, 24 px): wedge hull, flat diamond turret, long gun, roof gun pod, lamp strip, solar strip.
- **Medium Tank** (Consortium, 36 px): sharper wedge, angled turret, muzzle brake, gun pod, sensor mast, lamp strip,
  solar strip.
- **Ranger** (Consortium, 24 px): closed four-wheel scout car with a sloped nose, an angled cab and a dark windscreen; a
  small round turret with a machine gun.
- **Heavy Tank** (Assembly, 36 px): slab hull, grey add-on armour bricks on the nose and the turret cheeks, a slat cage
  across the rear, twin guns, gun pod, mast, lamp strip.
- **Mammoth Tank** (Assembly, 48 px): double tracks, bricks and slat cage, a broad turret with twin heavy guns, angular
  grey missile pods on the shoulders, gun pod, mast, lamp strip.

The salvage look of the first draft (exhaust stacks, spare track links) was dropped. Each sheet mirrors its stock
`.shp`: 64 frames (hull 32, turret 32) at 24, 36 or 48 px, so `sequences/vehicles.yaml` changed by `Filename` only,
the `*.destroyed` husks reuse the sheet under their dark overlay, and selection boxes and health bars did not move.
Icons (`*icon.shp`) and muzzles (`gunfire2`, `minigun`) stay stock.

**Checks.** `make`; `--check-missing-sprites` clean, with the negative control (the Mammoth's `turret` `Start` 33 ->
`4tnk.png does not contain frames: 64`); `--check-yaml` clean across all maps; `--png-sheet-export` reads every sheet
at its frame size. Live: a throwaway snow map launched with `Launch.Map=` (fog off, one playable player, the vehicles
placed in the corner the camera opens on; `Camera.Position` set from Lua logged but did not move the view) showed all
five with team colour, shadows and turrets aligned at three facings. Not committed.

**Files:** `mods/sungrid/bits/gen_tanks.py`, `mods/sungrid/bits/{1tnk,2tnk,3tnk,4tnk,jeep}.png`,
`mods/sungrid/sequences/vehicles.yaml`, `docs/concept-art/issue157-vehicles.png`, `CHANGELOG.md`, `CLAUDE.md`,
`docs/VISUAL_PROPOSALS.md`.

### 158. APC, Artillery and Surge Rocket Launcher (VISUAL_PROPOSALS B7, tier 3)

**Status:** Done (2026-12-15), **seen in a running client**. Type: art. Owner-approved from an animated before/after
review (`docs/concept-art/issue158-vehicles.png`: stock on the left, the shipped sheets on the right).

The rest of B7's tier 3 after issue #157's Ranger: `APC` (the Assembly's troop carrier), `ARTY` (the Consortium's
Artillery) and `V2RL` (the Assembly's Surge Rocket Launcher) were the stock sprites. Asked before drawing, the owner
chose a wedge carrier for the APC, an open howitzer for the Artillery, an erector truck for the launcher, and the
Consortium's solar strip on the Artillery like the tanks.

- **APC** (Assembly, 24 px): a wide, low tracked hull with a sloped wedge nose, grey armour bricks on the flanks and
  the front deck, two roof hatches, a roof gun pod and the white lamp strip. Its rear ramp opens in the stock sheet's
  six extra frames (32-34 at facing 28, opening; 35-37 at facing 4, closing). Nothing plays them - stock `apc.shp`'s
  `open`/`unload` sequences are referenced by no trait here either - so the ramp is not seen in a match.
- **Artillery** (Consortium, x1.35 in a 48 px frame, stock 24): a low tracked chassis, a gun mount at the rear, a long
  barrel raised 26 degrees with a muzzle brake, recoil spades, the solar strip and the lamp strip. The barrel casts no
  stencil shadow and the spades have no struts: at this size both came out as thin grey streaks behind the hull.
- **Surge Rocket Launcher** (Assembly, x1.25 in a 48 px frame, stock 40): a six-wheel truck, a grey armoured cab with a
  dark windscreen, roof bricks and a sensor mast, a team-coloured flatbed with a slat cage, and one white missile with
  a violet warhead and team fins on an erector rail; the empty frames show the bare rail. The stock sheet's 16 extra
  frames (the rail raised, 8 facings loaded, then 8 empty) are drawn the same way and are, like stock, unused.

After the first look the owner asked for softer edges again and for the Artillery and the launcher to be bigger. These
three skip `vehicle_indexed`'s speckle and contour and go through `soften()` in `gen_tanks.py`: each team pixel's ramp
step and each grey pixel's tone is blended 45% toward its four neighbours of the same material, the lower contour is
three ramp steps (not five), and tracks and wheels are lighter (`TRACK_LIGHT` / `HUB_LIGHT`). The five issue #157
sheets are byte-identical after regenerating.

Bigger frames are not a Filename-only change: `V2RL`'s `DecorationBounds` went 1194 -> 1536 and `ARTY` gained
`Selectable: DecorationBounds: 1280, 1280` (both sized from the widest drawn frame; `Bounds` stays the default cell),
and `ARTY`'s `Armament.LocalOffset` moved 624,0,208 -> 646,0,615 to the longer, higher barrel's tip (computed from the
model: 15.1 px forward and 14.4 px up seen side on). Icons and muzzles (`gunfire2`, `minigun`) stay stock.

**Checks.** `make`; `--check-missing-sprites` clean, with a negative control on each sheet (`apc.png does not contain
frames: 38`, `arty.png ... 32`, `v2rl.png ... 80`); `--check-yaml` clean across all maps. Live, on a throwaway snow
map (not committed): all three render with team colour and shadows, and four Artillery force-attacking a Mammoth
Tank from four sides fire with the shell trail leaving the barrel tip.

**Files:** `mods/sungrid/bits/gen_tanks.py`, `mods/sungrid/bits/{apc,arty,v2rl}.png`,
`mods/sungrid/sequences/vehicles.yaml`, `mods/sungrid/rules/vehicles.yaml`, `docs/concept-art/issue158-vehicles.png`,
`CHANGELOG.md`, `CLAUDE.md`, `docs/VISUAL_PROPOSALS.md`.
