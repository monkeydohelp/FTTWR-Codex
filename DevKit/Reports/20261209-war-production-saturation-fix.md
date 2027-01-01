# War production saturation Assert build

Date: 2026-12-09

## Diagnosis

The repeated ScaledNum::uround assert (raw=-849787841, scale=2048) occurred in UWAI war-effort scoring, in Effort::preEvaluate. The nonnegative production and supply estimates could overflow during fixed-point aggregation and wrap negative before rounded logging.

## Changes included in the build

- CvGameCoreDLL_Source/WarUtilityAspect.cpp: saturating add/multiply for nonnegative war loss, production investment, supply, trade-value, utility, and fired-nuke cost estimates.
- CvGameCoreDLL_Source/InvasionGraph.cpp: saturating accumulation of predicted military production investment.
- Existing ScaledNum.h caller diagnostics were retained unchanged.

Negative values at the guarded estimate boundaries are treated as an already-wrapped estimate and saturated to the maximum representable positive cost.

## Build and checks

- Built the Assert target with the project VC7.1 toolchain, VS2010 x86 environment, and Windows SDK 7.0A.
- Build script: DevKit/Scripts/Build-WarProductionSaturationAssert.cmd
- Build log: DevKit/Reports/20261209-war-production-saturation-build.log (exit code 0).
- Link map: DevKit/Reports/20261209-war-production-saturation.map; Effort::preEvaluate is present.
- Candidate and installed DLLs are PE32 x86 (machine=0x014C) and expose the same 1,277 export names.
- The installed DLL/PDB were copied from the fresh temp_files/Assert link output after confirming the game process was closed and the previous installed pair matched the pre-deployment backup.

## Installed artifacts

- Assets/CvGameCoreDLL.dll SHA-256: 7A9BB6BF85CAB7280672583969BC50E22CD9BD3DFE07F3C244442A989EFF6DAE
- Assets/CvGameCoreDLL.pdb SHA-256: 84160651F1858908B408195C810DF2C409DF8ADD4AA9551E383554D4AA002AA6
- Previous pair preserved at DevKit/Backups/20261209-war-production-saturation-predeploy-01.

Runtime verification remains pending; the game was not launched.
