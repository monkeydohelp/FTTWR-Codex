# City power-count underflow assert — 2026-11-06

## Incident

At displayed turn 478, the Assert DLL stopped in CvCity::changePowerCount because getPowerCount() became negative. After continuing once, the same update path asserted that getDirtyPowerCount() became negative. The incident indicates the city's cached power-source counters had drifted out of sync.

## Correction

The resource bonus processor handles copy-count deltas for yields and other resource effects. PowerBonus buildings, however, provide power while the city has at least one copy of their resource; additional copies do not add more power plants. The prior counter update applied the resource copy delta to power, which could accumulate an incorrect count and later underflow.

PowerBonus accounting now changes only when a city transitions between zero and at least one copy. This transition is applied for connected resources, corporation-produced resources, and NoBonus suppression changes. On save load, power counters are rebuilt from active buildings and the city's available resources, which also repairs stale counters stored in an existing save. No serialized fields or save format were changed.

## Build and deployment

- Clean VC7.1 TARGET=Assert build from the installed FTTW-R Test source.
- Ran clean, source_list, and full all build separately.
- The build-only compatibility flags were /I. /Zd /D__out_z= and /DEBUG.
- Full compilation and DLL link completed successfully. Raw output: 20261106-city-power-count-underflow-assert-build.log.
- Game process was closed before deployment.
- Fresh candidate and deployed files match:
  - DLL SHA-256: 0130AF9B3F506B049E25A0323224CB85A35D1356C5CB6FB74BA79A257E097851
  - PDB SHA-256: 5962311B3089A064C952B8741167AB9A1E40DE0A84727CD3D34E604DCEF57C9B
- Previous deployed DLL/PDB are recoverable in DevKit/Backups/20261106-city-power-count-underflow-predeploy-01.

## Verification status

Scoped git diff --check found no whitespace errors; Git reported only the existing LF-to-CRLF normalization warnings. Runtime verification is pending. Load the same late-game save with the new DLL and continue around the former turn-478 failure point. The load-time rebuild is intended to make that existing save usable for this retest.
