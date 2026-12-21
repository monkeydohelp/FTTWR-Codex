# Economy civic group implementation and build

## Scope

Implemented in FTTW-R Test only: Barter, Bottle Caps, Stocks and Shares, Military Control, and Printed Currency. Stable FTTW-R was not changed. No new units were added.

## Content

Added 12 buildings/classes and three synthetic, non-map-placed resources:

- Barter: Swap Meet and Wasteland Canteen. Physical-goods and food resource yields plus Merchant, Scavenger, and Cook slots; Barter specialist and improvement effects are configured.
- Bottle Caps: Water Standard Exchange issues Bottle Caps into the trade network; Cap Exchange Counter requires connected Caps and converts them to local Production. The Merchant Great Person source uses the mod's actual UNITCLASS_MERCHANT ID.
- Stocks and Shares: Minerals Holdings Company and Wasteland Livestock Exchange pay out from the approved mineral and livestock resource groups; Brahmin Barons Combine grants the Exchange to current and future cities that lack it.
- Military Control: Logistics Corp Office and Supply Depot convert connected Munitions, Advanced Munitions, Fusion Cells, and Combat Drugs to Production. Strategic Reserve grants a Depot to current and future cities that lack one.
- Printed Currency: Legitimate Currency Authority issues Printed Currency and values connected Currency Trust, Gold, Silver, and Nuka-Cola. Circulation Bureau provides Currency Trust and values connected Printed Currency.
- The Cash Printer and Vault Cash Printing System no longer require the Printed Currency civic. Their technology, local Bank or Vault Bank, and city-type restrictions remain.

The Logistics Corp Office uses existing XML-driven Power Up support. Its eight eligible land combat categories, cumulative thresholds (5/15/30/50/80/120), 5 Gold multiplier, promotion pool, civic pause gate, and category-specific AI priorities are data. Six promotions add healing in neutral or enemy territory in three-rank prerequisite chains. The existing DLL support preserves purchased promotions on units when Military Control is inactive, pauses new track progress and purchases, persists local tracks in saves, resets them on capture, and starts fresh after destruction and rebuild.

The shared FreeBuilding DLL behavior skips grant placement in cities that already own the target building, avoiding duplicates for the new Combine and Strategic Reserve grants as well as other FreeBuilding uses.

## Validation

- All five owning XDR schema checks passed: CivicInfo, BuildingInfo, BuildingClassInfo, BonusInfo, and PromotionInfo.
- Changed Fallout Text XML parsed successfully.
- Semantic reference audit passed for the new building/classes, resources, promotion categories/pool/priorities, specialist and technology references, class grants, Cash Printer gates, and duplicate Type IDs in affected collections.
- The XML generator reran idempotently: all six affected XML files retained identical SHA-256 hashes.

## DLL build and deployment

A clean VC7.1 Assert build compiled the PCH and all 170 translation units, then linked a PE32 x86 DLL. The first restricted compiler launch stopped before compilation with Windows Illegal System DLL Relocation; the documented local-toolchain route succeeded.

- DLL SHA-256: 1B92326B4FB1CBC1B7079E971B79D14785C0DC76420028CD9C3D63F43452FD2B
- PDB SHA-256: 8749584452FEF464C000B1EAB8408B1DF0A52AD40D98969AD7848DBE27C602D2
- Build script: DevKit/Scripts/Build-EconomyCivics-VC71-Assert-20261220-02.ps1
- Build log: DevKit/Reports/20261220-economy-civics-vc71-assert-02-build.log
- Predeployment DLL/PDB and lane metadata backup: DevKit/Backups/20261220-economy-civics-predeploy-01

The DLL/PDB pair is installed in FTTW-R Test. The user reports the game launched successfully after deployment, confirming startup smoke only.

## Remaining runtime checks

Still verify AI use and valuation, resource outputs and network behavior, city-grant duplicate avoidance for existing and newly founded cities, Power Up progress and purchase legality across combat categories, civic switching, capture and destroy/rebuild resets, save/reload, player-facing text, and balance. The successful launch confirms startup smoke, not those mechanics. Stable promotion is not part of this pass.