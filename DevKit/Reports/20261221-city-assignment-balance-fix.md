# City assignment balance fix

## Scope and change

Implemented in FTTW-R Test only. In `CvCityAI::AI_assignWorkingPlots`, the code now checks the population balance immediately after automated citizen juggling. If juggling leaves `extraPopulation()` below zero, it records the pre/post assignment totals and assigned specialist counts in `CityAssignmentBalance.log`, then removes the worst citizen until the balance is restored. The existing final population invariant assert remains active, so an imbalance that cannot be repaired still fails visibly.

This targets the Cats Paw Town assert: turn 351, population 36, working 18, specialist population 25, free slots 7, and both extra population and extra specialists at -1.

## Build

- VC7.1 Assert build compiled the PCH and all 170 translation units and linked a PE32 x86 DLL.
- DLL SHA-256: `A2328035F169C724091EF526486B67397C5D22944FE3DA91C3B0B5FC5A4046AF`
- PDB SHA-256: `62766C634ED0FD366E2EFC5E2239728B66036DA69C2AA267B910BDBF52BEFA5E`
- Successful build script: `DevKit/Scripts/Build-CityAssignmentBalance-VC71-Assert-20261221-Retry02.ps1`
- Build log: `DevKit/Reports/20261221-city-assignment-balance-vc71-assert-retry02-build.log`

The first restricted launch failed before compilation with Windows Illegal System DLL Relocation. The full build then completed through the successful local-toolchain route.

## Deployment and runtime validation

The candidate DLL/PDB were installed after Civ IV exited, and both installed SHA-256 hashes match the build output. The previous installed pair is preserved in `DevKit/Backups/20261221-city-assignment-balance-predeploy-01`.

Runtime validation should reopen the affected save or reproduce the same AI city-juggling scenario, confirm the turn proceeds without the blocking assert, and inspect `CityAssignmentBalance.log` if a repair occurs. No gameplay validation has been performed yet.