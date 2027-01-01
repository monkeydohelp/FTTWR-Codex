# FTTW-R Test first-turn crash diagnosis

Date: 2026-11-01  
Lane: FTTW-R Test

## Crash evidence

The dump saved at C:/Users/johnn/AppData/Local/Temp/Civ4BeyondSword.exe.dmp shows an access violation reading address 0x00000004 during AI first-city founding. The call chain enters CvPlot::isSamePlotGroup from CvPlot::isConnectedTo, then proceeds through capital assignment and trade-route recalculation during CvCity::init.

The deployed DLL mixed CvPlot.obj compiled against an older CvCity layout with newer objects. In the current CvCity.h, m_pArea is at offset +0x3E0 and m_pPlot at +0x3E4. The stale CvPlot.obj read +0x3E0 as the city plot pointer, passing the area object into plot-group comparison. The bad pointer's first data value is 4, matching the faulting read. This was a stale-object build failure; no gameplay source patch was needed.

## Full rebuild and deployment

The first attempts exposed two separate process issues. One initial NMAKE call mistakenly requested the unavailable optional fastdep target; the supported source_list step was then run on its own. Subsequent compiler launches through the restricted process route returned NMAKE U1045, and a direct cl.exe probe returned Windows error 623. Earlier Test build records and chat history showed that the same VC7.1 toolchain had succeeded through the authorized local-toolchain execution path. Repeating the documented process that way let cl.exe launch normally.

Using the VC7.1 Assert configuration, generated the source list separately and ran the full all target. The build regenerated the precompiled header, compiled all 170 translation units (including CvPlot.cpp after the current CvCity.h), and linked successfully. Flags included /I., /Zd, /WX, /W4, /DEBUG, and FASSERT_ENABLE. NMAKE and Boost/Python dependencies came from the Fallout-TTW - R tool package. Civ IV was closed for deployment.

The candidate DLL is x86 and reports MSVC linker version 7.10. Its imports include the expected MSVCP71/MSVCR71, Boost Python, and Python 2.4 runtimes. The fresh linker PDB is temp_files/Assert/CvGameCoreDLL.pdb; the copy in the Assert output folder was stale, so deployment used the fresh linker PDB.

- Deployed DLL SHA-256: 508B84DD9CBE0B980601DEA1AE260BF518BDFFDD114425908FB5CCD1249F43BB
- Deployed PDB SHA-256: 7617FB16D9B15713869F80A564F4DE62AC7782E5CB4C6F53A9C415BC28CB34DD
- Build log: DevKit/Reports/20261101-first-turn-crash-local-assert-build.log
- Full prebuild snapshot: DevKit/Backups/20261101-first-turn-crash-predeploy-01
- Previous deployed DLL/PDB rollback pair: DevKit/Backups/20261101-first-turn-crash-local-build-predeploy-01

The deployed DLL and PDB hashes match the verified build outputs. The earlier full snapshot contains the prior DLL/PDB, prior Assert outputs, and the stale CvPlot.obj/CvCity.obj. No gameplay source code was changed.

## Runtime status

The corrected DLL is installed in FTTW-R Test. The user reports that the first turn ran successfully after deployment and the reported crash did not recur during that check. Later-turn stability has not been assessed.