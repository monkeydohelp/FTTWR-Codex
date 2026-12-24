# FTTW-R Stable promotion candidate — 2026-12-24

## Candidate and scope

Source is the FTTW-R Test working tree based on `d31111a85de2ef8abe50b2d16007ff353f030296`; GitHub `main` was at `1bce9f96aa14b149d1a05fecd997243d60362005` before this sync. The candidate includes the current Test XML/Python/UI, art, map and DLL changes, including the approved Research and Economy civic work, the eight-step seasonal calendar, unit button art, and city-assignment/worker-mission assertion fixes. Stable is being built as a cleaned runtime package with stable identity.

## Build and static checks

- Current Test DLL SHA-256: `0E19E58159971E64E43C32294F06E49385F4BA92F3603818F2A4D5995B38809D`.
- VC7.1 Assert build: 170 translation units; PE32 x86; 9,048,064 bytes. Build report: `20261222-cityai-worker-mission-assert-fix.md`.
- All 231 XML files under Test `Assets/XML` parse as well-formed XML.
- All 120 unit art mesh groups have Early, Middle, and Late art tags; every referenced unit art tag resolves. The updated Test manifest matches the installed DLL hash.

## Runtime evidence and remaining checks

The user reported the worker-mission assertion fix progressed to game end without recurrence. A later launch asserted because some unit art-style mesh groups lacked `LateArtDefineTag`; those groups were repaired and the complete Test art XML passed the static field/reference checks above. A post-repair Test startup confirmation has not been received. Stable has not been launched after this package. Research/Economy feature gameplay and save/reload checks remain human-runtime work; this publication does not claim those mechanics are runtime-accepted.

## Publication exclusions

The GitHub Test sync excludes recoverable backups, crash dumps/raw dump scans, compiler logs/maps/PDBs/intermediates, temporary disassembly files, and summary telemetry output. The Stable package excludes DevKit/source-only button-art folders, source PNGs, concepts, backups, PDBs, and build artifacts.