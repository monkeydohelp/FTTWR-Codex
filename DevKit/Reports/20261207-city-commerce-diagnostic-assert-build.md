# City commerce underflow diagnostics — 2026-12-07

## Build and deployment

- Built the current FTTW-R Test source as a clean VC7.1 `TARGET=Assert` build. The command environment was initialized with Visual Studio 2010 `vcvarsall.bat x86`; the actual compiler was the installed VC++ Toolkit 2003 compiler (13.10.3077), with the Civ4 NMAKE/dependency package.
- Ran NMAKE `clean`, `source_list`, and full `all` as separate invocations. The optional `fastdep` target was omitted; its installed copy rejects the current Makefile option and is only used to generate incremental header dependencies.
- Assert flags included `/DFASSERT_ENABLE`, `/I.`, `/Zd`, `/D__out_z=`, and linker `/DEBUG`. All source files compiled and link completed with exit code 0.
- Candidate PE is x86 (`0x014C`), DLL image, linked by MSVC 7.10. The `Project/Assert` DLL matches the fresh linked DLL.
- Installed DLL SHA-256: `456F1B70B6A232C72853B793AD903901533D27302993A85D077E2082CF5518FE`.
- Installed linker PDB SHA-256: `4432D828380520D7B46640013BA471A86119A24FE42B256A3D2330324404FA45`.
- Rollback DLL/PDB pair: `DevKit/Backups/20261207-city-commerce-diagnostic-predeploy-01`.
- Build transcript: `DevKit/Reports/20261207-city-commerce-diagnostic-assert-build.log`.

## Runtime diagnostics

This Assert build includes the city-conquest commerce trace and player commerce-underflow logging. It is intended to capture the ledger values and city teardown sequence if the assertion recurs; it does not establish that the runtime issue is fixed.

After reproducing the city capture or assertion, collect `CommerceUnderflow.log` and `CityCommerceKillTrace.log` from the Beyond the Sword `Logs` folder under Documents. No gameplay simulation was run as part of this build.
