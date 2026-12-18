# FTTWR_USA Vault Spacing Correction

Date: 2026-12-18
Status: Candidate map-script correction; a new map has not yet been generated with this correction.

## Map design status

FTTWR_USA is the current Phase 1 working map concept. The earlier 1v1 concept was an AI-generated suggestion and was not adopted. The user reports that the map script has run successfully in game several times. The latest pre-correction run placed two Vaults next to each other, which exposed a placement defect.

## Spacing requirement

Vaults must have a minimum Civ4 plot distance of 4, leaving at least three intervening plots. The distance check uses Chebyshev plot distance, so diagonal adjacency is included.

## Correction

VAULT_MIN_SPACING remains 4. Initial Vault candidate selection rejects any site closer than that threshold. A final scan of the actual Vault feature layer checks every Vault against the protected and already accepted Vault sites. If a conflict is found, the feature is moved to the nearest legal land site within radius 6; if no legal site is available, the conflicting Vault feature is removed.

The change is in PrivateMaps/FTTWR_USA.py and does not change the DLL. The deployed Test DLL remains SHA-256 22BEA634304B5A6A6F3CC53E81475149F59BBEABF03F2BC2B224631C3E9C71A2. The map-script SHA-256 in this candidate is 0BF0D9B142B8831ED2CC6611B6C042A8226FB62B62B34D7457B0BAC5474385CE.

## Validation and remaining runtime check

Static source review confirmed that initial placement and the final feature-layer audit share the four-plot threshold, and that a failed relocation removes the conflicting feature. The report does not treat earlier successful runs as verification of this correction: the adjacent-Vault map and the available saves predate it. Generate a new FTTWR_USA map and confirm each pair of Vaults is at least four Civ4 plot steps apart before treating the correction as runtime-verified.
## Published Test snapshot candidate

The FTTW-R Test GitHub candidate snapshot is commit `115d44d9e47e7a10b08389f9733ca636505008f3` based on `86c28c02ac30a4d1ffc28d5ce43731fd50ef9c01`. The resulting `main` tree contains 3,196 tracked files; 1,111 tracked paths changed against the remote base. The deployed Test DLL is included. The map correction is static-reviewed; a fresh map generation and minimum-spacing runtime check remain pending.
