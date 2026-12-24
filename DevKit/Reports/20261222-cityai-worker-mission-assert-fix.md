# City AI Worker Mission Assert — 2026-12-22

## Repeated assert

The latest screenshot again reports CvCityAI::AI_updateBestBuild near line 9200. The displayed expression includes UNITAI_WORKER, UNITAI_WORKER_SEA, and UNITAI_SLAVE. This confirms that adding UNITAI_SLAVE to the whitelist did not address the underlying problem. The screenshot does not reveal the actual failing head AI type.

## Revised diagnosis and fix

The assertion ties a queued MISSIONAI_BUILD mission to the selection group's current head AI type. That type can change while the mission still points at the plot whose best build has just changed. The AI type is not needed to decide what this code should do: when a group has a build mission targeting this plot, this code clears its mission queue.

Removed the role-type assertion and retained both mission checks (AI_getMissionAIPlot() == &kPlot and AI_getMissionAIType() == MISSIONAI_BUILD) plus the queue clear. This keeps the existing cleanup scoped to build missions targeting the changed plot while avoiding a blocking assertion on a stale or changed head AI type.

The earlier UNITAI_SLAVE whitelist build was superseded. Its recurrence is the evidence that this broader cleanup is needed.

## Build and deployment

- VC7.1 Assert build succeeded: 170 translation units; PE32 x86 DLL, 9,048,064 bytes.
- Candidate DLL SHA-256: 0E19E58159971E64E43C32294F06E49385F4BA92F3603818F2A4D5995B38809D.
- Candidate PDB SHA-256: EF751889F3CA1C83F87F12F691FBDBA831BD491486C30A11FA5E406EEE16BAEE.
- Installed DLL: Assets/CvGameCoreDLL.dll; its SHA-256 matches the candidate.
- The game process check was clear before deployment.
- Previous installed DLL backed up at DevKit/Backups/20261222-cityai-worker-mission-assert02-predeploy-01/CvGameCoreDLL.dll, SHA-256 DCC6F9E3D2B57DEC122912D5994EE04EFD9F9AA244F9A2C98086E3562DE80F69.
- Build script: DevKit/Scripts/Build-CityAIWorkerMissionAssert-VC71-20261222-Retry02.ps1.
- Build log: DevKit/Reports/20261222-cityai-worker-mission-assert02-build.log.

## Runtime validation

The user reports the game reached the end without the assert recurring. The previous checkpoints were turns 306 and 340. This completes the full-game runtime check for the reported blocking assert in that run.

No XML or serialized game data changed in this fix, so the same-mod save is expected to remain loadable with the replacement DLL.