# CLAUDE.md — Navigation map for Sungrid Protocol

This repo follows the [OpenRAModSDK](https://github.com/OpenRA/OpenRAModSDK) pattern: the OpenRA engine is a pinned, fetched build dependency (`engine/`, gitignored, not committed), not vendored source. Read this first before exploring the tree.

## What this repo is

`richardkfm/sungrid-protocol` is a Mod SDK-style repo for Sungrid Protocol, a solarpunk reinterpretation of the classic Red Alert RTS formula, built on the OpenRA engine. It started as a direct fork of the full OpenRA engine repository, but that was superseded in Phase 0 (before any mod content existed) in favor of the standard SDK pattern — see `docs/ARCHITECTURE.md` for the full rationale.

## Directory map

**Fetched engine dependency — never commit, never edit directly:**
- `engine/` — downloaded/built by `fetch-engine.sh` (or `make`), pinned via `mod.config`'s `ENGINE_VERSION`. Contains `OpenRA.Game`, `OpenRA.Mods.Common`, stock mods (`mods/ra`, `mods/cnc`, `mods/d2k`, `mods/ts`), etc. Gitignored — if a friction point genuinely needs an engine-level change, it usually does **not** need a separate personal fork repo: this repo's own pre-Phase-0 history already contains the full engine tree, so a fix can be pinned via an `engine-patch/*` branch built on the currently-pinned commit — see "Engine version pinning" below before touching `ENGINE_VERSION` or any `engine-patch/*` branch. Only reach for an actual personal fork of `OpenRA/OpenRA` if the needed base commit genuinely isn't already reachable in this repo's own history (see `docs/ARCHITECTURE.md`).

**Mod/content territory — where Sungrid Protocol work actually happens:**
- `mods/sungrid/` — **the Sungrid Protocol mod content**: real Red Alert-derived gameplay (rules/YAML, sequences, 79 maps - 75 ported, four made for the mod in issue #133 - chrome layouts, fluent strings) plus all Sungrid-original content on top of it. Art generators live beside their output: `bits/gen_concept_art.py` (in-world sprites — every building as a `Mesh` solid since issue #106, including the Sungrid Construction Yard `sgfact` that `FACT` renders, each planting its own plot since issue #108 and animated since issue #109 — build-ups, rubble — derived from each building's own mesh for twelve actors since issue #125 — husks, idle, production and docking overlays, programmatic cameos — its paver aprons were withdrawn in issue #127; since issue #126 also the Materials Refinery `sgproc` that `PROC` renders, and `scene_cameo()`, unused since issue #129; the Yard and the Refinery are on stock-concrete `LEGACY_GRAY` with surface detail since issue #128; since issue #130 the War Factory `sgweap` with its door overlay, both barracks `sgbarr`/`sgtent` and the Arc Pylon `sgtsla`, all drawn to the owner's renders), `bits/gen_photo_cameos.py` (the shipped photographic cameos: every Sungrid actor's, and since issue #129 the MCV's, the Ore Truck's, the Refinery's and the four stock buildings' from the owner's Ideogram renders), `bits/gen_cursor_art.py`, `bits/gen_intro_music.py`, `bits/gen_arc_sounds.py` (the two arc-weapon reports, issue #110), `bits/gen_unit_effects.py` (issue #120 — projectiles, muzzle bloom and impact effects, the drone uplink pips, the drone and Hauler wrecks and smoke, the discharge death), `bits/gen_core_units.py` (issue #121 — the MCV and the Ore Truck: `Mesh` vehicles at 32 yaws on the stock frame layouts, with scene cameos since issue #123; its rifleman was withdrawn in #123), `bits/gen_tanks.py` (issue #157 — the four tanks and the Ranger, modern and faceted, on its own stock-style renderer, art rule 31; since issue #158 also the APC, the Artillery and the Surge Rocket Launcher), `bits/gen_world_scenery.py` (issue #122 — the six neutral scenery pieces, the Field Clinic and the Seed Vault on the stock frame layouts), `bits/place_villages.py` (issue #131 — reads a map package without the engine and lays out a town and hamlets of stock houses, fences, poles and fields on open ground; deterministic, `--replace` to redo, `--render` for a schematic), `bits/paint_scrap.py` (issue #133 — Scrap fields in a map's contested middle, spread evenly around the centre, into `map.bin`'s resource layer), `bits/place_shellmap_roster.py` (issue #137 — the main-menu battle's roster: swaps each side's wrong-faction actors for their own same-footprint counterpart and places the additions at the nearest valid cell to fixed anchors, with the issue #131 ring rule; `--render` draws the camera's orbit; since issue #139 it also moves named actors that overlap another footprint and fails if any two footprints still share a cell), `bits/reskin_terrain_palette.py`, `uibits/gen_chrome.py` (dialog/sidebar/loadscreens/mod icons/faction flags, and since issue #124 the glyph-atlas patch: stock yellow to sun gold, Random plaques). Regenerating is always safe — output depends only on the script.
- `mods/sungrid-content/` — the content-installer mod. Sungrid Protocol reads Red Alert asset `.mix` files from `<SupportDir>/Content/ra/v2/`; this is the first-launch flow that fetches the official freeware package or extracts from a disc/Steam/Origin copy. Since issue #119 it draws on the game's own chrome (`sungrid|chrome.yaml` merged with its small `chrome.yaml`), cursors and `uibits/content-bg.png`; its `content.yaml` and the game's `chrome/lobby.yaml` are copies of the stock layouts with a header added — re-diff them against `engine/mods/common*` whenever `ENGINE_VERSION` moves.
- `OpenRA.Mods.Sungrid/` — mod-specific C# project. `GridReserve/` holds the whole economic-victory mode (`GridReserveVault`, `GridReserveManager`, `GridReserveController`, `GridReserveBotModule`, and the HUD/briefing/standings logic); `LoadScreens/SungridLoadScreen.cs` is the stock logo-stripe load screen wrapped so it sets the window title as soon as the mod's fluent strings exist, instead of the engine's hard-coded "OpenRA" lasting through the whole load (issue #117); `Rendering/` still holds the SDK's two renamed example traits (`ColorPickerColorShift`, `PlayerColorShift`); `BotModules/EnemyGridStateBotModule.cs` grants a bot a condition while an opponent's grid is down (optionally only after N blackouts), which is what holds the Saboteur AI's finishing push, and `BotModules/SpyBotModule.cs` sends a bot's Spies and Thieves to infiltrate and grants the condition that times its diversion attacks (issue #135); `UtilityCommands/RefreshMapPreviewsCommand.cs` is `./utility.sh --refresh-map-previews <map>...`, which re-saves a map so its `map.png` is rendered from the current tileset colours; `UtilityCommands/GenerateMapCommand.cs` is `./utility.sh --generate-map /abs/OUT.oramap Tileset=.. Size=W,H Title=.. Option=Value..`, the engine's classic random map generator run headlessly with the settings-panel option ids, which is how the four issue #133 maps were made (absolute paths - the utility cds into `engine/`) (issue #119 — previews and the radar minimap come from `tilesets/*.yaml`'s terrain-type `Color:` entries, not the palette; `bits/reskin_tileset_colors.py` keeps those in step with the palette reskin); `Economy/` holds `SpawnsResourceOnDeath` (issue #86 — drops a small amount of a resource at an actor's death cell for a Harvester-type unit to auto-collect) and `ResourceDecayManager` (a World-actor `ITick` trait owning both of that drop's timers: issue #87's decay, which expires an uncollected drop so battlefield wreckage stays temporary, and issue #97's `SpawnDelay`, which holds the drop back for 30s before it appears at all); both unverified, no engine build available in this environment to compile against.
  - `OpenRA.Mods.Sungrid/SunCycle/` (issue #136) holds the day/night option: `SunCycleController` (World; the `suncycle` lobby checkbox, phase as a pure function of `WorldTick`, announcements), `GrantConditionOnSunPhase`, `SunCycleTint` (its own `tint` post-process pass), `PowerStorage` + `PowerStorageMultiplier` (on the Battery Bank) and `PowerStorageManager` (Player; moves charge once a second), `InfiltrateForChargeDrain` (a Spy empties a bank), `PowerStateChangeNotifier` (Player; the Low <-> Critical notify the engine skips), `SunCycleHudLogic`, `SunCycleBotModule`, and `CheckSunCycleSolarPercent` (a lint pass).
- `mod.config`, `fetch-engine.sh`/`.cmd`, `Makefile`/`make.cmd`/`make.ps1`, `launch-game.*`, `launch-dedicated.*`, `utility.*`, `Sungrid.sln`, `packaging/` — SDK scaffolding, all mod-scale (not the engine's own build/packaging tooling). `packaging/artwork/` (the application icons for all three platform packages and the macOS DMG background) is generated output of `mods/sungrid/uibits/gen_chrome.py`, not hand-edited files, since issue #114 — before that it was still the SDK's "Ex" placeholder icon.

**Design docs:**
- `docs/BLUEPRINT.md` — the Phase 0 planning snapshot: vision, technical strategy, roadmap, MVP definition, all in one place. Historical by now — the sibling docs below are the maintained versions.
- `docs/VISION.md` — design pillars, tone, what differentiates Sungrid Protocol from vanilla RA.
- `docs/ROADMAP.md` — phase-by-phase plan (0 through 8+) with deliverables, exit criteria, explicit non-goals, and per-phase status.
- `docs/ARCHITECTURE.md` — OpenRA technical strategy, data-driven vs. engine-level split, known friction points.
- `docs/GAME_MODES.md` — full spec for the Grid Reserve economic victory mode, including the shipped tuning constants and why each one is what it is. **Read this before touching anything in `OpenRA.Mods.Sungrid/GridReserve/`.**
- `docs/BUILDINGS.md` — the building roster (the original ten, plus the three from the energy pass), categorized and staged.
- `docs/ENERGY_BALANCE.md` — the energy-scarcity rebalance and faction power-identity pass, plus the sub-faction rename history.
- `docs/ART_DIRECTION.md` — solarpunk tone/visual guardrails and the locked palette. `docs/concept-art/` holds non-canonical HTML sketches (the Phase 5 building dossier, its faux-pixel-art follow-up, the faction-roster dossier) — discussion drafts, not shippable assets — plus per-issue PNG review renders of actual generator output referenced inline from `docs/ART_DIRECTION.md`, and `cameo-sources/` (author-supplied concept renders the photographic cameos are cropped from).
- `docs/VISUAL_PROPOSALS.md` — the prioritized list of **unscheduled visual work** (UI/menu, units, terrain and world, buildings, engine-patch and artist items) from issue #118's survey; pick from it before inventing a new art pass, and mark an entry with its issue number when it is taken up.
- `docs/BETA_TESTING.md` — the **tester-facing** guide (issue #116): install and unsigned-app warnings, content install, LAN/VPN + Direct IP hosting, crash/desync/replay file locations, known issues. The packaged crash dialog's "View FAQ" opens it, and the issue forms in `.github/ISSUE_TEMPLATE/` link to it — keep its UI labels and paths in step with the engine.
- `docs/PLAYTESTING.md` — build/launch/troubleshooting steps for actually running a local match, including the RA content install and the known headless-environment blockers.
- `docs/CONTRIBUTING.md` — Sungrid-specific workflow (branches, labels, RFCs, PR checklist). Root `CONTRIBUTING.md` is the Mod SDK's own contributing guidelines (still points to OpenRA's coding-standard wiki for engine-level style).
- `docs/LICENSE_NOTES.md` — GPLv3 inheritance, EA non-affiliation, original-asset licensing notes.
- `docs/BACKLOG.md` — **the issue tracker** (GitHub Issues is disabled on this repo). Full engineering detail per issue; everything below cites issue numbers from it. `CHANGELOG.md` is the playtester-facing summary of the same work.

## Project goals and principles (condensed from `docs/VISION.md`)

1. Classic RTS legibility first — theme never overrides silhouette/UI readability.
2. Solarpunk as a lens that changes gameplay (power management, recycling, grid defense), not just reskinned names.
3. Spend vs. save is a first-class strategic decision (this is what Grid Reserve is for).
4. Pressure never disappears — scouting, harassment, raiding, and map control stay relevant in every mode, including the economic one.
5. Data-driven before engine-driven — YAML/Lua first, new C# only when provably necessary.
6. Small, reversible phases — every phase ships something playable and can be rolled back cleanly.
7. Destruction victory stays intact — Grid Reserve is additive and optional, never a replacement.
8. 3+ players is the target for new social/economic mechanics — diplomacy and shared-resource systems are deliberately deferred until this is validated.

## Key architecture decisions already made

- **Mod SDK pattern, not a vendored engine fork** — the engine is fetched/pinned via `mod.config` + `fetch-engine.sh`, not committed to this repo. Superseded the original "full engine fork" decision before any mod content existed (see `docs/ARCHITECTURE.md` for the full reasoning).
- Data-driven-first: buildings/units/rules go through YAML composing existing OpenRA traits wherever possible; new C# traits (in `OpenRA.Mods.Sungrid/`) are reserved for things YAML genuinely can't express (currently: only the Grid Reserve vault/win-condition mechanic).
- Destruction victory is permanent and always available; Grid Reserve is an additive lobby option, **on by default** since issue #39 (the trait's own C# default is off — `mods/sungrid/rules/world.yaml` turns it on).
- The Sun Cycle (day/night, issue #136) is a second lobby option, **off by default** again since issue #149 (tester feedback; it was on from issue #136's second revision to beta13). `rules/world.yaml` sets `CheckboxEnabled: false` explicitly, unlocked. It changes no victory condition; with Grid Reserve on, energy has first call on Battery Bank space (see "Sun Cycle" below).
- "Grid Reserve" is the recommended/working name for the economic victory mode (see `docs/GAME_MODES.md` for the other 4 candidates that were considered).
- Diplomacy, alliance mechanics, and shared/pooled resources are explicitly out of scope until Phase 3-5 playtests justify them (see Phase 8+ in `docs/ROADMAP.md`).

## Current status

`docs/BACKLOG.md` is the issue tracker and holds the full detail for every issue number cited below;
`CHANGELOG.md` is the plain-language summary of the same work. This section is the orientation layer:
what is true now, and the hard-won rules that are expensive to rediscover.

### Phase status

| Phase | State |
|---|---|
| 0 Bootstrap, 1 Baseline shell, 2 First content layer, 3 Grid Reserve MVP, 5 Expanded roster | Complete, playable |
| 4 Balance / AI / CI / packaging | Substantially done (AI plays Grid Reserve, CI green, all three platforms package). Not done: structured external multiplayer playtests |
| 6 World & UI identity | Complete: palette reskins for all three tilesets, and issue #122's scenery (six neutral pieces hand-placed on the shellmap, Crossfire and Doubles, the Scrap retune and the first painted Scrap field, the civilian tech buildings). Issue #137 put the rest of the roster and a sped-up Sun Cycle on the main-menu battle. Scenery on the other 72 maps is placement, map by map |
| 7 Unit & audio identity | Started on the effects side — three unit renames (issue #27), the Arc Turret / Disruptor Trooper's arc projectile plus original discharge sounds (issue #110), and issue #120's pass: drone rockets, uplink pips, drone and Hauler wrecks, the discharge death (its Grid Defense Turret bolt and its cameos for renamed stock units were withdrawn in issue #123 after the first live look - the turret is a heavy gun again, on the stock shell). The roster itself started with issue #121 (MCV, Ore Truck, with husks and cameos, on locked sheet conventions — art rule 24; its rifleman went back to stock in issue #123 after the first live look, as did issue #120's seven cameos for renamed stock actors); issue #157 redrew the four tanks and the Ranger (art rule 31), issue #158 the APC, the Artillery and the Surge Rocket Launcher; every other inherited unit sprite, voices, announcer, and in-game music are still stock |
| 8+ Diplomacy / shared resources | Deferred by design |

**"Beta ready" is now defined** — see the **Beta gate** section in `docs/ROADMAP.md` (issue #104), which sits
deliberately outside the phase plan: beta is *not* "Phase 7 is done". Seven criteria B1-B7; five are met,
and the two open ones (B6 first-run install verified on a clean machine, B7 one external multiplayer match
with 3+ testers) are the same session's work. **B7 is the real gate** — nothing has ever been played by
anyone but the author, and no further solo auditing substitutes for that. The section also lists what is
explicitly *not* a beta blocker (all of Phase 7, terrain scenery, issues #60 and #31), so the bar can't drift.
Issue #116 added **B8** (a non-author can install, find help and report unassisted: `docs/BETA_TESTING.md`,
Sungrid issue forms, the crash dialog's FAQ link) and a `beta1` checklist. Multiplayer facts since issue #140: the
first full match across two machines was played over Tailscale (Windows host, macOS client, Direct IP to the host's
`100.x` address, port 1234), so B7 is half-way - it still needs a third player. The server list fails because the
master server can't reach the host's port ("Server port is not accessible from the internet." in the lobby), not
because of the mod. A **Mac host** could not be reached over Tailscale even with its firewall and Shields Up off
(ICMP timed out too, `tailscale ping` answered) - cause open, testers are told to let Windows host. In the client,
"Unknown error" on connect is the engine's 5-second TCP timeout (packets dropped), not a refusal. Crashes land in
`<SupportDir>/Logs/exception-*.log`, not only the terminal.

Releases: `alpha1` … `alpha39`, then `beta01` … `beta16` (`CHANGELOG.md`'s release history maps every issue onto its tag). `alpha17` was the first run in the repo's history where all three
platform jobs (Linux AppImage, Windows installer, macOS DMG) succeeded together — Windows was fixed
twice (issues #21, #23) and macOS twice (issues #29, #30). macOS broke a third time when GitHub retired the `macos-14` runner: beta14-beta16 have no `.dmg` (issue #156,
`runs-on: macos-15`) - after tagging, check the release lists all three platforms' files.

### Grid Reserve (the mode this project exists for)

All of it lives in `OpenRA.Mods.Sungrid/GridReserve/`, wired from `rules/world.yaml` (controller +
lobby checkbox), `rules/player.yaml` (manager), `rules/structures.yaml` (`SILO` = the Battery Bank /
Vault), `rules/ai.yaml` (bot module) and `chrome/ingame-player.yaml` (HUD + briefing popup).
**`docs/GAME_MODES.md` is the spec and documents every constant with its reasoning — read it first.**

Shipped tuning: `Capacity` 8000/Vault (5,360 of it Reserve while the Sun Cycle is on - see below), `DepositRate` 3 Credits/tick (~75/sec),
`MinimumOperatingBalance` 3000, `MaximumTargetPercent` 100, `BaseTargetPerPlayer` 20000 (raised from
15000 by issue #93 - AI opponents were reaching Lockdown too soon),
`LockdownDurationTicks` 2250 (90s), `LockdownRearmTicks` 1125 (45s after a cancel before it may restart, issue #143),
Battery Banks capped at `ceil(Target / Reserve a bank holds) + SpareBanks` 4 (issue #147, `GridReserveBankLimit` provides the
`bankslot` prerequisite `SILO` needs; `BANKSLOT` in `misc.yaml` only names it for the tooltip). On by default.

Four bugs worth remembering, because each one came from the same blind spot — the mode's pieces read
each other's state and it is easy to leave one of them out:

- **#37** — only the controller read the lobby toggle, so Vaults drained Credits in *every* match.
- **#68** — Vaults banked with no spendable floor, and every engine bot production path gates on
  spendable cash (`ProductionMinCashRequirement` 500, `NewProductionCashThreshold` 7000-8000), so
  bots were pinned at zero cash and built nothing all match. A human with Vaults filling was equally
  locked out; the AI just made it visible. Hence `MinimumOperatingBalance`.
- **#69** — nothing capped banking at the *target*, so surplus Vault capacity (meant as raid
  redundancy) became a banked buffer and a Lockdown could not be broken. Hence `MaximumTargetPercent`,
  re-read every tick rather than latched.
- **#75/#76** — banking was fast enough that the raid window Core Rule 4 depends on wasn't real
  (hence `DepositRate` 3), and the Lockdown countdown was broadcast once and then invisible for the
  whole 90-second hold (hence `GridReserveController.LockdownTicksRemaining`).
- **#92** — `#76` wired `LockdownTicksRemaining` into `GridReserveHudLogic` (the local player's own HUD)
  but never into `GridReserveStandingsLogic` (the observer scoreboard), so an observer - including a
  player who dropped to spectating via `EarlyGameOver` - had no way to see the countdown at all during
  the exact "final timer" hold that matters most. Same fix, second widget.
- **#95** — `#76`/`#92` only ever showed a player their *own* Lockdown countdown (or an observer's).
  A player actively fighting rather than spectating had zero on-screen sign that an *opponent* was
  holding Lockdown - only the one-time broadcast, easy to miss mid-fight. `GridReserveHudLogic` now
  also warns ("ENEMY LOCKDOWN — Ns", naming the opponent) when someone else is in the hold and the
  local player isn't. Same underlying gap as #92, third widget-facing symptom.
- **#141** — `MissionObjectives.EarlyGameOver: true` (set so a Lockdown win would resolve the other players) also
  fires on every *defeat*: the first player knocked out of a 3+ free-for-all made every survivor the winner. It is
  off; `GridReserveController` force-defeats the winner's non-allied opponents itself. Never turn it back on. Same
  issue: a Vault cached its owner once, so a **captured** bank kept banking the old owner's Credits (a capture is
  remove -> owner change -> add, and an actor out of the world still ticks) - the Vault now registers on add,
  unregisters on removal, ticks only while registered and rebinds on owner change; and a destroyed bank now loses its
  *whole* holding (it used to leave half in `TotalReserve` with no building behind it).
- **#146** - #141's own win path picked the opponents *after* marking the winner, and a player with a WinState is
  spectating, which `Player.RelationshipWith` makes everyone's ally - so nobody was defeated, the match never ended and
  the loser could no longer target the winner's units. Opponents are collected first now. Any code that reads
  relationships after a WinState changes reads that spectator rule, not the teams. Reproduced and fixed with a
  throwaway `Launch.Map=` test map (needs an `mpspawn` per playable player) and a Lua log.

**Bots (issue #67).** `GridReserveBotModule` sizes Vault count off the real Target and queues them one
at a time so stock `BaseBuilderQueueManager` still does the placing. Seven lobby personalities: the four
stock ones plus **Grid Broker AI**, **Easy Grid Broker AI** and **Saboteur AI** (issue #135). **Easy Grid Broker AI is the
default bot** (issue #149, after tester feedback; Saboteur was from issue #138 to beta13): the engine's default is the
*first* `ModularBot` on the Player actor, so it heads `ai.yaml`; keep it first. Saboteur AI is listed last. "Add bots" picks at random in the engine, not from that order.

**Bots now raid Vaults (issue #105).** This was the deferral above, and it did need the engine-level
squad target-selection change #67 predicted. Squad targeting is *purely distance-based* — every state
routes through `FindClosestEnemy` → `ClosestToIgnoringPath`, and the only configurable steering is
`IgnoredEnemyTargetTypes`, an exclusion list. So a squad walked to whichever enemy structure was
nearest and stopped; a Vault was treated exactly like a power plant that happened to sit closer, and
the Core Rule 4 raid was human-only. The engine patch adds three opt-in
`SquadManagerBotModuleInfo` fields — `PreferredTargetTypes`, `PreferredTargetScanRadius`,
`PreferredTargetCondition` — and `ai.yaml` sets `silo` / 30 cells / `enemy-banking` on all five squad
managers **except Easy Grid Broker's**, which stays a beatable clock by design. `enemy-banking` is
`GridReserveBotModule`'s pre-existing `EnemyBankingCondition`, finally consumed by something, so the
preference switches on only while an opponent is actually banking and no-ops in destruction matches.
The 30-cell radius is reasoned (an enemy base plus approaches), not measured — playtest it.
Since issue #141 every personality but Easy Grid Broker answers an opponent's Lockdown: the stock four and the Grid
Broker grant `enemy-lockdown`, their squad managers carry `!enemy-lockdown`, and `SquadManagerBotModule@lockdown-response`
(squads of six, no delay, `silo` map-wide) takes over while it holds - Turtle included. Bots also keep 8500 spendable
(`GridReserveOperatingBalance@bots`, driven by `GrantConditionOnBotOwner`) instead of 3000, or their production and
expansion thresholds were unreachable once banking began. **A synced trait (a Vault, the floor) may only read
conditions every client agrees on** - `GrantConditionOnBotOwner`'s, never a bot module's.

Gotcha for any future personality: `McvExpansionManagerBotModule` is what deploys the starting MCV, so
a personality with no instance of it never builds anything at all.

**Saboteur AI plays for the Reserve and sends Spies (issue #135, reworked at the owner's request).** It banks like
the Grid Broker (`GridReserveBotModule@saboteur`), keeps a defensive base and a capped army at home, and every 90s
sends up to two Spies (Consortium) or Thieves (Assembly - it cannot build a Spy) with a small diversion attack.
`OpenRA.Mods.Sungrid/BotModules/SpyBotModule.cs` is the first bot code that orders an infiltration: it asks the unit's
own `IIssueOrder` targeters whether `Infiltrate` / `Disguise` can target an actor (how a player's click resolves, so it
needs no reference to `OpenRA.Mods.Cnc`) and queues that order. Targets are a YAML `TargetPriorities` dictionary
(actor -> cells of extra walk it is worth), scored by distance, nearby `DefenceTypes`, and separation from where the
diversion will land; `sgrel` is left out on purpose (blackout-proof, issue #101). Battery Banks are a **Spy-only,
Sun-Cycle-only** target (`SunCycleTargetPriorities` / `SunCycleInfiltratorTypes`, skipped under `MinimumTargetCharge`):
with the cycle off a bank holds no charge, and a Thief can enter `SILO` too and would rob it instead. The owner kept the
asymmetry on purpose - the Consortium's Spies sabotage, the Assembly's Thieves steal; don't add an Assembly blackout
infiltrator without asking. Three `SquadManagerBotModule`s, **exactly one enabled at a time by condition**:
`@saboteur-home` (`SquadSize` 200 - never attacks, only protects), `@saboteur-diversion` (while the Spy module holds
`saboteur-diversion`; light units and drones only) and `@saboteur-push` (`enemy-grid-down || enemy-lockdown`; everything).
`EnemyGridStateBotModule`'s `MinimumOutages: 3` holds the push until three blackouts have been seen, and the Saboteur's
`EnemyLockdownCondition` is the first consumer of that hook. A Thief cannot cause a blackout, so the Assembly's
Saboteur never pushed until issue #141's `FallbackTicks` (21000): 14 minutes without a push and it pushes anyway. Two rules: never enable two squad managers at once on
one bot (both would order the same units), and a bot-granted condition may only feed bot modules - bots run on the
host alone. Infiltrators belong in *every* squad manager's `ExcludeFromSquadsTypes`, or a squad takes them along.

**Easy Grid Broker AI now permits (not requires) a second base, and only late** —
`MinimumConstructionYardCount: 1` / `AdditionalConstructionYardCount: 0` was deliberate (issue #69): a
player who reported it "expanding" was seeing its pace, not a second Construction Yard. Issue #82 found
its War Factory was undelayed (so it reached production parity with a human on the bot's usual
no-hesitation clock) and its 25-unit attack force was most of its ~43-unit army cap in one wave. Both
eased (War Factory now delayed like its other buildings; attack force 25→16 with a longer rebuilding
gap; army cap ~43→~30) — ground-war tuning only, separate from issue #75's banking-speed retune of the
same personality. Both delays pushed out further still by issue #85 (weap `BuildingDelays` 3000→5000;
`GridReserveBotModule@easygridbroker`'s `StartDelayTicks` 15000→18000) after feedback that the War
Factory and first Battery Bank still arrived too soon. Issue #94 then raised
`AdditionalConstructionYardCount` 0→1 and added `BuildAdditionalMCVCashAmount: 12000` (every other
personality uses the engine default 5000, well below even the 7000-8000 `NewProductionCashThreshold`
other personalities use elsewhere) so a second base is now possible but only once this personality is
sitting on real spare cash - which its already-delayed, capped economy pushes well past when any other
personality would expand. Issue #94's 12000 still wasn't enough - issue #96 raised it again to 25000 and
pushed `weap` `BuildingDelays` 5000→7000 in the same pass, after feedback that both the second base and
its tanks were still arriving too fast.

**The base-building pace is `StructureProductionActiveDelay`, not `BuildingDelays` (issue #134).** `BuildingDelays`
only gates when a building may *first* be considered; between buildings `BaseBuilderQueueManager` re-checks after
`StructureProductionActiveDelay` ticks (also its poll while one is under construction), and the engine default 25
(~1s) started the next building about a second after the last went down, whatever the delays said. Easy Grid Broker
is at 175 (~10s a building on average), every other personality at 75; its War Factory, Radar, Repair Bay and drone
bay were pushed out in the same pass. A misspelled field name *is* caught by `--check-yaml` (`refers to a trait field
... that does not exist`), unlike a bad `UnitsToBuild` key.

**Only `AGUN`/`SAM` can hit an airborne target — `ARCT`/`SGTUR` never can.** Both anti-air structures are
`^AutoTargetAir`; the other two defenses every personality builds are `^AutoTargetGround` and will not
engage a drone or aircraft regardless of tuning. Every `SquadManagerBotModule` already treats `sgdro`/
`sgdrs` as air units (`AirUnitsTypes`, `AircraftTargetType: AirborneActor`), so bots do actively hunt
drones — but only if they have an anti-air answer standing. Issue #83 found Easy Grid Broker's
`DefenseTypes` had `sam` but not `agun` (at the time, `sam` was Assembly-only and `agun` Consortium-only),
leaving one faction's Easy Grid Broker with zero anti-air structures — fixed by adding `agun` alongside
`sam`, same pattern every other personality already used. Easy Grid Broker was ground-only by design (issue #78)
until issue #132, which gave it one late bay (`BuildingDelays` 12000, 18000 since issue #134) and at most two drones — `sgdro` *and* `sgdrs`
are both listed because each faction can build only its own, so listing one leaves the other side with an empty bay.

**Bot air units only launch through `AirIdleState.FindDefenselessTarget`, and that check was inverted (issue #132).**
Its flight-path test skipped every candidate whose path had *little* anti-air, counting the bot's own units too, so
stock RA's air squads only launched because the bot's own flak/SAM happened to stand near them. Here those need
Radar and are the first thing `PowerDownBotModule` switches off, so every personality built drones and aircraft and
parked them. Fixed in the engine (enemy anti-air only, `>=` threshold). If bot air ever looks idle again, check that
the units reached the air squad (`AirUnitsTypes`) before blaming the build side — and note that `--check-yaml` does
**not** validate `UnitsToBuild` keys as actor ids, so a typo there is silent.

**`AGUN` is Assembly's, `SAM` is Consortium's** — reversed from stock RA's original Allied-AAGun/
Soviet-SAM pairing (issue #84): the heavier industrial flak cannon (`ZSU-23`) reads as Assembly, the
guided missile (`Nike`) reads as Consortium. Only the `Prerequisites` faction flag on each actor changed
(`~structures.soviet`/`~structures.allies` in `mods/sungrid/rules/structures.yaml`) — everything else
(cost, HP, weapon, art) stays attached to the same actor id. `ai.yaml` needed no changes: every
personality's `DefenseTypes`/`BuildingFractions` already lists both `agun` and `sam`, since a bot only
ever builds the one its own faction's prerequisites allow.

**The roster the bots play on (issue #78).** Until this pass `ai.yaml` contained zero occurrences of any
Sungrid-original building, so #67 taught the AI the *mode* but not the *content*: every bot match
silently exercised the stock RA tech tree, and — because issue #22 gave all three superweapons an `sgdai`
prerequisite no bot could satisfy — no bot could finish a superweapon either. All five
`BaseBuilderBotModule` instances now carry the roster, with `sgwnd`/`sghyd`/`sgrel` in `PowerTypes`,
`sgtur` in `DefenseTypes`, the roster in `EnemyBaseBuildingTypes`/`ProtectionTypes`, and drones in
`AirUnitsTypes`/`UnitsToBuild`. Two rules that cost thought and are easy to get wrong again: `rcyd`
stays **out** of `RefineryTypes` (that list drives the ore-economy adequacy check and refinery-near-ore
placement — a Depot refines Scrap), and Easy Grid Broker deliberately gets only the low-tech subset,
which stays self-consistent because it never builds `atek`/`stek` and the tech buildings now need
`techcenter`. Same caveat as the Grid Reserve constants: the fractions are reasoned, not measured.

Not verified: that the tuning constants are *right*. They're reasoned from the engine's own cash gates
and config, not measured against observed income.

### Sun Cycle (day/night, issue #136)

A lobby option, `suncycle`, **off by default** since issue #149 (tester feedback, the owner's call; it was on from issue
#136's second revision until beta13; `rules/world.yaml` sets `CheckboxEnabled: false`, still unlocked).
`docs/GAME_MODES.md` ("Sun Cycle") is the spec with every constant
and its reasoning; read it before touching `OpenRA.Mods.Sungrid/SunCycle/` or the Battery Bank. Shipped: first dusk at
7500 ticks, then Day 5250 / Dusk 750 / Night 2250 / Dawn 750 (a 6-minute cycle; night = `LockdownDurationTicks`);
`POWR`/`APWR` at 65% at dusk/dawn and 30% at night via `^SolarPower`, nothing else changes; the Battery Bank (`SILO`)
stores charge as well as Reserve (40 in / 60 out per second; the Consortium's x1.5 capacity and discharge). The phase
is a pure function of `WorldTick`, so there is no state to sync; every timing field is per-map overridable.

Rules that are easy to break:

- **One capacity, two jobs, energy first** (issue #136, revised). Charge and Reserve share the Vault's `Capacity` at
  1 power-second per credit of space, and with the cycle on energy has priority (`PowerStorage.ReserveRoom`, the only
  place `GridReserveVault` asks): `ProtectedChargePercent` (33) of every bank's *space* is kept for charge and Reserve
  never occupies it (a plain bank holds at most 5,360 Reserve; the Consortium's x1.5 makes that third hold 3,960
  energy), and a bank that absorbed surplus in the last second (`IsCharging`) banks no Reserve. Reserve is still never
  removed for charge, charge only comes from surplus, and with the cycle **off** the Vault keeps its whole 8000 by the
  old formula, byte for byte. **Charge outside the protected third that sat unused for a whole cycle yields to
  Reserve** (`PowerStorage.IdleCharge`) - without it a base that never runs short at night fills its banks with charge
  that never drains and can never bank Reserve (bots stall too). Don't remove that rule to "simplify". Anything that
  sizes Reserve off a Vault must read `GridReserveVault.ReserveCapacity` (or `PowerStorageInfo.ProtectedSpace` before
  a bank exists), never `Capacity`: `GridReserveBotModule` does, and also counts unprotected charge as taken when it
  paces, or a bot whose newest bank is full of energy waits a whole cycle before building the next one.
- **The discharge is an `IPowerModifier` on a 1-power `Power@DISCHARGE`**, and a modifier scales *every* enabled
  `Power` trait on the actor - so the bank's upkeep `Power` is switched off (`!battery-discharging`) while it
  discharges and paid from the charge. Any other Power trait added to `SILO` must be off while it discharges too.
- **The night percentage lives twice**: the YAML `PowerMultiplier`s and `SunCycleController.NightSolarPercent` /
  `TwilightSolarPercent` (read by the HUD and bots). `CheckSunCycleSolarPercent` fails `--check-yaml` if they differ.
  Never put `^SolarPower` on a `PowerDownBotModule` toggle target.
- **The Spy target is conditional** (`Targetable@SPY`, only while the cycle is on): with the cycle off a bank cannot
  hold charge, so a Spy must not be spent on one (issue #103). `SpyBotModule` asks the unit's own targeters, so adding
  `silo` to the Saboteur's `TargetPriorities` would only send Spies while the cycle is on - not done, that is #135's call.
- **`PowerStateChangeNotifier` is on every player, cycle or not.** The engine only notifies power listeners when
  excess power changes sign, so Low <-> Critical was silent and the drones' Critical disarm went stale; every night
  walks a grid through that step. Mod-side, no engine patch.
- **The main-menu shellmap forces the cycle on** (issue #137): no lobby, so `OptionOrDefault` falls back to
  `CheckboxEnabled`, which `maps/desert-shellmap/rules.yaml` sets, with a 2750-tick showcase cycle. Phase lines are
  never announced on a `WorldType.Shellmap` - it keeps running behind the lobby, whose chat would collect them.
- **Spies and Thieves are cloaked at night** (`^NightCloak`, issue #138): seen only by `DetectCloaked` - the Sensor
  Array (8 cells), Arc Pylon and Pillbox (6), infantry beside them (1.5). The owner chose both infiltrators, Night only.
- **Bots:** `SunCycleBotModule` claims the idle Building queue for night-proof power at dusk/night before the base
  builder's low-power override buys a 30%-output Solar Array, and buys storage banks by day; `GridReserveBotModule`
  adds those storage banks on top of its Vault count and paces against the Vault share only. Its `MaximumVaults` (8)
  trims redundancy only, never below `ceil(Target / ReserveCapacity)` - 8 banks of 5,360 is a two-player target, and
  four players needed 9 even with the cycle off. `silo` stays out of `PowerTypes`. Night also makes
  `EnemyGridStateBotModule` see more low-power opponents - the Saboteur was tuned with the cycle off, and the cycle is
  now on in every default match, so its push timing is an open question (not retuned).
- **HUD** (issue #136, revised): the Grid Reserve bar has a gold `coin` and reads `Reserve 11,528 / 40,000`; the
  energy bar has a blue `bolt`, a `sun` / `sun-low` / `moon` that `SunCycleHudLogic` switches by phase (on the right),
  a blue `grid-reserve-bar-energy` fill and `Day — dusk in 0:53 · Energy 1,200 / 10,900 · charging`. Both are 380
  wide for that line. The glyphs are `gen_chrome.py`'s `hud_icons()` in `dialog.png`'s free corner; a bad chrome
  `ImageName` is caught by nothing (it throws on first draw), and nor is a missing Fluent key - `--check-yaml` only
  checks Fluent syntax. The old `battery` region is unused but kept so the sheet stays byte-identical around it.

Not verified live. Since issue #151 the bank's sprite shows both: `WithReserveLevelSpriteBody` drives the gold gauge from the Vault's Reserve (stock storage fill while Grid Reserve is off) and `WithChargeLevelOverlay` lights the blue `energy` column from `PowerStorage.Charge`, hidden while the cycle is off.

### Wreck salvage and the Hauler Drone

Dropped Scrap appears **at the cell where a unit died**, i.e. wherever the fighting is. That single fact
is behind every bug in this corner of the mod, and two fixes made it worse before anyone noticed:

- **#86** dropped Scrap on death and raised `SGHAU.Speed` 72 → 100 because the Hauler was dying while
  out collecting.
- **#89** raised `SearchFromProcRadius` 15 → 50 because drops sat uncollected. Correct — `Harvester`'s
  `ClosestHarvestablePos` centres on the **Depot's dock**, not on the unit, whenever there's no
  `lastHarvestedCell` (so `SearchFromHarvesterRadius` is irrelevant for a fresh drop) — but it also gave
  an idle Hauler a 50-cell leash straight to the front line.
- **#97** is the two of those colliding. `SpawnsResourceOnDeath.SpawnDelay` (750 ticks / 30s) means the
  resource does not exist for 30s, so the stock search can't see it and can't path to it; `Speed` went
  100 → 128 (APC parity, still under JEEP 164 so harassment stays a real counter — that's Pillar 4 and
  building #3's "Likely counters" line); and `ChangesHealth` was copied from HARV, which SGHAU had
  inexplicably never had.

Three rules that are easy to get wrong here:

1. **Don't lower `SearchFromProcRadius` to keep the Hauler home** — that's #89 again. Collection radius
   and arrival *timing* are separate problems with separate fixes.
2. **A delayed drop picks its cell when the timer fires, not at death.** A cell that could take it 30s
   ago may be full or holding another resource by then. Both paths go through
   `SpawnsResourceOnDeath.ChooseCell` so they can't drift.
3. **The decay clock starts at spawn, not at death**, so the hold-back isn't taken out of the collection
   window — and `Killed()` falls back to the immediate path if the world actor has no
   `ResourceDecayManager`, so an unregistered trait degrades instead of silently eating every drop.

Known limitation, not a bug: 30s decouples the Hauler from a skirmish, not from a sustained push at a
fixed front. Fixing that needs engine-side target selection ("don't path within N cells of a known
enemy"), so scope it as such rather than tuning these numbers a third time.

**The Depot's dock tile is part of its footprint (issue #148).** `RCYD`'s dock is the cell south of the building,
and as a plain 1x1 (`Footprint: x`) that cell was any free cell: a wall or building placed below the Depot, or the
Depot placed with a tree or cliff there, left every loaded Hauler waiting beside it for the rest of the match. The
tell in a report is that the Ore Truck kept unloading (storage was not full). The footprint is `x =` /
`Dimensions: 1,2` with `LocalCenterOffset: 0,-512,0`, the pattern `PROC` and `DOME` use, so the centre, sprite,
selection and `DockOffset` stay where they were and the minibib moves onto the dock tile. Any dock building whose
`DockOffset` lands outside its footprint has the same bug.

### Audit a Sungrid-original actor against its own fiction, not just its stats

Issues #102/#103. A Sungrid-original actor sits at the bottom of a stock RA `^` inheritance chain, and that
chain was written for Red Alert's units, not this mod's. Two failure directions, and both shipped for
months without anyone noticing:

- **Wrongly inherited** — the chain grants something that contradicts what the actor *is*. `SGDRO`/`SGDRS`
  inherit `EjectOnDeath` (`PilotActor: E1`) and `Voiced` (`GenericVoice`) from `^NeutralPlane`, so an
  uncrewed drone parachuted a rifleman out on death and answered "Yes sir!" when selected; `SGHAU` got
  `VehicleVoice` from `^Vehicle` for the same reason. Correct for the crewed helicopters sharing those
  templates, wrong here.
- **Silently missing** — the actor *lacks* something every stock analogue has. Neither drone had any
  `AutoTarget` inherit (so armed drones never returned fire), and neither Drone Bay had `^PrimaryBuilding`
  (so two of them couldn't be told apart). Nothing errors; the trait just isn't there.

**The tell for both is asymmetry**, and it's mechanical enough to grep: a `-Trait:` removal that stock
actors carry and the Sungrid analogue doesn't, or an `Inherits@X:` that every sibling has and this one
lacks. `BADR`/`U2` already carried `-EjectOnDeath:`/`-Voiced:`; five other aircraft already carried
`Inherits@AUTOTARGET:`. Run that comparison whenever adding an actor on a stock template.

**Two cautions.** First, an advertised capability with nothing behind it is the same bug wearing different
clothes — `SGCRY`/`SGDAI`/`SGSHL` listed `SpyInfiltrate` in `TargetTypes` with no `InfiltrateFor*` trait,
so a Spy was consumed for nothing (issue #103). Grep for `TargetTypes` entries with no matching trait in
the same block. Second, **check the docs before "fixing" an asymmetry**: the same audit flagged `SGREL` for
missing `^DisabledByPowerOutage` and `ScalePowerWithHealth`, which every other power building has — but
that gap is *deliberate*, is the Consortium's declared power identity, and is written down in
`docs/ENERGY_BALANCE.md`'s comparison table by issues #79/#101. Not every asymmetry is a defect.

### Art pipeline — rules that cost real debugging to learn

Everything Sungrid-original is generated by committed Python scripts (see the directory map). Two
invariants hold across all of them: **frame sizes/counts/layouts never change**, so no sequence YAML
gets touched; and **re-running a generator must leave every other sprite byte-identical** — that diff
is the regression check.

1. **In-world sprites are indexed, on the stock RA player palette** (`mods/sungrid/bits/temperat.pal`,
   committed for the generators). OpenRA renders indexed PngSheets through the actor's `player`
   palette, so pixels on the remap ramp (indices 80-95) take the owner's team color; truecolor sprites
   ignore ownership entirely (issue #43). **Build-menu cameos are the deliberate exception** — they
   stay truecolor 64×48, because nothing about a cameo needs team color and the photographic ones
   (issue #45) would not survive palettization. The photographic set is the owner's preference even where a
   cameo's subject drifted from the rebuilt sprite (issue #107 assessed all thirteen and kept them; do not
   replace one with a mesh render without asking). `FACT` keeps stock `facticon.shp`; there is no
   `sgfacticon.png`. **A cameo changes only when its actor's in-world art does** (issue #123, the owner's rule):
   issue #120's seven cameos for renamed-but-stock actors were withdrawn for it, old baked names and all, so
   don't re-skin a cameo ahead of its sprite. One owner-made exception (issue #129): the War Factory, both
   barracks and the Tesla Coil carry photographic cameos cut from the owner's own Ideogram renders ahead of their
   sprites, because the owner chose the renders and asked for all seven at once; those renders are also the design
   reference for the D5 buildings, so sprite and cameo converge rather than drift. Every photographic cameo is a
   crop in `gen_photo_cameos.py`'s `CROPS` from a file in `docs/concept-art/cameo-sources/` (the owner's renders;
   a contact sheet of every subject from every render at the real 64x48 is how a crop gets chosen); `scene_cameo()`
   is unused since #129 and stays for an actor with no photographic subject. The programmatic `make_icon` panel is
   only the fallback `gen_concept_art.py` writes before `gen_photo_cameos.py` overwrites it.
2. **Indexed alpha is 1-bit — translucency is silently deleted.** This has bitten repeatedly: swept
   rotor discs vanished leaving a body ringed by holes, discharge arcs and motion streaks disappeared,
   an alpha death-fade did nothing. Draw it opaque, or dither it.
3. **`contact_shadow()` must paint opaque.** At alpha 70 it didn't merely fail to draw — it *erased*
   the ground pad under it, punching a transparent lens through the sprite (issues #72, #73).
4. **`ShadowIndex` 4 is a stencil, and `indexed_strip()` only writes it where the body frame is
   transparent.** So a shadow projected onto the building's own pad is discarded. Rule: a sprite that
   fills its frame (buildings) gets a *painted* contact shadow; a sprite that doesn't (turret
   pedestals, husks, rubble) gets a real stencil shadow via `silhouette_shadow()`. Stock agrees —
   `fact.shp` bakes no cast shadow, `powrdead.shp` and `hhusk2.shp` do.
5. **The 4× LANCZOS downscale bleeds across pixel blocks**, so thin team-color accents land off the
   remap ramp. Accents are re-stamped at native resolution afterwards (`ACCENT_FRAMES`,
   `_vlt_accents`). Symptom to recognize: a gauge whose segments alternate team-colored and fixed gold.
6. **Facings must be genuine viewpoints, not one drawing rotated in the image plane.** This shipped
   twice — the Disruptor Trooper appeared lying on his side in seven of eight directions (issue #64),
   and the Grid Defense Turret's whole drum and shading orbited with the barrel (issue #65). Rotating
   a top-down drone body is fine; rotating anything with a fixed relationship to the ground is not.
   Turrets are now built on the `Mesh` axonometric renderer with the key light fixed in world space.
7. **Decode the stock art before drawing the replacement.** This is the established method and it has
   worked every time: `e6.shp` for infantry proportions (~15px tall, feet on the frame centre row),
   `heli.shp` for the frame-0-is-north / counter-clockwise facing convention, `sam2.shp` for what a
   32-facing turret keeps identical across facings, `silo2.shp` for fill-stage layout, `fcommake.shp`
   for build-ups, `powrdead.shp`/`hhusk.shp` for rubble and husks.
8. **Build-ups are derived, not hand-drawn** — one function for every building keeps the build-ups in step
   with their draw functions (issue #74). Since issue #153 `make_frames()` cuts the finished `Mesh` at a rising
   plane (`BUILD_CLIP` in `Mesh.draw`): the plinth first, then the walls at full size climbing to the roof, a pale
   course line along the cut and scaffold poles round each part still rising, grey until the last frame. The old
   bottom-anchored stretch (stock `fcommake.shp`'s method) read as the building being inflated - don't bring it back.
9. **Two distinct failure modes, don't conflate them.** *Silhouette collision* — two actors rendering
   alike (issues #34, #36, #58, #64, #65). *Wrong mechanic* — perfectly legible art describing
   something the actor doesn't do: the Vault as an ore silo, the Recycling Depot as an oil pumpjack,
   the Smart Grid Relay depicting a descoped pooling mechanic (issues #70, #71). Both are real bugs.
   Issue #80 adds two more: *wrong scale* — a correct drawing at the wrong size (the drones read as
   gunships next to a 14px trooper) — and *wrong subject* — a well-drawn building that isn't this
   building (the Aerial Fab as a masonry vault). Neither is fixable by shading.
10. **Changing a sprite's size means re-choosing its marks, not scaling its coordinates.** Below about
    1px of stroke, detail either disappears into the 1-bit alpha or welds to its neighbour under the
    readability outline. `rotor_blur()`'s dashes-and-streak recipe reads at a 3-4px disc and turns into
    a direction-changing spike at 2px, which is why the shrunk drones use `_small_rotor()`'s opaque
    ring instead (issue #80). Same rule the other way for fine structure: the Aerial Fab's truss web is
    *filled triangles*, because 0.9px diagonals come back from the 4× downscale as a chain of loops.
    Corollary from issue #100 (Wind Turbine 2×2 → 1×1): when a *footprint* shrinks, the fix is usually to
    draw **less**, not smaller. The old sheet held two turbines because it filled four cells; the 1×1 sheet
    holds one, so every mark stays at the scale it was drawn for and only the proportions are re-chosen. A
    sprite's ground pad also belongs inside the cells the building owns, not spread across the whole frame.
11. **An actor with bespoke art shouldn't also wear a generic overlay for a part its own sprite draws.**
    Both drones baked four rotors *and* mounted stock RA helicopter rotor discs on top (issue #80);
    scale changes made it obvious, but it was wrong at any size. Check `WithIdleOverlay` against what
    the sheet already contains before regenerating a body.
12. **Decorative copies of a unit have to track that unit's size.** `SGDRN`/`SGDRA` park an airframe on
    their pad; when the flyable drones shrank, a bigger parked model would have read as a different,
    larger aircraft (issue #80).
13. **If the facings were made by image-plane rotation, moving parts belong in the body sheet, not in a
    `WithIdleOverlay`.** An overlay is placed by a `WVec` run through `BodyOrientation.LocalToWorld`,
    which with the default `UseClassicPerspectiveFudge` shears y by sin(40°) — an ellipse where
    `rotated_frames()` made a circle, so a part pinned to a boom tip at north drifts ~2px off it by west
    on a 15px sprite. Baked-in animation is exact at every facing, and `WithShadow` clones the body
    renderable so it turns in the ground shadow for free (issue #81, `rotated_anim_frames()`).
14. **`Facings` x `Length` is the frame count, facing-major, and the engine will tell you.**
    `DefaultSpriteSequence` indexes `facingIndex * Length + frame % Length`, so the drones' 32 x 4 sheets
    hold 128 frames. `./utility.sh --check-missing-sprites` runs `SpriteCache.LoadReservations` and
    reports the out-of-range frames — the same error that crashed the shellmap in issue #35 — so an
    animated sheet's math is checkable here rather than by inspection. Verify with a negative control
    (bump `Length` by one, see it fail) before trusting a silent pass.
15. **Buildings are `Mesh` solids at `BUILDING_YAW` (45°), on a diamond plinth that fits the footprint (issue
    #106).** That is what stock RA's "3D feel" actually is (decode `fact.shp`: diamond footprint, roof plane,
    lit left wall, shaded right wall); a front elevation on a flat pad reads as a cutout no matter how it is
    shaded. Every building goes through `*_mesh()` -> `mesh_frame()`; the flat `*_draw` vocabulary is gone.
    Two rules that cost a draft each: **flag team-coloured faces `accent=True`** — a 1-2px gold strip on a
    diagonal loses ~half its pixels to fixed yellow under the LANCZOS downscale, and `mesh_frame()`'s native
    re-stamp (coverage-mask pass + accent-colour pass, snapped onto `_GOLD_REFS`) is what puts them on the remap
    ramp; check with a count of indices 80-95 vs fixed yellows. And **a prism's top cap is a full disc**, so an
    `order` override on a band/hoop prism paints that disc over whatever stands above it (the first draft's gold
    tank crowns) — leave bands at `order=0` and let depth sort them. Regeneration check is unchanged: run
    `gen_concept_art.py` *then* `gen_photo_cameos.py` (the first overwrites every cameo with its programmatic
    fallback) and `git status` must list only the sheets you meant to change.
    Since issue #108 every building also plants its own plot with the greenery vocabulary beside `plinth()`
    (`bed`, `shrub`, `tuft`, `tree`, `vines`, `green_roof`) on palette-exact foliage tones (`LEAF_*`,
    `temperat.pal` 145–152, grey-green so it is plausible on desert, temperate and snow alike); every position
    comes from `_scatter()`, a pure integer hash, so regeneration stays byte-identical. Two rules from that
    pass: **marks have to be few and large** (clumps under ~1.5 units dissolve into speckle under the 4×
    downscale), and **no tree beside a solar panel** (it shades it — the arrays get beds, shrubs and grasses
    only; halls get one tree at the near-right corner).
16. **A moving part goes in the body sheet unless the body cannot animate or the motion is conditional
    (issue #109).** `ANIM` in `gen_concept_art.py` lists each animated building's frames as kwargs for its
    `*_mesh()` (idle first, then damaged); `idle:` Length, `damaged-idle:` Start/Length and the `Tick` per
    state in `sequences/structures.yaml` must agree with it, and the negative control is to bump
    `damaged-idle` Length by one and watch `--check-missing-sprites` fail (`does not contain frames: N`).
    `WithResourceLevelSpriteBody` bodies (Battery Bank, Depot) pick their frame by fill level and cannot
    animate — motion there is a `WithIdleOverlay` with its own sheet at the body's frame size, and so is
    anything gated on a condition (the grid-strained lamps, `RequiresCondition: grid-strained &&
    !build-incomplete`). Three traps: `--check-yaml` counts a `PauseOnCondition` as a consumed condition, so
    an overlay on an actor that removed `^Building`'s `WithSpriteBody` cannot pause on `disabled`; the
    renderer culls by winding, so a part that turns away from the camera needs a back face
    (`tilted_disc(back=...)`); and a **dark amber is a dim gold to `_index_for`** — it lands on the remap
    ramp, so an unlit lamp is a plain dark grey and fixed ambers are exact palette entries (`AMBER`,
    `AMBER_DIM`), checked by counting indices 80–95 in an overlay sheet, which must be zero. The Yard's
    sheet no longer mirrors stock `fact:`'s starts (its idle is 8 frames; build starts at 8, damaged idle
    at 33, damaged build at 34).
17. **A `TeslaZap` sheet is four 8px segments, and a burst weapon restarts the infantry shoot animation on
    every shot (issue #110).** `TeslaZapRenderable` walks muzzle-to-target in 8px screen steps and stamps
    frame 0/1/2/3 (`\`, horizontal, vertical, `/`) centred on each step, two `dim` paths under one `bright`
    - so `arczap.png` is a segment through the frame centre per direction, zigzagging *inside* the segment
    with both ends on the centre line (a straight core with a dotted halo reads as a dashed rail). It is
    drawn on the `effect` palette, whose `ShadowIndex` is also 4. And `WithInfantryBody` replays the shoot
    sequence on every `PreparingAttack`, which `Armament.FireBarrel` raises per burst shot: a `Burst: 15` /
    `BurstDelays: 1` weapon's animation only really plays from its last call, so the shot window is
    `FireDelay` ticks after *that*, not after the first - which is why `DISR` carries `FireDelay: 16` and
    its bolt frames run through phase 14. Weapon sounds: `Report` plays per shot, `StartBurstReport` once
    per burst; a `.wav` in `bits/` is referenced by file name *with* extension.
18. **The defence pedestals are solids too, at their own origins (issue #111).** `arct.png` and
    `sgturpad.png` go through `_mesh_render(mesh, w, h, ox, oy, yaw)` - the accent re-stamp factored out of
    `_mesh_frame` - at yaw 0 and the contact row their rotating head expects (`ARCT_GROUND_DY` /
    `ARCT_RACE_TOP` derive `ARCT_PEDESTAL_DY`; `SGTUR_PIVOT_DY` is the slab's top-face centre), not on the
    roster's diamond plinth. Two constraints to keep: the footprint stays round/centred so the 32-facing head
    lands on it at every facing, and the head plus pedestal must fit the 36px turret frame - raising the race
    top raises the head, which is why the Arc Turret's rods are 19.5 units (check the head's bbox row 0
    after touching either). Greenery here is `grass_ring()`, a narrow fringe of tufts, not the roster's
    `bed()`s. The old flat `draw_ground_strip` vocabulary is gone entirely.
19. **A dark material cannot look solid under six-step flat shading, and a black outline makes a solid a
    sticker (issue #112).** The Grid Defense Turret's blue-black hull had no value room between its lit and
    shaded faces; rebuilt in `PALE_STEEL` with a bevel ring between two hull tiers, every face reads. It was
    also the only `Mesh` actor run through `outline_sprite` - don't add that to a solid. A rotating part that
    must stay pixel-identical across 32 facings can be a 32-gon prism instead of an ellipse (11.25 degrees
    maps it onto itself); the station's collar and the pad's seat both are. Fixed-orientation damage decals
    go through `_mesh_render(..., decals=fn)` so the frame still gets the accent re-stamp.
21. **Every sheet the engine uploads as a texture must be power-of-two in both dimensions (issue #119).**
    `Texture.SetData` throws `Non-power-of-two array WxH` otherwise, and a chrome sheet is uploaded whole -
    a 1024x480 installer background crashed the content installer at its load screen. `dialog.png`
    1024x512, `sidebar.png` 512x512, `loadscreen.png` 512x256 and `content-bg.png` 1024x512 are all sized
    for this, with the used region smaller where the stock rect (1024x480) demands it. The content
    installer *can* be run here: `launch-game.sh Game.Mod=sungrid` under Xvfb with no RA content shows it,
    and `import -window root` captures it - the one first-run screen that needs no game content.
22. **Map previews and the radar minimap are drawn from `tilesets/*.yaml`, not from the terrain palette
    (issue #119).** `Map.SavePreview` / `GetTerrainColorPair` take each cell's colour from its terrain
    type's `Color:` entry (a tile without `MinColor`/`MaxColor` falls back to it), so the palette reskin
    never touched them and every preview stayed stock tan. `bits/reskin_tileset_colors.py` applies the
    palette script's own hue remap to those entries (desert keeps its bright-sand cutoff), and
    `./utility.sh --refresh-map-previews` re-saves maps so `map.png` follows. A re-save also normalises
    `map.yaml` and rewrites the whole `.oramap`, so expect a large binary diff and a changed map UID.
23. **Projectile, muzzle and explosion sheets render on the `effect` palette, which is `temperat.pal` without the
    remap (issue #120).** Indices 80–95 are plain khaki there, so an effect sheet is indexed on the fixed entries only
    (`gen_unit_effects.py`'s `fx_index()`), never through `to_indexed()`'s gold routing; index 4 is still the shadow
    stencil. `Bullet` and `Missile` both take a facing function, so a `Facings: N` (x `Length: M`, facing-major)
    sheet works for a projectile exactly as for a unit, and `WithMuzzleOverlay` plays the armament's `MuzzleSequence`
    with the turret's facing. A `WithDecoration` is screen-space (chrome palette, truecolor is fine) and is the right
    tool for a per-condition cue on an image-plane-rotated body, where an overlay would drift (rule 13). Husks that
    `FallsToEarth` brings down get their tumble from the engine spinning the facing — a 32-facing wreck sheet, not an
    animated one. And the design line for death effects: electrical wrecks don't burn, buildings may
    (`docs/ART_DIRECTION.md`).
24. **Unit sheets: vehicles are `Mesh` solids at 32 genuine yaws, infantry is native-pixel, and every sheet mirrors
    the stock `.shp` layout frame for frame (issue #121).** `gen_core_units.py`'s `facing_frames()` renders frame 0
    facing north (+y in model space — the direction `sgtur_mesh`'s gun points) and advances the yaw counter-clockwise
    by 360/32, which is the engine's own facing sense (`WVec.Yaw`: 0 north, 256 west, so the Refinery's `DockAngle:
    256` is yaw 90). The ground origin sits at the frame centre plus a few rows (`MCV_OY`, `HARV_OY`) so the hull mass
    is centred; the cast shadow is the mesh's `draw_shadow` through `render_shadow_mask`, injected as the ShadowIndex
    stencil by `indexed_strip` exactly as the defence pedestals do; no readability outline (rule 19); team colour is
    `accent=True` faces (`flank_band()`), re-stamped by `_mesh_render`. Sub-animations are facing-major (`Facings` x
    `Length`), and a single-facing animation (the Harvester's dock) is drawn at the facing the engine will show it at.
    Infantry stays on the `PC` track at 20x26 with the boots on the centre row and eight genuine viewpoints, and a new
    infantryman reuses the Disruptor's part drawers so the army stays one army (the rifleman drawn that way was
    withdrawn in issue #123 after the first live look; the convention stands, the drawing is in history at the #121
    commit). Keeping the stock frame order and count (111 for `harv`, 378 for `e1`, unreferenced frames left blank)
    means the sequence YAML changes by Filename only, and `--check-missing-sprites`'s negative control is to lengthen
    the sheet's *last* block by one. Issue #145 (owner's call): the MCV is the same model at `MCV_SCALE` 1.5 in a 72x60
    frame, so it never reads as the Ore Truck; a frame size can grow without touching the sequence (it travels in the
    PNG), but the actor's `DecorationBounds` must grow with it. `gen_core_units.py` rewrites `harv*.png` here with no
    source change (library drift) - restore them from git unless you meant to change the Ore Truck.
20. **A turret sheet animates within a facing, and a baked idle sweep needs a static `aim` twin (issue
    #113).** `WithSpriteTurret` plays its sequence repeating, so `Facings: 32, Length: N` gives N frames per
    facing, facing-major (the Arc Turret's arc flicker, the Grid Defense Turret's +-15 degree scan). A sweep
    baked into the frames would swing the gun past its target while firing, so `SGTUR` carries two
    `WithSpriteTurret`s (`@IDLE` on `turret`, `@AIM` on the static `aim` frames) flipped by
    `GrantConditionWhileAiming`. Don't reach for `WithTurretAimAnimation` for this: it replaces sequence
    names raw, without the damage prefix, so a damaged turret that has aimed shows undamaged art until its
    next damage-state change. The negative control has to overflow the *sheet*, not the block: bumping the
    animated block's `Length` by one passed silently (32 x 17 still fits in a 608-frame sheet); put the extra
    `Length` on the sheet's last block (`damaged-aim:` / `damaged-turret:`) and `--check-missing-sprites` names it.
25. **Neutral scenery renders through `player`, not `terrain`, and `--check-yaml` reads YAML with its whitespace (issue
    #122).** The reskinned `terrain` palette is per tileset and hue-shifts the rust band toward green, so a scenery sheet
    indexed on `temperat.pal` and drawn through it would come out a different colour on each map; `player` is the same
    stock file everywhere (`^Box` already does this), and a neutral actor has no gold, so the remap ramp never enters
    into it. Scenery is `^Box` plus `Crushable: CrushClasses: wall` (the wall class is what every tracked locomotor
    crushes) and sits on the bare cell: no plinth, no conduit band. A resource tile has to fill its 24x24 cell the way
    `gold01-04` do - a growing scatter, not one object in a corner - and needs one hue the ground never has (the green
    cable) or it vanishes on the darkest tileset. Two lint facts: `CheckRunningUpdateRule` round-trips every YAML file
    through the writer and fails on a doubled trailing newline, and a bad `PlayerPalette` name is caught
    (`Undefined player palette reference`), so a new palette can be negative-controlled - but a palette's *look* only
    shows live: the derrick's whole-palette rust pull passed every check and read as the desert tileset's derrick on
    temperate ground (dropped in issue #123; shift an actor's own entries, never all 256). Hand placement on a map is a
    script over `map.bin` (format 2: 17-byte header, tiles `u16 type, u8 index`, resources `u8 type, u8 index`,
    i-major) and `map.yaml`'s `Actors:`; re-save with `--refresh-map-previews <absolute path>` (the utility `cd`s into
    `engine/`) so the preview follows, and expect `.oramap` to re-zip whole.
26. **The desert terrain palette is a different palette, and a wreck is derived, not drawn (issue #125).** Anything
    rendered through the `terrain` palette (bibs via `WithBuildingBib`, which is the Cnc trait and lays `Dimensions.X`
    x 2 one-cell frames over the bottom two rows of a building's dimensions, one row for `HasMinibib`) has to be
    indexed once per tileset against that tileset's own `sungrid-*-terrain.pal` with `TilesetFilenames` variants -
    the temperate and snow palettes share a layout, the desert one does not, so one sheet came out red and teal
    there; never pick index 0 or the terrain ShadowIndex 3-4. (The paver aprons that taught this were withdrawn in
    issue #127 after the first live look - the grey grid read as tiled flooring, not ground - and every Sungrid
    building stands on the stock `bib2`/`bib3`/`mb*` bibs again; the palette fact stands for the next thing drawn
    through `terrain`.) Death rubble for a `Mesh` building is `wreck_mesh()`:
    the damaged mesh flattened per face to about a fifth, charred, nudged apart, most accent faces dropped (an intact
    plinth band read as an undamaged plinth) and the rest kept as conduit stubs, over `_rubble_diamond()` and the
    slab/chip/ember decals - one function for twelve sheets, the way `make_frames()` is one function for the
    build-ups. Production and docking cues are `WithProductionOverlay` / `WithDockedOverlay` sheets at the body's
    frame size on fixed colours only (`overlay_sheet()` asserts zero remap pixels), gated `!build-incomplete`.
    Corollary from issue #126: rule 15's `order=0` constraint is about a *prism's* top cap; a box band with
    `top_face=False` can and should take an `order` override, or the walls it wraps sort over it.
27. **A hall-sized `PALE_STEEL` body reads as a white building in the game, and a big box needs marks (issue
    #128).** `PALE_STEEL` (0xB2 0xB6 0xBC) was chosen for the concept renders' hangar white and it holds on small
    parts - tanks, masts, dishes, the turret hull of rule 19 - but as the body of the two largest buildings it stood
    out white on the ground beside the stock buildings and the rest of the roster, which is where the owner saw it.
    The Construction Yard and the Materials Refinery are `LEGACY_GRAY`, stock Red Alert's concrete value (the
    Cryptominer's body), chosen from a four-material composite rendered through the real pipeline; the PV roofs and
    the gold trim carry the silhouette. The other pale-steel actors stay as they are until seen live. Same pass, same
    lesson as rule 10 in the other direction: a plain box the size of a 3x3 footprint reads as a block, so each wall
    the camera sees carries two or three marks (a window strip, a louvre set, a sill seam) as thin `top_face=False`
    boxes at `order=1`, and the plot carries clutter (drums, a parts stack, a cabin, a grate, a catwalk, a pipe). Keep
    every mark at or above a unit wide (rule 10) and off the gold radius (`dim(hall, ...)`, `PANEL_BLUEBLACK`,
    `WORK_LIGHT`); check the remap count of frame 0 against the previous sheet - it must move only where an accent is
    newly occluded. The before/after is `docs/concept-art/issue128-yard-refinery.png`.
28. **A production door is an overlay sheet the engine scrubs by frame, and a charge is a custom animation on the
    body (issue #130).** `WithProductionDoorOverlay` plays its sequence with `PlayFetchDirection` toward
    `Length - 1` while a produced unit stands on the exit cell and back to 0 after, so the sheet is the door alone
    (`sgweap_door_mesh`: panel and drum, nothing else) at the body's frame size, frame 0 closed, last frame open,
    with a `damaged-` twin; it is drawn after the body at the building's centre plus one cell, so the body keeps
    a dark opening under it and the door covers it. It is an overlay, so `overlay_sheet()`'s zero-remap
    assertion applies: the door is steel, the gold frame is on the body. `WithTeslaChargeAnimation` calls
    `WithSpriteBody.PlayCustomAnimation` with its `ChargeSequence` (`active`) on every charge, so the Arc Pylon's
    sheet is idle (6), `active` (9), damaged idle, `damaged-active` (9) in that order and the Starts are 0/6/15/16;
    the negative control is a `damaged-active` Length of 10 (`sgtsla.png does not contain frames: 25`). A tall
    1x1 actor takes its own frame family (`pylon`, 40x62) and the stock sequence's `Offset: 0,-13` on every body
    sequence, which is what keeps the pad on the cell. A fake building renders the real one's image
    (`WEAF`/`TENF` point at `sgweap`/`sgtent`, as `FACF` already did at `sgfact`), and `place:` is the last
    build-up frame for the actors whose `SequencePlaceBuildingPreview` asks for it. The flags are `accent`
    polys (both windings, or the renderer culls one side), so they take the owner's colour like stock RA's;
    the discharge is palette-exact `VIOLET` (index 1) and `VIOLET_PALE` (63), well off the gold radius.
    Second pass, the owner's note that every roof came out the same grey as the walls: **a flat PV slab cannot
    be dark**, because the key light lifts every top face by about 30% toward white before indexing, which
    turns any navy into a teal-grey (`_shaded`: shade 0.86 on +z). `Flat(colour)` is the answer, a tuple the
    renderer paints as-is, and `pv_field()` draws a cell field with it (`PV_CELL` index 172, `PV_CELL_DARK`
    mullions, a pale frame) the way `pv_panel()` already drew the Solar Array's collectors; `_bolt()` is `Flat`
    too, since a discharge is a light source. Wall detail goes through `wall_ribs()` (cladding joints,
    corrugation), framed window strips (a pale frame box under a `PV_CELL_DARK` glass box), `wall_lamp()` (a
    gold accent when on, dead grey when off) and `ac_unit()`; and every building carries two animated things
    (the factory's gantry and a welding flash, the barracks' flag and door lamp, the pylon's corona and
    transformer lamp) so a still frame is never the whole sprite. Third pass, at the owner's request: the same
    cell fields on the Yard's vault ribs and wall panel, the Refinery's roof teeth and tower cap (all planted since
    issue #152), and both Solar
    Arrays (`pv_panel()`'s face and mullions are `PV_CELL` / `PV_CELL_DARK` now), so every photovoltaic surface
    in the mod is one material; `PANEL_BLUEBLACK` is left for glass strips and the drones' parked airframes.
29. **Map actors are placed by script, and the script needs no engine (issue #131).** `bits/place_villages.py`
    resolves every cell's terrain from `map.bin` (format 2: 17-byte header, tiles `u16 template, u8 index`,
    resources `u8 type, u8 index`, i-major) through the tileset's `Templates` (`Id` -> tile index -> type), and
    every existing actor's footprint from `rules/*.yaml` (`Footprint`/`Dimensions` up the `Inherits` chain;
    `OccupiesSpace: false` is a marker, not a blocker). Three placement rules worth keeping for anything put on a
    map: only free Clear cells, never a resource; a one-cell ring clear of *every* other actor, the trees already
    there included, so nothing closes a path; and lanes two cells wide that are never built on. Actor names
    (`VilNNN`, `ScnNN`) survive `Map.Save`, so a re-run can recognise its own work; re-save with
    `--refresh-map-previews` (absolute paths - the utility cds into `engine/`) and expect the `.oramap` to re-zip
    whole. Within one hamlet, order matters: fields first, then the fence, then the poles, or the ring rule
    rejects the block that comes last. **`--check-yaml` checks a map actor's type, not where it stands**: a building
    moved onto another's cell, or into the sea, passes (negative-controlled in issue #137), so the placement script's
    own footprint/terrain/ring check is the only guard - and a Lua script's actor ids and named-actor globals are not
    checked by anything here either (`make check-scripts` is syntax only), so grep them against the rules and the map.

30. **The roster redesign runs in owner-approved batches of five (issue #150).** The package: B1 drones and bays
    (Hauler, Recon, Strike, Drone Bay, Aerial Fab), B2 economy (Battery Bank, Depot, Relay, Wind Turbine, Hydrogen
    Plant), B3 tech (Cryptominer, Datacenter, Sensor Array, Shelter, Seed Vault), B4 combat (both turrets, Disruptor
    Trooper, both Solar Arrays); the Yard, Refinery, War Factory, barracks, Arc Pylon, MCV and Ore Truck are the
    reference standard and stay. The owner wants new designs, asked about before drawing, and reviews each batch as an
    **animated before/after GIF** (old side from `git show HEAD:`, overlays composited, fill stages cycling) before
    anything is committed; only what is approved ships, the rest waits for notes. Photographic cameos stay. B2 is done:
    Battery Bank (issue #151, the owner's second note: one huge battery with terminal posts, no solar lid; `pulse` idle overlay, blue `energy` overlay), Recycling Depot (scrap bay under
    a team-coloured gantry; the magnet is the `crane` idle overlay, which replaced `smoke`), Smart Grid Relay
    (fuel-cell drum, pulsing accent slits), Hydrogen Plant (cylinders kept, hall with cell roof, animated in `ANIM`);
    the Wind Turbine stays as it was at the owner's call. **Panels only on power buildings (issue #152, the owner's rule):** `pv_field()` / `pv_panel()` belong on the
    Solar Arrays and the Hydrogen Plant only; every other roof is `planted_roof()` (irregular marks - a seamed metal
    roof or any regular grid still reads as panels) or `green_roof()`, with a tree beside the building where one fits. B3 is done (issue #154): Cryptominer as three stacked shipping-container rigs with turning fans, Datacenter as a glass campus with cooling towers venting (`beacon` frames), Shelter as an earth-bermed bunker with a pulsing emitter (`pulse` in `ANIM`, 8 frames), Sensor Array as a lattice mast with a sweeping phased-array panel, Seed Vault (`bio`, `gen_world_scenery.py`) as an entrance in a turfed hill whose door slit shimmers (4 idle frames now). B1 is done (issue #155): the Recon and Strike drones and the Hauler are `Mesh` solids at 32 genuine yaws (`drone_sheet`, `sghau_sheet`; no baked shadow on the drones - `WithShadow` draws an aircraft's; their husks are the damaged meshes, written by `gen_concept_art.py` now, not `gen_unit_effects.py`), the Hauler's bin tips at the Depot on its dock frames (drawn at yaw 90, the Depot's `DockAngle`), and the bays park the flyable meshes via `add_mesh()` (art rule 12): Drone Bay as a pad on a tube scaffold beside a patched workshop, Aerial Fab as a hangar with a rolled-back roof and a gantry whose trolley sweeps (`sweep`, 8 idle frames now). B4 (both turrets, the Disruptor Trooper, both Solar Arrays) stays as it is, the owner's call on 2026-12-14 ("they are fine as they are"), so the package is closed; don't redraw them unasked. First drafts the owner turned down, so don't re-propose
    them: Depot as hopper and shredder, Relay as transformer and mast, a taller turbine, spherical hydrogen tanks. Regenerating rewrites
    about twenty unrelated sheets by a handful of pixels here (library drift, as with `harv*.png`) - restore every
    sheet you did not mean to change from git.

31. **Combat vehicles render the stock way, not through `_mesh_render` (issue #157).** The first draft of the tanks on
    `gen_core_units.py`'s path was rejected outright: "the original ones have way better shading and thus are better
    visible on all kinds of bgs". Decoding stock `2tnk.shp` shows why: ~90% of its pixels are on the remap ramp and
    span all of it (80 on lit tops to 93-95 in shade), the barrel and the hull's lower edge are black, and it uses
    about 25 palette indices; the LANCZOS path gave ~150 indices with the remap squeezed into 82-89. `gen_tanks.py`
    therefore draws each native pixel from a 4x face-id buffer (`faces_ids`; small parts at `order >= 2` count
    double so a 1 px lamp or mast survives), maps a team face's light straight onto the ramp (`ramp_index`, under its
    own lower key light `VLIGHT`), darkens the turret two steps, adds a light one-step speckle and a dark lower
    contour. The owner then asked for less pixelated edges, so a pixel shared by faces of one material takes their
    coverage-weighted tone, and the contour is the team colour's dark end rather than black (black only under dark
    parts). Keep all of that if a vehicle is added: the readability on snow and dark ground comes from the full ramp
    and the contour, the softness from the weighted tones. The design is the owner's (2026-12-15): angular faceted
    armour, a remote gun pod on every turret roof, a sensor mast (not on the 24 px Light Tank), a pale `Flat`
    running-light strip; the Consortium sleek with the solar strip and a closed scout car for the Ranger, the Assembly
    heavier with grey armour bricks, a rear slat cage, twin guns and the Mammoth's angular missile pods. Sheets keep
    the stock frame size and order (64 frames: hull 32, turret 32), so the sequences changed by Filename only, the
    `*.destroyed` husks reuse them under the dark overlay, and selection boxes did not move; icons and muzzles stay
    stock. Seen live on a throwaway snow test map (`Launch.Map=`, fog off, units placed in the corner the camera
    opens on - `Camera.Position` from Lua did not move the view there).
    Issue #158 (APC, Artillery, Surge Rocket Launcher) added two things on top. The owner asked for softer edges again,
    so those three skip `vehicle_indexed`'s speckle and contour for `soften()` (each team and grey pixel blended 45%
    toward its same-material neighbours, a three-step lower contour, lighter tracks); the issue #157 five stay as they
    are, byte for byte. And the owner asked for the Artillery and the launcher bigger, so they are drawn at x1.35 /
    x1.25 in 48 px frames: a grown frame needs `DecorationBounds` sized from the widest drawn frame and any
    `Armament.LocalOffset` moved to the new muzzle (`ARTY` 646,0,615), or the flash and the selection box stay where
    the stock sprite was. A thin part's stencil shadow (a long barrel, a strut) comes out as a stray grey streak at
    this size - leave it off. Stock `apc.shp`'s ramp frames and `v2rl.shp`'s raised-erector frames are kept in the
    layout and drawn, but no trait plays them.

### What can and can't be verified in this environment

**A build environment is obtainable in a fresh session — set one up rather than assuming you can't
(issue #105).** Many past sessions recorded "no engine build / no `dotnet` in this environment" and
shipped unverified as a result. That is no longer accurate, and the recipe is three commands:

```
apt-get update && apt-get install -y dotnet-sdk-8.0    # the index is stale on a fresh container;
                                                       # without the update, every .deb 404s
./fetch-engine.sh                                      # downloads + compiles the pinned engine
make                                                   # builds the mod against it
```

Budget a few minutes. After that `./utility.sh --check-yaml` runs the full 79-map validation locally,
and **engine patches can be compiled before being pinned** instead of pushed blind.

Two things to know before trusting the results:

- **`make check` fails locally, it is not your change — and that failure MASKS the checks after it.**
  Ubuntu's `dotnet-sdk-8.0` (8.0.130 as of issue #105) reports 1840 `IDE0055` plus 2 `IDE0301` errors
  across 14 *engine* files. Verified identical on the previous engine pin with no local changes at all,
  so it is an SDK-patch-version artifact — the same sensitivity issue #20 hit with `CS0121`. But the
  Debug `-warnaserror` compile runs *before* the interface checks in the `check` target, so the target
  bails and never reaches them. Issue #105 shipped a real interface violation this way and CI caught
  what the local run had hidden. **Never read a red `make check` as "the known SDK thing" and stop.**
  Run the pieces directly instead:

  ```
  ./utility.sh --check-explicit-interfaces
  ./utility.sh --check-conditional-trait-interface-overrides
  ./utility.sh --check-yaml
  make check-scripts                      # needs lua5.1 for luac
  dotnet build -c Debug -warnaserror      # then grep the log for YOUR filenames, not the exit code
  ```

- **Writing a `ConditionalTrait` that observes an extra condition?** Override `GetVariableObservers` and
  chain to `base` — never implement `IObservesVariables` explicitly. The base class drives
  `RequiresCondition` through that same method, so an explicit implementation shadows it and silently
  breaks `RequiresCondition` on every instance of the trait.
  `--check-conditional-trait-interface-overrides` exists solely to catch this.
- **`make` exits 0 when the mod's own C# fails to compile (issue #135).** The `all` target runs
  `find ... -exec dotnet build ... \;`, which drops the command's exit status. Grep the build output for `error`.
- **Run a negative control before believing a silent pass** (the same rule as sprite sheets). For a new
  trait field, point it at a bogus actor or an ungranted condition and confirm `--check-yaml` actually
  errors. It does: `[ActorReference]` fields report `Missing actor`, and condition wiring reports both
  `consumes conditions that are not granted` and `grants conditions that are not consumed` — which is
  how a `PreferredTargetCondition` / `EnemyBankingCondition` pair gets proven connected rather than
  merely accepted.

Verifiable with a real engine build (`make`, then `./utility.sh`): `--check-yaml` (exits 0 across all
maps), `--check-missing-sprites`, `--png-sheet-export` (proves the engine's own PNG reader parses a
sheet at its intended frame layout), `--resolved-rules`, `--resolved-sequences`. Use these — they have
caught real bugs that reading YAML did not.

**The main-menu battle CAN be run and watched here (issue #144)** - the first live check in the repo. Install the
freeware RA content per `docs/PLAYTESTING.md` (`ra-quickinstall`, mirrors listed at
`https://www.openra.net/packages/ra-quickinstall-mirrors.txt`, SHA1 `44241f68...`) into `~/.config/openra/Content/ra/v2/`,
then `xvfb-run -a ./launch-game.sh Game.Mod=sungrid Game.IntroductionPromptVersion=99 Debug.SystemInformationVersionPrompt=99`
shows the menu with the battle behind it (`import -window root` for screenshots), and Lua `print()` goes to
`~/.config/openra/Logs/lua.log` - so a temporary diagnostic appended to a map script can measure units, then be
removed. The shellmap rendered normally; the black battlefield below was a bot skirmish. A `Launch.Map=` test map
renders too if its own `rules.yaml` sets `Player: Shroud: FogCheckboxEnabled: False, ExploredMapCheckboxEnabled: True`
(issue #148); never name a test script's function `Tick` (the engine calls a global `Tick()` every game tick), and
`lua.log` is written late, so time a screenshot by the on-screen clock, not by the log. Two lessons from the first
look: **never attack-move to a building's own cell** (`AttackMove(SomeBuilding.Location)` - unreachable, the move ends
at once, an `OnIdle` trigger re-issues it every tick and the unit never moves; issue #144's whole "no attacks"), and
**a footprint check is not a sprite check** - one-cell Sungrid buildings are drawn 40 px wide, so the placer's `SPREAD`
step keeps a one-cell gap around them.

**Not verifiable here: anything requiring a live client.** No RA game content is installed by default
(see `docs/PLAYTESTING.md` for the freeware install), and even with content plus the
`Launch.SkirmishBots` engine patch, a 4-player bot match runs to completion but the battlefield
renders fully black — `World.RenderPlayer` resolves correctly, but that player's `Shroud` reports
nothing explored. Root cause not found; scoped as an open blocker rather than a fifth open-ended
debugging pass. Every sprite pass since is verified via the utility commands above plus composited
sheet renders, and marked "not verified in a live client" — keep doing that rather than overclaiming.

CI is real and it catches things: a docs PR that happened to touch non-markdown files triggered the
first run in the repo's history and immediately found 4 analyzer errors and 45 rules/map validation
errors (issue #19). Local playtests catch a different class again — a crash on shellmap load from a
sequence that combined `Length` and `Facings` (issue #35), an actor-id collision, an invalid
`FluentReference`.

### Naming and tone conventions

The two sides are **The Consortium** (was Allies) and **The Assembly** (was Soviet). Sub-factions are
Greece, USA, Germany, China, Iran. Every rename in this project has been **fluent-text (and flag) only
— internal ids, prerequisites, AI weights and palette keys are never touched**; keep it that way. No
fire/immolation weapons (issue #14 replaced both, and four separate later passes caught leftover `e4`
references in a paratrooper table, an APC drop, a shellmap Lua script, and AI build orders — grep
widely, including `.lua`, when removing an actor).

### Known-open, deliberately not done

- **Animated sprite states, "batch 5"** (from issue #74's audit), mostly closed by issue #109: the
  Wind Turbine's rotor turns, the Sensor Array's dish sweeps, beacons/pips/pad lights/the Relay arc
  blink, the Depot's stack puffs, and `grid-strained` on `SGCRY`/`SGDAI`/`SGTUR` finally shows (amber
  line and beacon, dark pips with a red fault blink, a pad lamp). Earlier items off the list: in
  issue #80, the drones' doubled rotors (the stock overlays are gone) and `SGHAU`'s hex-sled fullness
  sheets (redrawn as the six-wheel scrap rover, cargo shown as the load itself); in issue #81, the
  drones' flight animation — both drone sheets are `Facings: 32` x `Length: 4` and their rotors turn.
  Issue #113 closed the two defences: the Arc Turret's arc flickers and its pedestal lamp blinks, the Grid
  Defense Turret scans while idle (static `aim` twin while firing) and its pad lamp blinks.
  Issue #120 gave the drones a lamp per uplink state (`WithDecoration`, screen-space, so no facing drift).
  Still open: `ARCT`'s head has no firing-flash state (issue #110 made the discharge itself leave the electrodes and
  the owner declined a `WithTurretAttackAnimation` pass on top); the drones have no separate
  slow-rotor state while landed (deliberate — a second 128-frame sheet and a pair of conditional sprite
  bodies for a state a 15px drone barely occupies); the arrays, the Fab Bay and the greenery are static by
  choice (the Hydrogen Plant and the Battery Bank move since issue #150).
- **Terrain scenery on the other 72 maps** — issue #122 placed the six pieces on the three maps testers play; the rest is a map-by-map job. Issue #131 put stock villages and towns on the 22 four-to-six-player maps that had the fewest houses with `bits/place_villages.py` (a committed, deterministic placer that resolves terrain from `map.bin` plus the tileset templates and footprints from the rules; lanes stay open, every house keeps a one-cell ring clear of trees); the Sungrid pieces stay off those villages until seen live. Issue #133 added four maps made for the mod with `--generate-map` plus villages and Scrap fields (`bits/paint_scrap.py`); the remaining ported maps and Scrap fields on them are still open.
- **Phase 7 proper** — the rest of the unit sprites after issue #121's MCV / Ore Truck and issue #157's tanks and Ranger and issue #158's APC, Artillery and Surge Rocket Launcher (B7 is done; the next tier is unscheduled), voices, announcer, in-game music.
- **Issue #60** — consolidating European sub-factions into an EU faction (and Iran et al. into a
  fictional Federation of the Middle East) is recorded as a design question, not implemented: unlike
  every rename so far it is many-to-one, shrinking the lobby list and forcing a call on which special
  units survive.
- **Issue #31** — drone cost skew and Cryptominer payback, flagged for playtest, no numbers changed.
- A human-designer pass over all the programmatic art, and a composer pass over the menu sting.
- Everything in `docs/VISUAL_PROPOSALS.md` (issue #118): the content installer's stock chrome, the stock shellmap
  battle, the glyph atlas, the Grid Reserve HUD's plain boxes, renamed stock units whose cameos still bake the old
  name, the Grid Defense Turret's tank shell, the Phase 7 unit order (MCV/HARV/E1 first), scenery, Scrap readability,
  rubble and bibs for the roster. Four fixes from the same survey already shipped (wordmark in the logo slot, fake
  arrays on Sungrid art, Hauler spills Scrap, no fireball on the Disruptor Trooper's death), and issue #119 took
  the whole first-impression group except the glyph atlas: installer chrome, main menu, a Sungrid shellmap
  battle, the Grid Reserve HUD chrome, loading tips, previews and titles, lobby header, emblem refinement
  (issue #124 then took the atlas, A4: stock yellow to sun gold and the Random plaques; the alert reds stay stock
  per `docs/ART_DIRECTION.md`'s guardrail, which wins over the survey).
  Issue #120 took section B except the roster itself: the drone rockets, the uplink cue, the burning wrecks and
  the electric death are done (the turret's bolt and the stale cameos were withdrawn again in issue #123 - the
  owner wants the turret read as a heavy gun, and a cameo follows its actor's art); issue #121 shipped B7's first tier (MCV, Ore Truck; the rifleman was withdrawn in #123);
  issue #122 took section C (scenery on three maps, the Scrap retune and field, the Legacy Derrick / Field Clinic /
  Seed Vault; the derrick's palette was dropped in #123; C5's Gem look needs game content). Issue #125 took section D short of the stock buildings: team rings on both defences (D2, narrowed - the
  roster's plinth band already carries the owner), derived rubble for twelve actors (D3), paver aprons indexed per
  tileset (D4 - withdrawn in issue #127 after the first live look; stock bibs again), production and docking
  overlays (D6). Issue #126 took D5's first
  building, the Materials Refinery (`sgproc`, with the stock `proctop` overlay dropped for a conveyor animated in the
  body); issue #128 re-toned it and the Yard to stock-concrete grey with surface detail after the first live look;
  issue #129 put photographic cameos from the owner's renders on the seven actors that had none (the four stock
  buildings ahead of their sprites, the owner's call); issue #130 then drew those four to the renders, animated,
  in one pass at the owner's request (War Factory `sgweap` with the roller-door overlay, Assembly Barracks
  `sgbarr`, Consortium Barracks `sgtent`, the Tesla Coil as the Arc Pylon `sgtsla` with its charge sequence), which
  closes D5.
  Still open from the survey: B7's later tiers and sections E–F.

## Working conventions

- Never edit or commit anything under `engine/` — it's fetched by `fetch-engine.sh` and gitignored. If a friction point genuinely needs an engine-level change, see "Engine version pinning" below (usually an `engine-patch/*` branch, not a personal fork).
- Prefer YAML/Lua trait composition in `mods/sungrid` over new C# traits in `OpenRA.Mods.Sungrid`; if a new trait seems necessary, check it against the "New C# traits" row in `docs/ARCHITECTURE.md` first.
- Keep commits/PRs scoped to one phase/issue at a time — see `docs/CONTRIBUTING.md` for the full PR checklist and label taxonomy.
- `main` is now the default/integration branch (previously `bleed`, inherited from the original OpenRA engine fork; `bleed` has since been deleted from the remote — its history lives on as `main`'s own ancestry, since `main` was built on top of it rather than starting fresh). Never push directly to `main`; always branch + PR.

## Engine version pinning: how `ENGINE_VERSION` actually works (read before touching `engine-patch/*` branches)

`mod.config`'s `ENGINE_VERSION` + `AUTOMATIC_ENGINE_SOURCE` do **not** point at a separate personal engine fork repo. They point at a specific commit SHA inside `richardkfm/sungrid-protocol`'s **own git history** — an ancestor of `main` predating the Phase 0 SDK migration (`e96d2ae`), from back when this repo still had the full vendored engine tree. `fetch-engine.sh` downloads that exact commit as a GitHub archive-by-SHA zip (`https://github.com/richardkfm/sungrid-protocol/archive/${ENGINE_VERSION}.zip`). See `docs/BACKLOG.md` issue #20 for the full history of why this exists (a `CS0121`/`CryptoUtil.SHA1Hash` overload ambiguity under some .NET 8 SDK patch versions, fixed with a one-line disambiguation plus a follow-up `IDE0301` suppression).

**`engine-patch/*` branches (e.g. `engine-patch/bf4102a-cryptoutil-fix`) exist only to keep one specific pinned engine commit reachable for that archive-by-SHA fetch. They are not mod-content branches.**

- **Never merge one into `main`.** Doing so would try to re-add the entire pre-SDK-migration vendored engine tree (`OpenRA.Game/`, `OpenRA.Mods.Common/`, etc.) that Phase 0 deliberately removed. GitHub will correctly report this as a conflicting/`dirty` merge — **that's expected, not a bug to fix or a conflict to resolve.**
- **Never delete one.** Deleting the branch risks GitHub garbage-collecting the commit it points at (no longer reachable from any ref), silently breaking `fetch-engine.sh`/CI for every future build pinned to that SHA.
- **This exact mistake has already happened twice**: once during issue #20's original implementation, and again as PR #33 ("Engine patch/bf4102a cryptoutil fix"), opened a second time against `main` and correctly showing `mergeable_state: dirty`. Investigation confirmed the fix it carried was already the pinned `ENGINE_VERSION` commit and already verified working — the PR was redundant, not a real conflict to resolve. **If you see a PR like this again: close it without merging, comment pointing at this section, and do not delete its source branch.**

**To ship a *new* engine-level fix in the future:** branch from the currently-pinned `ENGINE_VERSION` commit, add the fix, and push it as a new `engine-patch/<description>` branch — never opened as a PR against `main`. Then open a normal mod-content PR that only updates `mod.config`'s `ENGINE_VERSION`/`AUTOMATIC_ENGINE_SOURCE` to the new SHA; that `mod.config` change is the only part of this process that goes through normal review and merges into `main`.

**`fetch-engine.sh` fails loudly now, and that is deliberate (issue #99).** It used to run `curl -s` without
`-f`, so an HTTP error body was written into `engine.zip` and the script still `exit 0`-ed — which made the
`Makefile`'s own `|| (printf "Unable to continue without engine files\n"; exit 1)` guard dead code and surfaced
a failed download ~20 lines later as `No rule to make target 'version'`. It cost alpha34 its Windows installer.
The download now retries with backoff, the archive is verified with `unzip -qqt` before use, every extraction
step is checked, and `make version` propagates its exit code. If you are ever tempted to "simplify" this back
to a bare `curl`, don't. Note also that `AUTOMATIC_ENGINE_SOURCE` interpolates `${ENGINE_VERSION}` **at
mod.config source time**, so overriding only `ENGINE_VERSION` in `user.config` changes the version label but
not the URL it fetches — override both, or you will silently stamp the wrong SHA onto a correct engine.

**First fix shipped this way since issue #20 itself:** `engine-patch/461c7c7-flyattack-dead-target-pursuit` (issue #90) — `OpenRA.Mods.Common/Activities/Air/FlyAttack.cs`'s Hover-attack-type path didn't stop a drone from chasing/hovering over a killed target's last position, which read as the drone still firing on the wreck. Built on top of the `bf4102a-cryptoutil-fix` commit (so it carries that fix too), pinned via `ENGINE_VERSION`.

**Second fix, and the first one compiled before it was pinned:** `engine-patch/a15f080-squad-preferred-targets` (issue #105) — `SquadManagerBotModule` gains optional `PreferredTargetTypes` / `PreferredTargetScanRadius` / `PreferredTargetCondition` fields, because squad targeting was purely distance-based and no mod could express "raid the win-condition building first". Built on `461c7c7`'s commit, so it carries all three fixes. **Do this from now on:** set up the build environment first (see "What can and can't be verified" above), compile the patch with `dotnet build OpenRA.Mods.Common`, then re-pin, delete `engine/`, re-run `fetch-engine.sh` and confirm `make` + `--check-yaml` against the genuinely fetched archive. This patch failed its first compile on a missing `using OpenRA.Support` — a one-line error that under the old push-it-blind workflow would have broken CI and every platform installer, exactly as the `fetch-engine.sh` regression did to alpha34.

**Third fix:** `engine-patch/67f4063-air-squad-defenseless-target` (issue #132) — `AirIdleState.FindDefenselessTarget`'s flight-path anti-air check was inverted (and counted the bot's own units), so bot air squads only launched when the path was *covered* by anti-air. Upstream OpenRA has the same code. Built on `engine-patch/a15f080-squad-preferred-targets`'s head (`67f4063`), so it carries all four fixes; compiled before pinning, then re-fetched by SHA and validated.

**Fourth fix:** `engine-patch/bded548-ca1830-stringbuilder` (issue #149) — GitHub's `ubuntu-22.04` image moved `setup-dotnet`'s `8.0.x` to SDK 8.0.428, whose analyzers flag CA1830 on `ExceptionHandler.cs`'s `Append(new string(' ', n))`, so `make check`'s Debug `-warnaserror` pass failed on an unchanged engine. One line (`Append(' ', n)`), built on `bded548`, so it carries all five fixes. Locally the container's SDK never showed CA1830 (it shows IDE0055 / IDE0301 instead), so the proof is CI.
