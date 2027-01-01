# FTTW-R Test building and resource economy audit

**Snapshot:** installed FTTW-R Test data read on 2026-12-31. This is a static audit of XML, the USA map script, and the installed DLL source. The Barracks cleanup and National Capital revision are applied below; no game session was run.

## Audit files

- [Item cost register](20261230-building-economy-item-cost-register.csv) — all 272 buildings, 184 units, and 116 technologies, with production/research cost, era, resource gates, leases, population cost, recruitment capacity cost, and key prerequisites.
- [Building inventory](20261230-building-economy-building-inventory.csv) — fixed yield and commerce changes, resource outputs and costs, free resource declarations, specialist slots and effects, and Vault gates.
- [Building effect details](20261230-building-economy-building-effects.csv) — 789 nonzero scalar or structured effects, including modifiers, defense, health, happiness, trade, and other building fields.
- [Resource output entries](20261230-building-economy-resource-output-entries.csv) — all 1,039 ResourceCapacity output rows, including scope and duplicate-key count.
- [Resource summary](20261230-building-economy-resource-summary.csv) — all 49 bonus resources, access, capacity-cost and lease counts, output building counts, bonus-conditioned effects, improvement yields, and a gross class-envelope output profile.
- [Resource flow and use ledger](20261230-building-economy-resource-flow-uses.csv) — building and unit prerequisites, capacity costs and leases, building free-source declarations, corporation inputs/products, improvement yields, and the FTTWR USA strategic-resource floor targets.
- [Bonus-conditioned building effects](20261230-building-economy-resource-conditional-effects.csv) — 382 resource-conditioned production, health, and happiness effect rows: 346 production modifiers, 20 health changes, and 16 happiness changes. These use different activation/count rules from ResourceCapacity output rows.

## How resource output is calculated

The custom building output syntax is resource, output type, amount, and optional scope. CITY is the default. The DLL calculates a CITY output as:

**active building count × currently available connected city copies × amount**

A VICINITY output uses a yes/no local-presence check and multiplies by active building count; nearby copy count does not scale it. Available city copies are connected source copies minus generic capacity committed by queued reservations and unit capacity costs, then minus leases held by constructed buildings. Ten of the twelve unit capacity-cost declarations set ResourceCapacityConsumesOnCompletion=1; those costs stay committed after completion and unit death. The other two are unit-owned leases released when the unit dies. Every matching output row is accumulated, so duplicate keys stack. See [CvCity.cpp](../../CvGameCoreDLL_Source/CvCity.cpp#L9672), [unit completion](../../CvGameCoreDLL_Source/CvCity.cpp#L12279), [unit lease release](../../CvGameCoreDLL_Source/CvUnit.cpp#L621), and [CvInfo_Building.cpp](../../CvGameCoreDLL_Source/CvInfo_Building.cpp#L1686). COMMERCE_SCIENCE is accepted as a research alias by the parser.

Resource prerequisites are access gates. They do not by themselves consume copies. ResourceCapacityCosts is the explicit capacity-cost declaration. Buildings hold their lease while constructed; units either hold a lifecycle lease or permanently commit the cost on completion according to their XML flag. Corporation input gates are not leases. The ledgers keep these separate so “resource use” does not overcount every unit that can require a bonus.

The gross class envelope in the resource summary adds the strongest XML variant from each building class for each resource/output/scope. It assumes all selected classes can operate together in one city. It ignores technology timing, civic conflicts, Vault and faction restrictions, city availability, map geography, and other runtime conditions. It is a catalogue ceiling for triage, not a reachable city total. Improvement BonusTypeStruct yields are recorded as raw tile yield units and are not added to city building throughput.

## Findings that need review first

### Barracks test values removed

The standard Barracks at [CIV4BuildingInfos.xml line 10](../../Assets/XML/Buildings/CIV4BuildingInfos.xml#L10) now has ten resource output rows. Its base XML iCost remains 1,875 Production before game-speed scaling, it now requires Conquest, and it remains the no-Vault version. The Corn capacity cost is empty and the population capacity cost is zero.

The Silver-to-Production and Corn-to-Food/Research rows were removed along with both test comments. A pre-edit copy is saved at [the Barracks cleanup backup](../Backups/20261230-building-economy-pre-barracks-edit.xml). The remaining per-copy outputs are martial: Munitions +2 Culture and +1 Production; Junk +3 Culture and +1 Production; Advanced Munitions +4 Culture and +2 Production; Combat Drugs +4 Culture and +3 Production; Fusion Cells +4 Culture and +2 Production.

The matching Vault version is BUILDING_V_MILITARY_BILLET. It costs 2,500 Production and now shares the Conquest technology gate. It shares those martial output groups, has a second +3 Combat Drugs Production row and a -2 Health Combat Drugs output, and has no Corn or population cost.

### National Capital gate and cost revision

The National Capital at [CIV4BuildingInfos.xml line 1312](../../Assets/XML/Buildings/CIV4BuildingInfos.xml#L1312) now costs 1,250 Production. It requires Capital City technology, a Palace-class building (Capital Grounds by default for playable factions), at least 15 population, Fledgling culture, and a non-vassal owner. The nearby Vault and Great Palace exclusions were removed. Its text now names Capital City rather than Currency. Capital Grounds is already the default Palace-class building for playable factions; the non-playable Barbarian entry remains NONE.

### Resource output rows consolidated

The installed output loop adds repeated rows with the same key. Mining Company and Vault Mining Facility now give +10 Gold commerce for one connected Gold copy in the city vicinity, then +3 for each additional available connected copy. Vault Military Billet now expresses its +6 Combat Drugs Production as one row instead of two +3 rows. No duplicate resource/output/scope keys remain.

### Large per-copy rates

Each rate below is a per-turn output for one currently available CITY copy. Base XML building and technology iCost values are shown before game-speed scaling and in their own currencies; the ratio is not a payback calculation.

| Building | Resource output | Base building iCost | Base technology iCost |
| --- | --- | ---: | ---: |
| Coal Plant / Vault Coal Generator | Coal: +5 Research | 6,000 Production | Abolition of Slavery: 10,000 Research |
| Nuclear Facility / Vault Nuclear Laboratory | Uranium: +20 Gold and +20 Research | 15,000 Production | Nuclear Weapons: 11,000 Research |
| Prime Robot Facility | Pre-War Tech: +20 Gold and +20 Research | 25,000 Production | Mega Combat Robot: 16,000 Research |
| Cash Printer / Vault Cash Printing System | Books: +20 Gold and -5 Research per copy | 5,000 Production | Printed Currency: 5,600 Research |
| Advanced FEV Factory / Vault Advanced FEV Factory | Combat Drugs: +20 Gold | 18,000 Production | Advanced FEV: 14,000 Research |
| Vault Digital Library | Books: +10 Research per available copy | 1,200 Production | Writing: 60 Research |
| Public School | Senator: +20 Production | 1,000 Production | Bill of Rights: 12,000 Research |

The Vault Digital Library and Public School deserve early timing review: each has a low building cost against its output, and the Library’s technology is very early. That is a balance flag for scenario review, not a proposed value change.

## Resource demand and output profile

The XML contains 1,039 ResourceCapacity output rows across 217 buildings and 42 resources. The current output syntax supports up to 32 rows per building; the largest current list has 14. The full per-resource results, including positive and negative health/happiness effects, are in the resource summary.

| Resource | Unit prerequisite rows, direct + alternatives | Unit capacity-cost rows | Output rows / buildings | Selected gross class envelope examples |
| --- | ---: | ---: | ---: | --- |
| Pre-War Tech | 7 + 29 | 0 | 116 / 52 | +172 Research; +76 Gold; +72 Production |
| Fusion Cells | 6 + 32 | 0 | 106 / 49 | +78 Research; +61 Production; +58 Gold |
| Combat Drugs | 0 + 0 | 0 | 73 / 33 | +75 Gold; +36 Culture; -11 Health |
| Advanced Munitions | 31 + 0 | 1 | 50 / 25 | +60 Culture; +30 Production; +30 Gold |
| Books | 0 + 0 | 0 | 38 / 22 | +33 Research; +46 Gold |
| Munitions | 43 + 1 | 1 | 33 / 19 | +27 Production; +17 Culture; +16 Research |
| Junk | 8 + 7 | 0 | 28 / 24 | +27 Production; +13 Culture |

These envelope values combine different building classes and can be mutually unreachable. The table helps identify where to review first; it does not claim a city can realize every number.

The model has 103 direct unit resource prerequisite rows and 72 alternative prerequisite rows. Building records have two direct resource gate rows and seven PrereqBonuses gate rows. Corporation records have 37 resource prerequisite rows and one product declaration. There are twelve unit ResourceCapacityCosts declarations: ten permanently commit capacity on completion, while two are unit-owned leases released at unit death. No building resource capacity cost remains after the Barracks cleanup.

| Resource | Unit | Capacity use |
| --- | --- | --- |
| Advanced Munitions | Securitron Mk II | 1 permanently committed on completion |
| Munitions | Sentry Bot | 1 permanently committed on completion |
| Advanced Recruits | MASH, Militia Commander, Prize Fighter, Raider Lord | 1 each permanently committed on completion |
| Bounty Hunter | Bounty Hunter | 1 active unit lease, released at death |
| Citizen Police | Citizen Police Officer | 1 active unit lease, released at death |
| Faith | Chosen Fanatic | 1 permanently committed on completion |
| Liberty Prime Core | Liberty Prime | 1 permanently committed on completion |
| Champion | Pit Champion | 1 permanently committed on completion |
| Tribute | Royal Guard | 1 permanently committed on completion |

These amounts are per declared unit instance, not total player demand. A consumed-on-completion cost permanently commits capacity; it is not a physical resource destruction. The full ledger also lists 67 building free-source declarations and 53 resource-specific improvement yield profiles.

## Cost and progression benchmarks

Positive XML costs use nearest-rank quartiles. Production and Research remain separate currencies.

| Record family | Total records | Positive costs | Q1 | Median | Q3 | Maximum |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Buildings, Production | 272 | 260 | 1,250 | 3,200 | 8,000 | 30,000 |
| Units, Production | 184 | 168 | 500 | 6,000 | 10,800 | 500,000 |
| Technologies, Research | 116 | 116 | 150 | 2,400 | 9,000 | 20,000 |

The nonpositive building and unit records are counted but excluded from those quartiles. One is the zero-cost UNIT_TEST_SUBJECT. Keep test/placeholders separate when deciding balance medians. The 500,000 unit maximum is an extreme late-game value and should be reviewed against its intended role.

Technology cost medians by era are Ancient 40, Classical 1,200, Renaissance 4,000, Industrial 8,000, Modern 13,000, and Future 20,000 Research. Game-speed percentages multiply the underlying XML prices: Quick 67%; Normal 100%; Epic 150%; Marathon uses 200% unit training and 250% building construction and research.

Six FEV factory/lab building variants are gated by the Human Testing civic and cost 16,000–18,000 Production. Verify that civic dependency is intentional for the current content; those buildings’ gates are present in the item cost register.

## Map supply and next review pass

The FTTWR USA map script defines a 104 × 60 baseline. It uses defined urban, facility, and food resource POI packages, then attempts scaled strategic floors of 42 Advanced Munitions, 48 Fusion Cells, and 30 Gold. Gold also has 21 historical mining-district POIs across 13 states, weighted toward the largest producing regions represented on this continental map. Its placement search is wider because the Gold bonus is hills-only and restricted to eligible wasteland terrain. Gold is marked for starting-area normalization, so the engine can also add it near player starts; `iTilesPer=0` means it has no ordinary map-wide placement setting. Alaska, a major 1950s producer, lies outside this map's footprint. The district history and production weighting follow [USGS Professional Paper 610](https://pubs.usgs.gov/publication/pp610) and the [1950–60 production-by-state table](https://www.govinfo.gov/content/pkg/GPO-CRECB-1961-pt2/pdf/GPO-CRECB-1961-pt2-2-2.pdf#page=23). The script also trims Coal and Uranium toward scaled targets of 24 and 16. Placement attempts can fall short when suitable plots do not exist, so these are targets, not measured final map counts. Because CITY output scales with connected available copies, resource supply needs a map-size and actual network check.

Current review order:

1. Compare resource availability and output power as groups, including explicit map placements and building-granted sources.
2. Compare the strongest resource-linked building outputs with their building and technology costs and timing.
3. Check actual connected resource counts per map size for Munitions, Advanced Munitions, Fusion Cells, and Pre-War Tech against their unit gates, leases, and building outlets.
4. Build reachable city packages by era and compute the combined building output for those packages, not the all-class ceiling.
5. Compare each package’s cumulative output with its construction costs, available unit costs, and technology research costs at that progression point.
6. Follow with controlled in-game checks for 0, 1, and 2 connected copies, nearby-only resources, queued reservations, and an active unit lease. Runtime output, AI valuation, map placements, UI text, and balance are not verified by this report.

## Snapshot integrity

The source files have different timestamps, so this is a current installed-file snapshot rather than a synchronized build manifest. The installed DLL is dated 2026-12-22, while the building XML is dated 2026-12-30 and the technology XML is dated 2026-12-29. Confirm runtime evidence before treating static values as observed gameplay. Stable was not touched.

| Source | Modified | SHA-256 |
| --- | --- | --- |
| Assets/XML/Buildings/CIV4BuildingInfos.xml | 2026-12-31 | DA55ACF2BEE29150C8C895384B1919897BC410696F1836B06C07F33C73668C68 |
| Assets/XML/Text/PoliticalAuthority_CIV4GameText.xml | 2026-12-30 | 7C990766BD0A950BFD13E64E4A57C07494DB142A765C4BA849F985428E57AD5B |
| Assets/XML/Units/CIV4UnitInfos.xml | 2026-12-27 | 0DD1EE7DA5BAE4AFBAFC2E716F1223BBE1F79CFA39368C1FC18BBDEC2DF94916 |
| Assets/XML/Technologies/CIV4TechInfos.xml | 2026-12-29 | FE2577C35C9BAC2C699B02B421B9FBF6CF4493A2EE4D65ECC440493BAA178AB1 |
| Assets/XML/Terrain/CIV4BonusInfos.xml | 2026-12-28 | 09A87945867B22587461674EB4C510EEA713B9DDF325867C39B716F53FA67341 |
| Assets/XML/Terrain/CIV4ImprovementInfos.xml | 2026-12-22 | 75DD13F4654059BAFBAFF685F0FDAEC3262F5F74BE05CC2BAA98BDB2BCFA96BD |
| Assets/XML/GameInfo/CIV4CorporationInfo.xml | 2026-12-10 | CBEB58D4355F5F1860A903A62C5EF2D81226EEE965A3D63C754C6296686EB18D |
| Assets/XML/GameInfo/CIV4GameSpeedInfo.xml | 2026-08-11 | 86C5C61739B98B71BE912EBDAF345C341B0FA45D650282685D4282EAD7ADDBCB |
| PrivateMaps/FTTWR_USA.py | 2026-12-18 | 0BF0D9B142B8831ED2CC6611B6C042A8226FB62B62B34D7457B0BAC5474385CE |
| Assets/CvGameCoreDLL.dll | 2026-12-22 | 0E19E58159971E64E43C32294F06E49385F4BA92F3603818F2A4D5995B38809D |













