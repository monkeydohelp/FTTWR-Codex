# Armed Survivor progression review — 2026-11-03

Lane: FTTW-R Test  
Evidence: XML and source inspection only; no gameplay change, DLL build, or in-game test was performed.

## Current state

The earlier proposal to charge `UNIT_ARMED_SURVIVOR` a Basic Recruit was reverted after identifying the risk of removing the only practical early combat option. The current unit record remains a 50-production unit with `TECH_IMPROVISED_WEAPONS`, a one-population cost, no Recruit tier cost, and no permanent Recruit cost. Its class is `UNITCLASS_WARRIOR`. Its two `UnitClassUpgrades` entries are `NONE`, so it has no upgrade path.

## Confirmed obsolescence and upgrade behavior

- The technology schema has no unit-obsolescence field. The unit schema exposes `UnitClassUpgrades`.
- `CvCity::allUpgradesAvailable` recursively follows the unit-class upgrade links and checks whether the target can be trained in that city, including its technology, civic, building, bonus, and Resource Capacity requirements.
- `CvCity::canTrain` blocks production of an older unit when its upgrade chain is fully available. `CvCity::upgradeProduction` also transfers queued production to the available upgrade.
- The AI has an automatic upgrade pass. `CvUnitAI::AI_upgrade` prefers a target only when its AI value is better and `canUpgrade` passes. Upgrading still depends on the unit being ready, sufficient gold, an eligible upgrade city, and target Resource Capacity.
- The AI also has maintenance-pressure scrapping for some surplus defenders, but this is a general cost-and-garrison rule, not a technology-triggered disband system.

This means the earlier statement that unit obsolescence would require DLL work was wrong. Civ4's existing upgrade chain already provides the relevant production cutoff; no new `ObsoleteTech` field is needed.

## Implication for Armed Survivors

Because the current unit has no upgrade target, it remains available for production and cannot be upgraded by the AI through the normal class-upgrade system. Adding a suitable next class would let the existing game rules suppress new Armed Survivor production in a city once its replacement is actually trainable there. It would also let the AI upgrade existing units when its value, gold, and capacity checks favor doing so. A new Recruit gate on the starter unit is not necessary to achieve this progression behavior.

The target class and threshold still need design review. `UNIT_FIGHTER` is a possible but large jump: it has 14 combat strength, requires `TECH_BRAWLING`, costs 500 production, and requires one Basic Recruit. That target would only suppress Armed Survivor production in cities where the full Fighter requirement is met. Preserve `UNIT_TOWN_WATCH` and other defensive options until city garrison supply is understood.

## Verification limits

All findings are static. AI upgrade rates, production-list behavior in FTTW-R, and city defense after any new link remain unverified. No XML or DLL gameplay change is included in this review.
