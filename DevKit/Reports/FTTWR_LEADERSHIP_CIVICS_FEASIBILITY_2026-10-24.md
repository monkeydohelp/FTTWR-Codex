# FTTW-R Leadership Civics: Phase 0/1 Feasibility

Date: 2026-10-24; candidate: `FTTW-R Test` on C:
Design authority: `C:\Users\johnn\Documents\ChatGPT\FTTW\FTTWR_LEADERSHIP_CIVICS_IMPLEMENTATION_HANDOFF_2026-10-24.md` and `FTTWR_CIVIC_DOCTRINE_REVAMP_PLAN_2026-10-14.md`

## Scope and preservation

The five records were located and their current technology prerequisites confirmed:

| Civic Type | Technology prerequisite |
| --- | --- |
| `CIVIC_CHOSEN_ONE` | `NONE` |
| `CIVIC_STRENGTH` | `TECH_LAW_OF_THE_GUN` |
| `CIVIC_WEALTH` | `TECH_LOCAL_BUSINESS` |
| `CIVIC_MILITARY` | `TECH_CONQUEST` |
| `CIVIC_DEMOCRATIC` | `TECH_DEMOCRATIC_LEADERSHIP` |

The working tree already contains unrelated active art, unit, and specialist UI edits; they were left untouched. Before changing civic data, a recoverable copy was saved at `DevKit/Backups/20261024-leadership-civics-pre-edit/Assets/XML/GameInfo/CIV4CivicInfos.xml` (SHA-256 `B293114DC1106632D1924D2A5CC178E05B284980202F12389D4AD1805418E2D9`). The candidate CivicInfos file now has SHA-256 `A9BA2D67B6B30B0AB73E07B10E8895EC6FBF2D60E3DE50639064AAED6BA37C3D`.

## Native support confirmed

### Civic specialist outputs

`CvInfo_Civics.cpp` parses specialist yield changes, happiness, health, and commerce (`563–574`). Those current fields are sufficient for the approved Strength, Wealth, and Military Trainer yield/happiness/health/commerce deltas. There is no civic-specific specialist experience field/parser: the Military Trainer's additional +1 XP to city-trained units needs a narrow XML/DLL extension; changing the Trainer's base specialist XP would incorrectly affect every civic.

Great Person point production is class-based in building XML (`GreatPeopleUnitClass` / `iGreatPeopleRateChange`, `CIV4BuildingsSchema.xml:201–202, 501–502`). The Great Protector presentation is still the `UNITCLASS_ARTIST` / `UNIT_ARTIST` pair (class record at `CIV4UnitClassInfos.xml:162`; unit at `CIV4UnitInfos.xml:1894–1950`); the unit's display text is Great Protector, while `SPECIALIST_GREAT_PROTECTOR` exists as a specialist record. Approved Great Protector point sources must therefore target `UNITCLASS_ARTIST`; no new class or full Great Artist combat-role conversion is needed.

### Resource sources, connections, and output

- A building's `FreeBonus` is applied/removed by building processing (`CvCity.cpp:3529–3536`). The city plot-group update adds a city's free bonuses to its connected resource ledger (`CvPlot.cpp:1423–1447`), so a civic-gated Monument/Temple can supply a network-connected Tribute/Faith while active and remove that source when its civic is inactive. This is viable for the handoff's source loop; it is not a local-only token.
- `getResourceCapacitySourceCount` reads the city's connected bonus count (`CvCity.cpp:9160–9164`). `ResourceCapacityOutputs` can scale local yield/commerce/health/happiness by available connected copies and active building count (`CvCity.cpp:9454–9488`; parser `CvInfo_Building.cpp:1270–1297`). Outputs do not consume the resource.
- Civic-gated building effects are removed before a civic switch and re-applied only when prerequisites are met afterward (`CvPlayer.cpp:10877–10932`; `CvCity.cpp:3468–3482`). This covers building effects and their `FreeBonus` source lifecycle.
- For project resources required only at construction, use ordinary building/unit bonus prerequisites, not `ResourceCapacityCosts` unless a persistent capacity lease is intended. The latter is tracked separately from a one-time construction gate (`CvCity.cpp:9167–9190`).

### Prerequisites and combat fields

- City population prerequisites are already supported for buildings (`CvCity.cpp:1987–1989`) and units (`CvPlot.cpp:8596–8597`).
- OR building-class prerequisites are parsed and checked for units (`CvInfo_Unit.cpp:1760`; `CvPlot.cpp:8621–8635`) and buildings (`CvInfo_Building.cpp:1119`; `CvCity.cpp:2012–2026`), sufficient for the Vertibird's either/or Triage Center requirement.
- Existing unit XML/schema fields cover suicide and collateral values (`CIV4UnitSchema.xml:700, 785–787`), so the Chosen Fanatic and zero-collateral fighter definitions need no new combat hook.
- Standard civic prerequisites are evaluated by `CvPlayer::isUnitCivicPrereqMet` / `isBuildingCivicPrereqMet` (`CvPlayer.cpp:6906–6954`). Civic-gated units are blocked from movement when their civic is absent (`CvUnit.cpp:8433–8437`), but this alone does not gate every mission.
- `bCapital` is not a capital-only placement flag: when a building with it is added, it makes that city the capital (`CvCity.cpp:10243–10246`). Capital-only structures can use the existing local Capital City building prerequisite where appropriate. No inverse “must not be the capital” XML field/check was found; non-capital counterparts need a narrow new location gate.

## Action audit: gaps requiring targeted work

| Feature | Existing path | Gap before it matches the contract |
| --- | --- | --- |
| Secret Service removes one foreign Authority, hostile first | Authority is stored using the religion/authority city state; `CvCity::setHasReligion(type, false, ...)` removes it and emits normal effects/events (`CvCity.cpp:10411+`). | No unit mission was found for removal or hostile-first target selection. Add a dedicated mission/UI/help/AI route, validate foreign Authority eligibility, spend movement, and retain the unit. |
| Civil Engineer adds 500 Production in any owned city, then is consumed | `MISSION_HURRY` plus a Civil Engineer-only contract in `CvUnit.cpp`; `UNITAI_ENGINEER` routes it to a safe eligible city. | Implemented in the C: Test candidate: owned-city, active unit/building/project production, Democratic prerequisite, 500 base Production, and native unit consumption. In-game action and AI checks remain pending. |
| Trade Caravan earns half Great Merchant payout in a foreign city and is consumed | MISSION_TRADE already pays getTradeGold and consumes the unit; canTrade now checks isCivicPrereqMet(), and trade() rechecks canTrade() before payout. The Trade Caravan XML has half the Great Merchant base payout and multiplier and uses the Merchant AI role. | Civic gate, one-use foreign-city mission, consumption, and half-payout configuration are present. AI target selection and in-game use still need runtime confirmation. |
| Field Commander attaches and its host shuts down outside Military | `MISSION_LEAD` adds the UnitInfo leader promotion and consumes the leader (`CvUnit.cpp:7712–7740`). | `canLead` has no civic guard (`CvUnit.cpp:7744–7782`); `PROMOTION_LEADER` alone cannot distinguish a civic-sensitive attachment. Add/use the dedicated marker and gate the marker-bearing host's actions while Military is inactive; verify save/reload and civic re-entry. |
| Royal Guard stays within city limits | UNITCLASS_ROYAL_GUARD has bCityTied=1; CvUnit::canMoveInto enforces the home-city plot restriction across movement paths while preserving combat and self-defense. | Already present in the current Test candidate; confirm home-city tether and civic interaction in game. |
| Capital-only versus non-capital placements | Local building prerequisites and `bCapital` exist. | Do not use `bCapital` as a placement restriction. Use a local Capital City prerequisite for capital-only records; add a non-capital gate for Monument/Temple and Democratic town counterparts. |
| Military Trainer civic XP | Existing Trainer base experience and civic specialist yield/commerce fields exist. | No per-specialist, civic-specific training-XP field. Add a small parser/schema/runtime path and help text; preserve base Trainer XP and Great General points. |

## Candidate changes and validation

Only the independent, explicitly approved civic scalar/specialist adjustments have been applied in `Assets/XML/GameInfo/CIV4CivicInfos.xml`:

- Strength: Labour and Super Mutant +1 Production; Labour +1 Happiness and -1 Health; Protector and Super Mutant +2 Culture.
- Wealth: number-of-cities maintenance `50 → 20`; Merchant +2 Commerce yield, -1 Happiness, and +8 specialist Gold. Wealth's global -3 Gold remains, so Merchant's net is +5 Gold. The earlier Great Merchant-specific +5 yield and +5 Gold effects were removed in the follow-up below.
- Military: Great General rate modifier `50 → 30`; Military Trainer's old +5 Production/-10 Gold/+10 Culture package is replaced with +1 Food, +2 Production, +1 Happiness, and +2 Culture. The separate +1 training XP remains pending the extension above.

The pre-existing Doctor/Ghoul specialist entries visible in the Git diff were present in the pre-edit snapshot and were preserved. No new resources, buildings, units, text, art, Python, or DLL code were added in this pass. Static validation passed with `Validate-Civ4Xdr.ps1` against `CIV4GameInfoSchema.xml`; scoped `git diff --check` passed. No game runtime was run, so this is not runtime acceptance.

## Recommended next implementation order

1. Run focused in-game checks for non-capital building placement, Military Trainer XP, the Field Commander shutdown/re-entry path, and the Truck/Medevac prerequisite/upgrade path.
2. Define the remaining approved resources and civic-gated buildings, using `FreeBonus` as network sources and `ResourceCapacityOutputs` for per-connected-copy benefits; use ordinary prerequisites for one-time construction gates.
3. Verify the implemented Secret Service action and the existing Royal Guard city-tied restriction in game. The Trade Caravan and Civil Engineer action paths are also in the Test candidate; runtime checks remain pending.
4. Complete remaining help/AI routes, run the full static reference/schema audit, and keep any release synchronization separate.

## Follow-up implementation pass — 2026-10-24

The first two prerequisite gaps are now represented in the C: Test candidate:

- Buildings accept optional `bNonCapital` XML metadata. It is included in the building schema/parser and appended to the XML-info cache behind its own save flag. `CvCity::canConstruct` rejects a flagged building in the capital on the authoritative path before the Python override; no building records opt into this field yet.
- Civics accept `SpecialistExperienceChanges` entries. The active civic's per-specialist amount is multiplied by assigned plus free specialists in the city and added to city production XP. `CIVIC_MILITARY` grants each `SPECIALIST_MILITARY_TRAINER` +1 starting XP to units trained in that city. The existing Military Trainer base `iExperience=2` is unchanged. Civic XML-cache serialization uses a separate optional flag to preserve older cache records.
- The Military civic help text now calls out the trainer XP benefit.

Static checks passed: `CIV4CivicInfos.xml` and `CIV4BuildingInfos.xml` each pass the XDR structure validator; the edited Fallout text XML is well formed; the Military civic has exactly one +1 Trainer XP entry; the Trainer's base XP remains 2; and scoped `git diff --check` reports no whitespace errors. The active C: Test source was then clean-rebuilt with the installed VC7.1 toolchain as `TARGET=Assert` (`/Zd`, `/DEBUG`, `FASSERT_ENABLE`), using the Civ4SDK/Windows SDK and the local FTTW Boost 1.32/Python 2.4 dependency copy. The missing `fastdep.exe` was bypassed with a clean generated-object/PCH rebuild. Build and deployed DLL SHA-256 values match (`5D4E315A407058CA3AA5EF18024E9E606CA01E4E0A52C3A3D8F2FE63C7DA3B61`); the deployed PDB SHA-256 is `2001B00028CE5583BFCF7A35DE11583253FE9CC43BA4504E98C73EF0A1231B12`. The previous Test DLL/PDB are recoverably backed up at `DevKit/Backups/20261024-civic-hooks-predeploy-01`. No in-game runtime or save/reload check has been performed, so this is a compiled and deployed Test candidate, not runtime acceptance or a release sync.

## Follow-up implementation pass — 2026-10-24: Field Commander

The approved Military Field Commander has been added to the Test candidate. `UNIT_FIELD_COMMANDER` is trained at the War Council for 1,000 Production after Military Out Posts, requires Military Leadership, consumes one population on completion, has one movement, and has no Recruit requirement or national limit. Its Great-General-style `MISSION_LEAD` grants the standard Leader promotion and 20 XP, transfers the dedicated `PROMOTION_FIELD_COMMANDER` marker to the host, and consumes the Commander. The marker-bearing host is civic-ineligible outside Military and becomes eligible again when Military Leadership is restored. The marker promotion is made unavailable as a normal level-up choice; the Commander has no settlement, Military Academy, or Talon Company actions.

Validation: UnitInfo and UnitClassInfo pass the receiving XDR schema checks; Type IDs/localization and War Council, Military Out Posts, Military civic, Leader promotion, and button-art references were checked; focused `git diff --check` passed. A clean full VC7.1 `TARGET=Assert` build completed with `/I.`, `/Zd`, `/DEBUG`, and `FASSERT_ENABLE`; the Test DLL SHA-256 is `ED02852019145863ECABF114FD86C380371FBC1A6BF93F0909FDAA6295DBFCA5`, matching the deployed `Assets/CvGameCoreDLL.dll`. The PDB SHA-256 is `1F2499464D368F36106EF31986196C5DD2DA12DB7F6BB8253B58BFB0B047B7AA`. The previous deployed DLL/PDB are recoverably backed up at `DevKit/Backups/20261024-field-commander-prebuild-01`. The in-game training, attach, civic-switch/re-entry, and save/reload checks remain pending; this is a compiled Test candidate, not runtime acceptance or release synchronization.

## Follow-up implementation pass — 2026-10-24: Military medical units

Added the approved `UNIT_COMBAT_MEDIC_TRUCK` → `UNIT_VERTIBIRD_MEDEVAC` path to the Test candidate. The Truck uses Combat Medicine, 4 strength, 2 movement, 6,000 Production, one population on completion, no resource requirement, and no Recruit-capacity requirement. It keeps the Doctor's `PROMOTION_FIRST_AID` and `PROMOTION_DOCTOR` healing promotions and `ART_DEF_UNIT_DOCTOR` art. Medevac uses Rotary Flight, 4 strength, 3 movement, 10,000 Production, city population 40, Fusion Cells, one population on completion, and upgrades from the Truck. Both are Military-civic gated. Direct build requires either Triage Center; Medevac also requires either Air Base class.

Because standard unit XML could express only one OR group, added optional `PrereqOrBuildingClassGroups` metadata for additional independent groups. Unit XML parsing, cache serialization behind a new non-colliding save flag, and `CvPlot::canTrain` enforce each group as AND-of-ORs. Existing unit definitions and old XML-info caches receive neutral defaults.

Validation: UnitInfo and UnitClassInfos passed the receiving XDR validator; edited XML files parse; exact unit values, class/tech/resource/civic/upgrade/art references, and the retained Doctor promotions were checked. A full VC7.1 `TARGET=Assert` rebuild was forced by invalidating the PCH, compiled all translation units, and linked successfully. The deployed Test DLL SHA-256 is `9406C1036608247E0A016D1834818607F881DEDD6FCF3A1FC846B9E4E44BF28C`, matching the build output; the PDB SHA-256 is `18E9E299D9889499812228C693352407771CD51C21461F1FFC0F8EEA6F0F7BFB`. Pre-deploy DLL/PDB copies are recoverable at `DevKit/Backups/20261024-medevac-prereq-predeploy-01`. In-game direct-build combinations, upgrade behavior, civic switching/re-entry, and save/reload checks remain pending; this is a compiled Test candidate, not runtime acceptance or release synchronization.

## Follow-up implementation pass — 2026-10-24: Wealth specialist effects

Removed the Wealth civic's direct `+5 YIELD_COMMERCE` and `+5 COMMERCE_GOLD` modifiers for `SPECIALIST_GREAT_MERCHANT`, as the approved contract limits those bonuses to ordinary Merchants. `SPECIALIST_MERCHANT` remains at +2 `YIELD_COMMERCE`, +8 direct `COMMERCE_GOLD`, and -1 Happiness. The existing -3 all-specialist Gold modifier was deliberately preserved, so the Merchant's net civic Gold change is +5; all other Wealth fields remain unchanged.

`CIV4CivicInfos.xml` passes the receiving XDR validator and targeted checks confirm the exact Merchant vectors and no Great Merchant entries in the three specialist-specific containers. No DLL change was necessary; the currently deployed Test DLL remains `9406C1036608247E0A016D1834818607F881DEDD6FCF3A1FC846B9E4E44BF28C`. The civic screen and in-game specialist outputs still need human verification.

## Follow-up implementation pass — 2026-10-24: Wealth Trade Hub

Added the approved `BUILDING_TRADE_HUB` / `BUILDINGCLASS_TRADE_HUB` data to the Test candidate. It requires Trade Caravans, Wealth, and city population 30; costs 2,000 Production; and has no area or empire limit. While active, it provides +5 Commerce, +2 Great Merchant points per turn, five Merchant slots, and +1 Commerce per connected Books, Nuka-Cola, pre-War Booze, pre-War Clothing, and pre-War Goods. The existing Caravanserai art is reused temporarily; its trade-route bonuses, Market prerequisite, and resource production bonuses were not copied.

BuildingInfo and BuildingClassInfo pass the receiving XDR validator; all three edited XML files parse; the referenced civic, technology, class, art, specialist, bonus, and text IDs were checked; and targeted checks confirm the exact contract values. Existing civic-gated building processing deactivates effects outside Wealth and reapplies them when Wealth is restored. This is XML-only and leaves the current Test DLL unchanged (`9406C1036608247E0A016D1834818607F881DEDD6FCF3A1FC846B9E4E44BF28C`). In-game construction, connected-resource output, specialist slots, Great Merchant points, and civic switch/re-entry still need runtime verification.

## Follow-up implementation pass — 2026-10-24: Wealth Caravan Company Office

Added the approved `BUILDING_CARAVAN_COMPANY_OFFICE` / `BUILDINGCLASS_CARAVAN_COMPANY_OFFICE`. It requires Assault Rifles, Wealth, a city population of 15, and Munitions when constructed; costs 2,000 Production; has no area or empire cap; and provides +5 Commerce plus +2 Great Protector points per turn while Wealth is active. Population and Munitions are ordinary construction prerequisites, not continuing effect gates. Great Protector points target `UNITCLASS_ARTIST`, which is the existing class mapped to the Great Protector presentation; no new Great Person class or deferred combat-role conversion was introduced. The existing Bank art is reused as a visual placeholder.

BuildingInfo and BuildingClassInfo pass the receiving XDR validator; the edited XML files parse; the exact civic, tech, Munitions, Great Person class, art, and text references were checked; and targeted checks confirm the approved outputs, population/cost constraints, empty specialist/resource-output lists, and unlimited class caps. The earlier feasibility note's incorrect `UNITCLASS_GREAT_PROTECTOR` statement was corrected. This is XML-only and leaves the current Test DLL unchanged (`9406C1036608247E0A016D1834818607F881DEDD6FCF3A1FC846B9E4E44BF28C`). In-game construction, Great Person point production, and Wealth switch/re-entry still need verification.

## Follow-up implementation pass — 2026-10-25: Democratic Senate

Added the approved `BUILDING_SENATE` / `BUILDINGCLASS_SENATE` and the network resource `BONUS_SENATOR` to the C: Test candidate. The Senate requires Democratic Leadership technology and the Democratic civic, costs 10,000 Production, is limited to one per player, and uses a local Palace prerequisite for capital-only placement (not `bCapital`). While active, it supplies one Senator, provides ten Politician slots and +10 Great Person points per turn, and applies -10 Food and -20 Gold Commerce to its city. The existing civic-gated building path is expected to switch these effects and the resource off outside Democratic and reactivate them when it returns.

The Senate reuses Courthouse art/audio; Senator temporarily reuses the Gold bonus icon. Its Great Person rate now targets the distinct `UNITCLASS_GREAT_POLITICIAN`. Politician points generate `UNIT_GREAT_POLITICIAN`; Priest points remain mapped to `UNIT_PROPHET`, whose settled specialist remains `SPECIALIST_PRIEST`. The new type has its own Great Person bar icon and map button; its map model currently reuses the standard Great Artist mesh. Its unique political action set remains deferred.

BuildingInfo, BuildingClassInfo, and BonusInfo pass their receiving XDR validators. All four edited XML files parse, the exact Senate fields and class caps were checked, all five localization tags are present, and scoped `git diff --check` passes. This is XML-only; no DLL was rebuilt or deployed, and in-game capital placement, resource connectivity, outputs, and civic switch/re-entry still require runtime verification.

## Follow-up implementation pass — 2026-10-25: Democratic Authority effects and civic gated content

Set Democratic's native state-Authority fields to +2 Happiness, +20% Unit Production, and +20% Building Production in cities containing the player's Authority. The existing civic-help builder already derives civic-gated unit and building names from their AND/OR civic prerequisite arrays; the in-game Civics screen and both Civilopedia civic routes call that builder, so the newly added gated content is included without hard-coded lists.

Added the approved Ministry of Education/Public School and Department of Worker Safety/Employment Office pairs to the C: Test candidate, with Education and Safety Standards network sources. The existing Senator, Municipal Supply, Senate, Town Hall, Chamber of Commerce, and Trade Bureau records are also in the candidate. The separate resource loop and unit-action acceptance checks remain open.

CIV4CivicInfos.xml parses after the Democratic Authority change, and the scoped XML diff check reports no whitespace errors. No DLL was changed or rebuilt in this XML-only pass. In-game civic help, Authority-city bonuses, building placement, resource connectivity, and civic switch/re-entry remain to be confirmed.


## Follow-up implementation pass — 2026-10-25: Democratic Civil Engineer

Added `UNIT_CIVIL_ENGINEER` / `UNITCLASS_CIVIL_ENGINEER` to the Test candidate. It requires the Democratic civic, Employment Office, Bill of Rights, and Building Materials; costs 1,000 Production; consumes one population on completion; has one movement; and has no per-player cap. Its built-in Hurry action adds 500 base Production to active unit, building, or project production in any owned city, then consumes the Engineer. The narrow DLL exception preserves all ordinary Hurry restrictions for other units. Its AI routes it to a safe owned city with eligible production.

Validation: UnitInfo passed `CIV4UnitSchema.xml` XDR validation; UnitClassInfos and text XML parse; the exact prerequisites and numeric values were checked; and scoped `git diff --check` passed. The VC7.1 `TARGET=Assert` incremental build recompiled `CvUnit.cpp` and `CvUnitAI.cpp` and linked successfully. Build and deployed Test DLL SHA-256 values match: `3055F938BA2D4E6F9ADF1C94A025C8588B4FF4CEE27EE3B3AB030B9D1FBF8199`; the PDB hash is `FED75DE3FF1B11372B340D0553805EA6542893BF359D26C637FA6E10B62679C9`. The previous runtime DLL and PDB are backed up at `DevKit/Backups/20261025-civil-engineer-predeploy-01`. The game was not launched. In-game availability, production amount, unit consumption, AI use, civic exit/re-entry, and save/reload remain to be checked.

## Follow-up implementation pass — 2026-10-25: Democratic Secret Service action

Added UNIT_SECRET_SERVICE / UNITCLASS_SECRET_SERVICE to the C: FTTW-R Test candidate. The unit requires the Democratic civic, Printed Currency, and the Senate; it costs 1,000 Production, consumes one population on completion, has 20 combat strength and 10 ranged strength at range one with an 80% maximum damage limit, and is capped at five per player.

Added the visible MISSION_REMOVE_AUTHORITY action. It removes one Authority whose religion is not the state religion of this player from the current city, prioritizes factions at war and then factions the player views least favorably, spends the unit movement, and retains the unit. The AI routes Secret Service units to eligible cities.

The Royal Guard restriction did not need a new code path: UNITCLASS_ROYAL_GUARD already sets bCityTied=1, and CvUnit::canMoveInto enforces movement within the home city plot area. The remaining requirement is in-game confirmation.

Static validation: UnitInfo, UnitClassInfo, and MissionInfo passed the receiving XDR validator; the edited unit, class, mission, and text files parse; the Democratic civic, Senate, Printed Currency, class cap, combat values, population cost, mission, and all seven localization tags were checked. Scoped git diff --check reported no whitespace errors.

A clean VC7.1 TARGET=Assert rebuild compiled all 170 object files and linked successfully. Build and deployed Test DLL SHA-256 values match: 0D23D5BD8C5FCEE08379BD207EAD17CF13EBD13E572A8298DA15ED72B444C29D. PDB SHA-256: C0D3E9010B059AE38510AA1BE63AB10A48E820FD074B0B878CD74DD76FB7EBA0. The previous deployed DLL and PDB are recoverable at DevKit/Backups/20261025-secret-service-predeploy-01.

Civ IV was closed during deployment and was not launched afterward. In-game unit availability, targeting order, action repeatability, movement cost and unit retention, AI routing, civic exit/re-entry, save/reload, and Royal Guard city-tied movement remain to be verified. This build is for FTTW-R Test; no release synchronization was performed.

## Follow-up correction — 2026-10-25: Civil Engineer technology identifier

The startup assert was caused by the Civil Engineer UnitInfo referring to TECH_BILL_OF_RIGHTS. The technology definition uses the exact type TECH_BILL_O_RIGHTS. Corrected the unit prerequisite to match the definition.

CIV4UnitInfos.xml passes the receiving XDR validator, and a cross-reference scan confirms every unit PrereqTech resolves to a Type in CIV4TechInfos.xml. This is an XML-only correction; the deployed DLL is unchanged. Restart the game to load the corrected XML.

## Follow-up implementation pass — 2026-10-25: Strength civic combat content

Added the Strength-gated Iron House and Proving Pit, the generated Champion resource, and two melee units to the FTTW-R Test XML.

- Iron House: Pugilism + Strength, 10,000 Production, one per player. It supplies one Elite Recruit and grants, per connected Champion, +5 unit XP, +5 Production, +1 Happiness, +5 Gold, and -2 Food in its city.
- Proving Pit: Gambling + Strength, 2,000 Production, no player cap. Each active Pit supplies one Champion, +2 Great Protector Great Person points through the existing Artist unit class, +5 unit XP, +4 Happiness, +5 Culture, -4 Food, and -4 Health.
- Prize Fighter: requires Strength and an Iron House; costs 1,000 Production, has 30 strength and 1 movement, and consumes one Elite Recruit plus two population on completion.
- Pit Champion: requires Strength and an Iron House; costs 800 Production, has 25 strength and 1 movement, and consumes one Champion plus two population on completion. Both units have zero collateral damage and reuse the existing `ART_DEF_UNIT_FIGHTER` art definition.

The buildings and units use `PrereqAndCivics` for Strength, so the existing civic-help builder includes them in the Strength gated-content lists. The unit and building art tags reuse existing mod assets. The Iron House has no flat yield bonus; its outputs come from connected Champions only.

Validation: BuildingInfo, BuildingClassInfo, UnitInfo, UnitClassInfo, and BonusInfo each pass their receiving XDR schema validator. All six edited XML files parse. Targeted checks confirm the approved civic/tech gates, caps, costs, outputs, resource consumption, fighter art reference, and localization keys. Scoped `git diff --check` passes.

This pass changes XML only; the existing Test DLL was not rebuilt. Civ IV was not launched. In-game building placement, resource connection and civic-switch behavior, outputs, training costs, and unit appearance remain to be verified. Stable and main were not changed.## Follow-up correction — 2026-10-26: Great Prophet settlement label

`UNIT_PROPHET` already offers the hidden `SPECIALIST_GREAT_PRIEST` settlement specialist. This internal Type ID is distinct from the ordinary `SPECIALIST_PRIEST` and uses the Great Prophet specialist art; Shaman and Priest both generate `UNITCLASS_PROPHET` points. The earlier Democratic Senate note incorrectly said Great Prophets settle as `SPECIALIST_PRIEST`. Kept the existing Type IDs and corrected the player-facing label and specialist strategy text to “Great Prophet.”

This is an XML text-only correction; no DLL change was needed. The game was not launched, so the visible in-game label still needs a fresh load check.
