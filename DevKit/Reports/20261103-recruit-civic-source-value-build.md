# Recruit civic source valuation — 2026-11-03

## Goal

Give the AI a modest reason to adopt civics that unlock buildings granting Veteran or Advanced Recruit capacity. The corrected turn-350 unit-mix capture showed that all 74 sampled AI cities had zero supply of either tier.

## Change

`CvPlayerAI::AI_civicValue` now inspects civilization buildings whose `FreeBonusGrantCivic` matches the civic being evaluated. It estimates the value of Veteran and Advanced Recruit grants with the existing `AI_bonusVal` function, using the grant amount and up to two owned copies. It retains only the strongest source at each tier, then adds a forward-looking civic value capped at 40.

Unowned sources are considered only when they are buildable and their technology prerequisites are acquired or researchable. A non-buildable source contributes only when already owned. The calculation does not stack multiple sources of the same Recruit tier. It does not account for city-count prerequisites such as the Great Palace's eight-city requirement, so that source can add a capped future-access value before the AI reaches that city count.

This changes civic valuation only. It does not force civic adoption, queue source buildings, or guarantee production of advanced units. The existing Recruit bonus/building valuation and unit-composition logger remain in place.

## Build and deployment

The recorded VC7.1 `TARGET=Assert` incremental build compiled `CvPlayerAI.cpp` and linked successfully with `/WX`, `/W4`, `/Zd`, `/DEBUG`, `/I.`, and `FASSERT_ENABLE`. Civ IV was closed before deployment. Build output is recorded in `DevKit/Reports/20261103-recruit-civic-source-value-assert-build.log`.

The candidate and deployed files match:

- DLL SHA-256: `592FCBB2840CCF66BC0B035E3632807213B4E3196C771256A27F00C277CD3AC4`
- PDB SHA-256: `4EEE7A86DB8BA9C20EC2A7392682D8B1CE1C2F29A7A1ECD0D7E95ED552796722`
- Previous DLL/PDB backup: `DevKit/Backups/20261103-recruit-civic-source-value-predeploy-01`

## Validation and next evidence

The manifest parses as JSON, the changed source passed scoped whitespace checks, and deployed hashes match the build candidate. This establishes static/build evidence only; the AI's in-game response has not yet been observed.

In the next AI run, compare civic adoption, Recruit-grant building counts, per-city Veteran/Advanced Recruit supply, Recruit-dependent unit counts, and turn-time logs against the corrected unit-mix baseline. If the AI still leaves both higher tiers unused, the next step is a separate building-production valuation or role-specific unit-demand change guided by the logger data.
