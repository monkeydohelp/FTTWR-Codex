# Fallout-TTW Reimagined (FTTW-R)

Stable snapshot: 2026-12-18

This is the game-ready FTTW-R package for Beyond the Sword. It uses the stable mod identity in its folder, INI, theme resource path, and Python display name.

## Phase 1 map

FTTWR_USA is the current Phase 1 working map concept. Vaults are intended to stay at least four Civ4 plot steps apart, including diagonals. The map script contains a static-reviewed correction for initial placement and a final Vault-feature spacing audit. A fresh map has not yet been generated with this correction, so runtime spacing verification remains open.

## Validation

The included Assert DLL matches the Test-lane build with SHA-256 `22BEA634304B5A6A6F3CC53E81475149F59BBEABF03F2BC2B224631C3E9C71A2`. The VC7.1 build completed on 2026-12-16. All 229 XML files in this package parse as well-formed XML. Stable has not been launched after this promotion.

## Install

Copy this `FTTW-R` folder into Beyond the Sword's `Mods` directory, then load `FTTW-R` from the game's Advanced menu.

## Source revision

Published from FTTW-R Codex `main` at `3f44a294c620453209a5d6fca1dcc41cfebae8a5` (Test content snapshot `115d44d9e47e7a10b08389f9733ca636505008f3`).