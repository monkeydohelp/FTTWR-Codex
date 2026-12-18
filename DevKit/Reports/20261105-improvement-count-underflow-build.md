# Late-game improvement-count underflow — 2026-11-05

## Incident

At displayed turn 485, the Assert DLL stopped on `CvPlayer::changeImprovementCount` in `CvPlayer.cpp` with the condition `getImprovementCount(eImprov) >= 0`. The game was able to continue after the popup was handled and reached approximately turn 496 before it was closed. This identifies an inconsistent cached improvement tally; the exact plot transition that first desynchronized the cache was not present in the earlier logs.

## Change

`CvPlayer::changeImprovementCount` now performs a full map recount only when a decrement would make the cached count negative. It writes `ImprovementCount.log` with player ID, improvement ID, cached and recounted values, delta, and caller context. It rebases the count to owned plots, applies the decrement if map state supports it, and ignores a stale decrement only if the map shows there is no matching owned plot. `CvPlot::setOwner` and `CvPlot::setImprovementType` provide plot coordinates and transition details at each counter update.

The recount is an exceptional recovery path; normal improvement changes retain the prior O(1) counter update. The original assertion remains as a final invariant check.

## Build and deployment

A full clean VC7.1 Assert build was performed from the FTTW-R Test source using separate NMAKE `clean`, `source_list`, and `all` steps. The first compile stopped on the old Windows SDK `__out_z` annotation under VC7.1; the successful retry supplied `/D__out_z=` as a build-only compatibility flag. The project source was not altered to work around the SDK issue. Compilation and linking then completed successfully.

The game was closed during deployment. The candidate and installed files match:

- DLL SHA-256: `A721E87EC082EED5B1325283F4FED944D006383D3E231B8D46B6D8ACF5D4796D`
- PDB SHA-256: `0100A9EC3570A02CF81108F36D561B0E26340EC23B9938C4B730AE6673C2DE01`
- Rollback copy: `DevKit/Backups/20261105-improvement-count-underflow-predeploy-01`
- Build summary: `DevKit/Reports/20261105-improvement-count-underflow-assert-build.log`

## Verification status

Source whitespace checking completed; only line-ending warnings were reported. No in-game test has been run. There are no serialized-data changes, so the existing save should remain compatible. Continue the save through the same late-game point. If reconciliation triggers, inspect `ImprovementCount.log` in the Civ IV Logs folder; the first entry will identify the plot and transition to investigate. The source-level root cause remains unconfirmed until that event is captured.