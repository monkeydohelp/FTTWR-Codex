# Immigrant city-join population mechanic

## Diagnosis

This was not a port regression. `UNIT_IMMIGRANT` is marked “Broken Feature” in both the Fallout-TTW and Fallout-TTW-R source trees. Their native join path only accepts Great People and slaves, and `CvUnit::join` adds a free specialist before consuming the unit; neither source has an Immigrant population-change branch. FTTW-R Test inherited that gap: its Immigrant has no Great People join mapping, `canJoin` rejects it, and the generic join implementation would add a specialist rather than population.

## Implemented contract

- Immigrant XML data configures a population change of 1, an exclusive city-population limit of 7, and `SPECIALIST_CITIZEN` as the existing `MISSION_JOIN` action carrier.
- A valid action requires a live Immigrant, a friendly city, existing civic/join eligibility, and city population below 7. The same checks run when the native mission executes. The unit is consumed only by a successful join; the city receives population, not a free Citizen specialist.
- The existing Great Person and slave join paths are unchanged. Immigrant `PopulationCapacityCost` and all other production economics are unchanged.
- AI Immigrants use the same synchronized join mission and choose the nearest safe eligible city by path length, with stable city iteration as the tie-break. The route contains no local or unsynchronized random choice; when no destination is eligible, the unit waits/retreats instead of attempting to found a city.
- Action help explains the population gain and exclusive limit. The unit help no longer calls the feature broken.

## Multiplayer, save, and cache considerations

The population mutation is executed in native `MISSION_JOIN`, not in Python or UI-local code. That keeps the authoritative state change in the normal synchronized command path and introduces no new gameplay RNG or per-unit save field. The three optional UnitInfo fields default to neutral values. Their XML-info cache serialization is appended behind `FTTWR_UNIT_INFO_JOIN_CITY_POPULATION_FLAG`, so older cached UnitInfo records remain readable.

All multiplayer peers must use the same mod data and DLL, as with any ruleset change. A deterministic native path is a design property, not proof of multiplayer compatibility; the two-client test below remains a release gate.

## Verification and remaining gate

- `CIV4UnitInfos.xml` passes the receiving XDR schema validator; the unit and text XML files parse.
- The user confirmed the Immigrant join ability works in-game. Explicit edge-case validation remains: population 6 joins to 7; population 7 is rejected; foreign/no-city/invalid-unit cases do not consume the unit; two Immigrants cannot push the city above 7; an AI Immigrant chooses a legal city; save/reload preserves the pending unit and city state; two clients observe the same successful join and city population.
- The current Civilopedia paragraph still describes the legacy training threshold/population loss. This change intentionally leaves production rules untouched; reconcile that text only after separately verifying the target production contract.
- Build and deployment evidence is recorded in `FTTWR_BUILD_LANE.json` after the Assert build. Human in-game, save/reload, AI, and network runtime checks remain distinct from static/build success.

## WorldBuilder-added Immigrant assertion follow-up

The reported assertion was in `CvDLLWidgetData::parseActionHelp` while constructing the `COMMAND_DELETE` cost-preview tooltip, not in `MISSION_JOIN`. The tooltip summed each selected unit's raw `iExtraCost` (hundredths of a gold piece) but subtracted that value from projected expenses measured in whole gold. A WorldBuilder-created selection containing two Immigrants (`iExtraCost=2` apiece) could therefore make the preview negative and trip its assertion.

The tooltip now compares the player's aggregate extra-unit-cost ledger before and after removing the selected units, converts both totals to whole gold, and subtracts only the actual rounded difference. This includes cargo removed with transports and does not alter Immigrant join behavior or unit economics. Static cases for two Immigrants and hundredths-boundary rounding pass. Re-run the WorldBuilder reproduction in-game before treating the runtime report as closed.

