# Survivalism combat modifier build

Date: 2026-12-15

## Implemented in FTTW-R Test

- Added a reusable civic XML map from unit-combat type to combat-strength percentage.
- Survivalism supplies +5% combat strength to land `UNITCOMBAT_MELEE`, `UNITCOMBAT_ARCHER`, and `UNITCOMBAT_GUN` units while it is active.
- The civic modifier also increases ranged strength for land units with a ranged attack. It does not affect air units or other domains.
- Updated Survivalism Help to show the new bonus.
- Added a versioned XML-cache flag so earlier cached civic records load with a zero modifier.

## Build and deployment

The clean VC7.1 Assert build used `DevKit/Scripts/Build-Recruitment-Hunter-VC71-Assert.cmd`, Visual Studio 2010 x86 tools, VC++ Toolkit 2003 compiler 13.10.3077, Windows SDK 7.0A, separate NMAKE `clean`, `source_list`, and `all` steps, `/I.`, `/Zd`, `/D__out_z=`, `/WX`, `/W4`, `/DEBUG`, and `FASSERT_ENABLE`. All 170 object files compiled and the DLL linked successfully.

The candidate DLL is PE32 x86 and has 1,277 named exports.

Candidate and installed Test DLL SHA-256: `325197D421BBCA537ADCF49461171F2485F1DADABE97B346123136F104C2D394`.

Candidate and installed Test PDB SHA-256: `92924225E63AA01BE6C5C27A57DCCDDF992151E98683B1D061A0C742F8167E02`.

The previous installed Test DLL/PDB pair is backed up at `DevKit/Backups/20261215-recruitment-survivalism-combat-predeploy-01`.

The build script console output was not redirected to a separate transcript. This report records the completed build result.

## Validation and limitations

`CIV4CivicInfos.xml` passes the receiving `CIV4GameInfoSchema.xml` XDR validator. CivicInfo, schema, and Fallout text XML parse successfully. The three Survivalism unit-combat entries were checked for exact types and values.

The game was not launched. Melee/Archer/Gun combat, ranged attacks, civic switching, save/reload, and balance require runtime verification. The DLL is installed in FTTW-R Test only. Stable FTTW-R was not changed.
