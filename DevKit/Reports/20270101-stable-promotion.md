# FTTW-R Stable promotion — 2027-01-01

## Source and branch commits

- Installed Test checkout base: `d31111a85de2ef8abe50b2d16007ff353f030296`
- GitHub main parent: `7687ef2868b87bf8dbef2cd13b82f83c08be5654`
- GitHub main candidate commit: `4e2c65217ef52146934b4f21124adfca4646ce42`
- GitHub stable commit: `d13e8996bb330ed12b365ecf8f6b58f8d51148b8`
- Both branch updates were normal fast-forward pushes. No force push was used.

## Package and deployment

- Stable package and installed `FTTW-R` contain 4,343 files.
- The installed Stable tree was compared with staging by relative path, file size, and SHA-256; there were no mismatches.
- DLL SHA-256: `0E19E58159971E64E43C32294F06E49385F4BA92F3603818F2A4D5995B38809D`.
- The verified prior Stable install backup is `DevKit/Backups/20270101-stable-prepromotion-01` (2,769 files).
- The release retains only `FTTWR_Pangaea.py`, `FTTWR_USA.py`, and `Fury_Road.py` in `PrivateMaps`.

## Static evidence

- 262 XML files parsed successfully.
- 183 active custom unit button types are present with 366 valid 64px/128px DXT3 DDS files. Active UnitButtonArt references were verified in the candidate audit.
- 47 improvement 128px DDS assets are present.
- No PDB, object, library, DevKit, or source-build artifacts are in the Stable package.

## Runtime gate

The game was not launched after the final Pedia layout and art sync. The earlier Test run reached game end, but that does not verify this exact release snapshot. A human startup, Pedia review, and save/reload check remain pending.