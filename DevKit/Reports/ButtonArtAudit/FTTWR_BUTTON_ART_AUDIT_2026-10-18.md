# FTTW-R Button Art Audit — 2026-10-18

## Scope and source choice

Compared the recursive `Assets/Art/Interface/Buttons` DDS tree and the DDS paths referenced by `<Button>` tags in the active FTTW-R Test XML. The port source is the later `Fallout-TTW - R` folder. It contains 164 button-tree DDS files; the earlier `Fallout-TTW` folder contains 158. All 158 shared relative paths are byte-identical. The six later-only promotion icons are already present in FTTW-R and byte-identical to that later source.

## Ported: referenced source art missing from FTTW-R

The audit found 44 paths referenced by current XML that existed in the later Fallout source but were absent from the target. These have now been copied to their referenced paths, without overwriting any existing target image:

| Category | Count | Assets |
| --- | ---: | --- |
| Actions | 9 | `delete.dds`, `explore.dds`, `fortify.dds`, `GoTo.dds`, `Heal.dds`, `pillage.dds`, `sentry.dds`, `sleep.dds`, `wake.dds` |
| Builds | 9 | `BuildChopDown.dds`, `BuildFarm.dds`, `BuildFort.dds`, `BuildLumberMill.dds`, `BuildPasture.dds`, `BuildPlantation.dds`, `BuildRoad.dds`, `BuildScav.dds`, `BuildWinery.dds` |
| WorldBuilder / bonus resources | 26 | `aluminum.dds`, `banana.dds`, `copper.dds`, `corn.dds`, `cow.dds`, `deer.dds`, `drama.dds`, `dye.dds`, `fur.dds`, `gems.dds`, `incense.dds`, `iron.dds`, `ivory.dds`, `marble.dds`, `movies.dds`, `music.dds`, `pig.dds`, `rice.dds`, `sheep.dds`, `silk.dds`, `spices.dds`, `stone.dds`, `sugar.dds`, `uranium.dds`, `wheat.dds`, `wine.dds` |

The action and build files are the conspicuous green Pip-Boy-style art. The 26 resource files are more illustrative than monochrome, but are also active button references in `CIV4ArtDefines_Bonus.xml`, so they were included in the complete referenced-art port.

## Same-path images reviewed and preserved

Twelve referenced paths already existed in FTTW-R but had different bytes from `Fallout-TTW - R`. They were not replaced:

- `Builds/BuildHighway.dds`, `Builds/BuildPath.dds`, `Builds/BuildPavedRoad.dds`: the original-source images show conventional road/scenery; FTTW-R already has distinct wasteland-themed road art.
- `Civilizations/BrotherhoodOfSteel.dds`, `Civilizations/Enclave.dds`, `Civilizations/Ghoul.dds`, `Civilizations/LEGION.dds`, `Civilizations/NewCaliforniaRepublic.dds`, `Civilizations/NewRenoFamilies.dds`, `Civilizations/Raiders.dds`, `Civilizations/SuperMutant.dds`, and `Process/ProcessCulture.dds`: FTTW-R has different custom faction/process art rather than missing vanilla placeholders. These are shown in `same-path-differences-original-r.png` for an explicit visual comparison.

## Source-only art not copied

Twenty additional DDS files in the original button tree had no matching button path in the current XML, so they were catalogued but left out rather than introducing apparently orphaned assets:

`Actions/sentry_actions.dds`, `Actions/skip.dds`, `Civilizations/LEGION_d.dds`, `Civilizations/vegas_d.dds`, `MainScreen/trait.dds`, `Process/ProcessEspionage.dds`, `Promotions/slaver_hunter.dds`, `Traits/trait.dds`, `Traits/traitCounterNegative.dds`, `Traits/traitCounterPositive.dds`, `Traits/traitGain.dds`, `Traits/traitLoss.dds`, `Units/ghoul.dds`, `Units/joincity.dds`, `Units/migration.dds`, `Units/protectron_button.dds`, `Units/sentrybot_button.dds`, `Units/slaver.dds`, `Units/spider.dds`, and `WorldBuilder/salt.dds`.

## Verification and limits

- FTTW-R button-tree count: 117 before the port, 161 after it.
- All 44 newly copied files passed SHA-256 source/destination equality checks.
- Pillow successfully decoded all 161 DDS images in the target button tree.
- The target XML was not changed; this is an asset-only port. No DLL build or in-game rendering test was performed, so final visual confirmation should be done after restarting/reloading the mod.
- Contact sheets: `fallout-source-only.png` and `same-path-differences-original-r.png`.
