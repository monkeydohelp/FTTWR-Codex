# Refuge buildings and local specialist output

## Change

FTTW-R Test now has the first two approved Refuge buildings. The existing `BUILDING_REFUGEE_CENTRE` displays as Refugee Aid Station. It requires Basic Medicine and Refuge, costs 1,000 Production, works in Vault and non-Vault cities, and provides ten Doctor slots. In its city, each Homeless specialist receives +2 Health and +2 Happiness and produces -5 Commerce Gold. The Health and Happiness changes offset the Homeless specialist's base -2 values.

The new `BUILDING_REFUGEE_WORK_CENTER` requires Hospitality and Refuge, costs 1,000 Production, works in Vault and non-Vault cities, and provides five Entertainer slots. It gives each Homeless specialist +1 Production in its city. It has no Refugee Aid Station building prerequisite.

The DLL adds local specialist Yield, Commerce, Health, and Happiness fields to BuildingInfo. CvCity applies them on building and specialist changes, and building help displays the local effects. These values stack by active building copies in the city and do not alter specialists in other cities.

## Build and validation

The full VC7.1 Assert build compiled 170 translation units, including the precompiled-header unit. It used the configured Windows SDK 7.0A, Boost 1.32, Python 2.4, `/Zd`, `/DEBUG`, `/WX`, `/W4`, and `FASSERT_ENABLE` options.

Candidate and installed Test DLL SHA-256 `7F719753E13163A0DF8594A5DA9218B083A46600D4C6BD290B08C27FEE2EB4ED`.

Candidate and installed Test PDB SHA-256 `4AD71A6B6F6DB6E8E3B60EF8D8CF1C057D9F4AAB759C1633001C9CBFB651C8C0`.

The candidate is PE32 x86 and its 1,277 named exports match the previous Test DLL. BuildingInfo and BuildingClassInfo pass the active Buildings XDR schema. The updated Fallout game text parses as XML.

## Deployment and status

The candidate DLL and PDB are installed in FTTW-R Test. The previous Test DLL and PDB are backed up in `DevKit/Backups/20261215-recruitment-local-specialist-active-predeploy-01`. Stable FTTW-R was not changed.

The game has not been launched. Runtime checks for city-local specialist effects, civic switching, tooltips, and save/reload remain pending. Refugee Camp progress and spawning, Aid Worker production, and the remaining Recruitment civic content are not implemented by this checkpoint.

Build helper `DevKit/Scripts/Build-Recruitment-LocalSpecialist-VC71-Local.ps1`.

Build log `DevKit/Reports/20261215-recruitment-local-specialist-vc71-local01-build.log`.