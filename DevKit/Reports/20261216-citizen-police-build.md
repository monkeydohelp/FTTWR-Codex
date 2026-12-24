# Citizen Police garrison Happiness build

Date: 2026-12-16  
Lane: FTTW-R Test

## Implementation

Added a civic-gated Citizen Police Officer and Citizen Police bonus-resource capacity in FTTW-R Test. The Citizen Administrative Office supplies five capacity copies and is the local training prerequisite. Each living officer leases one copy, one population is consumed when training completes, and the capacity is released when the unit dies.

The officer has Strength 6, one move, a 1,000 Production cost, and +4 garrison Happiness while stationed in a city owned by its player. The reusable Public Confidence promotion adds +2 garrison Happiness while its unit is stationed in an owned city. Both garrison effects are included in city happiness and unit help. Moving units, changing promotions, or changing civics refreshes the affected city values.

The building, bonus, unit, and promotion reuse existing game art for the courthouse, books, Sheriff, and a neutral promotion icon. This keeps the first implementation focused on mechanics and existing assets.

## Validation

The edited BuildingInfo, BuildingClassInfo, BonusInfo, UnitInfo, UnitClassInfo, and PromotionInfo files passed their receiving XDR schemas. The changed Fallout text file parses successfully. The full VC7.1 Assert build compiled 170 translation units including the precompiled-header translation unit, with /Zd, /DEBUG, /WX, /W4, and FASSERT_ENABLE. It linked a PE32 x86 DLL with 1,277 named exports, matching the previous installed Test DLL's export count.

A source-list attempt through NMAKE failed before compilation with NMAKE U1045. A separate compiler launch inside the restricted process sandbox also failed before compilation. The established VC7.1 full-source build completed successfully when run outside that restriction. The isolated candidate output is C:\Users\johnn\AppData\Local\Temp\FTTWR-CitizenPolice-20261216-vc71-assert02.

Candidate and installed DLL SHA-256: `7ED0B55242379CF934F5CDDE0783B8F2DBC1C064193C48646C2A5485272ED350`  
Candidate and installed PDB SHA-256: `40572A4BD626873EF6BA5A20B7EC464DF4881A9DB43E63393EE4492004615642`  
Map SHA-256: `AFD2CA018091931D885AAEE486B27CABB91B84F61E93D9915141FFFF79600B5F`

The DLL and PDB are installed in FTTW-R Test. The predeployment runtime, affected source and XML files, and lane metadata are preserved at `DevKit/Backups/20261216-citizen-police-predeploy-01`. Stable FTTW-R was not changed.

Build script: `DevKit/Scripts/Build-CitizenPolice-VC71-Assert-20261216-02.ps1`  
Build log: `DevKit/Reports/20261216-citizen-police-vc71-assert02-build.log`  
Build map: `DevKit/Reports/20261216-citizen-police-vc71-assert02.map`

## Runtime status

Civ4 was closed during deployment. The game was not launched. Garrison Happiness display and stacking, promotion acquisition, civic switching, resource-capacity release, save and reload, and AI use remain to be verified in-game.