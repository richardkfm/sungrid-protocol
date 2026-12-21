# Sungrid Protocol

**An RTS where you can win by saving money, and everyone else gets to try to stop you.**

Sungrid Protocol is a solarpunk take on the classic Red Alert formula. You still build a base, scout, raid and fight over the map, and you can still win by destroying everyone. What is different is that money and electricity are worth fighting over too:

* **Bank your way to victory.** In **Grid Reserve**, Battery Banks turn your Credits into Reserve. Banked money can never be spent again, so every Credit you save is a tank you didn't build. Reach the target and a 90-second **Grid Lockdown** starts: hold it and you win.
* **Saving makes you a target.** At half the target, your banks show up on every enemy's minimap. Destroy a bank and all the Reserve inside is lost, a quarter of it paid to the attacker. One good raid can stop a Lockdown with seconds to go.
* **Power is a weakness you can attack.** When a grid runs critically short, its drones can't fire. The two sides also solve power differently: **The Consortium** relies on a few big, armoured Hydrogen Plants, **The Assembly** on many cheap, fragile Wind Turbines.
* **Battles leave something behind.** Destroyed units drop Scrap, and Hauler Drones collect it for your Recycling Depot, so whoever holds the battlefield can earn from it.
* **Nightfall, if you want it.** The optional Day/Night Cycle cuts Solar Arrays to 30% at night, so you live off the energy your Battery Banks stored by day.
* **AI opponents that play the same game.** Three of the seven AIs bank toward their own Lockdown, and all but the easiest go after your banks. Saboteur AI sends Spies to black out your grid, or Thieves to rob you, while a small attack distracts you.

Grid Reserve is on by default and can be switched off in the lobby. Destroying your enemies always works, either way.

<img width="848" height="1264" alt="sungridprotocol_newart_v3b" src="https://github.com/user-attachments/assets/4239032a-973f-4a87-b995-455762c8a19d" />


## Start here

* [`docs/BLUEPRINT.md`](docs/BLUEPRINT.md) — the original project blueprint in one place: vision, technical strategy, phased roadmap, MVP definition, economic victory mode spec, building plan, and workflow. Read it for the reasoning; it's a Phase 0 snapshot, so the docs below are the maintained versions.
* [`docs/VISION.md`](docs/VISION.md) — design pillars and what differentiates Sungrid Protocol from vanilla Red Alert-style play.
* [`docs/ROADMAP.md`](docs/ROADMAP.md) — phase-by-phase deliverables, exit criteria, and explicit non-goals.
* [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — how this is structured as an OpenRA mod, and what's data-driven vs. engine-level.
* [`docs/GAME_MODES.md`](docs/GAME_MODES.md) — full spec for the Grid Reserve economic victory mode.
* [`docs/BUILDINGS.md`](docs/BUILDINGS.md) — the initial building roster. Full unit/building roster by faction, plus a makeover-vs-new-mechanic breakdown and parity flags: <a href="https://raw.githack.com/richardkfm/sungrid-protocol/main/docs/concept-art/faction-roster-dossier.html">via githack</a>
* [`docs/ENERGY_BALANCE.md`](docs/ENERGY_BALANCE.md) — the energy-scarcity rebalance and faction power-identity pass (Wind Turbine Array, Hydrogen Plant, Drone Bay parity, drone/AI Datacenter power-gating), plus scoped suggestions for a future unit/vehicle reskin pass.
* [`docs/BETA_TESTING.md`](docs/BETA_TESTING.md) — **for testers:** install, first launch, playing together over LAN/VPN, where the logs and replays are, how to report, and the known-issues list.
* [`docs/PLAYTESTING.md`](docs/PLAYTESTING.md) — step-by-step build/launch/troubleshooting instructions to actually run a local match.
* [`docs/ART_DIRECTION.md`](docs/ART_DIRECTION.md) — tone and visual direction. Non-canonical concept art: <a href="https://raw.githack.com/richardkfm/sungrid-protocol/main/docs/concept-art/phase5-pixel-mockups.html">via githack</a> 
* [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) — branch strategy, labels, RFC process, PR checklist, release strategy (Sungrid-specific — for engine-level C# style, see the root [`CONTRIBUTING.md`](CONTRIBUTING.md)).
* [`docs/LICENSE_NOTES.md`](docs/LICENSE_NOTES.md) — license inheritance and EA non-affiliation.
* [`docs/BACKLOG.md`](docs/BACKLOG.md) — the engineering issue log (158 issues and counting), with the full detail for every change. Player and tester reports go to [GitHub Issues](https://github.com/richardkfm/sungrid-protocol/issues/new/choose) instead.
* [`CHANGELOG.md`](CHANGELOG.md) — what has actually shipped, in plain language, grouped by phase.
* [`CLAUDE.md`](CLAUDE.md) — navigation map for AI-assisted development sessions in this repo.

## Play

Playable today: `mods/sungrid` holds real Red Alert-derived gameplay (Phase 1), the full Phase 2/5 building roster, and the Grid Reserve economic victory mode (Phase 3), all confirmed working end-to-end in a local skirmish. Sungrid Protocol launches as its own entry in the OpenRA mod chooser — see [`docs/PLAYTESTING.md`](docs/PLAYTESTING.md) for exact build/launch/troubleshooting steps.

Grid Reserve is enabled by default in the lobby (the optional Day/Night Cycle is off by default), and a one-time in-match popup explains the rules the first time you play a match with it on. Seven AI personalities are selectable, including two — **Grid Broker AI** and **Easy Grid Broker AI** (the default) — that actually play the economic mode rather than ignoring it, and **Saboteur AI**, which banks toward the Reserve while its Spies black out your grid under cover of small diversion attacks.

The latest release is **beta17** (see [Releases](https://github.com/richardkfm/sungrid-protocol/releases)). Phase 6's visual identity work is complete: original UI chrome, cursors, main menu and a Sungrid main-menu battle, menu music, per-faction badges and lobby flags, reskinned palettes for all three terrain tilesets, and original in-world sprites, build-ups, rubble, husks and cameos for every Sungrid-specific building and unit — redesigned batch by batch in late 2026, with solar panels only on the buildings that actually make solar power. Phase 7 (unit and audio identity) is under way: the MCV, Ore Truck, Light/Medium/Heavy/Mammoth Tanks, Ranger, APC, Artillery and Surge Rocket Launcher are redrawn; infantry, aircraft, voices, announcer and in-game music are still stock. The optional **Day/Night Cycle** (off by default) dims Solar Arrays at dusk and night and turns Battery Banks into energy storage as well as the Reserve vault. See `docs/ROADMAP.md`'s Phase 6/7 for the plan and [`CHANGELOG.md`](CHANGELOG.md) for the detail.

EA has not endorsed and does not support this product. See [`docs/LICENSE_NOTES.md`](docs/LICENSE_NOTES.md) for the full non-affiliation and licensing notes.

### Screenshots (beta17)

A Consortium base on **The Commons** (temperate): Construction Yard, Materials Refinery, War Factory, Solar Arrays, Hydrogen Plant, Battery Banks, Recycling Depot, Drone Bay and the redrawn Medium Tanks, Ranger and Artillery.

![A Consortium base on The Commons](docs/screenshots/base-the-commons.png)

**Grid Reserve** on **Salt Flats Array** (desert): an Assembly base has filled its Battery Banks to the Reserve target and started the 90-second Grid Lockdown, while a Consortium raid comes for the banks — break the Lockdown or lose the match.

![Grid Lockdown under attack on Salt Flats Array](docs/screenshots/grid-reserve-lockdown-salt-flats.png)

The **redrawn vehicles** on **Thaw Line** (snow): Consortium Medium and Light Tanks, Rangers and Artillery meet Assembly Heavy and Mammoth Tanks, APCs and Surge Rocket Launchers; the new MCV and Ore Truck work behind the line.

![New units fighting on Thaw Line](docs/screenshots/new-units-thaw-line.png)

These are staged scenes (actors placed on throwaway copies of the maps, fog off), captured from a running client.



### Download

You don't need to build from source to try it — pre-built Windows installers, macOS disk images, and Linux AppImages are published on the [Releases](https://github.com/richardkfm/sungrid-protocol/releases) page for each tagged version. Grab the package for your platform and run it; building (below) is only needed if you want the latest `main` or plan to make changes.

**Testing it?** Read the [beta tester guide](docs/BETA_TESTING.md) — it covers the install warnings, playing together over a LAN or VPN, and where the crash logs are — and report bugs, crashes, connection problems and match feedback through the [issue forms](https://github.com/richardkfm/sungrid-protocol/issues/new/choose).

### Multiplayer

The first full online match across two machines was played in October 2026: a Windows host and a Mac player, over
[Tailscale](https://tailscale.com) with Direct IP, on The Commons with Grid Reserve on (issue #140). That is the route
the [beta tester guide](docs/BETA_TESTING.md#over-the-internet--use-a-vpn-recommended-for-this-beta) walks through
step by step. What is still open for beta is one match with **three or more** testers and no desyncs (gate B7 in the
[roadmap](docs/ROADMAP.md)), and a Mac as host, which has not worked over Tailscale yet. The public server list stays
empty for most hosts: the lobby reports that the host's port is not reachable from the internet, so the game is never
advertised - a VPN avoids that.

**Game content:** like OpenRA's own Red Alert mod, Sungrid Protocol doesn't ship the underlying Red Alert asset files — it reads them from your own copy. On first launch it offers the same options OpenRA does: download the official freeware Red Alert package (~13MB, no purchase required), or install from an original disc, Steam, or Origin copy. Everything Sungrid Protocol-specific — buildings, drones, UI, cursors, cameos, menu music — is original art shipped in the package itself.

## Building

This repository follows the [OpenRAModSDK](https://github.com/OpenRA/OpenRAModSDK) pattern — the OpenRA engine is a pinned, fetched build dependency (see [Technical Architecture](docs/ARCHITECTURE.md) for why, and the trade-offs of that choice). Sungrid Protocol content lives in `mods/sungrid`: real Red Alert-derived gameplay, the full building roster, the Grid Reserve mode (including AI opponents that play it), an optional Day/Night Cycle, and the game's own visual identity for UI, cursors, menu, terrain palettes, every Sungrid-specific building and unit sprite, and the redrawn core vehicles (MCV, Ore Truck, all four tanks, Ranger, APC, Artillery, Surge Rocket Launcher). Infantry and aircraft inherited from Red Alert, and all audio beyond the menu sting, are still stock — see [Roadmap](docs/ROADMAP.md) for exact phase-by-phase status and [CHANGELOG.md](CHANGELOG.md) for what has shipped.

This repo uses the OpenRA Mod SDK build flow — the engine is not vendored, it's fetched on demand:

* **Linux/macOS:** run `make` (this calls `fetch-engine.sh` automatically, then builds). Launch with `./launch-game.sh`.
* **Windows:** run `make.cmd`. Launch with `launch-game.cmd`.

See [`docs/PLAYTESTING.md`](docs/PLAYTESTING.md) for a full walkthrough including common launch errors (`.NET` runtime mismatches, crash log locations), and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for how the engine pinning (`mod.config`'s `ENGINE_VERSION`) works.

## Contribute

* Read [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) first for Sungrid Protocol's workflow (branches, labels, RFCs, PR checklist).
* Read and follow the [Code of Conduct](CODE_OF_CONDUCT.md).
* Engine-level C# style still follows the upstream OpenRA coding standard linked from the root [`CONTRIBUTING.md`](CONTRIBUTING.md) (the Mod SDK's own contributing guidelines).


## Upstream OpenRA

Sungrid Protocol builds on the OpenRA engine and community tooling. If you're looking for the original OpenRA project (Red Alert, Tiberian Dawn, and Dune 2000 mods): [https://github.com/OpenRA/OpenRA](https://github.com/OpenRA/OpenRA), [https://www.openra.net](https://www.openra.net), [Discord](https://discord.openra.net).

## License

Copyright (c) OpenRA Developers and Contributors, and Sungrid Protocol Contributors.
This project is free software, available under the terms of the GNU General Public License
as published by the Free Software Foundation, either version 3 of
the License, or (at your option) any later version. For more
information, see [COPYING](COPYING) and [`docs/LICENSE_NOTES.md`](docs/LICENSE_NOTES.md).
