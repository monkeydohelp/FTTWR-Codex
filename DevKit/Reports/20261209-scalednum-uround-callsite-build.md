# Turn-409 ScaledNum caller diagnostic — 2026-12-09

## Interpretation

The reported input `raw=-849787841` at scale `2048` represents about `-414935.47`. That value is within the signed fixed-point representation range. The assertion is specifically rejecting a negative value passed to `uround()`, whose documented contract only accepts nonnegative values. The evidence does not show that `ScaledNum` overflowed.

The apparent barbarian-research call in `CvTeam::updateBarbarianResearch` clamps its result to at least 1 before calling `uround()`, so that call does not explain the negative input under normal `ScaledNum::clamp` behavior.

## Diagnostic change

Assert builds now keep `uround()` out of line and include its caller return address in the failure message. A linker map was generated with preferred image base `0x10000000`, so the caller address from the next reproduction can be matched to the containing source function. The change is limited to builds with `FASSERT_ENABLE`; normal Release builds retain the original inline behavior.

## Build and deployment

- Clean VC7.1 `TARGET=Assert` build completed successfully; all 170 translation units compiled and the DLL linked.
- Build setup: Visual Studio 2010 x86 environment, VC++ Toolkit 2003 compiler 13.10.3077, Windows SDK v7.0A, and separate NMAKE `clean`, `source_list`, and `all` steps using `/I. /Zd /D__out_z= /DEBUG /WX /W4 /DFASSERT_ENABLE`.
- Deployed DLL SHA-256: `7AAF36BB0F9896869D12B648CF54BFA7266430DECBE55FBD81F9806127E7CCBA`
- Deployed PDB SHA-256: `C32F2DBC18465BA8B4B799E18882CDC71166E48F4E465BB3D742CEF74A97D8E8`
- Caller map SHA-256: `E00A094598B5FACAA489B14385E3D49033FF84CB0BE1EB355D17944A071E5F91`
- Previous DLL/PDB rollback copy: `DevKit/Backups/20261209-scalednum-caller-diagnostic-predeploy-01` (DLL `E68300020367900A47C646079C970AC07699C44E32A67F29E58E7BEA52A0724D`; PDB `CE891853A5823672B54D0F468A8F77D9214A5326B02E7DD3891F055419284395`).
- Build transcript: `DevKit/Reports/20261209-scalednum-uround-callsite-build.log`
- Reproducible build script: `DevKit/Scripts/Build-ScaledNumCallerAssert.cmd`

Civ IV was closed for deployment. The caller diagnostic build is staged in FTTW-R Test. Runtime reproduction is pending; the caller address should identify the function to fix. The same save is appropriate for reproducing this late-game state; a new game is not needed for this diagnostic.
