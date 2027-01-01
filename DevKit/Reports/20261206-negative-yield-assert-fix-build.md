# Negative city-yield floor — 2026-12-06

## Cause

The assertion was triggered in `CvCity::setBaseYieldRate` when a city's raw yield contributions summed below zero. This can occur during city ownership changes when buildings and population are being reconstructed. The exact building combination is not needed to fix the general failure: negative yield effects can temporarily or persistently outweigh positive sources.

## Correction

- Preserve the signed raw contribution total in `m_aiBaseYieldRate`; remove the invalid assertion that the raw total must be nonnegative.
- `getBaseYieldRate` combines the raw cache with the live ResourceCapacity output, then exposes a floor of zero. This prevents negative effective yields while retaining any deficit so later source changes continue to balance correctly.
- Update the debug invariant to compare the raw calculator against the raw cache and the exposed value against the floored raw-plus-ResourceCapacity total.
- No save-format fields changed.

## Build and deployment

- Clean VC7.1 `TARGET=Assert` build. `clean`, `source_list`, and full `all` were separate invocations; full build used `/I. /Zd /D__out_z=` and linked with `/DEBUG`.
- The default restricted compiler spawn returned NMAKE U1045. The local-toolchain retry completed compilation and linking successfully.
- Civ IV was closed before deployment. The installed DLL and PDB match the fresh Assert candidates.
- DLL SHA-256: `F5941280B2DB9D08E066EF37036360FA652D11E6125E1331D77668684B2E8C3B`
- PDB SHA-256: `74E24558367DCE8B08566C31345958421950C9BC01E59A89ADE84DBD664E1697`
- Previous deployed DLL/PDB backup: `DevKit/Backups/20261206-negative-yield-predeploy-01`
- Build transcript: `20261206-negative-yield-assert-build.log`

## Verification status

The clean Assert build succeeded. No tests or gameplay simulation were run. Runtime verification is pending: load the affected late-game save with this DLL and continue past the city capture that previously asserted.
