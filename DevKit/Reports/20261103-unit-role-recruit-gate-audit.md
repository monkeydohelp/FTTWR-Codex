# Unit role and Recruit gate audit — 2026-11-03

Lane: FTTW-R Test  
Evidence: static XML and source inspection only. No build or gameplay test was performed for this audit.

## Why this audit

The current problem is not simply that the AI has too few advanced units. The roster also contains low-cost units that can bypass Human Recruit capacity, while Operative and Security categories lack a common AI composition policy. This audit separates those cases before any new Recruit pool or blanket unit gate is introduced.

## Roster counts

Assets/XML/Units/CIV4UnitInfos.xml contains 178 unit definitions:

| Category | Units | Zero or missing Human Recruit cost |
|---|---:|---:|
| Military | 103 | 40 |
| Operative | 19 | 12 |
| Security | 11 | 7 |

A zero Human Recruit cost does not mean a unit is freely available. The list includes units with civic, technology, building, ordinary bonus, capacity, class-limit, or spawn-only restrictions. These totals must not be used as a count of exploitable production options.

## Confirmed low-cost gaps to investigate

These are specific production candidates found with no positive Human Recruit cost, no ResourceCapacityCosts, and no ordinary PrereqBonuses:

| Unit | Cost | Other gate | Default AI role | Class limit | Assessment |
|---|---:|---|---|---:|---|
| Armed Survivor | 50 | Improvised Weapons technology; 1 population | Reserve | Unlimited | Clearest repeatable military candidate: cheap, no Recruit or other bonus-resource gate, and no player cap. |
| Skavenger | 50 | Improvised Weapons technology; 1 population | Pillage | 5 per player | Cheap and Recruit-free, but the existing class cap limits the total. |
| Thief | 70 | Law of the Gun technology; 1 population | Pillage | 5 per player | Cheap and Recruit-free, but the existing class cap limits the total. |
| Crossbow Armed Survivor | 100 | Missile Weapons technology; 1 population | City Defense | Unlimited | Later cheap defender candidate; assess separately from the earliest unit pool. |
| Town Watch | 200 | Improvised Armour technology; 1 population | City Defense | Unlimited | Deliberate low-cost garrison option. Preserve its availability while the city-defense resource question is resolved. |

The generic Survivor costs 20, has no technology prerequisite, and uses the Worker AI role, but this audit does not classify it as a general military-spam target. It has appeared in the project as a generic spawned survivor, so its civilization replacements and training availability need to be checked separately before changing it.

Other Recruit-free units such as Town Militia, Town Militia Regiment, Slaver, and Caravan Guard Company have civic or technology requirements and are not equivalent to the three cheapest candidates above.

## Existing AI behavior

- **City garrisons already have a demand model.** CvCityAI::AI_neededDefenders computes defender need, and city production already evaluates UNITAI_CITY_DEFENSE. This is a useful base for a defensive Recruit pool; the open question is whether its supply must be guaranteed locally in each city.
- **Security has two narrow special behaviors.** CvUnitAI::AI_purgeGangsterMove checks Security-category units and sends eligible units to purge Gangsters. AI_spyMove has a unit-specific Secret Service behavior for removing hostile authority. The source has no shared Security demand for border coverage, counter-Operative screening, or vision placement.
- **Operatives have some unit-specific behavior, but no shared composition goal.** AI_spyMove sends Gang Infiltrators toward profitable rival cities. Skavenger and Thief use UNITAI_PILLAGE; the generic AI_pillageMove searches for targets and can defend territory, but its strategic pillage action is entered only when the area is offensive or the unit is already on enemy territory. That does not provide a clear peacetime infrastructure-sabotage objective.
- **Deniable pillaging is narrowly scoped to Banditry.** CvUnit::canPillage and CvUnit::pillage have a peace-time exception only for a hidden-nationality Nomad Bandit with Raiders Instinct. This does not grant the Operative category permission to pillage at peace, and the general Operative mechanic should not be implemented by broadening that exception without a defined unit and counterplay.
- **The existing Recruit valuation is an economic signal, not a unit-composition policy.** The 2026-11-03 Recruit AI build report says the AI now values Recruit capacity when it unlocks otherwise trainable units and values marginal Recruit-grant buildings. It does not directly assign unit roles, guarantee a garrison, or force a faction to choose an advanced unit.
- **AI performance constrains the design.** The turn-350 follow-up found per-unit AI decisions consumed nearly all selection-group update time in the measured round. New role logic should avoid scanning every city or every unit for each acting unit; prefer cached or local needs and evaluate them at production/assignment points.

## Recommended implementation order

1. **Keep an evidence baseline.** In the next composition run, record unit counts by category and type alongside existing per-turn AI timings. Compare early Recruit-free units against Recruit-dependent units; do not infer spam from XML counts alone.
2. **Implement role goals with existing AI jobs first.** Give the AI explicit city-defense need, border-security coverage, and operative opportunity goals. Reuse UNITAI_CITY_DEFENSE, UNITAI_SPY, and UNITAI_PILLAGE where their mechanics match. Do not make every unit in a category behave identically.
3. **Treat peacetime sabotage as a distinct mechanic.** The generic pillage role is not enough to establish a legal, deniable action. Define which Operative units can perform it and whether the action uses espionage missions, a deniable raid rule, or another established mechanic before changing pillage permissions.
4. **Resolve Defensive Recruit scope before adding it.** If its purpose is one defender per city, verify that capacity is city-local or that production reservations prevent one city from consuming another city's garrison allocation. A purely shared empire pool may not guarantee coverage in each settlement.
5. **Close only measured production gaps.** Armed Survivor is the strongest early candidate for a Recruit or class-limit adjustment. Keep Town Watch and other city defenders available until an alternative defensive supply has been implemented and measured. The five-per-player Skavenger and Thief caps already constrain those two operative options.
6. **Recheck high-end access after role logic.** The Recruit-capacity valuation change still needs a fresh-game result showing the AI builds source buildings, retains the capacity, and produces the intended higher-tier units. Do not raise unit strengths until production availability and AI role selection have been separated.

## Current conclusion

The first concrete composition gap is the unlimited, 50-production Armed Survivor, not every Recruit-free unit. The clearest behavior gap is the lack of an explicit AI target for peacetime Operative sabotage and for empire-wide Security coverage. Defensive Recruit is plausible, but its city-local guarantee must be established before adding another shared resource.

No gameplay data, XML, source, DLL, or save compatibility was changed by this audit.
