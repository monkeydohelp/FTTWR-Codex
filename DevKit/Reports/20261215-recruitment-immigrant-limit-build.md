# Immigrant population-cap removal build

Date: 2026-12-15  
Lane: FTTW-R Test

## Change

The Refuge design removes the existing seven-population limit from the Immigrant's join-city action. The Test DLL now checks JoinCityPopulationLimit only when the configured value is above zero. Zero is the unlimited setting. Unit metadata validation accepts zero, and the join-action tooltip uses the uncapped Help key. The active Immigrant XML is configured with a limit of zero.

The Refuge civic Help, Immigrant unit Help, and Civilopedia entry now say that an Immigrant can join any friendly city. The existing unit cost remains 500 Production and one population. Training cost and population transfer behavior were unchanged.

## Build

The final Assert build used the installed Visual C++ Toolkit 2003 compiler, Windows SDK 7.0A, and the local Boost 1.32 and Python 2.4 packages. It compiled 169 C++ files plus the precompiled-header translation unit, then linked an x86 DLL. Compiler flags included /Zd, /DEBUG, /WX, /W4, and FASSERT_ENABLE. The candidate has 1,277 named exports, matching the previous Test DLL.

Candidate DLL SHA-256 799745BE36910137CDD6FEBCC74603027B76637394BB0C65312F650775FB4417  
Candidate PDB SHA-256 E93BD4574148783D2A0C6D50B34DE1DAD38E5B998931AD22AA241C48B543C5F6  
Candidate map SHA-256 D2E68E603B1A748D015A17D99E1AA82D47EDED1BCBD02979D813DC2CEDEF5EBC

The first full-build helper completed compilation and linking but returned a failure afterward because its PowerShell 2 child process lacked Get-FileHash. The DLL and PDB hashes were independently computed in the current shell. The helper's final hash step now uses .NET SHA-256.

## Validation and deployment

CIV4UnitInfos.xml passed the receiving Unit XDR schema with the Immigrant limit set to zero. CIV4CivicInfos.xml passed the receiving GameInfo XDR schema. The edited game text XML parsed successfully. Static checks confirm the candidate is PE32 x86 and has the same 1,277 named exports as the previous Test DLL.

The candidate DLL and PDB are installed in FTTW-R Test Assets. Stable FTTW-R was not modified. The predeployment DLL, PDB, UnitInfo XML, and text XML are backed up at DevKit/Backups/20261215-recruitment-unlimited-immigrant-predeploy-01. The active Test DLL SHA-256 is 799745BE36910137CDD6FEBCC74603027B76637394BB0C65312F650775FB4417.

The full compile log is DevKit/Reports/20261215-recruitment-immigrant-limit-vc71-local01-build.log. The build helper is DevKit/Scripts/Build-RecruitmentImmigrantLimit-VC71-Local.ps1.

## Runtime status

The game was not launched. Immigrant settlement into cities above population seven, population transfers between cities, save/reload, and the uncapped tooltip need in-game verification.