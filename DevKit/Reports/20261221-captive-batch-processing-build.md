# Captive processing one at a time

## Change

At a friendly Slave Market or Prison Work Camp, one action click now processes exactly one captive. The carrier may repeat the action while captive counts remain. The selection order is deterministic: unprocessed captives, carried Slaves, then carried Chain Gangs; within each group, specialist types are visited in XML order.

The Slave Market creates one Slave for an unprocessed captive or carried Slave, and pays the normal single-captive sale value. A carried Chain Gang remains a Chain Gang and pays no Gold. The Prison Work Camp converts one unprocessed captive to a Chain Gang, while carried Slaves and Chain Gangs retain their types. Counts are decremented only after the output unit is successfully created.

Action help and result messages now describe one captive per use. The existing civic and building gates remain in place.

## Shared-source review

After another workspace installed a city-assignment DLL, the change was reviewed against the current Test source. Its `CvCityAI.cpp` update is separate from the captive-processing changes in `CvUnit.cpp` and the captive help text. The final full-source build includes both source changes and was built after the shared DLL update.

## Build and deployment

- Clean VC7.1 Assert build compiled the PCH and all 170 translation units, then linked a PE32 x86 DLL.
- Candidate and installed DLL SHA-256: `CD4F3706F3E4ACCD2BA904DEAAE9706CD7BF60D805E68632E08E835DB92E5328`.
- Candidate and installed PDB SHA-256: `72A43976063DA3CD4FEED8D329A90B2B6641DBE234455F552A36AA92BD88E3B3`.
- Build log: `DevKit/Reports/20261221-captive-batch-vc71-assert-current-source-build.log`.
- Previous Test DLL/PDB and lane manifest backup: `DevKit/Backups/20261221-captive-batch-predeploy-01`.
- FTTW-R Stable was not changed.

The restricted compiler launch failed before compilation with Windows Illegal System DLL Relocation. The installed local-toolchain route completed the build. Text XML parsing and `git diff --check` passed. No game startup or gameplay test was run.
