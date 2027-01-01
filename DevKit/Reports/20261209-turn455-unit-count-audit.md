# Turn 455 unit-count audit

Snapshot: the latest auto-save is AutoSave_AD-2159-July-Week 1.CivBeyondSwordSave, modified 2026-12-09 06:45:38 UTC. The save header identifies the mod as FTTW-R Test.

The matching AIUnitMix log was modified one second earlier and its latest records are game turn 455. Counts below come from that DLL snapshot. The logger records AI-controlled players, so it excludes the human-controlled player; this is not the full world unit total.

## Summary

- AI and barbarian units recorded: 708
- Distinct unit types: 66
- Logged players with units: 7
- Old assert point: turn 409; this snapshot is 46 turns later.

## Units by category

| Category | Units | Share |
|---|---:|---:|
| Military | 482 | 68.1% |
| Civilian | 186 | 26.3% |
| Operative | 17 | 2.4% |
| Security | 23 | 3.2% |

## Unit totals by logged faction

| Player ID | Faction / leader | Units |
|---:|---|---:|
| 0 | New Reno Families — John Maxson | 233 |
| 1 | Master's Army — Ironhead | 26 |
| 18 | Barbarians | 9 |
| 2 | Brotherhood of Steel — The Master | 239 |
| 3 | Raiders and Slavers — leader defaults | 17 |
| 4 | Enclave — Great Elder | 119 |
| 6 | New California Republic — President Richardson | 65 |

## Most numerous unit types

| Unit type | Count |
|---|---:|
| WORKER | 111 |
| HUMVEE | 45 |
| APC_MELEE | 36 |
| APC_GUARD | 32 |
| PAT52_POWER_ARMOR_WITH_PLASMA_RIFLE | 30 |
| RPG | 29 |
| PAT52_POWER_ARMOR_WITH_MINIGUN | 26 |
| ELITE_BATTLER | 25 |
| SPY | 25 |
| MISTER_HANDY | 24 |
| PAT52_POWER_ARMOR_WITH_GAUSS_MINIGUN | 23 |
| PAT52_POWER_ARMOR_WITH_POWER_WEAPON | 21 |
| HEAVY_GAUSS_GATLING_GUNNER | 21 |
| AUTO_TURRET_MINIGUN | 20 |
| MISSILE_LAUNCHER | 20 |
| CROSSBOW_ARMED_SURVIVOR | 19 |
| PLASMA_MORTAR | 17 |
| HEAVY_GATLING_GUNNER | 14 |
| CITY_GUARD | 14 |
| QRF | 13 |

## Full unit-type breakdown

| Unit type | Count |
|---|---:|
| WORKER | 111 |
| HUMVEE | 45 |
| APC_MELEE | 36 |
| APC_GUARD | 32 |
| PAT52_POWER_ARMOR_WITH_PLASMA_RIFLE | 30 |
| RPG | 29 |
| PAT52_POWER_ARMOR_WITH_MINIGUN | 26 |
| ELITE_BATTLER | 25 |
| SPY | 25 |
| MISTER_HANDY | 24 |
| PAT52_POWER_ARMOR_WITH_GAUSS_MINIGUN | 23 |
| PAT52_POWER_ARMOR_WITH_POWER_WEAPON | 21 |
| HEAVY_GAUSS_GATLING_GUNNER | 21 |
| AUTO_TURRET_MINIGUN | 20 |
| MISSILE_LAUNCHER | 20 |
| CROSSBOW_ARMED_SURVIVOR | 19 |
| PLASMA_MORTAR | 17 |
| HEAVY_GATLING_GUNNER | 14 |
| CITY_GUARD | 14 |
| QRF | 13 |
| SETTLER | 10 |
| HIGHWAYMAN | 7 |
| PLASMA_TROOPER | 7 |
| ROYAL_GUARD | 7 |
| EMP_SOLDIER | 7 |
| SLAVER | 7 |
| SOLDIER_REGIMENT_COMBAT_ARMOR | 6 |
| BATTLER | 5 |
| SURVIVOR | 5 |
| DERIGIBLE_CONVOY | 4 |
| T51B_POWER_ARMOR | 4 |
| ROBOBRAIN | 4 |
| SKILLED_FIGHTER_COMBAT_ARMOUR | 4 |
| TOWN_GUARD_COMBAT_ARMOR | 4 |
| TOWN_GUARD_METAL_ARMOR | 4 |
| HEAVY_MACHINE_GUNNER | 4 |
| TOWN_GUARD_REGIMENT_COMBAT_ARMOR | 3 |
| SENTRY_BOT | 3 |
| FIGHTER | 3 |
| TOWN_MILITIA_REGIMENT | 3 |
| AUTO_TURRET_MINIGUN_POPUP | 3 |
| ENGINEER | 3 |
| SHERIFF | 2 |
| APC_RANGED | 2 |
| CHOSEN_FANATIC | 2 |
| MISTER_GUTSY | 2 |
| DURAFRAME_EYEBOT | 2 |
| T51B_POWER_ARMOR_WITH_MINIGUN | 2 |
| T51B_POWER_ARMOR_WITH_PLASMA_GUN | 2 |
| FIGHTER_METAL_ARMORED | 2 |
| EXECUTIVE_WANNAMINGO_MINING_CONSORTIUM | 2 |
| EXECUTIVE_NEW_CLASSIC_NUKA_COLA_COMPANY | 2 |
| ARMED_SURVIVOR | 2 |
| STUPID_MUTANT_MINIGUNNER | 2 |
| TOWN_GUARD_REGIMENT_METAL_ARMOR | 1 |
| MERCHANT | 1 |
| WANDERER | 1 |
| GREAT_SPY | 1 |
| FIGHTER_REGIMENT_COMBAT_ARMOR | 1 |
| EXECUTIVE_IGUANA_BOB_S_BITES | 1 |
| ENVOY_NCR | 1 |
| ELITE_T51B_POWER_ARMOR_WITH_POWER_WEAPONS | 1 |
| ASSASSIN | 1 |
| ADVANCED_POWER_ARMOR_WITH_POWER_WEAPON | 1 |
| STUPID_MUTANT_FIGHTER | 1 |
| ADVANCED_POWER_ARMOR | 1 |

## Interpretation

Operatives and Security are present (17 and 23). The mix also includes advanced formations: 100 PAT52 Power Armor variants, 32 APC Guard, 36 APC Melee, 20 Missile Launchers, 17 Plasma Mortars, and 25 Elite Battlers. Workers are the largest single type at 111.

The 708 count comprises 699 non-barbarian AI units and 9 barbarian units. The human player is additional and is not counted by this logger.

Sources:
- Auto-save: C:\Users\johnn\Documents\My Games\Beyond the Sword\Saves\single\auto\AutoSave_AD-2159-July-Week 1.CivBeyondSwordSave
- Unit-mix CSV: C:\Users\johnn\Documents\My Games\beyond the sword\Logs\AIUnitMix_20261209_062109_696.csv
