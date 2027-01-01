# FTTW-R Stable promotion manifest

- Promotion date: 2027-01-01 UTC
- Source lane: installed FTTW-R Test candidate, synchronized to GitHub main
- GitHub main source commit: 4e2c65217ef52146934b4f21124adfca4646ce42
- GitHub main parent: 7687ef2868b87bf8dbef2cd13b82f83c08be5654
- Installed Test checkout base: d31111a85de2ef8abe50b2d16007ff353f030296
- Stable package files: 4343 (runtime directories, stable INI, README, and this manifest)
- DLL SHA-256: 0E19E58159971E64E43C32294F06E49385F4BA92F3603818F2A4D5995B38809D
- DLL build evidence: VC7.1 Assert full-source build, 170 translation units; build report DevKit/Reports/20261222-cityai-worker-mission-assert-fix.md. The installed Test and Stable candidate DLLs match this recorded build.
- Unit button art: 183 active custom unit button types, 366 64px/128px DXT3 files; all active UnitButtonArt XML references resolve.
- Static validation: 262 XML files parsed; reference checks passed; 47 improvement 128px DDS assets present. The Stable package retains FTTWR_Pangaea.py, FTTWR_USA.py, and Fury_Road.py only.
- Runtime gate: no launch/save-load run after the final Pedia layout and art sync. Earlier Test runtime reached game end; that does not verify this exact release snapshot.