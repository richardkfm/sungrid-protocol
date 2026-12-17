# Changelog

All notable changes to Sungrid Protocol are logged here, grouped by phase and theme rather than by
commit. Written in plain language for playtesters, not raw commit messages. Issue numbers in
parentheses refer to `docs/BACKLOG.md`, which holds the full engineering detail for each item
(GitHub Issues is disabled on this repo, so the backlog file is the issue tracker).

Pre-built packages for each tagged version are on the
[Releases](https://github.com/richardkfm/sungrid-protocol/releases) page. Latest release: **beta17** (issues #156-#157: the macOS download is back, and the tanks and
the Ranger redrawn). **Testing a release?** Start with the
[beta tester guide](docs/BETA_TESTING.md) and report through the
[issue forms](https://github.com/richardkfm/sungrid-protocol/issues/new/choose).

## Where the project stands

Playable end-to-end: real Red Alert-derived gameplay, the full solarpunk building roster, the Grid
Reserve economic victory mode (on by default), original UI chrome, cursors, menu music, faction
badges, reskinned terrain palettes, and original in-world art for every Sungrid-specific building
and unit. Still stock: most of the inherited RA unit sprites (the tanks, the Ranger, the APC, the Artillery and the Surge Rocket Launcher are new, issues #157-#158), all voice and sound effects, and
in-game music beyond the menu sting — that's Phase 7, barely started (its first entries are the Arc
Turret's and Disruptor Trooper's discharge effects and sounds, issue #110). See `docs/ROADMAP.md` for the
phase plan and `CLAUDE.md` for detailed current status.

## Release history (recent)

The detailed entries below track every issue through #119, plus #132; this list maps every issue onto its release tag.

- **beta11 - beta13** (tagged without entries of their own at the time; issues #134-#143): every AI opponent builds its base more slowly, Easy Grid Broker most of all, and
  its pair of drones arrives later (issue #134); a seventh AI personality, **Saboteur AI**, that banks toward the
  Reserve and sends Spies at your power grid under cover of small diversion attacks - and, with the Day/Night Cycle on, at your
  charged Battery Banks to drain them before nightfall (issue #135); a **Day/Night
  Cycle** lobby option, on by default (switch it off in the lobby; off by default again since beta14, issue #149): Solar Arrays drop to 65% at dusk and 30% at night on a six-minute cycle, the
  screen dims and cools after dark, and Battery Banks now store surplus power by day and release it at night - in the
  same space they bank Grid Reserve credits, so night storage and the economic victory compete for the same banks.
  The Consortium's banks hold half as much again and discharge faster; the Assembly's Wind Turbines run all night. A
  Spy drains a bank's charge, and banks stay dark during a Spy blackout. Bots build storage and night-proof power
  instead of buying Solar Arrays in the dark. A HUD line shows the time of day and stored charge. Also fixed along the
  way: drones now really do lose their weapons when power drops from low to critical (issue #136). The Battery
  Bank's build tooltip and the Day/Night option now say plainly that storing energy is automatic: a bank charges
  from spare power by day and powers the base at night, so keep power above zero in daylight (issue #136). After
  the first live look, **energy now comes first** in the Battery Banks: a third of every bank is always kept for
  energy, and a bank that is charging banks no Grid Reserve credits until it stops - so your night storage is no
  longer squeezed out by Reserve over a match. With the cycle on, one bank holds up to 5,360 Reserve instead of 8,000,
  so the target takes a few more banks (bots know). The two bars at the top are easier to read: the Grid Reserve bar
  has a gold coin and says "Reserve 11,528 / 40,000", and the energy bar has a blue lightning bolt, a sun or moon for
  the time of day, and says how much energy is stored and what the banks are doing, e.g. "Day — dusk in 0:53 ·
  Energy 1,200 / 10,900 · charging". The Day/Night Cycle is now on by default (issue #136). The
  **main-menu battle** now runs the day/night cycle sped up (dusk half a minute in, a full cycle under two minutes)
  and shows much more of the roster: Arc Pylons, flak and Battery Banks on the Assembly side, a War Factory,
  Materials Refineries with Ore Trucks, an Aerial Fabrication Bay and SAM sites on the Consortium's, each side's
  drone buildings and power on the right side of the faction line; new waves - Assembly drone raids on the
  Consortium's Battery Banks, a disguised Spy walking into an Assembly bank or Solar Array followed by a Strike Drone
  raid, Haulers driving out to collect the Scrap a fight left - and the Assembly rebuilds what it loses, so the
  battle never runs down (issue #137). Spies and Thieves are **invisible at night**: only a Sensor
  Array (8 cells), a Pillbox or Arc Pylon (6) or infantry standing right beside them can see one (issue #138).
  **Saboteur AI is the default bot** - a fresh skirmish adds it and it heads every bot list; "Add bots" still picks at
  random (issue #138). The **main-menu battle** is busier: the Consortium's barracks finally produce (the troopers
  already on the map had held them at their cap all along) and send infantry north, Assembly waves are larger and
  return sooner, and a few tanks join in - at most two a side, from the Consortium's War Factory and an Assembly tank
  column from the north or east. Two Battery Banks no longer stand on top of the Data Center, and a Solar Array and
  a rock no longer overlap their neighbours (issue #139). **The first full online match** has been played, between a
  Windows host and a Mac player over Tailscale; the tester guide now walks through that setup step by step, with a
  connection check to run before joining, what "Unknown error" means, and why a game doesn't show up in the server
  list (the lobby says so: the host's port isn't reachable from the internet). A Mac can't host that way yet - let a
  Windows player host (issue #140). **Clicks land where the mouse pointer points again**: since the new cursor
  art, every click had hit a spot about 9 pixels left of the pointer's tip (twice that on high-resolution screens)
  (issue #142). **A free-for-all of three or more no longer ends at the first defeat** - it
  used to hand every survivor the win the moment one player was knocked out; now the match plays on to the last
  side standing (or a Grid Lockdown). **Battery Banks:** destroying one now wipes all the Reserve it held, not half
  (you still get a quarter of it as cash), and an Engineer can capture one cleanly - its owner loses what it held,
  you get the same quarter, and the bank banks for you from then on. Everyone now hears the Lockdown warning, not
  just the player holding it. **The bots got better:** every one but Easy Grid Broker now attacks your Battery Banks
  as soon as you go into Lockdown (Turtle included); the Assembly's Saboteur actually sends its army now (it waited
  for blackouts only a Spy can cause); bots keep enough cash to keep building factories and new bases while they
  bank; and each bot's name says how hard it is, from "beginner" to "advanced". **Drones hit about three times as
  hard**, and the Assembly's **Wasp Gunship** can finally reload at its own Airfield (issue #141). **Breaking a
  Lockdown now buys real time:** after a raid cancels it, it cannot start again for 45 seconds, even if the owner
  banks straight back to the target - before, it restarted about five seconds later. The bar shows "LOCKDOWN
  RE-ARMING" to the owner and "ENEMY RE-ARMING" to everyone else, with the seconds left (issue #143).
- **beta14**: **Back to plain Grid Reserve by default.** After tester feedback, a fresh skirmish now starts the way
  it did before the Day/Night Cycle: the **Day/Night Cycle is off by default** (tick it in the lobby if you want it;
  the main-menu battle still shows it), and the default bot is **Easy Grid Broker AI** instead of Saboteur AI. Grid
  Reserve stays on. Saboteur AI is still in every bot list, now at the bottom; Grid Broker AI is second (issue #149).
  **The main-menu
  battle actually fights now:** every Assembly unit was ordered to march onto the Consortium Construction Yard's own
  building, which nobody can stand on, so most of them - every trooper its barracks built - stood still all match.
  They now attack open ground in the Consortium base and pour across the valley. The Battery Banks, Sensor Arrays,
  Relays and Wind Turbines on the menu map no longer stand shoulder to shoulder and draw into each other (issue #144).
  The **MCV** is now half again as big as before and clearly the largest vehicle on the field, and its build icon
  shows a green container carrier instead of a grey truck, so it can't be mistaken for the Ore Truck (issue #145).
  **Fixed: a Grid Reserve win now ends the match.** Since the 3+ player fix the opponent was never actually defeated
  - the game carried on, and the loser's units could no longer attack the winner's (no attack cursor, only
  force-fire). If your units ever "stopped attacking" late in a match, the other side had just won on the Reserve
  (issue #146). **Battery Banks are capped under Grid Reserve:** as many as your Reserve target needs, plus four
  spare - 12 in a two-player match with the Day/Night Cycle on. At the cap the build button greys out; lose a bank
  and you can build another. The Reserve bar's tooltip shows how many you have of how many. No cap with Grid Reserve
  off (issue #147). **Fixed: a fully loaded Hauler Drone could get stuck for good beside its Recycling Depot** if
  anything stood on the tile directly below the Depot, where it unloads - a wall or another building, or a tree or
  cliff the Depot had been placed next to. That tile now belongs to the Depot: the placement preview shows it, nothing
  can be built on it, and the Depot can only be placed where it is open ground. The small concrete pad now lies on
  that tile (issue #148).
- **beta15**: the first batch of the roster redesign (issue #150): the **Recycling Depot** is an open scrap bay under a
  gantry crane, the **Smart Grid Relay** a fuel-cell drum with pulsing slits, the **Hydrogen Plant** a hall beside its
  tanks; the **Battery Bank** looks like one huge battery with terminal posts, its gold gauge shows the Reserve that
  bank really holds, and with the Day/Night Cycle on a blue column shows its stored energy (issue #151).
- **beta16**: **only power buildings carry solar panels** now - the Construction Yard, Refinery, War Factory, both
  barracks and the Depot have planted green roofs instead (issue #152); **calmer build-ups**: the foundation first,
  then the walls rising course by course at their real size inside scaffolding, instead of the whole building
  stretching up like a balloon (issue #153); the **Cryptominer**, **Datacenter**, **Resilience Shelter**, **Sensor
  Array** and **Seed Vault** redesigned and animated (issue #154); the **Recon** and **Strike Drones** and the **Hauler
  Drone** drawn from every angle, the Hauler tipping its bin at the Depot, and new **Drone Bay** and **Aerial Fab**
  buildings with the drones parked on them (issue #155).
- **beta17**: the macOS download is back (issue #156); the **Light**, **Medium**, **Heavy** and **Mammoth Tanks** and
  the **Ranger** redrawn - modern, faceted, shaded like the originals so they read on any ground (issue #157).
- **beta10**: a town and one or two hamlets of stock houses, fences, poles and crop fields on the 22
  four-to-six-player maps that had the fewest (issue #131); bots that actually fly their drones and aircraft, and a
  pair of late drones for Easy Grid Broker (issue #132); four new large maps made for the mod - Reclaimed Grid and
  The Commons (temperate, 6 players), Salt Flats Array (desert, 4) and Thaw Line (snow, 4) - from the engine's map
  generator, with villages and the first Scrap fields outside the shellmap (issue #133).
- **beta09**: the War Factory, both barracks and the Tesla Coil, now the Arc Pylon, as Sungrid art drawn to the
  owner's renders, animated: the factory's loading gantry and roller door, the barracks' flags, the pylon's idle
  corona and the bolt that climbs it as it charges (issue #130).
- **beta08**: photographic build-menu cameos for the Mobile Construction Vehicle, the Ore Truck, the Materials
  Refinery, the War Factory, both barracks and the Tesla Coil, cut from the owner's own renders (issue #129).
- **beta07**: the paver aprons taken back to the stock concrete bibs after the first live look (issue #127); the
  Construction Yard and the Refinery on stock-concrete grey instead of white, with windows, louvres, pipes, a
  ladder, a hopper grate and yard clutter (issue #128).
- **beta06**: the sidebar's highlight icons in sun gold and the lobby's Random plaques in the faction plaque style
  (issue #124); team-colour rings on both defence pedestals, rubble for the twelve buildings and defences that used
  to vanish when destroyed, paver aprons under every Sungrid building, and work lights on the Drone Bays and a scrap
  cascade at the Depot while they work (issue #125); the Materials Refinery as Sungrid art, with a running intake
  conveyor, its own wreck and a scene cameo (issue #126).
- **beta05**: after a first live look, the rifleman and the seven renamed-actor cameos back to stock, the derrick
  back on stock colours, the Grid Defense Turret back on its tank shell, and scene cameos for the MCV and the Ore
  Truck (issue #123).
- **beta04**: scenery on the shellmap, Crossfire and Doubles, Scrap piles that read on every ground plus a Scrap
  field on the shellmap, and the Legacy Derrick, Field Clinic and Seed Vault (issue #122).
- **beta03**: the Grid Defense Turret's own bolt and sound, drone rockets, uplink lamps on the drones, drone and
  Hauler wrecks that smoulder instead of burning, the discharge death, and cameos for the renamed stock units
  (issue #120); the first three units of the core roster as Sungrid art - the MCV, the Ore Truck and the rifleman
  (issue #121).
- **beta02**: the window title while loading (issue #117); the name on the load screen and main menu, fake Solar
  Arrays on Sungrid art, the Hauler's Scrap spill, no fireball on the Disruptor Trooper, and the visual-work
  proposals doc (issue #118); the first-impression pass - installer, menu, shellmap, HUD chrome, tips, previews,
  lobby, emblem (issue #119).
- **beta01**: the Sungrid app icons and disk-image background (issue #114), the plain "Sungrid Protocol"
  shortcut and app names (issue #115), and the beta-testing groundwork (issue #116).
- **alpha39**: issues #110–#113 — the Arc Turret and Disruptor Trooper's arc weapon and discharge sounds,
  both defences' pedestals rebuilt as solids, the Grid Defense Turret redrawn, and both defences animated.
- **alpha38**: issue #109 — idle animations across the building roster (turbine, dish, lights,
  grid-strained warnings).
- **alpha37**: issues #106–#108 — every building rebuilt as a 3D solid, a Sungrid Construction Yard, the
  cameo assessment, and greenery on every building.
- **alpha36** (all three platforms — Windows installer, macOS DMG, Linux AppImage): shipped
  issues #102–#105 — the drone crew-removal and auto-fire fix, the Spy fixes at the
  Cryptominer/Datacenter, the "beta ready" definition (roadmap Beta gate), bot Vault raiding plus
  the engine patch it required, the Drone Reserve briefing text rewording, and the Drone Bay /
  Aerial Fab tooltip rewording. This was also the first release where the engine patch was compiled
  *before* being pinned.
- **alpha35**: shipped issues #100 (Wind Turbine 1x1 footprint) and #101 (Smart Grid Relay
  Consortium-only), plus the `fetch-engine.sh` download-failure guard (issue #99) so the alpha34
  regression class can't recur.
- **alpha34**: shipped issues #97 (Hauler Drone round two) and #98 (Datacenter for AI docs/tooltip
  fix). Shipped **without** a Windows installer because its packaging job hit a transient engine
  download blip that the old `fetch-engine.sh` masked as success — issue #99's guard addresses the
  root cause; the installer gap itself needed its job re-run.

For every release's package list and notes, see the
[Releases](https://github.com/richardkfm/sungrid-protocol/releases) page — that's the authoritative
per-version record.

## Phase 1 — Baseline playable shell

- Replaced the OpenRA Mod SDK's placeholder example content in `mods/sungrid` with real gameplay forked from `mods/ra` (pinned engine commit `bf4102a`): the full Red Alert ruleset (structures, vehicles, infantry, aircraft, ships, weapons, AI), classic sprite/audio formats, and 75 real maps (a main-menu shellmap plus 74 multiplayer/skirmish maps).
- The mod still identifies itself as "Sungrid Protocol" in the title bar and OpenRA mod chooser; only the gameplay data underneath is (for now) unmodified Red Alert content, running under the `sungrid` mod id instead of `ra`.
- No new buildings, mechanics, or art — this phase is plumbing, not content. Solarpunk reskinning starts in Phase 2.

## Phase 2 — First solarpunk content layer

- Added the first solarpunk economy buildings: **Solar Array** and **Advanced Solar Array** (power), and the **Battery Bank** (storage), plus first-pass renames of the core economy buildings to fit the fiction (issue #4).
- Added the **Recycling Depot** (issue #5). It shipped here as a reflavored cash-trickler; its real salvage mechanic — a separate `Scrap` resource, the **Hauler Drone** (`SGHAU`) that collects it, and the Depot's refinery/dock rework — landed later as a dedicated design pass.

## Phase 3 — Grid Reserve economic victory mode

- Implemented the **Grid Reserve** mode: Vaults (Battery Banks) bank Credits into a per-player Reserve, reaching the map's Reserve target starts a 90-second **Grid Lockdown**, and holding it wins the match without destroying anyone (issues #6, #7). Destruction victory is untouched and always available.
- Added the HUD side of the mode: per-player Reserve bars, the Lockdown state, and a minimap beacon that reveals a player once they pass 50% of target (issue #8).
- Deposits are irreversible: destroying a Vault drains half its holdings from the owner's Reserve and pays a quarter of them to the attacker; selling a Vault forfeits its holdings entirely, so you can't launder Reserve back into cash.
- **Fixed:** Vaults drained Credits into Reserve in every match, whether or not the lobby checkbox was on — only the HUD/win-condition side actually read the toggle (issue #37).
- **Grid Reserve is now on by default** in the lobby, with destruction victory fully intact regardless (issue #39). A one-time, non-blocking in-match popup explains the core rules at match start so nobody is dropped into the mode with no explanation.
- **Fixed:** the Lockdown countdown was announced once and then invisible for the rest of the 90-second hold. The Reserve bar now shows a live `GRID LOCKDOWN — Ns` countdown for the duration, reverting on win or cancel (issue #76).

### Grid Reserve balance

- **Vaults no longer bankrupt their owner.** Deposits used to take every Credit the instant it arrived, so anyone with a Vault still filling literally could not spend — "save only," not spend-vs-save. Vaults now bank only the surplus above a 3000-Credit spendable floor (`MinimumOperatingBalance`), and the deposit rate was cut from 30 Credits/tick (~750/sec per Vault) to 10 (issue #68).
- **Vaults no longer bank past the target.** Spare Vault capacity is meant to be raid redundancy, not a buffer — banking past target made a Lockdown effectively unbreakable, since kills came off the surplus instead of off the target. A new ceiling caps the owner's *total* Reserve at 100% of target, re-checked every tick, so a successful raid re-opens banking and the leader has to earn the Lockdown back (issue #69).
- **Banking slowed further so raiding is real counterplay** (issue #75). At the previous rate a single Vault capped in ~32 seconds and several fill in parallel, so a Grid Reserve win could land ~15 minutes in with no fighting at all. The rate is now 3 Credits/tick (~75/sec per Vault, ~107 seconds to fill one), which leaves an attentive opponent several real-time minutes between the beacon reveal and Lockdown to scout, redirect, and break the countdown.

### AI opponents

- **Bots can play Grid Reserve at all** (issue #67). Nothing in the bot stack knew the mode existed, so bots only ever built one or two Vaults by accident and every AI match quietly collapsed back to destruction victory. A new bot module sizes the Vault count off the actual Reserve target, banks harder when an opponent passes the reveal threshold, and stops buying Vaults when an opponent is already holding Lockdown. All four stock personalities get it; bots are unchanged when the mode is off.
- Added a fifth lobby personality, **Grid Broker AI** — the same Normal AI in the ground war, but it over-builds Vault capacity and never concedes an opponent's Lockdown.
- Added a sixth, **Easy Grid Broker AI**, as a genuine beginner opponent (issue #69): its own smaller base builder, hard unit caps, a flat 25-unit attack force with a rebuilding gap, half the opening harvesters, no expansion, no support powers, and a Reserve economy that banks late.
- **Easy Grid Broker AI's ground war eased further** (issue #82). Its single-base design was never the problem — it doesn't expand, as intended — but its first attack wave arrived at full strength before a new player had even finished their first War Factory. Its own War Factory is now delayed like its other buildings, its attack force shrank from a flat 25 units to 16 with a longer rebuilding gap between pushes, and its total army cap dropped from ~43 to ~30 units so a single push is no longer most of its standing force.
- **Fixed:** a Consortium-side Easy Grid Broker AI had no anti-air structure at all — its `DefenseTypes` list had `sam` (the Assembly-only anti-air site) but not `agun` (its Consortium equivalent), so it could never build any defense against enemy aircraft or drones. Every other personality already listed both (issue #83).
- **Swapped which side builds `AA Gun` vs `SAM Site`** (issue #84): `AA Gun` (`AGUN`) now requires the Assembly tech tree and `SAM Site` (`SAM`) now requires Consortium's, reversed from stock RA's original pairing — the heavier flak cannon reads as Assembly, the guided missile as Consortium. Cost, HP, and weapon are unchanged on both; only which faction can build which moved.
- **Easy Grid Broker AI eased further still** (issue #85): its War Factory delay grew (3000→5000 ticks) and its first Battery Bank now starts banking Credits even later (`StartDelayTicks` 15000→18000), on top of issue #82's earlier ground-war ease.
- **Fixed:** Grid Reserve bots banked themselves into paralysis — pinned at zero cash, they built no defenses and no army for the whole match (issue #68). Bots now build a base and an army before banking at all, and add the next Vault only when the standing ones are ~80% full.
- **Fixed:** the Grid Lockdown countdown never showed on the observer scoreboard, only on the local player's own HUD bar (issue #92) — an observer, or a player who dropped to spectating, had no on-screen way to see the one timer that decides the match. Both widgets now show the same "GRID LOCKDOWN — Ns" countdown.
- **Grid Reserve targets raised — AI opponents were reaching Lockdown too soon** (issue #93): `BaseTargetPerPlayer` raised from 15000 to 20000 (+33%), the single constant every player's and bot's Reserve target is computed from.
- **Easy Grid Broker AI can now expand, just later than everyone else** (issue #94): it was permanently single-base since issue #69; it can now build one additional Construction Yard, but only once it is sitting on real spare cash (`BuildAdditionalMCVCashAmount` 12000, well above the engine default every other personality uses), so the second base still lands well after its already-delayed opening build.
- **Fixed:** an actively-playing local player had no on-screen sign that an *opponent* was holding Grid Lockdown, only their own countdown or the observer scoreboard (issue #95) — the one-time start broadcast was the only signal, easy to miss mid-fight. The HUD now warns "ENEMY LOCKDOWN — Ns" when someone else is in the hold.
- **Easy Grid Broker AI eased again — its second base and War Factory were still too fast** (issue #96): War Factory delay raised 5000→7000 ticks, and the second-base cash threshold from issue #94 raised 12000→25000.

## Phase 4 — Balance, CI, and release packaging

- **Energy economy rebalance and faction power identity** (issue #26): the Advanced Solar Array is a real tradeoff rather than a strict upgrade, the Cryptominer and Datacenter for AI now genuinely interact with power state (reduced output when the grid is strained instead of silently zeroing), and each side got its own power line — **Wind Turbine Array** and **Hydrogen Plant**. The neutral Bio-Research Lab's `Zombie`/`Ant` B-movie units were replaced with tone-appropriate content.
- Gave the Datacenter for AI and Drone Bay real tech-tree and logistics identity instead of being cosmetic (issue #22), made the Recon Drone an actual flying unit rather than a wheeled vehicle (issue #23), and armed both drones with faction-specific, balanced loadouts (issue #24).
- **Fixed:** the Grid Defense Turret shared the standard Turret's weapon, and the Hind was disabled dead content (issue #32).
- **CI turned out never to have run.** A docs PR that happened to touch non-markdown files triggered the first real CI run in the repo's history and immediately found 4 latent analyzer errors in the Grid Reserve code plus 45 rules/map validation errors — dangling references to the removed Flame Infantry and wrong prerequisites on two Phase 5 buildings — all fixed in the same pass (issue #19).
- **Re-pinned the engine** to a commit fixing a compile-time ambiguity that broke builds under some .NET 8 SDK patch versions, verified on real CI runs on Linux and Windows (issue #20).
- **Windows installers fixed** — twice. First a missing multiarch dependency broke version-stamping (issue #21), then the real underlying cause turned out to be the version string itself (issue #23), confirmed on a real release tag.
- **macOS builds fixed** — also twice. Every release through alpha8 shipped without a macOS package because the job was pinned to a runner image GitHub retired, so it queued forever and was auto-cancelled after 24h (issue #29). Once it could actually run, it failed on packaging steps referencing engine files the pinned engine doesn't have (issue #30).
- **alpha17 is the first release in the repo's history where all three platform jobs — Linux AppImages, Windows installers, and the macOS disk image — succeeded in the same run.**

## Phase 5 — Expanded roster

- Added the remaining building roster: **Cryptominer, Datacenter for AI, Drone Bay, Grid Defense Turret, Smart Grid Relay, Resilience Shelter, Sensor Array** (issue #11).
- First custom art pass on the Solar Array — the mod's namesake building, until then still the unmodified stock RA power plant (issue #12).
- **Fixed by the first real local playtest** (things CI could never catch): an invalid attribute, an actor-id collision that broke rules loading, a nonexistent server-trait class, and a missing sprite icon sequence.
- **Fixed:** the Hauler Drone's harvest sequence crashed the game on load (issue #35).

## Phase 6 — World & UI visual identity

- **Original UI chrome** (issue #41, superseding the earlier recolor pass in #13): the dialog frame, sidebar, loading screens, and mod icons are generated from scratch in the locked palette with zero stock-derived pixels, around a redesigned sun-over-horizon-in-hex emblem, with Consortium-gold and Assembly-green faction accents. Existing widget geometry is unchanged.
- **Terrain reskin for all three tilesets** (issue #18) — temperate, snow, and desert now use mod-owned palettes shifting the dominant tan/dirt band toward the project's green while preserving ore glints, water, and rock/road grays. Desert needed a brightness cutoff so bright dune sand stays sand.
- **Original cursors** (issue #49), replacing the earlier palette-tint-only pass.
- **Main menu cleanup** (issue #49): the mod now owns its menu layout, dropping the stock "Battlefield News" feed (which pulls upstream OpenRA release announcements) and the OpenRA forum-account prompt.
- **Original main-menu music** (issue #49) — a synthesized ambient loop replacing stock RA's intro track.
- **Faction badges and logos.** The radar placeholder rendered the same gold badge for both sides despite per-faction plumbing already existing (issue #51); then each faction got a genuinely distinct mark rather than a recolor — the Consortium's **Citadel Seal** (fortress hex, spokes converging on a vault core) and the Assembly's **Swarm Rig** (three uneven nodes in a peer mesh, no hub), grounded in the centralized-vs-decentralized axis in the design docs (issue #52). Those marks then replaced the stock Allied eagle and Soviet hammer-and-sickle still showing in the lobby faction picker (issue #56).
- **Sidebar polish:** removed a decorative rectangle baked into the money-bin art that rendered as a stray gold box next to the live cash readout (issue #50), and softened the hard-edged panel borders that made existing stock RA panel-width differences read as a glitch (issues #51, #53).
- **Build-menu cameos.** Sungrid-original cameos got baked-in name labels to match the ported stock ones (issue #44), were replaced with photographic "real-style" crops from concept renders (issue #45), had their labels harmonized to single-line white to match the stock cameos beside them (issue #46), and picked up the Recycling Depot cameo the pass had missed (issue #47).
- **Fixed:** the chrome redesign initially emptied the build menu — an opaque overlay hid every production icon (issue #42) — and cameos were variously hidden, crowded, or shifted up by leftover fixes and a world-sprite offset leaking into the icon sequence (issues #61, #62, #63).
- Terrain scenery (issue #122): six Sungrid decorations - a ground-mounted solar array, a salvage pile (drive a
  tank over it and it leaves Scrap), a vine-grown pylon stump, a rain tank, a bike shelter and a rewilded planter -
  placed by hand on the Desert Shellmap, Crossfire and Doubles. Scrap piles were redrawn so they read on green, snow
  and sand alike (lit plates spread over the tile, a green cable on every pile), and the shellmap has the first
  painted Scrap field, next to its eastern Recycling Depot. The Oil Derrick is the **Legacy Derrick** (same
  structure; its rust-shifted colours were dropped again in issue #123 after a live look showed them reading as
  the desert derrick), the Hospital is the **Field Clinic** and the Containment Ruins are the **Seed Vault**, both
  with new art; what they do is unchanged.

## Phase 7 — Unit & audio identity (first wave only)

- Renamed three faction-general units away from 90s C&C vocabulary: V2 Rocket Launcher → **Surge Rocket Launcher**, MAD Tank → **Tremor Tank**, Spy Plane → **Recon Plane** (issue #27). Deliberately capped as a first wave; sub-faction special units were left alone as a larger creative decision.
- The effects half of the unit pass (issue #120): the Grid Defense Turret fires a green-gold bolt with its own
  report, bloom and scorching impact instead of a tank shell (**reversed in issue #123** - it reads better as a
  heavy anti-tank gun, so the shell, fireball and cannon report are back; its stats never changed); drone rockets are a slim white rocket with a cold
  exhaust; each drone shows a lamp for its uplink state (green / amber / red for no power); shot-down drones fall as
  wrecks with the rotors stopped and hit the ground in sparks and dust, the Hauler's wreck smoulders instead of
  burning (electrical wrecks don't burn; buildings still do); soldiers killed by an arc weapon die in a white-green
  discharge; and the Surge Rocket Launcher, Tremor Tank, Materials Refinery, both Barracks and both Tech Centers
  have build-menu cameos that no longer say V2 ROCKET, MAD TANK, ORE REFINERY or the Allied/Soviet names.
  **Reversed in issue #123:** those seven cameos are stock again - a cameo changes only when the unit or
  building itself does, so they will follow their actors' own art passes.
- The core roster, tier 1 (issue #121): the MCV (a flatbed carrying the folded Construction Yard), the Ore Truck
  (a tracked collector whose hopper heap shows how full it is, with harvest, dock and unload animations) and the
  rifleman (on the Disruptor Trooper's figure, with a carbine) are Sungrid art, with their wrecks and cameos. The
  tanks, Jeep, APC and artillery are next; voices, announcer and in-game music are **not started**.
  **Issue #123:** the rifleman is back on the stock sprite; the MCV and Ore Truck stay, and their cameos now
  show the vehicle in a scene (sky, ground, shadow) instead of on a flat panel.

## Art passes over the Sungrid-original roster

- **First dedicated art** for every Sungrid-original building and unit that had been reusing an unrelated actor's sprite (issue #34), fixing a real silhouette collision where two buildings rendered identically to the SAM Site. The Hauler Drone initially kept the Ore Truck chassis and then got its own, once it was clear an unarmed drone indistinguishable from an idle Ore Truck reads as a bug.
- **Quality pass over the whole programmatic set** (issue #40): supersampled rendering, consistent key lighting, readability outlines, and genuinely distinct damaged frames (the first pass had every building's damaged frame pixel-identical to its idle one).
- **Team colors** (issue #43): the roster switched from truecolor to indexed sprites on the stock RA player palette, so the gold "grid-live" accent now recolors to each player's team color like the ported stock buildings, instead of a fixed gold that ignored ownership.
- **Arc Turret and Disruptor Trooper** stopped looking like the Flame Tower and Flame Infantry they replaced (issue #36) — the earlier rename kept the original chassis art on a call that turned out to be the same identity mistake.
- **Redesign package, first building** (issue #150): the Battery Bank is now a white battery container with a solar lid, a turning roof fan and a much larger team-coloured charge gauge on its lit side, so you can read how full an opponent's bank is. It is the first of a roster-wide redesign done in batches of five. In the same batch: the **Recycling Depot** is an open scrap bay under a gantry crane in your team colour, whose magnet lifts plates off a heap that grows as the Depot fills; the **Smart Grid Relay** is an armoured fuel-cell drum with pulsing core slits; and the **Hydrogen Plant** keeps its two tanks, gains an electrolyser hall with a solar roof, and finally moves (pipe lights, a turning pump, vapour, a blinking lamp). The Wind Turbine stays as it was.
- **Battery Bank, second pass** (issue #151): it now looks like one huge battery - ribbed casing, dark lid, two terminal posts, no solar panel. The gold gauge shows the Reserve that bank really holds (it used to follow your ore storage), and with Day/Night on a blue column beside it shows the stored energy.
- **No more solar panels where nothing makes solar power** (issue #152): the Construction Yard, Materials Refinery, War Factory, both Barracks and the Recycling Depot have planted green roofs instead, and most of them a tree beside them; the Field Clinic's panel is a herb garden. Only the Solar Arrays and the Hydrogen Plant carry panels now, so a panel always means a power building.
- **Calmer build-ups** (issue #153): a building under construction no longer stretches up out of the ground like a balloon. The foundation appears first, then the walls rise course by course at their real size, with scaffolding around the part still going up.
- **Tech buildings redesigned** (issue #154): the **Cryptominer** is three stacked shipping containers full of rigs with turning fans; the **Datacenter** is a glass-fronted campus with a green roof and two cooling towers that vent; the **Resilience Shelter** is a concrete bunker dug into an earth mound, with blast doors and a pulsing emitter; the **Sensor Array** is a lattice mast with a sweeping flat radar panel; the **Seed Vault** is an entrance set into a grassy hillside, its door slit glowing softly.
- **Drones and drone bays redesigned** (issue #155): the **Recon Drone** is a scrappy quadcopter of bare struts with guarded rotors, a camera and two rocket tubes; the **Strike Drone** a clean gunship with four ducted fans and rocket pods. Both, and the **Hauler Drone**, are now drawn from every angle instead of one picture turned flat, so they look right whichever way they fly or drive. The Hauler is a six-wheel rover whose bin fills with scrap and tips it out at the Depot. The **Drone Bay** is a landing pad raised on scaffolding beside a patched workshop; the **Aerial Fabrication Bay** a hangar with its roof rolled back and a gantry that works over a Strike Drone.
- **Modern tanks and Ranger** (issue #157): the **Light**, **Medium**, **Heavy** and **Mammoth Tanks** and the **Ranger** are new: angular, faceted armour, a remote gun on every turret roof, a sensor mast and white running lights across the nose. The Consortium's are sleek, with a solar strip on the deck, and the Ranger is now a closed armoured scout car; the Assembly's are heavier, with add-on armour blocks, a slat cage over the engine, twin guns and, on the Mammoth, angular missile pods. They are shaded like the original sprites, with the owner's colour over the whole vehicle and a dark lower edge, so they read on sand, grass, snow and dark ground alike. Build-menu pictures stay as they were.
- **APC, Artillery and Surge Rocket Launcher** (issue #158), in the same style with softer edges: the **APC** is a wide, low wedge-nosed carrier with armour blocks on its flanks and a gun on the roof; the **Artillery** a low tracked chassis with a long gun raised over the front and recoil spades at the back; the **Surge Rocket Launcher** a six-wheel truck with a grey armoured cab and one big white missile with a violet warhead on its launch rail - an empty rail when it has fired. The Artillery and the Launcher are bigger than before, and their selection boxes grew with them.
- **Volumetric in-world sprites**, three batches, covering the whole roster (issues #48, #58, #73): flat front-elevation shapes replaced with genuine volume at the game's overhead camera angle.
- **Rebuilt as real pixel art, not rotated drawings** (issues #64, #65, #66): the Disruptor Trooper's eight facings had been one side-view image spun around, so the trooper appeared lying on his side in seven of eight directions, and he stood half again as tall as every stock infantryman with his boots clipped off the frame. The Grid Defense Turret had the same construction bug — the whole drum and its shading rotated with the barrel, so the mount visibly orbited while tracking. Both were rebuilt as genuine per-facing views with real ground shadows. The Arc Turret's emitter head was then split into its own rotating turret sprite, so the Arc Turret visibly points at what it is shooting (issue #66).
- **Sprites that described the wrong mechanic** (issues #70, #71): the Grid Reserve Vault still rendered stock RA's rusty ore silo filling with ore — for the building whose entire job is banking Credits as grid capacity — and is now a containerized battery energy storage system with a readable charge level. The Recycling Depot still rendered an oil pumpjack, and the Smart Grid Relay depicted a cluster-pooling mechanic that was explicitly descoped and never shipped; both were redrawn.
- **Build-ups, rubble, and husks** (issue #74): almost no Sungrid building had a construction animation (they popped in fully formed) or its own death rubble, and the Hauler Drone died into the Ore Truck wreck — undoing the point of giving it a chassis of its own. 21 new sprite sheets fixed all three.
- **Fixed:** a shadow helper was punching a transparent hole through the sprite it was drawn on, on every affected sheet (issue #72).
- **Scale and subject pass** (issue #80), from four playtest reads:
  - **Both drones are much smaller.** A Recon or Strike Drone used to be drawn bigger than the Hauler Drone and nearly twice the height of an infantryman — on screen it read as a gunship, not a scout you buy for 350 credits. Both are now about the size of a trooper, redrawn at that scale rather than shrunk.
  - **Drones no longer fly wearing two sets of rotors.** Each drone's sprite bakes its own four rotors *and* mounted a stock Red Alert helicopter rotor disc on top — by the end wider than the whole drone. The stock discs are gone; the cost is that drones no longer have a spinning-rotor animation in flight.
  - **The Hauler Drone is a scrap rover again.** It had drifted into a smooth grey pod with a green panel on the back (the "vacuum cleaner" read) and is redrawn as the six-wheeled salvage rover from the project's own concept render: ploughed prow, open bed, and a bed you can actually see the scrap piled in — full, half and empty now read from the load itself rather than from a level bar. Its wreck was redrawn to match.
  - **The Recycling Depot is an open bay, not a box.** It shared the Battery Bank's shape — a closed cabinet with a lit gauge on the front — so the two read as the same building. It is now a canopy on posts with the scrap heap piled underneath in the open and the shredder off to one end.
  - **The Aerial Fabrication Bay is a hangar, not a bunker.** The dark barrel vault with a black arched mouth read as a kiln; it is now a light steel space frame under a field of solar panels, open on all sides, with an airframe being built on the apron underneath.
- **Drone rotors turn again** (issue #81), and this time they are the drone's own rotors rather than a stock helicopter disc bolted on top: each drone sheet now carries four rotor-spin frames per facing, so the blades sweep while the airframe flies — and because the spin is part of the body sprite, it shows in the drone's ground shadow too. Drones have always had that shadow, inherited from the same trait every other aircraft uses; what shrank it was the size fix, not a missing shadow.

## Ongoing — tone, naming, and content fixes

- Replaced Flame Infantry (`E4`) and the Flame Tower (`FTUR`) with the **Disruptor Trooper** (`DISR`) and the **Arc Turret** (`ARCT`) — a tone call that immolation weapons don't fit the project (issue #14). Same cost, stats, and tech-tier slot; only the weapon changed, from fire to a grid-current disruptor with equivalent damage. Three later passes caught references the first sweep missed: a shellmap paratrooper table, an APC drop (issue #25), and a shellmap Lua script (issue #28).
- Renamed the two playable sides: **Allies → The Consortium**, **Soviet → The Assembly** (issue #15).
- Renamed the real-world-coded sub-factions and corrected their flags: Ukraine → **Iran** (issue #54); England, France, Germany, and Russia renamed (issue #55), then corrected on request to **Greece** (England's slot), **USA** (France's slot), and **China** (Russia's slot), each flying its real flag instead of inherited stock art (issue #57); Germany reverted to plain Germany (issue #59). "British Spy" became "Auditor." All of these are display-text and flag changes only — no rules, AI, or actor-id changes.
- First-boot menu/intro pass (issue #16): fixed a regression where the main-menu shellmap still placed the removed Flame Tower in six spots, replaced the window/taskbar/mod-chooser icon (a literal stock Soviet star and hammer-and-sickle) with the project emblem, and reworded two off-theme loading-screen tips.

## Building system — tech-tree and bot-support fix pass

An audit of the whole building roster (issue #77) started from one question: *why would I build a Drone
Bay if I can only build drones after building the AI Data Center?* The answer was that you wouldn't —
and the audit found eleven more problems of the same shape. Issue #78 fixes all of them.

- **Drone Bays are now where drones are built.** Both bays used to share the Helipad's production type,
  so Strike Drones actually rolled out of the Helipad and Recon Drones out of the Airfield — you could
  destroy a bay without interrupting a single drone. The bays now have their own production type and are
  the only structures that can build drones.
- **Drones no longer need the Datacenter for AI.** Bay and drone now sit at the same tech tier, gated on
  the bay alone: build a Drone Bay, get drones. Previously the bay unlocked a whole tier early, so in a
  Medium-tech lobby it could produce literally nothing while still opening an empty Aircraft tab. The
  Datacenter still gates the three superweapons, which is what it was given that job for.
- **Cryptominer, Datacenter for AI and Resilience Shelter now need a Tech Center**, as their descriptions
  have said since Phase 5. In particular the Cryptominer's ~1,350 credits/minute was reachable two cheap
  buildings from a Construction Yard with no military structure built at all.
- **The Sensor Array is now the detection building.** It used to cost 800 credits for +2 detection range
  over the Datacenter, which the same tech path already required. The Datacenter loses cloak detection,
  the Sensor Array becomes the only structure that spots cloaked units away from a base defense, and it
  drops to radar tier so it arrives when scouting actually matters.
- **The Smart Grid Relay counts as a power source.** It was the only power building that didn't, so a base
  kept alive entirely on Relays couldn't rebuild a Refinery, Barracks, Naval Yard, Depot — or another Relay.
- **The Smart Grid Relay's tooltip now says what it's for** (issue #79). At 400 credits for +60 power it
  reads as the worst deal in the roster with nothing to explain why — it's actually the one power source
  that survives a Spy blackout and doesn't lose output as it takes damage, and the description now says so.
- **Ore Trucks can no longer unload at a Recycling Depot.** A 600-credit Depot was a working substitute for
  the 1400-credit Refinery. Haulers deliver Scrap to Depots, Ore Trucks deliver Ore to Refineries.
- **Build menus read correctly.** The Grid Defense Turret moved out of the tail of the Defense tab (it sat
  *after* all three superweapons) into the turret block, and the Consortium's Aerial Fabrication Bay now
  occupies the same slot as the Assembly's Drone Bay, so the two faction tabs are exact mirrors.
- **The AI plays the Sungrid roster.** Until now no bot ever built a Wind Turbine Array, Hydrogen Plant,
  Smart Grid Relay, Recycling Depot, Cryptominer, Datacenter, Sensor Array, Resilience Shelter, Grid
  Defense Turret or either Drone Bay — every bot match silently played the stock Red Alert tech tree, and
  bot squads didn't even recognise a Grid Defense Turret as enemy defense. All five personalities now
  build, defend and target the roster, and build drones. **Side effect worth knowing:** because all three
  superweapons were given a Datacenter prerequisite and no bot built one, *no bot has been able to finish
  a superweapon* since that change. They can again. One knock-on caught and fixed in the same pass:
  bots that build Recycling Depots get the free Hauler Drone that comes with one, and the squad
  manager would have sent that unarmed hauler along on attacks — it's now excluded from attack
  squads the same way Ore Trucks are.

Not verified in a live client, per the standing blocker below. Two things specifically want a playtest:
whether medium-tier drones are priced right against the 1500-credit helicopters they now share a tier
with, and whether the new bot build fractions produce a sensible opening.

## Hauler Drone follow-up: art, wreck salvage, speed (issue #86)

Direct player feedback on the Hauler Drone, three separate fixes:

- **Sharper art.** The bed-rim team-color trim was two short corner nubs that a full load of scrap
  could visually swallow — now full-length rails down each flank, so ownership reads at a glance
  regardless of load state. Wheels and hull highlights got a touch more contrast against the busy
  scrap texture.
- **Destroyed units now leave collectible Scrap.** This is the "death-triggered wreck salvage" idea
  from the Recycling Depot's original design (issue #5), revisited now that it's a direct request —
  it needed genuinely new engine-level code, which is why it didn't ship the first time. Any ground
  unit (both factions, not just Sungrid-original ones) now drops a small amount of Scrap where it
  dies, which an idle Hauler Drone collects the same way it collects map-painted Scrap. A dropped
  pile decays after 150 seconds if nobody collects it, so a contested chokepoint can't slowly turn
  into a permanent farmable resource node — battlefield debris is a temporary bonus, not new economy.
- **Faster, so it survives harassment better.** Speed 72 → 100 — it was matched to the Ore Truck's
  speed despite having under half its HP and lighter armor. Still slower than dedicated raiders, so
  it's still a legitimate harassment target, just no longer an automatic loss the moment anything
  catches it.
- **Fixed a real crash (issue #87):** the very first time a unit died in an actual match, the game
  crashed with `Tileset 'TEMPERAT' lacks terrain type 'Scrap'`. The Scrap resource had referenced a
  terrain type that was never actually defined in any tileset — a gap that existed since Scrap was
  first added (issue #5) and stayed invisible only because no map ever had Scrap painted on it until
  now. All four tilesets now define it, matching how Ore and Gems have always worked.
- **Restored the Hauler Drone's build-menu cameo (issue #88).** The art regen above accidentally
  overwrote the nicer photographic cameo with the flatter placeholder icon the art generator falls
  back to — the photo cameo pass just needed to be re-run afterward. Back to the version players
  already knew, confirmed byte-identical to what shipped before this whole follow-up started.
- **Fixed dropped Scrap not getting collected (issue #89).** The Hauler Drone's automatic resource
  search was inherited from the Ore Truck's tuning, which searches close to the Recycling Depot —
  reasonable for Ore, which sits near a Refinery on purpose, but wrong for Scrap, which drops
  wherever a unit dies in combat, usually well away from base. Its search radius is now wide enough
  to reach a typical battlefield instead of just the Depot's doorstep. A second report from the same
  feedback — units continuing to fire on Scrap piles — is still being investigated; the resource
  itself and the wreck sitting on it were both checked and neither should be attackable, so this
  needs more detail from a live match before it can be fixed.
- **Found and fixed the drones-still-firing-on-wrecks bug (issue #90) — engine-level, not a rules
  change.** Turned out to be specifically the drones (Hover-type attackers): once they kill something,
  they kept closing in on and hovering over the empty spot where it died instead of disengaging,
  because the fallback position they fall back to when a target dies is always treated as "still
  there" by the engine's own target-validity check. That let them linger right on top of a fresh kill
  and keep finding other things to shoot at nearby, which is what looked like continued fire on the
  wreck itself. Fixed in the pinned engine build (`ENGINE_VERSION` bumped) — this is the mod's first
  engine-level patch since the original build-compatibility fix from issue #20.
- **Gave Scrap its own art (issue #91).** Player feedback: "a destroyed enemy tank turns into ore" —
  and it genuinely did, visually. Scrap's four resource-pile stages had been aliased straight to Ore's
  own sprite files since Scrap was first added, which had zero effect until Scrap started actually
  appearing on the battlefield. Scrap now renders as its own thing: a heap of salvaged plate metal,
  a pipe, and a gear, distinct from Ore's gold nuggets and Gems' purple crystals.

## Hauler Drone, round two: fast enough to leave, late enough not to arrive mid-fight (issue #97)

Follow-up to the feedback above — "make hauler drone even faster, I can see it working but it's always
coming directly into combat and gets destroyed too quickly. Maybe there is a chance we delay it going
after scraps too?"

The speed half was straightforward. The "walks into combat" half turned out to be structural, and
worth explaining, because the two earlier fixes each quietly made it worse: dropped Scrap appears at
the cell where something died — which is *by definition* wherever the fighting is — and issue #89 then
widened the Hauler's search radius so it could actually reach those drops. Correct on its own terms,
but between them they added up to the game paying you to drive an unarmed, lightly armored drone into
every engagement the moment it started.

- **Faster again: speed 100 → 128.** Issue #86's bump wasn't enough. It now matches an APC or a Stealth
  Tank, which means nothing with a turret and treads catches it any more. A Ranger (164) is still
  faster on purpose — harassing the Hauler while it's out collecting is meant to be a real counter, not
  a fixed cost. Near one of your own Drone Bays the existing speed aura takes it to 147, still short of
  a Ranger.
- **It now repairs itself between trips**, the same way an Ore Truck always has. The Hauler simply never
  had this, which looks like an oversight rather than a decision — the frailer of the two collectors was
  the one that couldn't heal. It only kicks in below half health and only after 20 seconds without
  taking a hit, so it patches up a drone that got away and does nothing at all for one under fire.
- **Scrap now takes 30 seconds to appear after a kill.** The wreckage is there; the salvage isn't
  collectible yet. Because the resource genuinely doesn't exist during that window, the Hauler cannot
  see it and won't set off toward it, so short skirmishes have usually resolved before anything draws it
  out. The 150-second decay timer starts when the Scrap appears rather than when the unit died, so this
  costs you no collection time — a pile is now live for the same 150 seconds it always was.

Straight talk about what this doesn't fix: 30 seconds is enough to sit out a skirmish, not a sustained
push. During a long fight over one position, the Scrap will still land while the shooting is going on
and the Hauler will still drive into it. Fixing *that* means teaching the drone to avoid cells near
known enemies, which is engine-side work — worth doing if this is still the complaint after a playtest,
but deliberately not attempted as a third round of number-tuning.

## Datacenter for AI: documentation and tooltip corrected (issue #98)

Prompted by a player asking a plain question — what is this building actually capable of? — which was
harder to answer than it should have been, because three places described a building that no longer
exists. No gameplay change; the rules were right and the text was wrong.

- Its tooltip claimed income "stops outright under critical power". It doesn't — it drops from 20 to 8
  per tick when the grid is strained and stays there, at Low *and* Critical power. Reworded to say what
  it does.
- Two design docs still credited it with detecting cloaked units. That moved to the Sensor Array a while
  back (issue #77), and `docs/BUILDINGS.md` was actually contradicting itself inside a single paragraph.
  Both corrected.

For the record, since it wasn't written down clearly anywhere: the Datacenter does exactly four things —
a small passive income (about a fifth of a Cryptominer's, for nearly the same power draw), wide static
vision, a −140 power draw, and gating the three superweapons (Missile Silo, Iron Curtain, Chronosphere).
That last one is a hard requirement, so losing the Datacenter re-locks all three. If you aren't going for
a superweapon, it is a poor purchase.

## Release packaging: alpha34's missing Windows installer (issue #99)

The alpha34 release went out with only the Linux AppImage and the macOS DMG. **The gameplay changes in that
release did not cause this** — they touched no packaging, build or workflow file at all. What failed was the
Windows job's download of the pinned engine, which returned something that wasn't a zip while the Linux and
macOS jobs, fetching the same URL at the same moment, both succeeded. In other words: a transient network blip.

A blip should cost a retry, not a release. The reason it cost a release is that `fetch-engine.sh` had no error
handling after the download: `curl` was invoked without the flag that makes HTTP errors count as failures, so
an error page was saved as `engine.zip` and the script carried on — unpacking nothing, deleting the evidence,
and finally reporting **success**. That last part is why the build system's own "unable to continue without
engine files" safety net never fired; the failure surfaced a step later as an unrelated-looking error about a
missing make target, which is why the log gave no hint that a download was at fault.

The script now fails on HTTP errors, retries up to four times with a backoff, verifies the archive really is a
zip before trusting it, checks every unpacking step, and stops claiming success when it hasn't succeeded. A
failed fetch now says so in plain terms and names the URL it couldn't get.

This protects releases from alpha35 onward. Getting alpha34's Windows installer published needs its packaging
job re-run.

## Wind Turbines take a quarter of the space (issue #100)

A Wind Turbine Array used to occupy the same 2x2 block of your base as a Solar Array, while supplying less
power - so the "cheap, spread-out, decentralised" building it is meant to be cost exactly as much room as the
big plant it was supposed to be an alternative to. Earlier passes had cut its price and left it there, which
never addressed the actual complaint.

**A turbine now stands on a single cell.** Same 250 Credits, same +70 power, same fragility - but four
turbines now fit where one Solar Array stood, and they slot into gaps, base corners and space behind walls
that a 2x2 building simply cannot use. Per cell that is 70 power against a Solar Array's 25. What you pay for
the density is what you already paid: the lowest hit points of any power building, output that drops as the
turbine takes damage, and vulnerability to an infiltration blackout.

The sprite is redrawn to match - it used to be two turbines sharing one plinth, drawn to fill the four cells
it held. It is now a single mast, and the "Array" is the several you plant around your base.

Also answered, in `docs/ENERGY_BALANCE.md`: no, this does not make the Smart Grid Relay pointless. The
Consortium cannot build turbines at all, so the Relay stays its only compact and only blackout-proof power;
for the Assembly the Relay is now the durable option on the same footprint rather than the only small one.

## The Smart Grid Relay is now Consortium-only (issue #101)

A direct consequence of the turbine change above. The Relay has been buildable by both sides since Phase 5,
from back before each faction had its own power line - so once turbines shrank to one cell, the Assembly had
two single-cell power buildings and the Consortium had one, and the Assembly's second one was cheaper,
earlier and higher-output.

Each side now has exactly one single-cell power building, and they are opposites: the Assembly's Wind Turbine
is cheap, early and fragile; the Consortium's Smart Grid Relay is expensive, hardened, keeps full output
while burning, and cannot be switched off by an infiltration blackout. That mirrors the pairing the two sides
already have at the large end - Wind Turbines against the Hydrogen Plant.

**This is a real loss for the Assembly**, not just tidying: they no longer have any power source that
survives a Spy blackout at full output. Their answer to power denial is now building more turbines, faster,
which is what the faction is supposed to be about - but if it plays badly, it is a one-line reversal.

## Drones fly themselves now — no pilot, no voice, and they finally shoot back (issue #102)

Reported straight from an alpha35 playtest: **a shot-down drone dropped a parachuting rifleman.** It did,
about half the time. Drones inherit their behaviour from Red Alert's helicopters, and RA helicopters have a
pilot who bails out — so every Sunfire and Strike Drone had been carrying an invisible crewman it was never
supposed to have. That's fixed. Crewed helicopters still eject their pilots, exactly as before.

Checking the rest of what the drones were quietly inheriting turned up three more of the same kind:

- **Drones and the Hauler Drone no longer answer in a human voice.** Clicking one used to get "Yes sir!" in a
  soldier's voice, because they inherited stock RA's crew chatter. All three are silent for now — a proper
  drone voiceset (beeps, servos, radio noise) is Phase 7 audio work.
- **Drones now return fire.** This is the big one. Neither drone had any auto-targeting at all, so they would
  sit and be shot at unless you personally ordered every shot, and they ignored attack-move and guard orders.
  Every other armed aircraft in the game already had this; the drones were simply missed when they were armed.
  Expect them to feel noticeably more active — if that turns out to be too much, it's a one-line dial-back.
- **Two Drone Bays can now be told apart.** You can set one as primary, like every other production building.

Downed drones still fall out of the sky and explode; that part was never the problem.

## Spies can finally do something at the Cryptominer and the Datacenter (issue #103)

Three buildings — the Cryptominer, the Datacenter for AI and the Resilience Shelter — looked like valid Spy
targets and were not. A Spy would walk in, be consumed, and *nothing would happen*: no cash, no intel, no
message explaining why. Every stock Red Alert building a Spy can enter does something; these three were the
only exceptions in the mod.

- **Cryptominer:** a Spy now steals half your banked credits, same as infiltrating a Refinery. It mines money;
  robbing it is the obvious move, and it gives that permanently-safe in-base income a real vulnerability.
- **Datacenter for AI:** a Spy now reveals the whole map, same as infiltrating a Radar Dome. Both buildings
  make money, so giving them both the cash steal would have wasted the choice — and stealing what a data
  centre *knows* is the better read. This is a genuine (small) buff to Spy play: there are now two map-reveal
  targets instead of one.
- **Resilience Shelter:** Spies no longer target it. There was nothing sensible to give it — it holds no money
  and no superweapon, and its only asset is an aura that no existing mechanic can switch off. Better that a
  Spy visibly declines the target than dies for nothing.

Also settled, with no rules change: the Recycling Depot is deliberately the one storage building a Thief can't
rob. That's now written down as a property of the Scrap economy rather than sitting as an open question.

## What "beta" actually means (issue #104)

Until now nothing in the project said what beta *is*. Releases are numbered `alpha1` through `alpha35`, the
roadmap thinks in phases, and "is it beta yet?" could only be answered by opinion. `docs/ROADMAP.md` now has a
**Beta gate** with seven checkable criteria and a stated status for each.

The important decision: **beta does not require Phase 7 to be finished.** Unit art, voices and music are the
largest job in the whole roadmap, and gating a public test on them would mean never running one. Beta means
feature-complete for what the project has actually promised, stable, and — the part that matters — *played by
someone other than its author*.

Five of the seven criteria are already met. The two open ones are verifying the first-run install on a clean
machine, and running one real multiplayer match with three or more outside testers. **That second one is the
gate.** Nothing else on the list is hard; this game has simply never been played by anyone but the person
making it, and no amount of further solo bug-hunting is a substitute.

The section also spells out what does *not* block beta — all of Phase 7, terrain scenery, the EU-faction
question, drone cost tuning — so the bar can't quietly creep upward.

## Bots now raid your Vaults (issue #105)

Until now, bots built Vaults but never deliberately attacked yours. The reason turned out to be in the engine:
bot squads pick their target purely by distance, with no way for a mod to say "hit this kind of building
first". A squad walked to whichever enemy structure happened to be nearest and stopped there — so a Vault was
treated exactly like a power plant that happened to sit closer, and the raiding pressure the Grid Reserve mode
is built around only ever existed when a *human* applied it. A bot could break your Lockdown by accident, but
never on purpose.

Bots on the Rush, Normal, Turtle, Naval and Grid Broker personalities now go for Vaults specifically — but
only while an opponent is actually banking toward the Reserve target, and only within about 30 cells, so they
won't abandon a fight to march across the map. In a destruction-only match nothing changes at all.

**The Easy Grid Broker deliberately does not do this.** It is the learn-the-mode opponent; its Reserve win is
supposed to be a clock you can beat by pressuring its base, not an opponent that also cracks your Vaults.

Expect this to need tuning — the 30-cell range is a reasoned first guess, not a measured one. If raids feel
too eager or too rare, that is the number to change.

Two things this does *not* change. Units still never open fire on a building on their own initiative; that is
stock Red Alert behaviour (only defensive structures like turrets and pillboxes get shot at automatically),
and it applies to your army and the bot's alike. And Turtle AI still won't abandon turtling to stop an
imminent economic win — that half of the problem is still open.

### Side effect: this project can now verify its own work

Sessions working on this repo have logged "no engine build available in this environment" since Phase 6, and
shipped changes unverified because of it. That turned out to be a stale package index and nothing more. The
engine now builds here, the full 75-map validation runs locally, and — for the first time in this project's
history — **an engine patch was compiled before being pinned rather than after**. That immediately caught a
missing `using` that would otherwise have broken CI and all three platform installers.

## Every building is a solid now, not a cutout (issue #106)

- **All thirteen Sungrid buildings redrawn as 3D solids at the same 45° angle stock Red Alert buildings use** —
  diamond footprint, visible roof, lit left wall, shaded right wall — instead of front elevations standing on a
  flat pad. This is the "still looks 2D" fix: the Hydrogen Plant and Drone Bay were the reported cases, but the
  whole roster is done so nothing sits at odds with its neighbour. Buildings now fit their cell footprint the way
  stock ones do; the team-coloured conduit band wraps the plinth. Solar panels are larger, and the Advanced
  Solar Array is now a full field of nine collectors instead of three panels beside a concentrator dish.
- **New Construction Yard art.** The base is now a Sungrid-original building — a vaulted space-frame
  fabrication hall with a solar roof, a team-coloured door frame and a gantry crane over an open assembly yard —
  replacing the stock Red Alert yard, with the same crane animation when a building is placed. The fake
  Construction Yard matches it.
- Battery Bank charge and Recycling Depot fill are read off a vertical gauge on the building, and the Depot's
  scrap heap visibly grows. Rubble for the buildings that leave any is redrawn to match.
- Verified with the engine's full map validation and sprite checks; not yet seen in a live client. The other
  ported stock buildings (War Factory, Refinery, Barracks, etc.) keep their stock art for now — see
  `docs/BACKLOG.md` issue #106 for what a pass over those would involve.

## Build-menu cameos after the building rework (issue #107)

- The photographic sidebar cameos stay exactly as they were: they are the concept renders the new buildings
  were built from, each carries the building's name, and the owner prefers them to a render of the pixel
  model even where the subject drifted (the Advanced Solar Array's cameo still shows its former dish).
- The Construction Yard keeps its original Red Alert cameo; only its in-world sprite is Sungrid's.

## Greenery on every building (issue #108)

- No Sungrid building sits on bare concrete any more. The solar arrays and the Wind Turbine stand in a
  planted bed inside their concrete rim, with groundcover under the panels and shrubs and grasses along the
  front. The halls get a sedum green roof where the roof is flat, ivy on the sunlit wall, shrubs and grasses
  on the front strip, and one small tree at the near corner of the plot. The Shelter's earth berm is planted;
  the open Fab Bay gets an ivy-clad column and a bed along its open side.
- The planting is grey-green, drought-tolerant stock — olive-type trees, lavender/rosemary mounds, feather
  grass, sedum — chosen to be plausible on desert, temperate and snow maps alike, and drawn on the same
  palette entries on every tileset so it never shifts colour with the terrain.
- Nothing else changed: same frame sizes, same build-ups, same cameos, same rubble; team colour on the
  conduit band is unaffected.

## The buildings move now (issue #109)

- The Wind Turbine's rotor turns (slower, with a blade missing, when damaged) and the Sensor Array's dish
  sweeps. The static turbine was the owner's complaint: it read as broken.
- Small signs of life everywhere else: the Datacenter, Shelter, Drone Bay and Construction Yard beacons
  blink, the Cryptominer's status pips flicker, the Drone Bay's pad ring runs chase lights, the Smart Grid
  Relay's arc flickers between its terminals, and the Recycling Depot's shredder stack puffs.
- Grid strain is finally visible. While your power is short, the Datacenter's data line and beacon turn
  amber, the Cryptominer's pips go dark with a red fault blink, and the Grid Defense Turret's pad shows a
  blinking amber fault lamp - the same moment those three buildings lose output.
- Nothing about placement, footprints, build-ups or team colour changed.

## The Arc Turret and Disruptor Trooper look and sound electric now (issue #110)

- Both had been firing the tank cannon's shell sprite ever since they replaced the flame weapons. They now
  fire a green-white arc that jumps from the turret's electrodes, or the trooper's prod, to the target - the
  same kind of lightning the Tesla Coil throws, in Sungrid's own colour so the two stay distinct.
- Sounds: the Disruptor Trooper had been completely silent, and the Arc Turret sounded like a machine-gun
  turret. Both have original discharge sounds now - a heavy crack for the turret, a sustained sizzle for
  the trooper's burst. Please report how they sit in the mix; they have not been heard in a running game
  yet.
- The Arc Turret's head sweeps to its target instead of snapping to it.
- The trooper's firing animation now lines up with when its shots actually land; the bolt at the prod is
  the same green as the arc.
- Damage numbers are unchanged. The arc always connects on the tick where the old shell could scatter or
  be blocked by a wall, so both hit a little more reliably - flagged for playtest.

## The two defences stand on real pedestals now (issue #111)

- The Arc Turret's base is a proper stepped concrete drum with a mount race, anchor bolts, a cable feed
  and a hatch, instead of a flat oval on a grey strip; its head gained a turntable collar, cooling fins
  and insulators on the discharge rods.
- The Grid Defense Turret's pad is a solid octagonal slab with a raised turntable seat, bolts and a
  cable trench.
- Both have a narrow fringe of grass around the base - the only two Sungrid buildings that still stood
  on bare ground.
- Footprints, placement, build-ups and team colour are unchanged.

## The Grid Defense Turret finally looks like its cameo (issue #112)

- The station is a pale armoured block now, bevelled between a wide base and a narrower top, with a dark
  weapon port and a short, thick gun with a muzzle ring - the silhouette its build-menu cameo has shown
  all along. The old dark box with a thin bar and a black outline read as flat.
- It turns on a proper turntable ring seated in the pad, and carries capacitor drums on its flank.
- The muzzle flash now comes out of the barrel instead of the middle of the hull.

## Both defences move now (issue #113)

- The Arc Turret's discharge arc flickers and jumps between its rods, and a status lamp on its pedestal
  blinks.
- The Grid Defense Turret scans a little either side of where it is pointing while idle, and settles on
  its target the moment it starts aiming. Its pad has a blinking status lamp too.
- Damaged turrets stop moving: no arc, no scan, lamps dark.

## The installers finally carry the Sungrid logo (issue #114)

- The Windows launcher `.exe`, its desktop and Start Menu shortcuts, the macOS app and the Linux AppImage
  all showed the Mod SDK's placeholder "Ex" icon; they now carry the Sungrid emblem on a dark grid-glass
  tile, at every size from 16 px up. The macOS disk image's backdrop no longer says "OpenRA Example Mod".
- Windows file properties and Task Manager now name the game "Sungrid Protocol" instead of "OpenRA"; the
  Start Menu folder defaults to "Sungrid Protocol" too.
- The desktop shortcut, the macOS app and the Linux application-menu entry are named plain
  "Sungrid Protocol" rather than "OpenRA - Sungrid Protocol" (issue #115).
- The "Grid Reserve Enabled" popup at match start no longer has a line of text running out through its
  border. The text was reflowed so each line fits, and reads as whole sentences.

## Getting ready for outside testers (issue #116)

Nothing in the game changed; this is everything around it that a tester who isn't the author runs into.

- **A tester guide**, [`docs/BETA_TESTING.md`](docs/BETA_TESTING.md): which file to download, how to get past
  the Windows and macOS "unknown developer" warnings, what the first-launch content installer does, how to play
  together, where the crash logs, desync logs and replays are, what to report, and a list of known issues not to
  report (stock unit art and audio, recoloured terrain, internet play via the server list).
- **Playing together over the internet: use a VPN for now.** Hosting through the public server list hasn't
  worked yet (the game didn't appear, and a direct connection failed too). The guide walks through Tailscale or
  ZeroTier plus Direct IP, and asks anyone trying the normal route to send the host's `server.log`, which
  records the master server's verdict — that is what will pin the cause down.
- **Reporting works now** — or will, once GitHub Issues is switched on. The issue templates were still
  OpenRA's own and sent people to OpenRA's forum and Discord; they're replaced by four Sungrid forms: bug,
  crash, multiplayer/connection problem, and a playtest-feedback form that asks the questions the beta
  depends on (did anyone reach Lockdown, did a raid break it, could someone win by hiding).
- **The crash dialog's "View FAQ" button** opened a Phase 0 design document. It now opens the tester guide.
- **Fixed a wrong instruction:** the build guide said crash details only go to the terminal. The game writes
  them to `Logs/exception-<date>.log` in its data folder on every platform, which is what a player without a
  terminal needs to know.

## The window no longer says "OpenRA" while the game loads (issue #117)

- On Windows the taskbar button read "OpenRA" for the first seconds of every launch, and for the whole first-launch
  content install, before switching to "Sungrid Protocol". The engine names its window "OpenRA" and only renamed it
  after every map had loaded; Sungrid's loading screen now renames it as soon as the mod starts loading. The loading
  screen itself looks exactly as before.

## The game finally says its name, and three small art bugs (issue #118)

- The load screen and the main menu's logo now read **SUNGRID PROTOCOL** under the emblem. Before, neither screen
  carried the name anywhere except a small label inside the menu panel.
- The two fake Solar Arrays (the decoy buildings one Consortium sub-faction can build) looked like old Red Alert
  power plants - the only place that art still appeared - which made the decoys easy to pick out. They now look
  exactly like the real arrays, and their build-menu cameos carry a FAKE stamp so *you* can still tell.
- A Hauler Drone destroyed with a load on board spilled Ore on the ground. It carries Scrap; it now spills Scrap.
- The Disruptor Trooper no longer goes up in a fireball when killed, a leftover from the flamethrower he replaced.
- A new `docs/VISUAL_PROPOSALS.md` lists the next visual work in priority order: the installer's stock look, a
  Sungrid battle behind the main menu, the Grid Reserve HUD's styling, cameos that still show old unit names, the
  Grid Defense Turret's tank shell, the first stock units to redraw, scenery, and more. Nothing in it is scheduled yet.

## The first five minutes look like Sungrid Protocol (issue #119)

- The content installer that greets a clean machine now uses the game's own panels, buttons, cursor and emblem
  instead of the engine's grey "OpenRA" screen.
- The main menu's top-right corner is one block: logo, tagline, version. The menu panel's title is set in the
  game's own title face.
- The battle behind the main menu is now ours: Arc and Grid Defense Turrets, Solar and Wind arrays, Battery Banks,
  Drone Bays and Aerial Fabs, Disruptor Troopers probing the line, Strike and Recon Drones overhead, and Hauler
  Drones driving out to collect the Scrap the fighting leaves behind. No Red Alert tanks, MiGs or Chinooks.
- The Grid Reserve bar and the observer standings sit on proper panels with a battery glyph. The bar is green while
  you bank, turns gold and drains while you hold Lockdown, and red while an opponent holds it.
- Loading tips are about the grid; the deploy/force-fire tooltips name drones instead of Chrono Tanks.
- Map previews in the chooser and lobby are rendered from the reskinned terrain, so they match what you play on.
  Seven maps with explicitly Cold-War names were retitled (Chernobyl is Reclaimed Zone, A Nuclear Winter is A Long
  Winter, Siberian Pass is Northern Pass, and so on). Because every map was re-saved, replays from earlier alphas
  don't match these maps.
- The lobby has an emblem-and-title header, and the emblem itself is more drawn than drafted (a designer pass is
  still wanted).

## Bots fly their drones and aircraft (issue #132)

- **Fixed:** bots built drones, helicopters and planes and then left them parked in their base all match. The
  engine's air-attack logic for bots had a check the wrong way round: it only sent air units out when their flight
  path was covered by anti-air, and it counted the bot's own flak and SAM sites as that anti-air. In stock Red Alert
  those sites usually happened to be close enough to make it work by accident; here they need Radar first and are
  the first thing a bot switches off when power runs short, so the planes and drones almost never left. Bot air
  units now go after targets where *your* anti-air is thin. Applies to Rush, Normal, Turtle, Naval and Grid Broker.
- Rush, Normal and Grid Broker bots put up their Drone Bay a little earlier.
- **Easy Grid Broker AI now fields drones, just two and late.** It was deliberately ground-only; it now builds one
  Drone Bay (or Aerial Fab) around the eight-minute mark and at most two drones from it, so a player learning the
  mode also learns that the Battery Banks need anti-air cover.
- Not yet seen in a real match - if bot drones feel too aggressive or Easy Grid Broker's pair arrives too soon,
  say so.

## AI opponents build their bases more slowly (issue #134)

- After beta10, AI opponents felt much stronger, Easy Grid Broker included. Part of that was how fast they build:
  a bot started its next building about a second after the last one went down, all match long, whatever its other
  delays said.
- **Easy Grid Broker** now pauses about ten seconds per building on average, on top of each building's own
  build time, so its base fills in noticeably more slowly. Its War Factory, Radar and Repair Bay come later too, and its two drones now arrive around
  the twelve-minute mark instead of eight.
- **Every other personality** pauses about four seconds per building.
- Not yet seen in a real match - say if Easy Grid Broker now feels too passive, or the others still too fast.

## Saboteur AI - a bot that plays for the Reserve and sends Spies at your grid (issue #135)

- A seventh lobby personality, and a patient one. It builds a well-defended base, keeps a small army at home, and
  banks toward the Grid Reserve target the way Grid Broker AI does.
- Every minute and a half or so it sends one or two Spies at your Solar Arrays, Wind Turbines or Hydrogen Plants -
  disguised as one of your own soldiers - to black out your grid. Playing the Assembly, which has no Spy, it sends
  Thieves at your Refinery to steal half your cash instead. Your Smart Grid Relays are safe: they cannot be blacked out.
- Each infiltration is covered by a small raid on the other side of your base - your War Factory, barracks or
  Construction Yard - to pull your attention away from the Spies. It picks plants away from your defences and away
  from that raid.
- Its tanks and artillery only move once it has blacked you out three times and your grid is down again, or straight
  away if you go into Grid Lockdown. With Grid Reserve off, that push is how it means to win.
- Keep dogs and defences by your power plants (dogs see through a disguise), and don't chase every raid.
- Not yet seen in a real match - say if its Spies never arrive, or if it feels too passive to matter.

## Open / recorded but not implemented

- Consolidating the European sub-factions into a single EU faction, with a fictional Federation of the Middle East as the Assembly's counterpart, is recorded as a design question (issue #60) rather than implemented — unlike every rename so far, it would shrink the lobby's sub-faction list and force a decision about which special units each merged identity keeps.
- Drone cost skew and Cryptominer payback time are flagged for playtest with no numbers changed yet (issue #31).
- A live-client view of a running battlefield in a headless environment is still blocked (issues #18, #33, #49): a bot match runs to completion, but the battlefield renders black because the local player's shroud reports nothing explored. Root cause not found; the sprite and terrain work above is verified through the engine's own asset-validation tooling and composited renders instead.
