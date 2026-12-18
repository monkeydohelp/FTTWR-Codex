# Civic-gated content in civic help

Date: 2026-10-25  
Candidate: `FTTW-R Test` on C:  
Scope: Show the units and buildings made available by adopting each civic.

## Implementation

`CvGameTextMgr::parseCivicInfo` now checks every unit and building's `PrereqAndCivics` and `PrereqOrCivics` entries against the civic being previewed. It adds matching unit and building names as alphabetized Civilopedia links under **Units gated by this civic** and **Buildings gated by this civic**. The list is generated from the active XML prerequisite data, so future civic gates appear without maintaining a second roster.

The same parser supplies the normal Civic screen and the civic Civilopedia effects panel. The Civilopedia page now also appends the existing `CivicSpawnHelp` output, so improvement-spawned units are described there as they already are in the Civic screen. A unit or building with an alternative civic prerequisite can appear in more than one civic's list; all its other requirements still apply.

No civic prerequisites or gameplay effects changed.

## Validation and Test deployment

- The edited game text XML parses; both new heading tags have exactly one entry.
- `PlatyPediaCivic.py` passes Python AST parsing.
- Focused `git diff --check` passes.
- VC7.1 NMAKE `TARGET=Assert` incremental build recompiled `CvGameTextMgr.cpp` and linked successfully with `/Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE`.
- The build DLL and deployed Test DLL SHA-256 match: `0F5C72C53392F06CCE174A045FF903236AC0A29B3DCB48FBC5198B4FCA6A4EF3`.
- The build PDB and deployed Test PDB SHA-256 match: `216F4F234170E8CD7719D64BED91FC341F064CC09DE49BEF7501E3D23AECA56D`.
- The previous deployed DLL and PDB are recoverable at `DevKit/Backups/20261025-civic-gated-content-help-predeploy-01`.

The game was not launched because the recent session reported severe system slowdown when Civ IV started. The Civic screen and Civilopedia still need an in-game visual check.
