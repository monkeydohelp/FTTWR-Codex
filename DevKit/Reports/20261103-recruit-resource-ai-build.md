# Recruit resource AI valuation — 2026-11-03

## Goal

Improve the AI's incentive to secure Basic, Veteran, and Advanced Recruit capacity so it can access higher-end human units instead of treating Recruit-gated units as irrelevant or unavailable.

## Change

- Recruit resource bonus valuation now considers units in the exceptional capacity family that have a positive human Recruit cost. A Recruit tier values the unit when it can satisfy that unit's tier; higher tiers can substitute for lower tiers.
- The unit value is credited only when the unit's other required bonus prerequisites are already available. This avoids making a Recruit source look valuable for a unit that is still blocked by a missing weapon or other resource.
- City building valuation now examines active-civic Recruit `FreeBonusGrant` sources. It estimates marginal Recruit capacity relief in the candidate city for units the AI could otherwise train, using the AI's existing unit-role valuation and city-count scaling. Generic AI bonus valuation remains as a fallback.
- No unit stats, resource requirements, or save data structures were changed.

This improves the AI's economic valuation signals; it does not add a special production order or guarantee that the AI will choose advanced units.

## Build and deployment

A clean VC7.1 Assert build completed successfully. NMAKE `clean`, `source_list`, and `all` were run separately with `/I.`, `/Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE`. Civ IV was closed before deployment.

The candidate and deployed files match:

- DLL SHA-256: `DF71A60C0D10975BC3EC472933AD0524420ABC8631A5625A2E47C26EDF1CFE22`
- PDB SHA-256: `A6428170231E435ED555D03F28F671104F4A4ECBE05CC364CC20861A9A53DE75`

The prior Test DLL/PDB pair is backed up at `DevKit/Backups/20261103-recruit-resource-ai-predeploy-01` with a hash manifest.

## Evidence and remaining validation

The changed C++ files passed scoped `git diff --check`, and the full Assert build compiled and linked. These establish source/build correctness, not AI behavior. A new game or autoplay run should check whether factions build Recruit-grant buildings, acquire the tier resources, and field a more varied share of Recruit-dependent advanced units. Compare those results with the existing unit-composition and AI turn-time data; check that the added valuation does not create a measurable late-game slowdown.
