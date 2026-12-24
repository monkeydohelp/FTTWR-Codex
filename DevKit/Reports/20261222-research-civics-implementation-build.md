# Research Civic Implementation — 2026-12-22

## Scope

Implemented the five Research civics in **FTTW-R Test**: Scavenging, Human Testing, Scientific Study, Military Science, and Computer Simulation. Stable was not changed. The work adds no new combat units; the Human Testing flow adds the noncombat Test Subject.

## Implemented components

- **Scavenging:** added the Sifters Yard and Old World Curios, their resource/specialist effects and civic/technology gates, and updated the existing Skavenger. Skavengers can forage eligible unimproved resource plots for 100 Research. `CvUnitAI` now routes Skavengers through the existing Forager resource-gathering behavior.
- **Human Testing:** added the Testing Facility, Test Subject, Subject Cages improvement/build action, and Prepare Lab Rat mission. The mission requires an active Testing Facility, Human Testing, and Slavery or Penal Labour; it creates one subject, adds 100 Research to the current technology, then consumes one captive. Subject Cage progress advances on worked plots, pauses when unworked, and is cancelled/reset when its civic or plot conditions cease to apply. Jet Lab and Stash House content/text were updated as specified.
- **Scientific Study:** added the Wasteland Research Directorate and Post-War Applications Institute with their gates, costs, specialist effects, resource outputs, and player-facing text.
- **Military Science:** added the Ordnance Research Bureau and After-Action Analysis Bureau. The latter has 5 Military Trainer and 5 Protector slots, +3 Great General points, specialist bonuses, and connected-resource XP outputs. The XP list now follows the consolidated handoff, including Pre-War Tech at +10 XP.
- **Computer Simulation:** added Neural Simulator and Behavioral Model. Robot specialist capacity follows city population while the civic is active; specialist reassignment and commerce updates run when the civic changes.
- Added corresponding civic, building, unit, mission, improvement, strategy, help, and Civilopedia text. Native mission dispatch, plot/unit/city handlers, UI widget support, and enum bindings were updated in the DLL source. No in-game Python changes were needed; the DevKit Python generation helper was updated to keep future XML generation in sync.

## Design discrepancy recorded

The Research discussion’s explicit After-Action Analysis Bureau XP list names five resources: Elite Recruits +5, Veteran Recruits +3, Munitions +2, Advanced Munitions +2, and Fusion Cells +2. The consolidated implementation handoff adds Pre-War Tech +10. This build follows the handoff and exposes all six in XML and the building text. The extra Pre-War Tech bonus should be confirmed during design/runtime review.

## Build and deployment

- Built with the VC7.1 Assert toolchain: **170 translation units**, PE32 x86 DLL, 9,048,064 bytes.
- DLL SHA-256: `24DC008E2B005355F9425233B10696B52422F5240A004C910675D9BDDA58AB7A`.
- PDB SHA-256: `DA18BBD69706EB20C6B8946838CC6687A3C4CCABF64825ED2BF5312BF417C1CB`.
- The first two restricted compiler launches failed with `Illegal System DLL Relocation`; the Retry03 local VC7.1 run completed successfully.
- Installed the successful DLL in `Assets/CvGameCoreDLL.dll` under FTTW-R Test. Its SHA-256 matches the build output. The previous installed DLL is backed up at `DevKit/Backups/20261222-research-civics-predeploy-01/CvGameCoreDLL.dll`.
- The final Pre-War Tech XP adjustment was XML/text only and did not require a DLL rebuild.
- Follow-up to the first game launch: corrected the After-Action Analysis Bureau prerequisite from the nonexistent `TECH_ADVANCED_MILITARY_TRAINING` to the defined `TECH_ADV_MILITARY_TRAINING` in both game XML and the generation helper. This is also XML-only and does not require a DLL rebuild.

## Static validation

The following eight changed XML files pass the receiving Civ4 XDR schema check:

- `CIV4CivicInfos.xml` against `CIV4GameInfoSchema.xml`
- `CIV4BuildingInfos.xml` and `CIV4BuildingClassInfos.xml` against `CIV4BuildingsSchema.xml`
- `CIV4ImprovementInfos.xml` against `CIV4TerrainSchema.xml`
- `CIV4BuildInfos.xml`, `CIV4MissionInfos.xml`, `CIV4UnitClassInfos.xml`, and `CIV4UnitInfos.xml` against `CIV4UnitSchema.xml`

Semantic parse/count checks passed: 25 civic, 272 building, 287 building-class, 48 improvement, 43 build, 55 mission, 178 unit-class, and 184 unit records, with no duplicate type IDs. The 2,204 text entries have no duplicate tags. The After-Action Analysis Bureau has six connected-resource XP entries.

## Runtime validation still needed

No game startup or gameplay run was performed. Please validate in a fresh Test game:

1. Start the mod and confirm XML loading, civic/building gates, and the new text/tooltips.
2. Under Scavenging, verify a Skavenger and AI Skavenger choose eligible unimproved resource plots and grant exactly 100 Research per forage action.
3. Test Prepare Lab Rat with Slavery and Penal Labour separately: one captive should be consumed only after a Test Subject is created, with 100 Research added to the active technology.
4. Verify Test Subject city joining and Subject Cage progress, pause, completion, and reset behavior across worked/unworked plots and civic changes.
5. Check both Scientific Study buildings’ city/resource effects and the Military Science specialist/resource outputs. Train units in a city with the After-Action Analysis Bureau to verify each connected resource’s XP.
6. Under Computer Simulation, check Robot specialist assignment limits, city population changes, civic switching, and save/reload behavior.

## Artifacts

- Build script: `DevKit/Scripts/Build-ResearchCivics-VC71-Assert-20261222.ps1`
- Successful build log: `DevKit/Reports/20261222-research-civics-vc71-assert03-build.log`
- Generator/source helper: `DevKit/Scripts/Implement-ResearchCivics-20261222.py`
