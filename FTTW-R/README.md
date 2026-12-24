# Fallout-TTW Reimagined (FTTW-R)

Stable snapshot: 2026-12-24

This is the game-ready FTTW-R package for Civilization IV: Beyond the Sword. It uses the stable identity in its folder, INI, theme resource path, and Python display name.

## Included in this snapshot

- The Test candidate published to GitHub `main` at `4f575d94688eabf560a5fa44dccfb50f27672fcc`.
- The eight-step seasonal calendar, current Economy and Research civic implementations, city production screen icon sizing, and the custom unit button art.
- The revised city worker mission cleanup. The user-reported Test run reached game end without that assert recurring.
- The repaired unit art-style era fields that addressed the recent `LateArtDefineTag` XML assertion.

## Validation

The packaged DLL is the VC7.1 Assert build from 2026-12-22: 170 translation units, PE32 x86, 9,048,064 bytes. Its SHA-256 is recorded in `FTTWR_BUILD_LANE.json`. All 231 packaged XML files parse as well-formed XML. The unit art-style data has 120 mesh groups with Early, Middle, and Late art tags, and all of those references resolve to unit art definitions.

## Runtime checks still open

The repaired Test XML has passed static parsing and art-reference checks, but a human startup check after that repair has not yet been confirmed. Stable has not yet been launched from this package. Research and Economy civic mechanics, their save/reload behavior, fresh-map resource placement, and Vault spacing still need the planned human-runtime checks. The completed worker-mission assert run does not validate those separate systems.

## Install

Copy this `FTTW-R` folder into Beyond the Sword's `Mods` directory, then load `FTTW-R` from the game's Advanced menu.

## Source revision

Published from `monkeydohelp/FTTWR-Codex` `main` at `4f575d94688eabf560a5fa44dccfb50f27672fcc`.