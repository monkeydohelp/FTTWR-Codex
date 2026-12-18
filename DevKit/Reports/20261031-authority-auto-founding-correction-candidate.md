# Faction Authority auto-founding correction candidate

Date: 2026-10-31  
Lane: FTTW-R Test

## Finding

All ten `ReligionInfo` entries in this lane have `TechPrereq=NONE`. The generic `CvGame::doHolyCity` path treated `NO_TECH` as already satisfied, so it could auto-found each Authority after the opening turns for any eligible civilization. The faction and religion were selected independently; this explains both the same-turn founding notices and Ghouls appearing in Raiders' Dry County. The civilization XML confirms Dry County is a Raiders city.

## Candidate changes

- Generic Holy City auto-founding skips no-tech religion slots.
- Generic tech acquisition skips no-tech religion slots.
- AI religion choice and the human tech-founded religion popup exclude no-tech Authorities.
- The separate building-completion path remains responsible for founding an Authority, using the completing civilization's `FoundingReligion` mapping.

The ten no-tech religion definitions and ten civilization founding mappings were parsed successfully. Scoped `git diff --check` reported no whitespace errors.

## Build

- Clean VC7.1 `TARGET=Assert` rebuild from the installed Test source; all source files rebuilt and the DLL linked successfully.
- Build flags include `/I.`, `/Ob1`, `/Zd`, `/DEBUG`, `/WX`, `/W4`, and the Assert target.
- Candidate DLL SHA-256: `4F6DFD9174B14F6AFA2DCEDECAEAB104CDE4C888003B96D38DE9D3F9CE8B7BB6`
- Candidate PDB SHA-256: `30B0497C992B110C0E8FFF7D078043593EFF7F478B5C691854E59881F06A01C0`

## Deployment and runtime status

At the time this candidate report was written, the game was still open and the DLL had not been copied to `Assets`. The candidate was superseded and its no-tech Authority correction was deployed with the settler AI repeated-move safeguard in [`20261031-settler-ai-loop-build.md`](20261031-settler-ai-loop-build.md). The deployed hashes are recorded in that report and in `FTTWR_BUILD_LANE.json`.

In later human runtime testing, the user reports the game passed turn 60 with no mass Authority founding. The premature mass-founding symptom did not recur through turn 60. This does not yet verify each faction-to-National-Capital mapping, the completing civilization's identity, or retroactive behavior for Authorities already founded in an existing save.
