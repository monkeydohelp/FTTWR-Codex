# Turn-409 ScaledNum rounding diagnostic — 2026-12-09

## Finding

The new turn-409 assertion is the ScaledNum_T::uround guard in CvGameCoreDLL_Source/ScaledNum.h. It requires a nonnegative scaled value that can safely receive the rounding offset. The dialog alone shows that the input violates that range; it does not identify the caller or where the bad value originated.

## Diagnostic change

The Assert message now prints the raw scaled input, scale, and largest safe rounding input. This gives the next repeat enough information to trace the invalid value. The change does not yet repair or clamp the upstream value.

## Build and deployment

- Clean VC7.1 TARGET=Assert build completed successfully; all 170 translation units compiled and the DLL linked.
- Build setup used the Visual Studio 2010 x86 environment, VC++ Toolkit 2003 compiler 13.10.3077, and Windows SDK v7.0A. NMAKE clean, source_list, and all ran as separate steps with /I., /Zd, /D__out_z=, /DEBUG, /WX, /W4, and FASSERT_ENABLE.
- Candidate PE machine is 0x014C (x86).
- Deployed DLL SHA-256: E68300020367900A47C646079C970AC07699C44E32A67F29E58E7BEA52A0724D
- Deployed PDB SHA-256: CE891853A5823672B54D0F468A8F77D9214A5326B02E7DD3891F055419284395
- Previous DLL/PDB rollback copy: DevKit/Backups/20261209-scalednum-uround-diagnostic-predeploy-01
- Build transcript: DevKit/Reports/20261209-scalednum-uround-diagnostic-assert-build.log
- Reproducible build script: DevKit/Scripts/Build-ScaledNumDiagnosticAssert.cmd

The game process was not running during deployment. Runtime validation is pending. Load the same save or continue the same reproduction. If the assertion recurs, its message should show raw, scale, and maximum values needed for the next diagnosis.