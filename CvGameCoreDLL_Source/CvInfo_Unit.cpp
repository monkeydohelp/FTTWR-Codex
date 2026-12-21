// advc.003x: Cut from CvInfos.cpp

#include "CvGameCoreDLL.h"
#include "CvInfo_Unit.h"
#include "CvXMLLoadUtility.h"

#include <vector>


bool CvUnitInfo::m_bCanAnyMoveAllTerrain = false; // advc.opt (static initialization)

CvRaceInfo::CvRaceInfo() :
m_piRaceAttackPercent(NULL),
m_piRaceDefencePercent(NULL)
{}

CvRaceInfo::~CvRaceInfo()
{
	SAFE_DELETE_ARRAY(m_piRaceAttackPercent);
	SAFE_DELETE_ARRAY(m_piRaceDefencePercent);
}

int CvRaceInfo::getRaceAttackPercent(int i) const
{
	if (i < 0 || i >= GC.getNumRaceInfos())
		return 0;
	return m_piRaceAttackPercent ? m_piRaceAttackPercent[i] : 0;
}

int CvRaceInfo::getRaceDefencePercent(int i) const
{
	if (i < 0 || i >= GC.getNumRaceInfos())
		return 0;
	return m_piRaceDefencePercent ? m_piRaceDefencePercent[i] : 0;
}

bool CvRaceInfo::read(CvXMLLoadUtility* pXML)
{
	if (!base_t::read(pXML))
		return false;
	pXML->SetVariableListTagPair(&m_piRaceAttackPercent, "RaceAttacks",
		sizeof(GC.getRaceInfo((RaceTypes)0)), GC.getNumRaceInfos());
	pXML->SetVariableListTagPair(&m_piRaceDefencePercent, "RaceDefences",
		sizeof(GC.getRaceInfo((RaceTypes)0)), GC.getNumRaceInfos());
	return true;
}

CvUnitCategoryInfo::CvUnitCategoryInfo() :
m_piUnitCategoryAttackPercent(NULL),
m_piUnitCategoryDefencePercent(NULL)
{}

CvUnitCategoryInfo::~CvUnitCategoryInfo()
{
	SAFE_DELETE_ARRAY(m_piUnitCategoryAttackPercent);
	SAFE_DELETE_ARRAY(m_piUnitCategoryDefencePercent);
}

int CvUnitCategoryInfo::getUnitCategoryAttackPercent(int i) const
{
	if (i < 0 || i >= GC.getNumUnitCategoryInfos())
		return 0;
	return m_piUnitCategoryAttackPercent ? m_piUnitCategoryAttackPercent[i] : 0;
}

int CvUnitCategoryInfo::getUnitCategoryDefencePercent(int i) const
{
	if (i < 0 || i >= GC.getNumUnitCategoryInfos())
		return 0;
	return m_piUnitCategoryDefencePercent ? m_piUnitCategoryDefencePercent[i] : 0;
}

bool CvUnitCategoryInfo::read(CvXMLLoadUtility* pXML)
{
	if (!base_t::read(pXML))
		return false;
	return true;
}

bool CvUnitCategoryInfo::readPass2(CvXMLLoadUtility* pXML)
{
	pXML->SetVariableListTagPair(&m_piUnitCategoryAttackPercent,
		"UnitCategoryAttacks", sizeof(GC.getUnitCategoryInfo((UnitCategoryTypes)0)),
		GC.getNumUnitCategoryInfos());
	pXML->SetVariableListTagPair(&m_piUnitCategoryDefencePercent,
		"UnitCategoryDefences", sizeof(GC.getUnitCategoryInfo((UnitCategoryTypes)0)),
		GC.getNumUnitCategoryInfos());
	return true;
}

CvUnitInfo::CvUnitInfo() :
m_iAIWeight(0),
m_iProductionCost(0),
m_iHurryCostModifier(0),
m_iAdvancedStartCost(100), // advc (from MNAI)
m_iAdvancedStartCostIncrease(0),
m_iMinAreaSize(0),
m_iMoves(0),
m_iAirRange(0),
m_iRangedCombatStrength(0),
m_iRangedCombatRange(0),
m_iRangedCombatLimit(100),
m_bRangedCombatCanCounterFire(false),
m_iAirUnitCap(0),
m_iDropRange(0),
m_iNukeRange(0),
m_iWorkRate(0),
m_iBaseDiscover(0),
m_iDiscoverMultiplier(0),
m_iBaseHurry(0),
m_iHurryMultiplier(0),
m_iBaseTrade(0),
m_iTradeMultiplier(0),
m_iGreatWorkCulture(0),
m_iEspionagePoints(0),
m_iCombat(0),
m_iCombatLimit(0),
m_iAirCombat(0),
m_iAirCombatLimit(0),
m_iXPValueAttack(0),
m_iXPValueDefense(0),
m_iFirstStrikes(0),
m_iChanceFirstStrikes(0),
m_iInterceptionProbability(0),
m_iEvasionProbability(0),
m_iWithdrawalProbability(0),
m_iCollateralDamage(0),
m_iCollateralDamageLimit(0),
m_iCollateralDamageMaxUnits(0),
m_iCityAttackModifier(0),
m_iCityDefenseModifier(0),
m_iAnimalCombatModifier(0),
m_iBarbarianCombatModifier(0), // advc.315c
m_iHillsAttackModifier(0),
m_iHillsDefenseModifier(0),
m_iBombRate(0),
m_iBombardRate(0),
m_eSpecialCargo(/* advc (was 0): */ NO_SPECIALUNIT),
m_eDomainCargo(/* advc (was 0): */ NO_DOMAIN),
m_iCargoSpace(0),
m_iConscriptionValue(0),
m_iCultureGarrisonValue(0),
m_iExtraCost(0),
m_iAssetValue(0),
m_iPowerValue(0),
m_iGangsterPurgeChance(-1),
m_iGarrisonHappiness(0),
m_iBuildGoldCostModifier(0),
m_eTrainingExperienceBuilding(NO_BUILDING),
m_iTrainingExperience(0),
m_iEnslaveCount(0),
m_eSlaveSpecialistType(NO_SPECIALIST),
m_iFTTWRProjectFamily(FTTWR_PROJECT_FAMILY_REVIEW),
m_iFTTWRRecruitTier(FTTWR_RECRUIT_TIER_NONE),
m_iFTTWRHumanCapacityCost(0),
m_iFTTWRRobotCapacityCost(0),
m_iFTTWRPopulationCapacityCost(0),
m_bResourceCapacityConsumesOnCompletion(false),
m_iJoinCityPopulationChange(0),
m_iJoinCityPopulationLimit(0),
m_iHealingAuraRadius(0),
m_iCommandAuraRadius(0),
m_iCommandAuraCombatPercent(0),
m_iCommandAuraExperiencePercent(0),
m_iCommandControlPoints(0),
m_eCommandAuraCivicPrereq(NO_CIVIC),
m_eJoinCityPopulationSpecialist(NO_SPECIALIST),
m_iFTTWRCapacityCostCount(0),
m_eUnitClassType(NO_UNITCLASS),
m_eUnitCategoryType(NO_UNITCATEGORY),
m_eRaceType(NO_RACE),
m_eSpecialUnitType(NO_SPECIALUNIT),
m_eUnitCaptureClassType(NO_UNITCLASS),
m_eUnitCombatType(NO_UNITCOMBAT),
m_eDomainType(NO_DOMAIN),
m_eDefaultUnitAIType(NO_UNITAI),
m_eInvisibleType(NO_INVISIBLE),
m_eAdvisorType(NO_ADVISOR),
m_eHolyCity(NO_RELIGION),
m_eReligionType(NO_RELIGION),
m_eStateReligion(NO_RELIGION),
m_ePrereqReligion(NO_RELIGION),
m_ePrereqCorporation(NO_CORPORATION),
m_ePrereqBuilding(NO_BUILDING),
m_ePrereqAndTech(NO_TECH),
m_ePrereqAndBonus(NO_BONUS),
m_iGroupSize(0),
m_iGroupDefinitions(0),
m_iUnitMeleeWaveSize(0),
m_iUnitRangedWaveSize(0),
m_iNumUnitNames(0),
m_eCommandType(NO_COMMAND),
// <kmodx>
m_iLeaderExperience(0),
m_iLeaderPromotion(NO_PROMOTION),
// </kmodx>
m_bAnimal(false),
m_bSlave(false),
m_bPrereqVault(false),
m_bPrereqNoVault(false),
m_bPrereqPower(false),
m_bFoodProduction(false),
m_bNoBadGoodies(false),
m_bOnlyDefensive(false),
m_bOnlyAttackAnimals(false), // advc.315a
m_bOnlyAttackBarbarians(false), // advc.315b
m_bNoCapture(false),
m_bQuickCombat(false),
m_bRivalTerritory(false),
m_bMilitaryHappiness(false),
m_bMilitarySupport(false),
m_bMilitaryProduction(false),
m_bPillage(false),
m_bSpy(false),
m_bSabotage(false),
m_bDestroy(false),
m_bStealPlans(false),
m_bInvestigate(false),
m_bCounterSpy(false),
m_bFound(false),
m_bGoldenAge(false),
m_bInvisible(false),
m_bFirstStrikeImmune(false),
m_bNoDefensiveBonus(false),
m_bIgnoreBuildingDefense(false),
m_bCanMoveImpassable(false),
m_bCanMoveAllTerrain(false),
m_bFlatMovementCost(false),
m_bIgnoreTerrainCost(false),
m_bNukeImmune(false),
m_bPrereqBonuses(false),
m_bPrereqReligion(false),
m_bMechanized(false),
m_bRenderBelowWater(false),
m_bRenderAlways(false),
m_bSuicide(false),
m_bSingleBuild(false),
m_bLineOfSight(false),
m_bHiddenNationality(false),
m_bAlwaysHostile(false),
m_bNoRevealMap(false),
m_fUnitMaxSpeed(0.0f),
m_fUnitPadTime(0.0f),
m_iPrereqPopulation(0),
m_ePrereqCultureLevel(NO_CULTURELEVEL),
m_ePrereqVicinityBonus(NO_BONUS),
m_piPrereqOrVicinityBonuses(NULL),
m_pbPrereqVicinityImprovement(NULL),
m_pbPrereqVicinityFeature(NULL),
m_pbPrereqOrBuildingClass(NULL),
m_pbPrereqNotBuildingClass(NULL),
m_pbUpgradeUnitClass(NULL),
m_pbTargetUnitClass(NULL),
m_pbTargetUnitCombat(NULL),
m_pbDefenderUnitClass(NULL),
m_pbDefenderUnitCombat(NULL),
m_piFlankingStrikeUnitClass(NULL),
m_pbUnitAIType(NULL),
m_pbNotUnitAIType(NULL),
m_pbBuilds(NULL),
m_piReligionSpreads(NULL),
m_piCorporationSpreads(NULL),
m_piTerrainPassableTech(NULL),
m_piFeaturePassableTech(NULL),
m_pbGreatPeoples(NULL),
m_pbBuildings(NULL),
//m_pbForceBuildings(NULL), // advc.003t
m_pbTerrainImpassable(NULL),
m_pbFeatureImpassable(NULL),
m_piProductionTraits(NULL),
m_piFlavorValue(NULL),
m_piTerrainAttackModifier(NULL),
m_piTerrainDefenseModifier(NULL),
m_piFeatureAttackModifier(NULL),
m_piFeatureDefenseModifier(NULL),
m_piUnitClassAttackModifier(NULL),
m_piUnitClassDefenseModifier(NULL),
m_piUnitCombatModifier(NULL),
m_piUnitCombatCollateralImmune(NULL),
m_piDomainModifier(NULL),
m_piBonusProductionModifier(NULL),
m_piUnitGroupRequired(NULL),
m_pbTerrainNative(NULL),
m_pbFeatureNative(NULL),
m_pbFreePromotions(NULL),
m_paszEarlyArtDefineTags(NULL),
m_paszLateArtDefineTags(NULL),
m_paszMiddleArtDefineTags(NULL),
m_paszUnitNames(NULL)
{
	for (int i = 0; i < FTTWRP1_MAX_CAPACITY_COSTS; ++i)
	{
		m_aiFTTWRCapacityResource[i] = NO_BONUS;
		m_aiFTTWRCapacityCost[i] = 0;
	}
}


CvUnitInfo::~CvUnitInfo()
{
	SAFE_DELETE_ARRAY(m_piPrereqOrVicinityBonuses);
	SAFE_DELETE_ARRAY(m_pbPrereqVicinityImprovement);
	SAFE_DELETE_ARRAY(m_pbPrereqVicinityFeature);
	SAFE_DELETE_ARRAY(m_pbPrereqOrBuildingClass);
	SAFE_DELETE_ARRAY(m_pbPrereqNotBuildingClass);
	SAFE_DELETE_ARRAY(m_pbUpgradeUnitClass);
	SAFE_DELETE_ARRAY(m_pbTargetUnitClass);
	SAFE_DELETE_ARRAY(m_pbTargetUnitCombat);
	SAFE_DELETE_ARRAY(m_pbDefenderUnitClass);
	SAFE_DELETE_ARRAY(m_pbDefenderUnitCombat);
	SAFE_DELETE_ARRAY(m_piFlankingStrikeUnitClass);
	SAFE_DELETE_ARRAY(m_pbUnitAIType);
	SAFE_DELETE_ARRAY(m_pbNotUnitAIType);
	SAFE_DELETE_ARRAY(m_pbBuilds);
	SAFE_DELETE_ARRAY(m_piReligionSpreads);
	SAFE_DELETE_ARRAY(m_piCorporationSpreads);
	SAFE_DELETE_ARRAY(m_piTerrainPassableTech);
	SAFE_DELETE_ARRAY(m_piFeaturePassableTech);
	SAFE_DELETE_ARRAY(m_pbGreatPeoples);
	SAFE_DELETE_ARRAY(m_pbBuildings);
	//SAFE_DELETE_ARRAY(m_pbForceBuildings); // advc.003t
	SAFE_DELETE_ARRAY(m_pbTerrainImpassable);
	SAFE_DELETE_ARRAY(m_pbFeatureImpassable);
	SAFE_DELETE_ARRAY(m_piProductionTraits);
	SAFE_DELETE_ARRAY(m_piFlavorValue);
	SAFE_DELETE_ARRAY(m_piTerrainAttackModifier);
	SAFE_DELETE_ARRAY(m_piTerrainDefenseModifier);
	SAFE_DELETE_ARRAY(m_piFeatureAttackModifier);
	SAFE_DELETE_ARRAY(m_piFeatureDefenseModifier);
	SAFE_DELETE_ARRAY(m_piUnitClassAttackModifier);
	SAFE_DELETE_ARRAY(m_piUnitClassDefenseModifier);
	SAFE_DELETE_ARRAY(m_piUnitCombatModifier);
	SAFE_DELETE_ARRAY(m_piUnitCombatCollateralImmune);
	SAFE_DELETE_ARRAY(m_piDomainModifier);
	SAFE_DELETE_ARRAY(m_piBonusProductionModifier);
	SAFE_DELETE_ARRAY(m_piUnitGroupRequired);
	SAFE_DELETE_ARRAY(m_pbTerrainNative);
	SAFE_DELETE_ARRAY(m_pbFeatureNative);
	SAFE_DELETE_ARRAY(m_pbFreePromotions);
	SAFE_DELETE_ARRAY(m_paszEarlyArtDefineTags);
	SAFE_DELETE_ARRAY(m_paszLateArtDefineTags);
	SAFE_DELETE_ARRAY(m_paszMiddleArtDefineTags);
	SAFE_DELETE_ARRAY(m_paszUnitNames);
}

int CvUnitInfo::getAdvancedStartCost() const
{
	return m_iAdvancedStartCost;
}

int CvUnitInfo::getAdvancedStartCostIncrease() const
{
	return m_iAdvancedStartCostIncrease;
}

void CvUnitInfo::setCombat(int iNum)
{
	m_iCombat = iNum;
}
// advc.003w:
bool CvUnitInfo::isTechRequired(TechTypes eTech) const
{
	if (getPrereqAndTech() == eTech)
		return true;
	for (int i = 0; i < getNumPrereqAndTechs(); i++)
	{
		if (getPrereqAndTechs(i) == eTech)
			return true;
	}
	return false;
}

int CvUnitInfo::getGroupSize() const
{
	return m_iGroupSize;
}

int CvUnitInfo::getGroupDefinitions() const
{
	return m_iGroupDefinitions;
}

int CvUnitInfo::getMeleeWaveSize() const
{
	return m_iUnitMeleeWaveSize;
}

int CvUnitInfo::getRangedWaveSize() const
{
	return m_iUnitRangedWaveSize;
}

int CvUnitInfo::getNumUnitNames() const
{
	return m_iNumUnitNames;
}

void CvUnitInfo::setInvisible(bool bEnable)
{
	m_bInvisible = bEnable;
}

bool CvUnitInfo::isRenderBelowWater() const
{
	return m_bRenderBelowWater;
}

bool CvUnitInfo::isRenderAlways() const
{
	return m_bRenderAlways;
}

float CvUnitInfo::getUnitMaxSpeed() const
{
	return m_fUnitMaxSpeed;
}

float CvUnitInfo::getUnitPadTime() const
{
	return m_fUnitPadTime;
}

CommandTypes CvUnitInfo::getCommandType() const
{
	return m_eCommandType;
}

void CvUnitInfo::setCommandType(CommandTypes eNewType)
{
	m_eCommandType = eNewType;
}
// <advc.003t> Calls from Python aren't going to respect the bounds
int CvUnitInfo::py_getPrereqAndTechs(int i) const
{
	if (i < 0 || i >= getNumPrereqAndTechs())
		return NO_TECH;
	return m_aePrereqAndTechs[i];
}

int CvUnitInfo::py_getPrereqOrBonuses(int i) const
{
	if (i < 0 || i >= getNumPrereqOrBonuses())
		return NO_BONUS;
	return m_aePrereqOrBonuses[i];
} // </advc.003t>
// <advc.905b>
int CvUnitInfo::py_getSpeedBonuses(int i) const
{
	if (i < 0 || i >= getNumSpeedBonuses())
		return NO_BONUS;
	return m_aeiSpeedBonuses[i].first;
}

int CvUnitInfo::py_getExtraMoves(int i) const
{
	if (i < 0 || i >= getNumSpeedBonuses())
		return 0;
	return m_aeiSpeedBonuses[i].second;
} // </advc.905>

int CvUnitInfo::getProductionTraits(int i) const
{
	FAssertBounds(0, GC.getNumTraitInfos(), i);
	return m_piProductionTraits ? m_piProductionTraits[i] : 0; // advc.003t
}

int CvUnitInfo::getFlavorValue(int i) const
{
	FAssertBounds(0, GC.getNumFlavorTypes(), i);
	return m_piFlavorValue ? m_piFlavorValue[i] : 0; // advc.003t
}

int CvUnitInfo::getTerrainAttackModifier(int i) const
{
	FAssertBounds(0, GC.getNumTerrainInfos(), i);
	return m_piTerrainAttackModifier ? m_piTerrainAttackModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getTerrainDefenseModifier(int i) const
{
	FAssertBounds(0, GC.getNumTerrainInfos(), i);
	return m_piTerrainDefenseModifier ? m_piTerrainDefenseModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getFeatureAttackModifier(int i) const
{
	FAssertBounds(0, GC.getNumFeatureInfos(), i);
	return m_piFeatureAttackModifier ? m_piFeatureAttackModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getFeatureDefenseModifier(int i) const
{
	FAssertBounds(0, GC.getNumFeatureInfos(), i);
	return m_piFeatureDefenseModifier ? m_piFeatureDefenseModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getUnitClassAttackModifier(int i) const
{
	FAssertBounds(0, GC.getNumUnitClassInfos(), i);
	return m_piUnitClassAttackModifier ? m_piUnitClassAttackModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getUnitClassDefenseModifier(int i) const
{
	FAssertBounds(0, GC.getNumUnitClassInfos(), i);
	return m_piUnitClassDefenseModifier ? m_piUnitClassDefenseModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getUnitCombatModifier(int i) const
{
	FAssertBounds(0, GC.getNumUnitCombatInfos(), i);
	return m_piUnitCombatModifier ? m_piUnitCombatModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getUnitCombatCollateralImmune(int i) const
{
	FAssertBounds(0, GC.getNumUnitCombatInfos(), i);
	return m_piUnitCombatCollateralImmune ? m_piUnitCombatCollateralImmune[i]
			: 0; // advc.003t: Was -1. This one acts as a boolean actually.
}

int CvUnitInfo::getDomainModifier(int i) const
{
	FAssertBounds(0, NUM_DOMAIN_TYPES, i);
	return m_piDomainModifier ? m_piDomainModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getBonusProductionModifier(int i) const
{
	FAssertBounds(0, GC.getNumBonusInfos(), i);
	return m_piBonusProductionModifier ? m_piBonusProductionModifier[i] : 0; // advc.003t
}

int CvUnitInfo::getUnitGroupRequired(int i) const
{
	FAssertBounds(0, getGroupDefinitions(), i);
	return m_piUnitGroupRequired ? m_piUnitGroupRequired[i] : NULL;
}

bool CvUnitInfo::getUpgradeUnitClass(int i) const
{
	FAssertBounds(0, GC.getNumUnitClassInfos(), i);
	return m_pbUpgradeUnitClass ? m_pbUpgradeUnitClass[i] : false;
}

bool CvUnitInfo::getTargetUnitClass(int i) const
{
	FAssertBounds(0, GC.getNumUnitClassInfos(), i);
	return m_pbTargetUnitClass ? m_pbTargetUnitClass[i] : false;
}

bool CvUnitInfo::getTargetUnitCombat(int i) const
{
	FAssertBounds(0, GC.getNumUnitCombatInfos(), i);
	return m_pbTargetUnitCombat ? m_pbTargetUnitCombat[i] : false;
}

bool CvUnitInfo::getDefenderUnitClass(int i) const
{
	FAssertBounds(0, GC.getNumUnitClassInfos(), i);
	return m_pbDefenderUnitClass ? m_pbDefenderUnitClass[i] : false;
}

bool CvUnitInfo::getDefenderUnitCombat(int i) const
{
	FAssertBounds(0, GC.getNumUnitCombatInfos(), i);
	return m_pbDefenderUnitCombat ? m_pbDefenderUnitCombat[i] : false;
}

bool CvUnitInfo::getUnitAIType(int i) const
{
	FAssertBounds(0, NUM_UNITAI_TYPES, i);
	return m_pbUnitAIType ? m_pbUnitAIType[i] : false;
}

int CvUnitInfo::getFlankingStrikeUnitClass(int i) const
{
	FAssertBounds(0, GC.getNumUnitClassInfos(), i);
	return m_piFlankingStrikeUnitClass ? m_piFlankingStrikeUnitClass[i]
			: 0; // advc.003t: Was -1. This is called iFlankingStrength in XML.
}

bool CvUnitInfo::getNotUnitAIType(int i) const
{
	FAssertBounds(0, NUM_UNITAI_TYPES, i);
	return m_pbNotUnitAIType ? m_pbNotUnitAIType[i] : false;
}

bool CvUnitInfo::getBuilds(int i) const
{
	FAssertBounds(0, GC.getNumBuildInfos(), i);
	return m_pbBuilds ? m_pbBuilds[i] : false;
}

int CvUnitInfo::getReligionSpreads(int i) const
{
	FAssertBounds(0, GC.getNumReligionInfos(), i);
	return m_piReligionSpreads ? m_piReligionSpreads[i] :
			0; // advc.003t: Was -1. This is called iReligionSpread in XML.
}

int CvUnitInfo::getCorporationSpreads(int i) const
{
	FAssertBounds(0, GC.getNumCorporationInfos(), i);
	return m_piCorporationSpreads ? m_piCorporationSpreads[i] : 0; // advc.003t
}

TechTypes CvUnitInfo::getTerrainPassableTech(int i) const
{
	FAssertBounds(0, GC.getNumTerrainInfos(), i);
	return m_piTerrainPassableTech ? (TechTypes)m_piTerrainPassableTech[i] : NO_TECH; // advc.003t
}

TechTypes CvUnitInfo::getFeaturePassableTech(int i) const
{
	FAssertBounds(0, GC.getNumFeatureInfos(), i);
	return m_piFeaturePassableTech ? (TechTypes)m_piFeaturePassableTech[i] : NO_TECH; // advc.003t
}

bool CvUnitInfo::getGreatPeoples(int i) const
{
	FAssertBounds(0, GC.getNumSpecialistInfos(), i);
	return m_pbGreatPeoples ? m_pbGreatPeoples[i] : false;
}

bool CvUnitInfo::getBuildings(int i) const
{
	FAssertBounds(0, GC.getNumBuildingInfos(), i);
	return m_pbBuildings ? m_pbBuildings[i] : false;
}

bool CvUnitInfo::getForceBuildings(int i) const
{
	/*FAssertBounds(0, GC.getNumBuildingInfos(), i, "CvUnitInfo::getForceBuildings");
	return m_pbForceBuildings ? m_pbForceBuildings[i] : false;*/
	/*  advc.003t: I've removed the tag from XML, but don't want to break Python
		code (yet). Specifically, the BtS CvCorporationScreen.py calls
		getForceBuldings in line 153. */
	return false;
}

bool CvUnitInfo::getTerrainImpassable(int i) const
{
	FAssertBounds(0, GC.getNumTerrainInfos(), i);
	return m_pbTerrainImpassable ? m_pbTerrainImpassable[i] : false;
}

bool CvUnitInfo::getFeatureImpassable(int i) const
{
	FAssertBounds(0, GC.getNumFeatureInfos(), i);
	return m_pbFeatureImpassable ? m_pbFeatureImpassable[i] : false;
}

bool CvUnitInfo::getTerrainNative(int i) const
{
	FAssertBounds(0, GC.getNumTerrainInfos(), i);
	return m_pbTerrainNative ? m_pbTerrainNative[i] : false;
}

bool CvUnitInfo::getFeatureNative(int i) const
{
	FAssertBounds(0, GC.getNumFeatureInfos(), i);
	return m_pbFeatureNative ? m_pbFeatureNative[i] : false;
}

bool CvUnitInfo::getFreePromotions(int i) const
{
	FAssertBounds(0, GC.getNumPromotionInfos(), i);
	return m_pbFreePromotions ? m_pbFreePromotions[i] : false;
}

int CvUnitInfo::getLeaderPromotion() const
{
	return m_iLeaderPromotion;
}

int CvUnitInfo::getLeaderExperience() const
{
	return m_iLeaderExperience;
}

namespace
{
	class PromotionValidationPathGuard
	{
	public:
		PromotionValidationPathGuard(std::vector<bool>& abPath,
			int iPromotion) : m_abPath(abPath), m_iPromotion(iPromotion),
			m_bEntered(!abPath[iPromotion])
		{
			if (m_bEntered)
				m_abPath[m_iPromotion] = true;
		}

		~PromotionValidationPathGuard()
		{
			if (m_bEntered)
				m_abPath[m_iPromotion] = false;
		}

		bool isEntered() const { return m_bEntered; }

	private:
		std::vector<bool>& m_abPath;
		int m_iPromotion;
		bool m_bEntered;
	};

	bool isPromotionValidRecursive(CvUnitInfo const& kUnit,
		PromotionTypes ePromotion, bool bLeader, std::vector<bool>& abPath)
	{
		int const iPromotion = (int)ePromotion;
		if (iPromotion < 0 || iPromotion >= GC.getNumPromotionInfos())
			return false;

		PromotionValidationPathGuard kPathGuard(abPath, iPromotion);
		if (!kPathGuard.isEntered())
			return false;

		CvPromotionInfo const& kPromotion = GC.getInfo(ePromotion);
		// Keep MASH-only radius and healing-strength upgrades off other Gun units.
		static UnitClassTypes const eMASHUnitClass = (UnitClassTypes)
			GC.getInfoTypeForString("UNITCLASS_MASH", true);
		static PromotionTypes const eForwardTriageI = (PromotionTypes)
			GC.getInfoTypeForString("PROMOTION_FORWARD_TRIAGE_I", true);
		static PromotionTypes const eForwardTriageII = (PromotionTypes)
			GC.getInfoTypeForString("PROMOTION_FORWARD_TRIAGE_II", true);
		static PromotionTypes const eCombatSurgeryI = (PromotionTypes)
			GC.getInfoTypeForString("PROMOTION_COMBAT_SURGERY_I", true);
		static PromotionTypes const eCombatSurgeryII = (PromotionTypes)
			GC.getInfoTypeForString("PROMOTION_COMBAT_SURGERY_II", true);
		static PromotionTypes const eCombatSurgeryIII = (PromotionTypes)
			GC.getInfoTypeForString("PROMOTION_COMBAT_SURGERY_III", true);
		if (ePromotion == eForwardTriageI ||
			ePromotion == eForwardTriageII ||
			ePromotion == eCombatSurgeryI ||
			ePromotion == eCombatSurgeryII ||
			ePromotion == eCombatSurgeryIII)
		{
			if (eMASHUnitClass == NO_UNITCLASS ||
				kUnit.getUnitClassType() != eMASHUnitClass)
			{
				return false;
			}
		}
		if (kUnit.getFreePromotions(ePromotion))
			return true;

		if (kUnit.getUnitCombatType() == NO_UNITCOMBAT)
			return false;

		if (!bLeader && kPromotion.isLeader())
			return false;

		if (!kPromotion.getUnitCombat(kUnit.getUnitCombatType()))
			return false;

		if (kUnit.isOnlyDefensive())
		{
			if (kPromotion.getCityAttackPercent() != 0 ||
				kPromotion.getWithdrawalChange() != 0 ||
				kPromotion.getCollateralDamageChange() != 0 ||
				kPromotion./*isBlitz()*/getBlitz() != 0 || // advc.164
				kPromotion.isAmphib() ||
				kPromotion.isRiver() ||
				kPromotion.getHillsAttackPercent() != 0)
			{
				return false;
			}
		}

		if (kUnit.isIgnoreTerrainCost() &&
			kPromotion.getMoveDiscountChange() != 0)
			return false;
		// advc.164: Check this in CvUnit::isPromotionValid instead
		/*if (getMoves() == 1 && kPromotion.isBlitz())
			return false;*/

		if (kUnit.getCollateralDamage() == 0 ||
			kUnit.getCollateralDamageLimit() == 0 ||
			kUnit.getCollateralDamageMaxUnits() == 0)
		{
			if (kPromotion.getCollateralDamageChange() != 0)
				return false;
		}

		if (kUnit.getInterceptionProbability() == 0 &&
			kPromotion.getInterceptChange() != 0)
		{
			return false;
		}

		if (kPromotion.getPrereqPromotion() != NO_PROMOTION &&
			!isPromotionValidRecursive(kUnit,
			(PromotionTypes)kPromotion.getPrereqPromotion(), bLeader, abPath))
		{
			return false;
		}

		PromotionTypes ePrereq1 =
			(PromotionTypes)kPromotion.getPrereqOrPromotion1();
		PromotionTypes ePrereq2 =
			(PromotionTypes)kPromotion.getPrereqOrPromotion2();
		/*if (NO_PROMOTION != ePrereq1 || NO_PROMOTION != ePrereq2) {
			bool bValid = false;
			if (!bValid) {
				if (NO_PROMOTION != ePrereq1 && isPromotionValid(ePrereq1, eUnit, bLeader))
					bValid = true;
			}
			if (!bValid) {
				if (NO_PROMOTION != ePrereq2 && isPromotionValid(ePrereq2, eUnit, bLeader))
					bValid = true;
			}*/ // BtS
		// K-Mod, 14/jan/11: third optional preq.
		PromotionTypes ePrereq3 =
			(PromotionTypes)kPromotion.getPrereqOrPromotion3();
		if (ePrereq1 != NO_PROMOTION || ePrereq2 != NO_PROMOTION ||
			ePrereq3 != NO_PROMOTION)
		{
			bool bValid = false;
			if (ePrereq1 != NO_PROMOTION && isPromotionValidRecursive(
				kUnit, ePrereq1, bLeader, abPath))
			{
				bValid = true;
			}
			if (ePrereq2 != NO_PROMOTION && isPromotionValidRecursive(
				kUnit, ePrereq2, bLeader, abPath))
			{
				bValid = true;
			}
			if (ePrereq3 != NO_PROMOTION && isPromotionValidRecursive(
				kUnit, ePrereq3, bLeader, abPath))
			{
				bValid = true;
			}
			if (!bValid)
				return false;
		} // K-Mod end

		return true;
	}
}

bool CvUnitInfo::isPromotionValid(PromotionTypes ePromotion, bool bLeader) const
{
	std::vector<bool> abPath(GC.getNumPromotionInfos(), false);
	return isPromotionValidRecursive(*this, ePromotion, bLeader, abPath);
}

const TCHAR* CvUnitInfo::getEarlyArtDefineTag(int i, UnitArtStyleTypes eStyle) const
{
	FAssertBounds(0, getGroupDefinitions(), i);
	if (NO_UNIT_ARTSTYLE != eStyle)
	{
		int iIndex = GC.getInfoTypeForString(getType());
		if (iIndex != -1)
		{
			const TCHAR* pcTag = GC.getInfo(eStyle).getEarlyArtDefineTag(i, iIndex);
			if (pcTag != NULL)
				return pcTag;
		}
	}
	return (m_paszEarlyArtDefineTags) ? m_paszEarlyArtDefineTags[i] : NULL;
}

void CvUnitInfo::setEarlyArtDefineTag(int i, const TCHAR* szVal)
{
	FAssertBounds(0, getGroupDefinitions(), i);
	m_paszEarlyArtDefineTags[i] = szVal;
}

const TCHAR* CvUnitInfo::getLateArtDefineTag(int i, UnitArtStyleTypes eStyle) const
{
	FAssertBounds(0, getGroupDefinitions(), i);
	if (NO_UNIT_ARTSTYLE != eStyle)
	{
		int iIndex = GC.getInfoTypeForString(getType());
		if (iIndex != -1)
		{
			const TCHAR* pcTag = GC.getInfo(eStyle).getLateArtDefineTag(i, iIndex);
			if (pcTag != NULL)
				return pcTag;
		}
	}
	return (m_paszLateArtDefineTags) ? m_paszLateArtDefineTags[i] : NULL;
}

void CvUnitInfo::setLateArtDefineTag(int i, const TCHAR* szVal)
{
	FAssertBounds(0, getGroupDefinitions(), i);
	m_paszLateArtDefineTags[i] = szVal;
}

const TCHAR* CvUnitInfo::getMiddleArtDefineTag(int i, UnitArtStyleTypes eStyle) const
{
	FAssertBounds(0, getGroupDefinitions(), i);
	if (NO_UNIT_ARTSTYLE != eStyle)
	{
		int iIndex = GC.getInfoTypeForString(getType());
		if (iIndex != -1)
		{
			const TCHAR* pcTag = GC.getInfo(eStyle).getMiddleArtDefineTag(i, iIndex);
			if (pcTag != NULL)
				return pcTag;
		}
	}
	return (m_paszMiddleArtDefineTags) ? m_paszMiddleArtDefineTags[i] : NULL;
}

void CvUnitInfo::setMiddleArtDefineTag(int i, const TCHAR* szVal)
{
	FAssertBounds(0, getGroupDefinitions(), i);
	m_paszMiddleArtDefineTags[i] = szVal;
}

const TCHAR* CvUnitInfo::getUnitNames(int i) const
{
	FAssertBounds(0, getNumUnitNames(), i);
	return (m_paszUnitNames) ? m_paszUnitNames[i] : NULL;
}

const TCHAR* CvUnitInfo::getFormationType() const
{
	return m_szFormationType;
}

const TCHAR* CvUnitInfo::getButton() const
{
	return m_szArtDefineButton;
}

void CvUnitInfo::updateArtDefineButton()
{
	m_szArtDefineButton = getArtInfo(0, NO_ERA, NO_UNIT_ARTSTYLE)->getButton();
}

const CvArtInfoUnit* CvUnitInfo::getArtInfo(int i, EraTypes eEra, UnitArtStyleTypes eStyle) const
{
	if (eEra > GC.getNumEraInfos() / 2 && !CvString(getLateArtDefineTag(i, eStyle)).empty())
		return ARTFILEMGR.getUnitArtInfo(getLateArtDefineTag(i, eStyle));
	else if (eEra > GC.getNumEraInfos() / 4 && !CvString(getMiddleArtDefineTag(i, eStyle)).empty())
		return ARTFILEMGR.getUnitArtInfo(getMiddleArtDefineTag(i, eStyle));
	return ARTFILEMGR.getUnitArtInfo(getEarlyArtDefineTag(i, eStyle));
}
#if ENABLE_XML_FILE_CACHE
void CvUnitInfo::read(FDataStreamBase* stream)
{
	base_t::read(stream);
	uint uiFlag=0;
	stream->Read(&uiFlag);

	stream->Read(&m_iAIWeight);
	stream->Read(&m_iProductionCost);
	stream->Read(&m_iHurryCostModifier);
	stream->Read(&m_iAdvancedStartCost);
	stream->Read(&m_iAdvancedStartCostIncrease);
	stream->Read(&m_iMinAreaSize);
	stream->Read(&m_iMoves);
	stream->Read(&m_iAirRange);
	stream->Read(&m_iRangedCombatStrength);
	stream->Read(&m_iRangedCombatRange);
	if ((uiFlag & FTTWR_UNIT_INFO_RANGED_LIMIT_FLAG) != 0)
		stream->Read(&m_iRangedCombatLimit);
	else
		 m_iRangedCombatLimit = 100;
	stream->Read(&m_bRangedCombatCanCounterFire);
	stream->Read(&m_iAirUnitCap);
	stream->Read(&m_iDropRange);
	stream->Read(&m_iNukeRange);
	stream->Read(&m_iWorkRate);
	stream->Read(&m_iBaseDiscover);
	stream->Read(&m_iDiscoverMultiplier);
	stream->Read(&m_iBaseHurry);
	stream->Read(&m_iHurryMultiplier);
	stream->Read(&m_iBaseTrade);
	stream->Read(&m_iTradeMultiplier);
	stream->Read(&m_iGreatWorkCulture);
	stream->Read(&m_iEspionagePoints);
	stream->Read(&m_iCombat);
	stream->Read(&m_iCombatLimit);
	stream->Read(&m_iAirCombat);
	stream->Read(&m_iAirCombatLimit);
	stream->Read(&m_iXPValueAttack);
	stream->Read(&m_iXPValueDefense);
	stream->Read(&m_iFirstStrikes);
	stream->Read(&m_iChanceFirstStrikes);
	stream->Read(&m_iInterceptionProbability);
	stream->Read(&m_iEvasionProbability);
	stream->Read(&m_iWithdrawalProbability);
	stream->Read(&m_iCollateralDamage);
	stream->Read(&m_iCollateralDamageLimit);
	stream->Read(&m_iCollateralDamageMaxUnits);
	stream->Read(&m_iCityAttackModifier);
	stream->Read(&m_iCityDefenseModifier);
	stream->Read(&m_iAnimalCombatModifier);
	stream->Read(&m_iBarbarianCombatModifier); // advc.315c
	stream->Read(&m_iHillsAttackModifier);
	stream->Read(&m_iHillsDefenseModifier);
	stream->Read(&m_iBombRate);
	stream->Read(&m_iBombardRate);
	stream->Read((int*)&m_eSpecialCargo);
	stream->Read((int*)&m_eDomainCargo);
	stream->Read(&m_iCargoSpace);
	stream->Read(&m_iConscriptionValue);
	stream->Read(&m_iCultureGarrisonValue);
	stream->Read(&m_iExtraCost);
	stream->Read(&m_iAssetValue);
	stream->Read(&m_iPowerValue);
	stream->Read(&m_iEnslaveCount);
	stream->Read((int*)&m_eSlaveSpecialistType);
	stream->Read(&m_bSlave);
	if ((uiFlag & FTTWR_UNIT_INFO_SAVE_FLAG) != 0)
	{
		stream->Read(&m_iFTTWRProjectFamily);
		stream->Read(&m_iFTTWRRecruitTier);
		stream->Read(&m_iFTTWRHumanCapacityCost);
		stream->Read(&m_iFTTWRRobotCapacityCost);
		stream->Read(&m_iFTTWRCapacityCostCount);
		for (int i = 0; i < FTTWRP1_MAX_CAPACITY_COSTS; ++i)
		{
			stream->Read(&m_aiFTTWRCapacityResource[i]);
			stream->Read(&m_aiFTTWRCapacityCost[i]);
		}
		if ((uiFlag & FTTWR_UNIT_INFO_POPULATION_FLAG) != 0)
			stream->Read(&m_iFTTWRPopulationCapacityCost);
		if ((uiFlag & FTTWR_UNIT_INFO_RESOURCE_CONSUMPTION_FLAG) != 0)
			stream->Read(&m_bResourceCapacityConsumesOnCompletion);
		else m_bResourceCapacityConsumesOnCompletion = false;
		if ((uiFlag & FTTWR_UNIT_INFO_JOIN_CITY_POPULATION_FLAG) != 0)
		{
			stream->Read(&m_iJoinCityPopulationChange);
			stream->Read(&m_iJoinCityPopulationLimit);
			stream->Read((int*)&m_eJoinCityPopulationSpecialist);
		}
		if ((uiFlag & FTTWR_UNIT_INFO_HEALING_AURA_RADIUS_FLAG) != 0)
			stream->Read(&m_iHealingAuraRadius);
		else m_iHealingAuraRadius = 0;
		if ((uiFlag & FTTWR_UNIT_INFO_COMMAND_AURA_FLAG) != 0)
		{
			stream->Read(&m_iCommandAuraRadius);
			stream->Read(&m_iCommandAuraCombatPercent);
			stream->Read(&m_iCommandAuraExperiencePercent);
			stream->Read(&m_iCommandControlPoints);
			stream->Read((int*)&m_eCommandAuraCivicPrereq);
		}
		else
		{
			m_iCommandAuraRadius = 0;
			m_iCommandAuraCombatPercent = 0;
			m_iCommandAuraExperiencePercent = 0;
			m_iCommandControlPoints = 0;
			m_eCommandAuraCivicPrereq = NO_CIVIC;
		}
		if ((uiFlag & FTTWR_UNIT_INFO_GANGSTER_PURGE_CHANCE_FLAG) != 0)
			stream->Read(&m_iGangsterPurgeChance);
		else m_iGangsterPurgeChance = -1;
		if ((uiFlag & FTTWR_UNIT_INFO_GARRISON_HAPPINESS_FLAG) != 0)
			stream->Read(&m_iGarrisonHappiness);
		else m_iGarrisonHappiness = 0;
		if ((uiFlag & FTTWR_UNIT_INFO_BUILD_GOLD_COST_MODIFIER_FLAG) != 0)
			stream->Read(&m_iBuildGoldCostModifier);
		else m_iBuildGoldCostModifier = 0;
		if ((uiFlag & FTTWR_UNIT_INFO_TRAINING_EXPERIENCE_FLAG) != 0)
		{
			stream->Read((int*)&m_eTrainingExperienceBuilding);
			stream->Read(&m_iTrainingExperience);
		}
		else
		{
			m_eTrainingExperienceBuilding = NO_BUILDING;
			m_iTrainingExperience = 0;
		}
	}
	stream->Read((int*)&m_eUnitClassType);
	stream->Read((int*)&m_eSpecialUnitType);
	stream->Read((int*)&m_eUnitCaptureClassType);
	stream->Read((int*)&m_eUnitCombatType);
	stream->Read((int*)&m_eDomainType);
	stream->Read((int*)&m_eDefaultUnitAIType);
	stream->Read((int*)&m_eInvisibleType);
	int iNumInvisibleTypes;
	stream->Read(&iNumInvisibleTypes);
	for(int i = 0; i < iNumInvisibleTypes; i++)
	{
		int iSeeInvisibleType;
		stream->Read(&iSeeInvisibleType);
		m_aeSeeInvisibleTypes.push_back((InvisibleTypes)iSeeInvisibleType);
	}
	stream->Read((int*)&m_eAdvisorType);
	stream->Read((int*)&m_eHolyCity);
	stream->Read((int*)&m_eReligionType);
	stream->Read((int*)&m_eStateReligion);
	stream->Read((int*)&m_ePrereqReligion);
	stream->Read((int*)&m_ePrereqCorporation);
	stream->Read((int*)&m_ePrereqBuilding);
	stream->Read((int*)&m_ePrereqAndTech);
	stream->Read((int*)&m_ePrereqAndBonus);
	stream->Read(&m_iGroupSize);
	stream->Read(&m_iGroupDefinitions);
	stream->Read(&m_iUnitMeleeWaveSize);
	stream->Read(&m_iUnitRangedWaveSize);
	stream->Read(&m_iNumUnitNames);
	stream->Read((int*)&m_eCommandType);
	stream->Read(&m_bAnimal);
	stream->Read(&m_bSlave);
	if ((uiFlag & VAULT_PREREQ_INFO_SAVE_FLAG) != 0)
	{
		stream->Read(&m_bPrereqVault);
		stream->Read(&m_bPrereqNoVault);
	}
	stream->Read(&m_bFoodProduction);
	stream->Read(&m_bNoBadGoodies);
	stream->Read(&m_bOnlyDefensive);
	stream->Read(&m_bOnlyAttackAnimals); // advc.315a
	stream->Read(&m_bOnlyAttackBarbarians); // advc.315b
	stream->Read(&m_bNoCapture);
	stream->Read(&m_bQuickCombat);
	stream->Read(&m_bRivalTerritory);
	stream->Read(&m_bMilitaryHappiness);
	stream->Read(&m_bMilitarySupport);
	stream->Read(&m_bMilitaryProduction);
	stream->Read(&m_bPillage);
	stream->Read(&m_bSpy);
	stream->Read(&m_bSabotage);
	stream->Read(&m_bDestroy);
	stream->Read(&m_bStealPlans);
	stream->Read(&m_bInvestigate);
	stream->Read(&m_bCounterSpy);
	stream->Read(&m_bFound);
	stream->Read(&m_bGoldenAge);
	stream->Read(&m_bInvisible);
	stream->Read(&m_bFirstStrikeImmune);
	stream->Read(&m_bNoDefensiveBonus);
	stream->Read(&m_bIgnoreBuildingDefense);
	stream->Read(&m_bCanMoveImpassable);
	stream->Read(&m_bCanMoveAllTerrain);
	// <advc.opt>
	if (m_bCanMoveAllTerrain)
		m_bCanAnyMoveAllTerrain = true; // </advc.opt>
	stream->Read(&m_bFlatMovementCost);
	stream->Read(&m_bIgnoreTerrainCost);
	stream->Read(&m_bNukeImmune);
	stream->Read(&m_bPrereqBonuses);
	stream->Read(&m_bPrereqReligion);
	stream->Read(&m_bMechanized);
	stream->Read(&m_bRenderBelowWater);
	stream->Read(&m_bRenderAlways);
	stream->Read(&m_bSuicide);
	stream->Read(&m_bSingleBuild);
	stream->Read(&m_bLineOfSight);
	stream->Read(&m_bHiddenNationality);
	stream->Read(&m_bAlwaysHostile);
	stream->Read(&m_bNoRevealMap);
	stream->Read(&m_fUnitMaxSpeed);
	stream->Read(&m_fUnitPadTime);
	// <advc.003t> (Pretty sure I'll never need this - not sure why I'm writing it.)
	int iPrereqAndTechs;
	stream->Read(&iPrereqAndTechs);
	if (iPrereqAndTechs > 0)
	{
		m_aePrereqAndTechs.resize(iPrereqAndTechs);
		stream->Read(iPrereqAndTechs, (int*)&m_aePrereqAndTechs[0]);
	}
	int iPrereqOrBonuses;
	stream->Read(&iPrereqOrBonuses);
	if (iPrereqOrBonuses > 0)
	{
		m_aePrereqOrBonuses.resize(iPrereqOrBonuses);
		stream->Read(iPrereqOrBonuses, (int*)&m_aePrereqOrBonuses[0]);
	} // </advc.003t>
	if ((uiFlag & CIVIC_PREREQ_INFO_SAVE_FLAG) != 0)
	{
		int iPrereqAndCivics;
		stream->Read(&iPrereqAndCivics);
		if (iPrereqAndCivics > 0)
		{
			m_aePrereqAndCivics.resize(iPrereqAndCivics);
			stream->Read(iPrereqAndCivics, (int*)&m_aePrereqAndCivics[0]);
		}
		int iPrereqOrCivics;
		stream->Read(&iPrereqOrCivics);
		if (iPrereqOrCivics > 0)
		{
			m_aePrereqOrCivics.resize(iPrereqOrCivics);
			stream->Read(iPrereqOrCivics, (int*)&m_aePrereqOrCivics[0]);
		}
	}
	if ((uiFlag & UNIT_OR_BUILDING_CLASS_GROUPS_INFO_SAVE_FLAG) != 0)
	{
		int iNumGroups;
		stream->Read(&iNumGroups);
		for (int iGroup = 0; iGroup < iNumGroups; ++iGroup)
		{
			int iNumClasses;
			stream->Read(&iNumClasses);
			std::vector<BuildingClassTypes> aeGroup;
			aeGroup.resize(iNumClasses);
			for (int iClass = 0; iClass < iNumClasses; ++iClass)
			{
				int iBuildingClass;
				stream->Read(&iBuildingClass);
				aeGroup[iClass] = (BuildingClassTypes)iBuildingClass;
			}
			m_aaePrereqOrBuildingClassGroups.push_back(aeGroup);
		}
	}
	// <advc.905b>
	int iSpeedBonuses;
	stream->Read(&iSpeedBonuses);
	for (int i = 0; i < iSpeedBonuses; i++)
	{
		int iFirst, iSecond;
		stream->Read(&iFirst);
		stream->Read(&iSecond);
		m_aeiSpeedBonuses.push_back(std::make_pair((BonusTypes)iFirst, iSecond));
	} // </advc.905b>
	SAFE_DELETE_ARRAY(m_piProductionTraits);
	m_piProductionTraits = new int[GC.getNumTraitInfos()];
	stream->Read(GC.getNumTraitInfos(), m_piProductionTraits);
	SAFE_DELETE_ARRAY(m_piFlavorValue);
	m_piFlavorValue = new int[GC.getNumFlavorTypes()];
	stream->Read(GC.getNumFlavorTypes(), m_piFlavorValue);
	SAFE_DELETE_ARRAY(m_piTerrainAttackModifier);
	m_piTerrainAttackModifier = new int[GC.getNumTerrainInfos()];
	stream->Read(GC.getNumTerrainInfos(), m_piTerrainAttackModifier);
	SAFE_DELETE_ARRAY(m_piTerrainDefenseModifier);
	m_piTerrainDefenseModifier = new int[GC.getNumTerrainInfos()];
	stream->Read(GC.getNumTerrainInfos(), m_piTerrainDefenseModifier);
	SAFE_DELETE_ARRAY(m_piFeatureAttackModifier);
	m_piFeatureAttackModifier = new int[GC.getNumFeatureInfos()];
	stream->Read(GC.getNumFeatureInfos(), m_piFeatureAttackModifier);
	SAFE_DELETE_ARRAY(m_piFeatureDefenseModifier);
	m_piFeatureDefenseModifier = new int[GC.getNumFeatureInfos()];
	stream->Read(GC.getNumFeatureInfos(), m_piFeatureDefenseModifier);
	SAFE_DELETE_ARRAY(m_piUnitClassAttackModifier);
	m_piUnitClassAttackModifier = new int[GC.getNumUnitClassInfos()];
	stream->Read(GC.getNumUnitClassInfos(), m_piUnitClassAttackModifier);
	SAFE_DELETE_ARRAY(m_piUnitClassDefenseModifier);
	m_piUnitClassDefenseModifier = new int[GC.getNumUnitClassInfos()];
	stream->Read(GC.getNumUnitClassInfos(), m_piUnitClassDefenseModifier);
	SAFE_DELETE_ARRAY(m_piUnitCombatModifier);
	m_piUnitCombatModifier = new int[GC.getNumUnitCombatInfos()];
	stream->Read(GC.getNumUnitCombatInfos(), m_piUnitCombatModifier);
	SAFE_DELETE_ARRAY(m_piUnitCombatCollateralImmune);
	m_piUnitCombatCollateralImmune = new int[GC.getNumUnitCombatInfos()];
	stream->Read(GC.getNumUnitCombatInfos(), m_piUnitCombatCollateralImmune);
	SAFE_DELETE_ARRAY(m_piDomainModifier);
	m_piDomainModifier = new int[NUM_DOMAIN_TYPES];
	stream->Read(NUM_DOMAIN_TYPES, m_piDomainModifier);
	SAFE_DELETE_ARRAY(m_piBonusProductionModifier);
	m_piBonusProductionModifier = new int[GC.getNumBonusInfos()];
	stream->Read(GC.getNumBonusInfos(), m_piBonusProductionModifier);
	SAFE_DELETE_ARRAY(m_piUnitGroupRequired);
	m_piUnitGroupRequired = new int[m_iGroupDefinitions];
	stream->Read(m_iGroupDefinitions, m_piUnitGroupRequired);
	SAFE_DELETE_ARRAY(m_pbUpgradeUnitClass);
	m_pbUpgradeUnitClass = new bool[GC.getNumUnitClassInfos()];
	stream->Read(GC.getNumUnitClassInfos(), m_pbUpgradeUnitClass);
	SAFE_DELETE_ARRAY(m_pbTargetUnitClass);
	m_pbTargetUnitClass = new bool[GC.getNumUnitClassInfos()];
	stream->Read(GC.getNumUnitClassInfos(), m_pbTargetUnitClass);
	SAFE_DELETE_ARRAY(m_pbTargetUnitCombat);
	m_pbTargetUnitCombat = new bool[GC.getNumUnitCombatInfos()];
	stream->Read(GC.getNumUnitCombatInfos(), m_pbTargetUnitCombat);
	SAFE_DELETE_ARRAY(m_pbDefenderUnitClass);
	m_pbDefenderUnitClass = new bool[GC.getNumUnitClassInfos()];
	stream->Read(GC.getNumUnitClassInfos(), m_pbDefenderUnitClass);
	SAFE_DELETE_ARRAY(m_pbDefenderUnitCombat);
	m_pbDefenderUnitCombat = new bool[GC.getNumUnitCombatInfos()];
	stream->Read(GC.getNumUnitCombatInfos(), m_pbDefenderUnitCombat);
	SAFE_DELETE_ARRAY(m_piFlankingStrikeUnitClass);
	m_piFlankingStrikeUnitClass = new int[GC.getNumUnitClassInfos()];
	stream->Read(GC.getNumUnitClassInfos(), m_piFlankingStrikeUnitClass);
	SAFE_DELETE_ARRAY(m_pbUnitAIType);
	m_pbUnitAIType = new bool[NUM_UNITAI_TYPES];
	stream->Read(NUM_UNITAI_TYPES, m_pbUnitAIType);
	SAFE_DELETE_ARRAY(m_pbNotUnitAIType);
	m_pbNotUnitAIType = new bool[NUM_UNITAI_TYPES];
	stream->Read(NUM_UNITAI_TYPES, m_pbNotUnitAIType);
	SAFE_DELETE_ARRAY(m_pbBuilds);
	m_pbBuilds = new bool[GC.getNumBuildInfos()];
	stream->Read(GC.getNumBuildInfos(), m_pbBuilds);
	SAFE_DELETE_ARRAY(m_piReligionSpreads);
	m_piReligionSpreads = new int[GC.getNumReligionInfos()];
	stream->Read(GC.getNumReligionInfos(), m_piReligionSpreads);
	SAFE_DELETE_ARRAY(m_piCorporationSpreads);
	m_piCorporationSpreads = new int[GC.getNumCorporationInfos()];
	stream->Read(GC.getNumCorporationInfos(), m_piCorporationSpreads);
	SAFE_DELETE_ARRAY(m_piTerrainPassableTech);
	m_piTerrainPassableTech = new int[GC.getNumTerrainInfos()];
	stream->Read(GC.getNumTerrainInfos(), m_piTerrainPassableTech);
	SAFE_DELETE_ARRAY(m_piFeaturePassableTech);
	m_piFeaturePassableTech = new int[GC.getNumFeatureInfos()];
	stream->Read(GC.getNumFeatureInfos(), m_piFeaturePassableTech);
	SAFE_DELETE_ARRAY(m_pbGreatPeoples);
	m_pbGreatPeoples = new bool[GC.getNumSpecialistInfos()];
	stream->Read(GC.getNumSpecialistInfos(), m_pbGreatPeoples);
	SAFE_DELETE_ARRAY(m_pbBuildings);
	m_pbBuildings = new bool[GC.getNumBuildingInfos()];
	stream->Read(GC.getNumBuildingInfos(), m_pbBuildings);
	// advc.003t:
	/*SAFE_DELETE_ARRAY(m_pbForceBuildings);
	m_pbForceBuildings = new bool[GC.getNumBuildingInfos()];
	stream->Read(GC.getNumBuildingInfos(), m_pbForceBuildings);*/
	SAFE_DELETE_ARRAY(m_pbTerrainNative);
	m_pbTerrainNative = new bool[GC.getNumTerrainInfos()];
	stream->Read(GC.getNumTerrainInfos(), m_pbTerrainNative);
	SAFE_DELETE_ARRAY(m_pbFeatureNative);
	m_pbFeatureNative = new bool[GC.getNumFeatureInfos()];
	stream->Read(GC.getNumFeatureInfos(), m_pbFeatureNative);
	SAFE_DELETE_ARRAY(m_pbTerrainImpassable);
	m_pbTerrainImpassable = new bool[GC.getNumTerrainInfos()];
	stream->Read(GC.getNumTerrainInfos(), m_pbTerrainImpassable);
	SAFE_DELETE_ARRAY(m_pbFeatureImpassable);
	m_pbFeatureImpassable = new bool[GC.getNumFeatureInfos()];
	stream->Read(GC.getNumFeatureInfos(), m_pbFeatureImpassable);
	SAFE_DELETE_ARRAY(m_pbFreePromotions);
	m_pbFreePromotions = new bool[GC.getNumPromotionInfos()];
	stream->Read(GC.getNumPromotionInfos(), m_pbFreePromotions);
	stream->Read(&m_iLeaderPromotion);
	stream->Read(&m_iLeaderExperience);
	SAFE_DELETE_ARRAY(m_paszEarlyArtDefineTags);
	m_paszEarlyArtDefineTags = new CvString [m_iGroupDefinitions];
	stream->ReadString(m_iGroupDefinitions, m_paszEarlyArtDefineTags);
	SAFE_DELETE_ARRAY(m_paszLateArtDefineTags);
	m_paszLateArtDefineTags = new CvString [m_iGroupDefinitions];
	stream->ReadString(m_iGroupDefinitions, m_paszLateArtDefineTags);
	SAFE_DELETE_ARRAY(m_paszMiddleArtDefineTags);
	m_paszMiddleArtDefineTags = new CvString [m_iGroupDefinitions];
	stream->ReadString(m_iGroupDefinitions, m_paszMiddleArtDefineTags);
	SAFE_DELETE_ARRAY(m_paszUnitNames);
	m_paszUnitNames = new CvString[m_iNumUnitNames];
	stream->ReadString(m_iNumUnitNames, m_paszUnitNames);
	stream->ReadString(m_szFormationType);
	updateArtDefineButton();
}

void CvUnitInfo::write(FDataStreamBase* stream)
{
	base_t::write(stream);
	uint uiFlag = FTTWR_UNIT_INFO_SAVE_FLAG | FTTWR_UNIT_INFO_POPULATION_FLAG | FTTWR_UNIT_INFO_RANGED_LIMIT_FLAG | FTTWR_UNIT_INFO_JOIN_CITY_POPULATION_FLAG | FTTWR_UNIT_INFO_RESOURCE_CONSUMPTION_FLAG | FTTWR_UNIT_INFO_HEALING_AURA_RADIUS_FLAG | FTTWR_UNIT_INFO_COMMAND_AURA_FLAG | FTTWR_UNIT_INFO_GANGSTER_PURGE_CHANCE_FLAG | FTTWR_UNIT_INFO_GARRISON_HAPPINESS_FLAG | FTTWR_UNIT_INFO_BUILD_GOLD_COST_MODIFIER_FLAG | FTTWR_UNIT_INFO_TRAINING_EXPERIENCE_FLAG | CIVIC_PREREQ_INFO_SAVE_FLAG | VAULT_PREREQ_INFO_SAVE_FLAG | UNIT_OR_BUILDING_CLASS_GROUPS_INFO_SAVE_FLAG;
	stream->Write(uiFlag);

	stream->Write(m_iAIWeight);
	stream->Write(m_iProductionCost);
	stream->Write(m_iHurryCostModifier);
	stream->Write(m_iAdvancedStartCost);
	stream->Write(m_iAdvancedStartCostIncrease);
	stream->Write(m_iMinAreaSize);
	stream->Write(m_iMoves);
	stream->Write(m_iAirRange);
	stream->Write(m_iRangedCombatStrength);
	stream->Write(m_iRangedCombatRange);
	stream->Write(m_iRangedCombatLimit);
	stream->Write(m_bRangedCombatCanCounterFire);
	stream->Write(m_iAirUnitCap);
	stream->Write(m_iDropRange);
	stream->Write(m_iNukeRange);
	stream->Write(m_iWorkRate);
	stream->Write(m_iBaseDiscover);
	stream->Write(m_iDiscoverMultiplier);
	stream->Write(m_iBaseHurry);
	stream->Write(m_iHurryMultiplier);
	stream->Write(m_iBaseTrade);
	stream->Write(m_iTradeMultiplier);
	stream->Write(m_iGreatWorkCulture);
	stream->Write(m_iEspionagePoints);
	stream->Write(m_iCombat);
	stream->Write(m_iCombatLimit);
	stream->Write(m_iAirCombat);
	stream->Write(m_iAirCombatLimit);
	stream->Write(m_iXPValueAttack);
	stream->Write(m_iXPValueDefense);
	stream->Write(m_iFirstStrikes);
	stream->Write(m_iChanceFirstStrikes);
	stream->Write(m_iInterceptionProbability);
	stream->Write(m_iEvasionProbability);
	stream->Write(m_iWithdrawalProbability);
	stream->Write(m_iCollateralDamage);
	stream->Write(m_iCollateralDamageLimit);
	stream->Write(m_iCollateralDamageMaxUnits);
	stream->Write(m_iCityAttackModifier);
	stream->Write(m_iCityDefenseModifier);
	stream->Write(m_iAnimalCombatModifier);
	stream->Write(m_iBarbarianCombatModifier); // advc.315c
	stream->Write(m_iHillsAttackModifier);
	stream->Write(m_iHillsDefenseModifier);
	stream->Write(m_iBombRate);
	stream->Write(m_iBombardRate);
	stream->Write(m_eSpecialCargo);
	stream->Write(m_eDomainCargo);
	stream->Write(m_iCargoSpace);
	stream->Write(m_iConscriptionValue);
	stream->Write(m_iCultureGarrisonValue);
	stream->Write(m_iExtraCost);
	stream->Write(m_iAssetValue);
	stream->Write(m_iPowerValue);
	stream->Write(m_iEnslaveCount);
	stream->Write(m_eSlaveSpecialistType);
	stream->Write(m_bSlave);
	stream->Write(m_iFTTWRProjectFamily);
	stream->Write(m_iFTTWRRecruitTier);
	stream->Write(m_iFTTWRHumanCapacityCost);
	stream->Write(m_iFTTWRRobotCapacityCost);
	stream->Write(m_iFTTWRCapacityCostCount);
	for (int i = 0; i < FTTWRP1_MAX_CAPACITY_COSTS; ++i)
	{
		stream->Write(m_aiFTTWRCapacityResource[i]);
		stream->Write(m_aiFTTWRCapacityCost[i]);
	}
	stream->Write(m_iFTTWRPopulationCapacityCost);
	stream->Write(m_bResourceCapacityConsumesOnCompletion);
	stream->Write(m_iJoinCityPopulationChange);
	stream->Write(m_iJoinCityPopulationLimit);
	stream->Write(m_eJoinCityPopulationSpecialist);
	stream->Write(m_iHealingAuraRadius);
	stream->Write(m_iCommandAuraRadius);
	stream->Write(m_iCommandAuraCombatPercent);
	stream->Write(m_iCommandAuraExperiencePercent);
	stream->Write(m_iCommandControlPoints);
	stream->Write(m_eCommandAuraCivicPrereq);
	stream->Write(m_iGangsterPurgeChance);
	stream->Write(m_iGarrisonHappiness);
	stream->Write(m_iBuildGoldCostModifier);
	stream->Write(m_eTrainingExperienceBuilding);
	stream->Write(m_iTrainingExperience);
	stream->Write(m_eUnitClassType);
	stream->Write(m_eSpecialUnitType);
	stream->Write(m_eUnitCaptureClassType);
	stream->Write(m_eUnitCombatType);
	stream->Write(m_eDomainType);
	stream->Write(m_eDefaultUnitAIType);
	stream->Write(m_eInvisibleType);
	stream->Write((int)m_aeSeeInvisibleTypes.size());
	for(size_t i = 0; i < m_aeSeeInvisibleTypes.size(); i++)
		stream->Write(m_aeSeeInvisibleTypes[i]);
	stream->Write(m_eAdvisorType);
	stream->Write(m_eHolyCity);
	stream->Write(m_eReligionType);
	stream->Write(m_eStateReligion);
	stream->Write(m_ePrereqReligion);
	stream->Write(m_ePrereqCorporation);
	stream->Write(m_ePrereqBuilding);
	stream->Write(m_ePrereqAndTech);
	stream->Write(m_ePrereqAndBonus);
	stream->Write(m_iGroupSize);
	stream->Write(m_iGroupDefinitions);
	stream->Write(m_iUnitMeleeWaveSize);
	stream->Write(m_iUnitRangedWaveSize);
	stream->Write(m_iNumUnitNames);
	stream->Write(m_eCommandType);
	stream->Write(m_bAnimal);
	stream->Write(m_bSlave);
	stream->Write(m_bPrereqVault);
	stream->Write(m_bPrereqNoVault);
	stream->Write(m_bFoodProduction);
	stream->Write(m_bNoBadGoodies);
	stream->Write(m_bOnlyDefensive);
	stream->Write(m_bOnlyAttackAnimals); // advc.315a
	stream->Write(m_bOnlyAttackBarbarians); // advc.315b
	stream->Write(m_bNoCapture);
	stream->Write(m_bQuickCombat);
	stream->Write(m_bRivalTerritory);
	stream->Write(m_bMilitaryHappiness);
	stream->Write(m_bMilitarySupport);
	stream->Write(m_bMilitaryProduction);
	stream->Write(m_bPillage);
	stream->Write(m_bSpy);
	stream->Write(m_bSabotage);
	stream->Write(m_bDestroy);
	stream->Write(m_bStealPlans);
	stream->Write(m_bInvestigate);
	stream->Write(m_bCounterSpy);
	stream->Write(m_bFound);
	stream->Write(m_bGoldenAge);
	stream->Write(m_bInvisible);
	stream->Write(m_bFirstStrikeImmune);
	stream->Write(m_bNoDefensiveBonus);
	stream->Write(m_bIgnoreBuildingDefense);
	stream->Write(m_bCanMoveImpassable);
	stream->Write(m_bCanMoveAllTerrain);
	stream->Write(m_bFlatMovementCost);
	stream->Write(m_bIgnoreTerrainCost);
	stream->Write(m_bNukeImmune);
	stream->Write(m_bPrereqBonuses);
	stream->Write(m_bPrereqReligion);
	stream->Write(m_bMechanized);
	stream->Write(m_bRenderBelowWater);
	stream->Write(m_bRenderAlways);
	stream->Write(m_bSuicide);
	stream->Write(m_bSingleBuild);
	stream->Write(m_bLineOfSight);
	stream->Write(m_bHiddenNationality);
	stream->Write(m_bAlwaysHostile);
	stream->Write(m_bNoRevealMap);
	stream->Write(m_fUnitMaxSpeed);
	stream->Write(m_fUnitPadTime);
	// <advc.003t>
	{
		int iPrereqAndTechs = getNumPrereqAndTechs();
		stream->Write(iPrereqAndTechs);
		if (iPrereqAndTechs > 0)
			stream->Write(iPrereqAndTechs, (int*)&m_aePrereqAndTechs[0]);
	}
	{
		int iPrereqOrBonuses = getNumPrereqOrBonuses();
		stream->Write(iPrereqOrBonuses);
		if (iPrereqOrBonuses > 0)
			stream->Write(iPrereqOrBonuses, (int*)&m_aePrereqOrBonuses[0]);
	} // </advc.003t>
	{
		int iPrereqAndCivics = getNumPrereqAndCivics();
		stream->Write(iPrereqAndCivics);
		if (iPrereqAndCivics > 0)
			stream->Write(iPrereqAndCivics, (int*)&m_aePrereqAndCivics[0]);
	}
	{
		int iPrereqOrCivics = getNumPrereqOrCivics();
		stream->Write(iPrereqOrCivics);
		if (iPrereqOrCivics > 0)
			stream->Write(iPrereqOrCivics, (int*)&m_aePrereqOrCivics[0]);
	}
	{
		int iNumGroups = getNumPrereqOrBuildingClassGroups();
		stream->Write(iNumGroups);
		for (int iGroup = 0; iGroup < iNumGroups; ++iGroup)
		{
			int iNumClasses = getNumPrereqOrBuildingClasses(iGroup);
			stream->Write(iNumClasses);
			for (int iClass = 0; iClass < iNumClasses; ++iClass)
				stream->Write((int)getPrereqOrBuildingClass(iGroup, iClass));
		}
	}
	// <advc.905b>
	stream->Write(getNumSpeedBonuses());
	for (int i = 0; i < getNumSpeedBonuses(); i++)
	{
		stream->Write(m_aeiSpeedBonuses[i].first);
		stream->Write(m_aeiSpeedBonuses[i].second);
	} // </advc.905b>
	stream->Write(GC.getNumTraitInfos(), m_piProductionTraits);
	stream->Write(GC.getNumFlavorTypes(), m_piFlavorValue);
	stream->Write(GC.getNumTerrainInfos(), m_piTerrainAttackModifier);
	stream->Write(GC.getNumTerrainInfos(), m_piTerrainDefenseModifier);
	stream->Write(GC.getNumFeatureInfos(), m_piFeatureAttackModifier);
	stream->Write(GC.getNumFeatureInfos(), m_piFeatureDefenseModifier);
	stream->Write(GC.getNumUnitClassInfos(), m_piUnitClassAttackModifier);
	stream->Write(GC.getNumUnitClassInfos(), m_piUnitClassDefenseModifier);
	stream->Write(GC.getNumUnitCombatInfos(), m_piUnitCombatModifier);
	stream->Write(GC.getNumUnitCombatInfos(), m_piUnitCombatCollateralImmune);
	stream->Write(NUM_DOMAIN_TYPES, m_piDomainModifier);
	stream->Write(GC.getNumBonusInfos(), m_piBonusProductionModifier);
	stream->Write(m_iGroupDefinitions, m_piUnitGroupRequired);
	stream->Write(GC.getNumUnitClassInfos(), m_pbUpgradeUnitClass);
	stream->Write(GC.getNumUnitClassInfos(), m_pbTargetUnitClass);
	stream->Write(GC.getNumUnitCombatInfos(), m_pbTargetUnitCombat);
	stream->Write(GC.getNumUnitClassInfos(), m_pbDefenderUnitClass);
	stream->Write(GC.getNumUnitCombatInfos(), m_pbDefenderUnitCombat);
	stream->Write(GC.getNumUnitClassInfos(), m_piFlankingStrikeUnitClass);
	stream->Write(NUM_UNITAI_TYPES, m_pbUnitAIType);
	stream->Write(NUM_UNITAI_TYPES, m_pbNotUnitAIType);
	stream->Write(GC.getNumBuildInfos(), m_pbBuilds);
	stream->Write(GC.getNumReligionInfos(), m_piReligionSpreads);
	stream->Write(GC.getNumCorporationInfos(), m_piCorporationSpreads);
	stream->Write(GC.getNumTerrainInfos(), m_piTerrainPassableTech);
	stream->Write(GC.getNumFeatureInfos(), m_piFeaturePassableTech);
	stream->Write(GC.getNumSpecialistInfos(), m_pbGreatPeoples);
	stream->Write(GC.getNumBuildingInfos(), m_pbBuildings);
	//stream->Write(GC.getNumBuildingInfos(), m_pbForceBuildings); // advc.003t
	stream->Write(GC.getNumTerrainInfos(), m_pbTerrainNative);
	stream->Write(GC.getNumFeatureInfos(), m_pbFeatureNative);
	stream->Write(GC.getNumTerrainInfos(), m_pbTerrainImpassable);
	stream->Write(GC.getNumFeatureInfos(), m_pbFeatureImpassable);
	stream->Write(GC.getNumPromotionInfos(), m_pbFreePromotions);
	stream->Write(m_iLeaderPromotion);
	stream->Write(m_iLeaderExperience);
	stream->WriteString(m_iGroupDefinitions, m_paszEarlyArtDefineTags);
	stream->WriteString(m_iGroupDefinitions, m_paszLateArtDefineTags);
	stream->WriteString(m_iGroupDefinitions, m_paszMiddleArtDefineTags);
	stream->WriteString(m_iNumUnitNames, m_paszUnitNames);
	stream->WriteString(m_szFormationType);
}
#endif

bool CvUnitInfo::read(CvXMLLoadUtility* pXML)
{
	if (!base_t::read(pXML))
		return false;

	pXML->SetInfoIDFromChildXmlVal(m_eUnitClassType, "Class");
	// Optional identity metadata.  Legacy unit records omit these tags and
	// retain the neutral NO_* identity until unit creation resolves a
	// civilization/class default.
	{
		CvString szTextVal;
		pXML->GetChildXmlValByName(szTextVal, "CategoryType", "");
		m_eUnitCategoryType = (UnitCategoryTypes)pXML->FindInInfoClass(szTextVal);
		pXML->GetChildXmlValByName(szTextVal, "RaceType", "");
		m_eRaceType = (RaceTypes)pXML->FindInInfoClass(szTextVal);
	}
	pXML->SetInfoIDFromChildXmlVal(m_eSpecialUnitType, "Special");
	pXML->SetInfoIDFromChildXmlVal(m_eUnitCaptureClassType, "Capture");
	pXML->SetInfoIDFromChildXmlVal(m_eUnitCombatType, "Combat");
	pXML->SetInfoIDFromChildXmlVal(m_eDomainType, "Domain");
	pXML->SetInfoIDFromChildXmlVal(m_eDefaultUnitAIType, "DefaultUnitAI");
	pXML->SetInfoIDFromChildXmlVal(m_eInvisibleType, "Invisible");
	{
		CvString szTextVal;
		pXML->GetChildXmlValByName(szTextVal, "SeeInvisible");
		std::vector<CvString> aszTokens;
		szTextVal.getTokens(",", aszTokens);
		for(size_t i = 0; i < aszTokens.size(); i++)
		{
			InvisibleTypes eInvisibleType = (InvisibleTypes)
					pXML->FindInInfoClass(aszTokens[i]);
			if(eInvisibleType != NO_INVISIBLE)
				m_aeSeeInvisibleTypes.push_back(eInvisibleType);
		}
	}
	pXML->SetInfoIDFromChildXmlVal(m_eAdvisorType, "Advisor");

	pXML->GetChildXmlValByName(&m_bAnimal, "bAnimal");
	pXML->GetChildXmlValByName(&m_bFoodProduction, "bFood");
	pXML->GetChildXmlValByName(&m_bNoBadGoodies, "bNoBadGoodies");
	pXML->GetChildXmlValByName(&m_bOnlyDefensive, "bOnlyDefensive");
	// advc.315a:
	pXML->GetChildXmlValByName(&m_bOnlyAttackAnimals, "bOnlyAttackAnimals", false);
	// advc.315b:
	pXML->GetChildXmlValByName(&m_bOnlyAttackBarbarians, "bOnlyAttackBarbarians", false);
	pXML->GetChildXmlValByName(&m_bNoCapture, "bNoCapture");
	pXML->GetChildXmlValByName(&m_bQuickCombat, "bQuickCombat");
	pXML->GetChildXmlValByName(&m_bRivalTerritory, "bRivalTerritory");
	pXML->GetChildXmlValByName(&m_bMilitaryHappiness, "bMilitaryHappiness");
	pXML->GetChildXmlValByName(&m_bMilitarySupport, "bMilitarySupport");
	pXML->GetChildXmlValByName(&m_bMilitaryProduction, "bMilitaryProduction");
	pXML->GetChildXmlValByName(&m_bPillage, "bPillage");
	pXML->GetChildXmlValByName(&m_bSpy, "bSpy");
	pXML->GetChildXmlValByName(&m_bSabotage, "bSabotage");
	pXML->GetChildXmlValByName(&m_bDestroy, "bDestroy");
	pXML->GetChildXmlValByName(&m_bStealPlans, "bStealPlans");
	pXML->GetChildXmlValByName(&m_bInvestigate, "bInvestigate");
	pXML->GetChildXmlValByName(&m_bCounterSpy, "bCounterSpy");
	pXML->GetChildXmlValByName(&m_bFound, "bFound");
	pXML->GetChildXmlValByName(&m_bGoldenAge, "bGoldenAge");
	pXML->GetChildXmlValByName(&m_bInvisible, "bInvisible");
	pXML->GetChildXmlValByName(&m_bFirstStrikeImmune, "bFirstStrikeImmune");
	pXML->GetChildXmlValByName(&m_bNoDefensiveBonus, "bNoDefensiveBonus");
	pXML->GetChildXmlValByName(&m_bIgnoreBuildingDefense, "bIgnoreBuildingDefense");
	pXML->GetChildXmlValByName(&m_bCanMoveImpassable, "bCanMoveImpassable");
	pXML->GetChildXmlValByName(&m_bCanMoveAllTerrain, "bCanMoveAllTerrain");
	// <advc.opt>
	if (m_bCanMoveAllTerrain)
		m_bCanAnyMoveAllTerrain = true; // </advc.opt>
	pXML->GetChildXmlValByName(&m_bFlatMovementCost, "bFlatMovementCost");
	pXML->GetChildXmlValByName(&m_bIgnoreTerrainCost, "bIgnoreTerrainCost");
	pXML->GetChildXmlValByName(&m_bNukeImmune, "bNukeImmune");
	pXML->GetChildXmlValByName(&m_bPrereqBonuses, "bPrereqBonuses");
	pXML->GetChildXmlValByName(&m_bPrereqReligion, "bPrereqReligion");
	pXML->GetChildXmlValByName(&m_bMechanized,"bMechanized",false);
	pXML->GetChildXmlValByName(&m_bRenderBelowWater,"bRenderBelowWater",false);
	pXML->GetChildXmlValByName(&m_bRenderAlways,"bRenderAlways",false);
	pXML->GetChildXmlValByName(&m_bSuicide,"bSuicide");
	pXML->GetChildXmlValByName(&m_bSingleBuild,"bSingleBuild",false);
	pXML->GetChildXmlValByName(&m_bLineOfSight,"bLineOfSight",false);
	pXML->GetChildXmlValByName(&m_bHiddenNationality,"bHiddenNationality",false);
	pXML->GetChildXmlValByName(&m_bAlwaysHostile,"bAlwaysHostile",false);
	pXML->GetChildXmlValByName(&m_bNoRevealMap,"bNoRevealMap",false);

	pXML->SetVariableListTagPair(&m_pbUpgradeUnitClass, "UnitClassUpgrades", GC.getNumUnitClassInfos());
	pXML->SetVariableListTagPair(&m_pbTargetUnitClass, "UnitClassTargets", GC.getNumUnitClassInfos());
	pXML->SetVariableListTagPair(&m_pbTargetUnitCombat, "UnitCombatTargets", GC.getNumUnitCombatInfos());
	pXML->SetVariableListTagPair(&m_pbDefenderUnitClass, "UnitClassDefenders", GC.getNumUnitClassInfos());
	pXML->SetVariableListTagPair(&m_pbDefenderUnitCombat, "UnitCombatDefenders", GC.getNumUnitCombatInfos());
	pXML->SetVariableListTagPair(&m_piFlankingStrikeUnitClass, "FlankingStrikes", GC.getNumUnitClassInfos());
	pXML->SetVariableListTagPair(&m_pbUnitAIType, "UnitAIs", NUM_UNITAI_TYPES);
	pXML->SetVariableListTagPair(&m_pbNotUnitAIType, "NotUnitAIs", NUM_UNITAI_TYPES);

	pXML->SetVariableListTagPair(&m_pbBuilds, "Builds", GC.getNumBuildInfos());

	pXML->SetVariableListTagPair(&m_piReligionSpreads, "ReligionSpreads", GC.getNumReligionInfos());
	pXML->SetVariableListTagPair(&m_piCorporationSpreads, "CorporationSpreads", GC.getNumCorporationInfos());

	CvString* pszTemp = NULL;
	pXML->SetVariableListTagPair(&pszTemp, "TerrainPassableTechs", GC.getNumTerrainInfos());
	if (pszTemp != NULL) // advc.003t
	{
		m_piTerrainPassableTech = new int[GC.getNumTerrainInfos()];
		for (int i = 0; i < GC.getNumTerrainInfos(); ++i)
			m_piTerrainPassableTech[i] = pszTemp[i].IsEmpty() ? NO_TECH : pXML->FindInInfoClass(pszTemp[i]);
		SAFE_DELETE_ARRAY(pszTemp);
	}
	pXML->SetVariableListTagPair(&pszTemp, "FeaturePassableTechs", GC.getNumFeatureInfos());
	if (pszTemp != NULL) // advc.003t
	{
		m_piFeaturePassableTech = new int[GC.getNumFeatureInfos()];
		for (int i = 0; i < GC.getNumFeatureInfos(); ++i)
			m_piFeaturePassableTech[i] = pszTemp[i].IsEmpty() ? NO_TECH : pXML->FindInInfoClass(pszTemp[i]);
		SAFE_DELETE_ARRAY(pszTemp);
	}
	pXML->SetVariableListTagPair(&m_pbGreatPeoples, "GreatPeoples", GC.getNumSpecialistInfos());

	pXML->SetVariableListTagPair(&m_pbBuildings, "Buildings", GC.getNumBuildingInfos());
	//pXML->SetVariableListTagPair(&m_pbForceBuildings, "ForceBuildings", GC.getNumBuildingInfos()); // advc.003t

	pXML->SetInfoIDFromChildXmlVal(m_eHolyCity, "HolyCity");
	pXML->SetInfoIDFromChildXmlVal(m_eReligionType, "ReligionType");
	pXML->SetInfoIDFromChildXmlVal(m_eStateReligion, "StateReligion");
	pXML->SetInfoIDFromChildXmlVal(m_ePrereqReligion, "PrereqReligion");
	pXML->SetInfoIDFromChildXmlVal(m_ePrereqCorporation, "PrereqCorporation");
	pXML->SetInfoIDFromChildXmlVal(m_ePrereqBuilding, "PrereqBuilding");
	pXML->SetInfoIDFromChildXmlVal(m_ePrereqAndTech, "PrereqTech");

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),"TechTypes"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumSibs = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumSibs > 0)
			{
				CvString szTextVal;
				if (pXML->GetChildXmlVal(szTextVal))
				{	// advc.003t: The DLL can handle any number, but Python maybe not.
					FAssert(iNumSibs <= GC.getDefineINT(CvGlobals::NUM_UNIT_AND_TECH_PREREQS));
					for (int j = 0; j < iNumSibs; j++)
					{	// <advc.003t>
						TechTypes eTech = (TechTypes)pXML->FindInInfoClass(szTextVal);
						if (eTech != NO_TECH)
							m_aePrereqAndTechs.push_back(eTech); // </advc.003t>
						if (!pXML->GetNextXmlVal(szTextVal))
							break;
					}
					gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
				}
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	pXML->SetInfoIDFromChildXmlVal(m_ePrereqAndBonus, "BonusType");

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(), "PrereqBonuses"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumSibs = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumSibs > 0)
			{
				CvString szTextVal;
				if (pXML->GetChildXmlVal(szTextVal))
				{
					FAssert(iNumSibs <= GC.getDefineINT(CvGlobals::NUM_UNIT_PREREQ_OR_BONUSES));
					for (int j = 0; j < iNumSibs; j++)
					{	// <advc.003t>
						BonusTypes eBonus = (BonusTypes)pXML->FindInInfoClass(szTextVal);
						if (eBonus != NO_BONUS)
							m_aePrereqOrBonuses.push_back(eBonus); // </advc.003t>
						if (!pXML->GetNextXmlVal(szTextVal))
							break;
					}
					gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
				}
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}
	// <advc.905b>
	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(), "SpeedBonuses"))
	{
		if(pXML->SkipToNextVal())
		{
			int const iNumSibs = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumSibs > 0 && gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
			{
				for (int j = 0; j < iNumSibs; j++)
				{
					CvString szTextVal;
					pXML->GetChildXmlValByName(szTextVal, "BonusType");
					BonusTypes eBonus = (BonusTypes)pXML->FindInInfoClass(szTextVal);
					if (eBonus != NO_BONUS)
					{
						int iExtraMoves = 0;
						pXML->GetChildXmlValByName(&iExtraMoves, "iExtraMoves");
						if (iExtraMoves != 0)
							m_aeiSpeedBonuses.push_back(std::make_pair(eBonus, iExtraMoves));
					}
					if(!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
						break;
				}
				gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	} // </advc.905b>


	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(), "PrereqAndCivics"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumChildren = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumChildren > 0)
			{
				CvString szTextVal;
				if (pXML->GetChildXmlVal(szTextVal))
				{
					for (int j = 0; j < iNumChildren; ++j)
					{
						CivicTypes eCivic = (CivicTypes)pXML->FindInInfoClass(szTextVal);
						if (eCivic != NO_CIVIC)
							m_aePrereqAndCivics.push_back(eCivic);
						if (!pXML->GetNextXmlVal(szTextVal))
							break;
					}
					gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
				}
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(), "PrereqOrCivics"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumChildren = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumChildren > 0)
			{
				CvString szTextVal;
				if (pXML->GetChildXmlVal(szTextVal))
				{
					for (int j = 0; j < iNumChildren; ++j)
					{
						CivicTypes eCivic = (CivicTypes)pXML->FindInInfoClass(szTextVal);
						if (eCivic != NO_CIVIC)
							m_aePrereqOrCivics.push_back(eCivic);
						if (!pXML->GetNextXmlVal(szTextVal))
							break;
					}
					gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
				}
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	// Fallout-compatible local-city prerequisite lists.  Unit records use
	// explicit key/bool child pairs for improvements, features and building
	// classes; keep the native boolean arrays so the existing info/Python style
	// remains compatible with the rest of AdvCiv.
	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),
		"PrereqVicinityImprovements"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumChildren = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumChildren > 0 && gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
			{
				m_pbPrereqVicinityImprovement = new bool[GC.getNumImprovementInfos()];
				memset(m_pbPrereqVicinityImprovement, 0,
					GC.getNumImprovementInfos() * sizeof(bool));
				for (int i = 0; i < iNumChildren; ++i)
				{
					CvString szTextVal;
					bool bPrereq = true;
					pXML->GetChildXmlValByName(szTextVal, "ImprovementType");
					pXML->GetChildXmlValByName(&bPrereq, "bPrereq", true);
					int const iImprovement = pXML->FindInInfoClass(szTextVal);
					if (iImprovement >= 0 && iImprovement < GC.getNumImprovementInfos())
						m_pbPrereqVicinityImprovement[iImprovement] = bPrereq;
					if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
						break;
				}
				gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),
		"PrereqVicinityFeatures"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumChildren = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumChildren > 0 && gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
			{
				m_pbPrereqVicinityFeature = new bool[GC.getNumFeatureInfos()];
				memset(m_pbPrereqVicinityFeature, 0,
					GC.getNumFeatureInfos() * sizeof(bool));
				for (int i = 0; i < iNumChildren; ++i)
				{
					CvString szTextVal;
					bool bPrereq = true;
					pXML->GetChildXmlValByName(szTextVal, "FeatureType");
					pXML->GetChildXmlValByName(&bPrereq, "bPrereq", true);
					int const iFeature = pXML->FindInInfoClass(szTextVal);
					if (iFeature >= 0 && iFeature < GC.getNumFeatureInfos())
						m_pbPrereqVicinityFeature[iFeature] = bPrereq;
					if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
						break;
				}
				gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	pXML->SetInfoIDFromChildXmlVal(m_ePrereqVicinityBonus, "PrereqVicinityBonus");
	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),
		"PrereqVicinityBonuses"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumChildren = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumChildren > 0)
			{
				CvString szTextVal;
				if (pXML->GetChildXmlVal(szTextVal))
				{
					int const iMax = getNumPrereqOrVicinityBonuses();
					m_piPrereqOrVicinityBonuses = new int[iMax];
					for (int i = 0; i < iMax; ++i)
						m_piPrereqOrVicinityBonuses[i] = NO_BONUS;
					for (int i = 0; i < iNumChildren && i < iMax; ++i)
					{
						int const iBonus = pXML->FindInInfoClass(szTextVal);
						if (iBonus >= 0)
							m_piPrereqOrVicinityBonuses[i] = iBonus;
						if (!pXML->GetNextXmlVal(szTextVal))
							break;
					}
					gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
				}
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),
		"PrereqOrBuildingClasses"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumChildren = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumChildren > 0 && gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
			{
				m_pbPrereqOrBuildingClass = new bool[GC.getNumBuildingClassInfos()];
				memset(m_pbPrereqOrBuildingClass, 0,
					GC.getNumBuildingClassInfos() * sizeof(bool));
				for (int i = 0; i < iNumChildren; ++i)
				{
					CvString szTextVal;
					bool bPrereq = true;
					pXML->GetChildXmlValByName(szTextVal, "BuildingClassType");
					pXML->GetChildXmlValByName(&bPrereq, "bPrereqBuildingClass", true);
					int const iClass = pXML->FindInInfoClass(szTextVal);
					if (iClass >= 0 && iClass < GC.getNumBuildingClassInfos())
						m_pbPrereqOrBuildingClass[iClass] = bPrereq;
					if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
						break;
				}
				gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),
		"PrereqOrBuildingClassGroups"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumGroups = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumGroups > 0 && gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
			{
				for (int iGroup = 0; iGroup < iNumGroups; ++iGroup)
				{
					std::vector<BuildingClassTypes> aeGroup;
					int const iNumClasses =
						gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
					if (iNumClasses > 0 &&
						gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
					{
						for (int iClass = 0; iClass < iNumClasses; ++iClass)
						{
							CvString szTextVal;
							bool bPrereq = true;
							pXML->GetChildXmlValByName(szTextVal,
								"BuildingClassType");
							pXML->GetChildXmlValByName(&bPrereq,
								"bPrereqBuildingClass", true);
							int const iClassType = pXML->FindInInfoClass(szTextVal);
							if (bPrereq && iClassType >= 0 &&
								iClassType < GC.getNumBuildingClassInfos())
							{
								aeGroup.push_back((BuildingClassTypes)iClassType);
							}
							if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
								break;
						}
						gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
					}
					if (!aeGroup.empty())
						m_aaePrereqOrBuildingClassGroups.push_back(aeGroup);
					if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
						break;
				}
				gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),
		"PrereqNotBuildingClasses"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumChildren = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumChildren > 0 && gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
			{
				m_pbPrereqNotBuildingClass = new bool[GC.getNumBuildingClassInfos()];
				memset(m_pbPrereqNotBuildingClass, 0,
					GC.getNumBuildingClassInfos() * sizeof(bool));
				for (int i = 0; i < iNumChildren; ++i)
				{
					CvString szTextVal;
					bool bPrereq = true;
					pXML->GetChildXmlValByName(szTextVal, "BuildingClassMustNotHave");
					pXML->GetChildXmlValByName(&bPrereq, "bPrereqNot", true);
					int const iClass = pXML->FindInInfoClass(szTextVal);
					if (iClass >= 0 && iClass < GC.getNumBuildingClassInfos())
						m_pbPrereqNotBuildingClass[iClass] = bPrereq;
					if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
						break;
				}
				gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	pXML->GetChildXmlValByName(&m_iPrereqPopulation, "iPrereqPopulation", 0);
	pXML->GetChildXmlValByName(&m_bPrereqPower, "bPrereqPower", false);
	{
		CvString szCulture;
		if (pXML->GetChildXmlValByName(szCulture, "PrereqCultureLevel", ""))
		{
			int const iCulture = pXML->FindInInfoClass(szCulture);
			if (iCulture >= 0)
				m_ePrereqCultureLevel = (CultureLevelTypes)iCulture;
		}
	}
	pXML->SetVariableListTagPair(&m_piProductionTraits, "ProductionTraits", GC.getNumTraitInfos());

	pXML->SetVariableListTagPair(&m_piFlavorValue, "Flavors", GC.getNumFlavorTypes());

	pXML->GetChildXmlValByName(&m_iAIWeight, "iAIWeight");
	pXML->GetChildXmlValByName(&m_iProductionCost, "iCost");
	pXML->GetChildXmlValByName(&m_iHurryCostModifier, "iHurryCostModifier");
	pXML->GetChildXmlValByName(&m_iAdvancedStartCost, "iAdvancedStartCost", /* advc: */ 100);
	pXML->GetChildXmlValByName(&m_iAdvancedStartCostIncrease, "iAdvancedStartCostIncrease");
	pXML->GetChildXmlValByName(&m_iMinAreaSize, "iMinAreaSize");
	pXML->GetChildXmlValByName(&m_iMoves, "iMoves");
	pXML->GetChildXmlValByName(&m_iAirRange, "iAirRange");
	pXML->GetChildXmlValByName(&m_iAirUnitCap, "iAirUnitCap");
	pXML->GetChildXmlValByName(&m_iDropRange, "iDropRange");
	pXML->GetChildXmlValByName(&m_iNukeRange, "iNukeRange");
	pXML->GetChildXmlValByName(&m_iWorkRate, "iWorkRate");
	pXML->GetChildXmlValByName(&m_iBaseDiscover, "iBaseDiscover");
	pXML->GetChildXmlValByName(&m_iDiscoverMultiplier, "iDiscoverMultiplier");
	pXML->GetChildXmlValByName(&m_iBaseHurry, "iBaseHurry");
	pXML->GetChildXmlValByName(&m_iHurryMultiplier, "iHurryMultiplier");
	pXML->GetChildXmlValByName(&m_iBaseTrade, "iBaseTrade");
	pXML->GetChildXmlValByName(&m_iTradeMultiplier, "iTradeMultiplier");
	pXML->GetChildXmlValByName(&m_iGreatWorkCulture, "iGreatWorkCulture");
	pXML->GetChildXmlValByName(&m_iEspionagePoints, "iEspionagePoints");

	pXML->SetVariableListTagPair(&m_pbTerrainImpassable, "TerrainImpassables", GC.getNumTerrainInfos(), false);
	pXML->SetVariableListTagPair(&m_pbFeatureImpassable, "FeatureImpassables", GC.getNumFeatureInfos(), false);

	pXML->GetChildXmlValByName(&m_iCombat, "iCombat");
	pXML->GetChildXmlValByName(&m_iCombatLimit, "iCombatLimit");
	pXML->GetChildXmlValByName(&m_iAirCombat, "iAirCombat");
	pXML->GetChildXmlValByName(&m_iAirCombatLimit, "iAirCombatLimit");
	pXML->GetChildXmlValByName(&m_iXPValueAttack, "iXPValueAttack");
	pXML->GetChildXmlValByName(&m_iXPValueDefense, "iXPValueDefense");
	pXML->GetChildXmlValByName(&m_iFirstStrikes, "iFirstStrikes");
	pXML->GetChildXmlValByName(&m_iChanceFirstStrikes, "iChanceFirstStrikes");
	pXML->GetChildXmlValByName(&m_iInterceptionProbability, "iInterceptionProbability");
	pXML->GetChildXmlValByName(&m_iEvasionProbability, "iEvasionProbability");
	pXML->GetChildXmlValByName(&m_iWithdrawalProbability, "iWithdrawalProb");
	pXML->GetChildXmlValByName(&m_iCollateralDamage, "iCollateralDamage");
	pXML->GetChildXmlValByName(&m_iCollateralDamageLimit, "iCollateralDamageLimit");
	pXML->GetChildXmlValByName(&m_iCollateralDamageMaxUnits, "iCollateralDamageMaxUnits");
	pXML->GetChildXmlValByName(&m_iCityAttackModifier, "iCityAttack");
	pXML->GetChildXmlValByName(&m_iCityDefenseModifier, "iCityDefense");
	pXML->GetChildXmlValByName(&m_iAnimalCombatModifier, "iAnimalCombat");
	// advc.315c:
	pXML->GetChildXmlValByName(&m_iBarbarianCombatModifier, "iBarbarianCombat", 0);
	pXML->GetChildXmlValByName(&m_iHillsAttackModifier, "iHillsAttack");
	pXML->GetChildXmlValByName(&m_iHillsDefenseModifier, "iHillsDefense");

	pXML->SetVariableListTagPair(&m_pbTerrainNative, "TerrainNatives", GC.getNumTerrainInfos());
	pXML->SetVariableListTagPair(&m_pbFeatureNative, "FeatureNatives", GC.getNumFeatureInfos());

	pXML->SetVariableListTagPair(&m_piTerrainAttackModifier, "TerrainAttacks", GC.getNumTerrainInfos());
	pXML->SetVariableListTagPair(&m_piTerrainDefenseModifier, "TerrainDefenses", GC.getNumTerrainInfos());
	pXML->SetVariableListTagPair(&m_piFeatureAttackModifier, "FeatureAttacks", GC.getNumFeatureInfos());
	pXML->SetVariableListTagPair(&m_piFeatureDefenseModifier, "FeatureDefenses", GC.getNumFeatureInfos());

	pXML->SetVariableListTagPair(&m_piUnitClassAttackModifier, "UnitClassAttackMods", GC.getNumUnitClassInfos());
	pXML->SetVariableListTagPair(&m_piUnitClassDefenseModifier, "UnitClassDefenseMods", GC.getNumUnitClassInfos());

	pXML->SetVariableListTagPair(&m_piUnitCombatModifier, "UnitCombatMods", GC.getNumUnitCombatInfos());
	pXML->SetVariableListTagPair(&m_piUnitCombatCollateralImmune, "UnitCombatCollateralImmunes", GC.getNumUnitCombatInfos());
	pXML->SetVariableListTagPair(&m_piDomainModifier, "DomainMods", NUM_DOMAIN_TYPES);

	pXML->SetVariableListTagPair(&m_piBonusProductionModifier, "BonusProductionModifiers", GC.getNumBonusInfos());

	pXML->GetChildXmlValByName(&m_iBombRate, "iBombRate");
	pXML->GetChildXmlValByName(&m_iBombardRate, "iBombardRate");

	pXML->SetInfoIDFromChildXmlVal(m_eSpecialCargo, "SpecialCargo");
	pXML->SetInfoIDFromChildXmlVal(m_eDomainCargo, "DomainCargo");

	pXML->GetChildXmlValByName(&m_iCargoSpace, "iCargo");
	pXML->GetChildXmlValByName(&m_iConscriptionValue, "iConscription");
	pXML->GetChildXmlValByName(&m_iCultureGarrisonValue, "iCultureGarrison");
	pXML->GetChildXmlValByName(&m_iExtraCost, "iExtraCost");
	pXML->GetChildXmlValByName(&m_iAssetValue, "iAsset");
	pXML->GetChildXmlValByName(&m_iPowerValue, "iPower");
	CvString szSlaveSpecialist;
	if (pXML->GetChildXmlValByName(szSlaveSpecialist, "SlaveSpecialistType", ""))
	{
		int const iSpecialist = pXML->FindInInfoClass(szSlaveSpecialist);
		if (iSpecialist >= 0)
			m_eSlaveSpecialistType = (SpecialistTypes)iSpecialist;
	}
	pXML->GetChildXmlValByName(&m_iEnslaveCount, "iEnslaveCount", 0);
	pXML->GetChildXmlValByName(&m_iGangsterPurgeChance,
		"GangsterPurgeChance", -1);
	if (m_iGangsterPurgeChance < 0)
		m_iGangsterPurgeChance = -1;
	else m_iGangsterPurgeChance = std::min(100,
		m_iGangsterPurgeChance);
	pXML->GetChildXmlValByName(&m_iGarrisonHappiness, "GarrisonHappiness", 0);
	pXML->GetChildXmlValByName(&m_iBuildGoldCostModifier,
		"BuildGoldCostModifier", 0);
	m_iBuildGoldCostModifier = std::max(0,
		std::min(100, m_iBuildGoldCostModifier));
	pXML->SetInfoIDFromChildXmlVal(m_eTrainingExperienceBuilding,
		"TrainingExperienceBuilding");
	pXML->GetChildXmlValByName(&m_iTrainingExperience,
		"TrainingExperience", 0);
	m_iTrainingExperience = std::max(0, m_iTrainingExperience);
	pXML->GetChildXmlValByName(&m_bSlave, "bSlave", false);
	pXML->GetChildXmlValByName(&m_bPrereqVault, "bPrereqVault", false);
	pXML->GetChildXmlValByName(&m_bPrereqNoVault, "bPrereqNoVault", false);
	m_iEnslaveCount = std::max(0, m_iEnslaveCount);
	// RangedCombat foundation: optional metadata deliberately uses a distinct
	// mechanic prefix. Existing units keep the neutral, disabled defaults.
	pXML->GetChildXmlValByName(&m_iRangedCombatStrength,
		"RangedCombatStrength", 0);
	pXML->GetChildXmlValByName(&m_iRangedCombatRange,
		"RangedCombatRange", 0);
	pXML->GetChildXmlValByName(&m_iRangedCombatLimit,
		"RangedCombatLimit", 100);
	pXML->GetChildXmlValByName(&m_bRangedCombatCanCounterFire,
		"RangedCombatCanCounterFire", false);
	m_iRangedCombatStrength = std::max(0, m_iRangedCombatStrength);
	m_iRangedCombatRange = std::max(0, m_iRangedCombatRange);
	m_iRangedCombatLimit = std::max(0, m_iRangedCombatLimit);
	// RESOURCE-CAPACITY-XML-UNIT-01: keep the parser beside the optional
	// schema fields (after iPower) so the input contract stays readable.
	// Resource names resolve through the existing BonusTypes table; the DLL
	// never hardcodes a particular counted resource such as recruits or FEV.
	{
		CvString szContract;
		m_iFTTWRProjectFamily = FTTWR_PROJECT_FAMILY_REVIEW;
		// All Resource Capacity metadata is optional so legacy unit records remain
		// valid and receive the neutral REVIEW/NONE/zero-cost defaults below.
		if (pXML->GetChildXmlValByName(szContract, "ResourceCapacityFamily", ""))
		{
			if (szContract.CompareNoCase("ORDINARY") == 0)
				m_iFTTWRProjectFamily = FTTWR_PROJECT_FAMILY_ORDINARY;
			else if (szContract.CompareNoCase("EXCEPTIONAL") == 0)
				m_iFTTWRProjectFamily = FTTWR_PROJECT_FAMILY_EXCEPTIONAL;
			else if (szContract.CompareNoCase("ROBOT") == 0)
				m_iFTTWRProjectFamily = FTTWR_PROJECT_FAMILY_ROBOT;
			else if (szContract.CompareNoCase("MUTANT_FEV") == 0)
				m_iFTTWRProjectFamily = FTTWR_PROJECT_FAMILY_MUTANT_FEV;
		}
		m_iFTTWRRecruitTier = FTTWR_RECRUIT_TIER_NONE;
		if (pXML->GetChildXmlValByName(szContract, "ResourceCapacityTier", ""))
		{
			if (szContract.CompareNoCase("BASIC") == 0)
				m_iFTTWRRecruitTier = FTTWR_RECRUIT_TIER_BASIC;
			else if (szContract.CompareNoCase("ELITE") == 0 ||
				szContract.CompareNoCase("ADVANCED") == 0)
				m_iFTTWRRecruitTier = FTTWR_RECRUIT_TIER_ELITE;
			else if (szContract.CompareNoCase("VETERAN") == 0)
				m_iFTTWRRecruitTier = FTTWR_RECRUIT_TIER_VETERAN;
		}
		pXML->GetChildXmlValByName(&m_iFTTWRHumanCapacityCost,
			"ResourceCapacityHumanCost", 0);
		pXML->GetChildXmlValByName(&m_iFTTWRRobotCapacityCost,
			"ResourceCapacityRobotCost", 0);
		m_iFTTWRHumanCapacityCost = std::max(0, m_iFTTWRHumanCapacityCost);
		m_iFTTWRRobotCapacityCost = std::max(0, m_iFTTWRRobotCapacityCost);
		pXML->GetChildXmlValByName(&m_iFTTWRPopulationCapacityCost,
			"PopulationCapacityCost", 0);
		m_iFTTWRPopulationCapacityCost = std::max(0,
			m_iFTTWRPopulationCapacityCost);
		pXML->GetChildXmlValByName(&m_iJoinCityPopulationChange,
			"JoinCityPopulationChange", 0);
		pXML->GetChildXmlValByName(&m_iJoinCityPopulationLimit,
			"JoinCityPopulationLimit", 0);
		pXML->GetChildXmlValByName(&m_iHealingAuraRadius,
			"HealingAuraRadius", 0);
		m_iJoinCityPopulationChange = std::max(0,
			m_iJoinCityPopulationChange);
		m_iJoinCityPopulationLimit = std::max(0,
			m_iJoinCityPopulationLimit);
		m_iHealingAuraRadius = std::max(0, std::min(3,
			m_iHealingAuraRadius));
		pXML->GetChildXmlValByName(&m_iCommandAuraRadius,
			"CommandAuraRadius", 0);
		pXML->GetChildXmlValByName(&m_iCommandAuraCombatPercent,
			"CommandAuraCombatPercent", 0);
		pXML->GetChildXmlValByName(&m_iCommandAuraExperiencePercent,
			"CommandAuraExperiencePercent", 0);
		pXML->GetChildXmlValByName(&m_iCommandControlPoints,
			"CommandControlPoints", 0);
		m_iCommandAuraRadius = std::max(0, std::min(3,
			m_iCommandAuraRadius));
		m_iCommandAuraCombatPercent = std::max(0,
			m_iCommandAuraCombatPercent);
		m_iCommandAuraExperiencePercent = std::max(0,
			m_iCommandAuraExperiencePercent);
		m_iCommandControlPoints = std::max(0, m_iCommandControlPoints);
		CvString szCommandAuraCivic;
		if (pXML->GetChildXmlValByName(szCommandAuraCivic,
			"CommandAuraCivicPrereq", "") && !szCommandAuraCivic.IsEmpty())
		{
			int const iCivic = GC.getInfoTypeForString(
				szCommandAuraCivic.GetCString(), true);
			if (iCivic >= 0 && iCivic < GC.getNumCivicInfos())
				m_eCommandAuraCivicPrereq = (CivicTypes)iCivic;
		}
		CvString szJoinCityPopulationSpecialist;
		if (pXML->GetChildXmlValByName(szJoinCityPopulationSpecialist,
			"JoinCityPopulationSpecialist", ""))
		{
			int const iSpecialist = pXML->FindInInfoClass(
				szJoinCityPopulationSpecialist);
			if (iSpecialist >= 0)
				m_eJoinCityPopulationSpecialist =
					(SpecialistTypes)iSpecialist;
		}
		// Invalid or partial metadata must never create a join action.
		if (m_iJoinCityPopulationChange <= 0 ||
			m_eJoinCityPopulationSpecialist == NO_SPECIALIST)
		{
			m_iJoinCityPopulationChange = 0;
			m_iJoinCityPopulationLimit = 0;
			m_eJoinCityPopulationSpecialist = NO_SPECIALIST;
		}

		m_iFTTWRCapacityCostCount = 0;
		for (int i = 0; i < FTTWRP1_MAX_CAPACITY_COSTS; ++i)
		{
			m_aiFTTWRCapacityResource[i] = NO_BONUS;
			m_aiFTTWRCapacityCost[i] = 0;
		}
		szContract = "";
		if (pXML->GetChildXmlValByName(szContract, "ResourceCapacityCosts", "") &&
			!szContract.IsEmpty())
		{
			std::vector<CvString> aCostTokens;
			szContract.getTokens(";,", aCostTokens);
			for (std::vector<CvString>::const_iterator it = aCostTokens.begin();
				it != aCostTokens.end() &&
				m_iFTTWRCapacityCostCount < FTTWRP1_MAX_CAPACITY_COSTS; ++it)
			{
				std::vector<CvString> aFields;
				it->getTokens(":=", aFields);
				if (aFields.size() < 2)
					continue;
				int iResource = pXML->FindInInfoClass(aFields[0]);
				int iCost = atoi(aFields[1].c_str());
				if (iResource < 0 || iCost <= 0)
					continue;
				m_aiFTTWRCapacityResource[m_iFTTWRCapacityCostCount] = iResource;
				m_aiFTTWRCapacityCost[m_iFTTWRCapacityCostCount] = iCost;
				++m_iFTTWRCapacityCostCount;
			}
		}
		pXML->GetChildXmlValByName(&m_bResourceCapacityConsumesOnCompletion,
			"ResourceCapacityConsumesOnCompletion", false);
	}

	// Read the mesh groups elements
	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),"UnitMeshGroups"))
	{
		pXML->GetChildXmlValByName( &m_iGroupSize, "iGroupSize");
		int iIndexVal = gDLL->getXMLIFace()->NumOfChildrenByTagName(pXML->GetXML(), "UnitMeshGroup");
		m_iGroupDefinitions = iIndexVal;
		// advc.006b: GetChildXmlValByName can't handle comments. Assert added to warn about that.
		FAssertMsg(m_iGroupDefinitions > 0, "XML comment inside UnitMeshGroups?");
		m_piUnitGroupRequired = new int[ iIndexVal ];
		pXML->GetChildXmlValByName(&m_iUnitMeleeWaveSize, "iMeleeWaveSize");
		pXML->GetChildXmlValByName(&m_iUnitRangedWaveSize, "iRangedWaveSize");
		pXML->GetChildXmlValByName(&m_fUnitMaxSpeed, "fMaxSpeed");
		pXML->GetChildXmlValByName(&m_fUnitPadTime, "fPadTime");
		m_paszEarlyArtDefineTags = new CvString[ iIndexVal ];
		m_paszLateArtDefineTags = new CvString[ iIndexVal ];
		m_paszMiddleArtDefineTags = new CvString[ iIndexVal ];

		if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(), "UnitMeshGroup"))
		{
			CvString szTextVal;
			for (int k = 0; k < iIndexVal; k++)
			{
				pXML->GetChildXmlValByName(&m_piUnitGroupRequired[k], "iRequired");
				pXML->GetChildXmlValByName(szTextVal, "EarlyArtDefineTag");
				setEarlyArtDefineTag(k, szTextVal);
				pXML->GetChildXmlValByName(szTextVal, "LateArtDefineTag", /* advc.006b: */ "");
				setLateArtDefineTag(k, szTextVal);
				pXML->GetChildXmlValByName(szTextVal, "MiddleArtDefineTag", /* advc.006b: */ "");
				setMiddleArtDefineTag(k, szTextVal);
				gDLL->getXMLIFace()->NextSibling(pXML->GetXML());
			}
			gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	pXML->GetChildXmlValByName(m_szFormationType, "FormationType");

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),"UniqueNames"))
	{
		pXML->SetStringList(&m_paszUnitNames, &m_iNumUnitNames);
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}

	pXML->SetVariableListTagPair(&m_pbFreePromotions, "FreePromotions", GC.getNumPromotionInfos());

	pXML->SetInfoIDFromChildXmlVal(m_iLeaderPromotion, "LeaderPromotion");

	pXML->GetChildXmlValByName(&m_iLeaderExperience, "iLeaderExperience");

	updateArtDefineButton();

	return true;
}

const TCHAR* CvUnitArtStyleInfo::getEarlyArtDefineTag(int i, int j) const
{
	FAssertBounds(0, GC.getNumUnitInfos(), j);
	FAssertBounds(0, GC.getInfo((UnitTypes)j).getGroupDefinitions(), i);
	for (ArtDefineArray::const_iterator it = m_azEarlyArtDefineTags.begin(); it != m_azEarlyArtDefineTags.end(); ++it)
	{
		if (it->iMeshIndex == i && it->iUnitType == j)
			return it->szTag;
	}
	return NULL;
}

void CvUnitArtStyleInfo::setEarlyArtDefineTag(int i, int j, const TCHAR* szVal)
{
	FAssertBounds(0, GC.getNumUnitInfos(), j);
	FAssertBounds(0, GC.getInfo((UnitTypes)j).getGroupDefinitions(), i);
	for (ArtDefineArray::iterator it = m_azEarlyArtDefineTags.begin(); it != m_azEarlyArtDefineTags.end(); ++it)
	{
		if (it->iMeshIndex == i && it->iUnitType == j)
		{
			it->szTag = szVal;
			return;
		}
	}
	ArtDefneTag kTag;
	kTag.iMeshIndex = i;
	kTag.iUnitType = j;
	kTag.szTag = szVal;
	m_azEarlyArtDefineTags.push_back(kTag);
}

const TCHAR* CvUnitArtStyleInfo::getLateArtDefineTag(int i, int j) const
{
	FAssertBounds(0, GC.getNumUnitInfos(), j);
	FAssertBounds(0, GC.getInfo((UnitTypes)j).getGroupDefinitions(), i);
	for (ArtDefineArray::const_iterator it = m_azLateArtDefineTags.begin(); it != m_azLateArtDefineTags.end(); ++it)
	{
		if (it->iMeshIndex == i && it->iUnitType == j)
			return it->szTag;
	}
	return NULL;
}

void CvUnitArtStyleInfo::setLateArtDefineTag(int i, int j, const TCHAR* szVal)
{
	FAssertBounds(0, GC.getNumUnitInfos(), j);
	FAssertBounds(0, GC.getInfo((UnitTypes)j).getGroupDefinitions(), i);
	for (ArtDefineArray::iterator it = m_azLateArtDefineTags.begin(); it != m_azLateArtDefineTags.end(); ++it)
	{
		if (it->iMeshIndex == i && it->iUnitType == j)
		{
			it->szTag = szVal;
			return;
		}
	}
	ArtDefneTag kTag;
	kTag.iMeshIndex = i;
	kTag.iUnitType = j;
	kTag.szTag = szVal;
	m_azLateArtDefineTags.push_back(kTag);
}

const TCHAR* CvUnitArtStyleInfo::getMiddleArtDefineTag(int i, int j) const
{
	FAssertBounds(0, GC.getNumUnitInfos(), j);
	FAssertBounds(0, GC.getInfo((UnitTypes)j).getGroupDefinitions(), i);
	for (ArtDefineArray::const_iterator it = m_azMiddleArtDefineTags.begin(); it != m_azMiddleArtDefineTags.end(); ++it)
	{
		if (it->iMeshIndex == i && it->iUnitType == j)
			return it->szTag;
	}
	return NULL;
}

void CvUnitArtStyleInfo::setMiddleArtDefineTag(int i, int j, const TCHAR* szVal)
{
	FAssertBounds(0, GC.getNumUnitInfos(), j);
	FAssertBounds(0, GC.getInfo((UnitTypes)j).getGroupDefinitions(), i);
	for (ArtDefineArray::iterator it = m_azMiddleArtDefineTags.begin(); it != m_azMiddleArtDefineTags.end(); ++it)
	{
		if (it->iMeshIndex == i && it->iUnitType == j)
		{
			it->szTag = szVal;
			return;
		}
	}
	ArtDefneTag kTag;
	kTag.iMeshIndex = i;
	kTag.iUnitType = j;
	kTag.szTag = szVal;
	m_azMiddleArtDefineTags.push_back(kTag);
}

bool CvUnitArtStyleInfo::read(CvXMLLoadUtility* pXML)
{
	if (!CvInfoBase::read(pXML))
		return false;

	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(), "StyleUnits"))
	{
		if (pXML->SkipToNextVal())
		{
			int iNumSibs = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
			{
				if (iNumSibs > 0)
				{
					for (int i = 0; i < iNumSibs; i++)
					{
						CvString szTextVal;
						pXML->GetChildXmlValByName(szTextVal, "UnitType");
						int iIndex = pXML->FindInInfoClass(szTextVal); // Unit index

						if (iIndex > -1)
						{
							int iMesh = GC.getInfo((UnitTypes)iIndex).getGroupDefinitions(); // Mesh index

							if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),"UnitMeshGroup"))
							{
								for (int j = 0; j < iMesh; j++)
								{
									// Overwrite with the Style Art
									pXML->GetChildXmlValByName(szTextVal, "EarlyArtDefineTag");
									setEarlyArtDefineTag(j, iIndex, szTextVal);
									pXML->GetChildXmlValByName(szTextVal, "LateArtDefineTag");
									setLateArtDefineTag(j, iIndex, szTextVal);
									pXML->GetChildXmlValByName(szTextVal, "MiddleArtDefineTag");
									setMiddleArtDefineTag(j, iIndex, szTextVal);

									if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
										break;
								}
								gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
							}
						}

						if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
							break;
					}
				}
				gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}
	return true;
}

CvUnitClassInfo::CvUnitClassInfo() :
m_iMaxGlobalInstances(0),
m_iMaxTeamInstances(0),
m_iMaxPlayerInstances(0),
m_iInstanceCostModifier(0),
m_iDefaultUnitIndex(NO_UNIT),
m_eRaceType(NO_RACE),
m_bCityTied(false),
m_bBorderTied(false)
{}

bool CvUnitClassInfo::read(CvXMLLoadUtility* pXML)
{
	if (!base_t::read(pXML))
		return false;

	pXML->GetChildXmlValByName(&m_iMaxGlobalInstances, "iMaxGlobalInstances");
	pXML->GetChildXmlValByName(&m_iMaxTeamInstances, "iMaxTeamInstances");
	pXML->GetChildXmlValByName(&m_iMaxPlayerInstances, "iMaxPlayerInstances");
	pXML->GetChildXmlValByName(&m_iInstanceCostModifier, "iInstanceCostModifier");
	// Optional extension: legacy unit-class entries omit these flags and retain
	// the original unrestricted movement behavior when absent.
	pXML->GetChildXmlValByName(&m_bCityTied, "bCityTied", false);
	pXML->GetChildXmlValByName(&m_bBorderTied, "bBorderTied", false);

	CvString szTextVal;
	pXML->GetChildXmlValByName(szTextVal, "RaceType", "");
	m_eRaceType = (RaceTypes)pXML->FindInInfoClass(szTextVal);
	pXML->GetChildXmlValByName(szTextVal, "DefaultUnit");
	m_aszExtraXMLforPass3.push_back(szTextVal);

	return true;
}

bool CvUnitClassInfo::readPass3()
{
	if (m_aszExtraXMLforPass3.size() < 1)
	{
		FAssert(false);
		return false;
	}

	m_iDefaultUnitIndex = GC.getInfoTypeForString(m_aszExtraXMLforPass3[0]);
	m_aszExtraXMLforPass3.clear();

	return true;
}

CvSpecialUnitInfo::CvSpecialUnitInfo() :
m_bValid(false),
m_bCityLoad(false),
m_pbCarrierUnitAITypes(NULL),
m_piProductionTraits(NULL)
{}

CvSpecialUnitInfo::~CvSpecialUnitInfo()
{
	SAFE_DELETE_ARRAY(m_pbCarrierUnitAITypes);
	SAFE_DELETE_ARRAY(m_piProductionTraits);
}

bool CvSpecialUnitInfo::isValid() const
{
	return m_bValid;
}

bool CvSpecialUnitInfo::isCityLoad() const
{
	return m_bCityLoad;
}

bool CvSpecialUnitInfo::isCarrierUnitAIType(int i) const
{
	FAssertBounds(0, NUM_UNITAI_TYPES, i);
	return m_pbCarrierUnitAITypes ? m_pbCarrierUnitAITypes[i]
			: false; // advc.003t: was -1 (which equals true)
}

int CvSpecialUnitInfo::getProductionTraits(int i) const
{
	FAssertBounds(0, GC.getNumTraitInfos(), i);
	return m_piProductionTraits ? m_piProductionTraits[i]
			: 0; // advc.003t: Was -1. This is the production discount percentage.
}

bool CvSpecialUnitInfo::read(CvXMLLoadUtility* pXML)
{
	if (!base_t::read(pXML))
		return false;

	pXML->GetChildXmlValByName(&m_bValid, "bValid");
	pXML->GetChildXmlValByName(&m_bCityLoad, "bCityLoad");
	pXML->SetVariableListTagPair(&m_pbCarrierUnitAITypes, "CarrierUnitAITypes", NUM_UNITAI_TYPES);
	pXML->SetVariableListTagPair(&m_piProductionTraits, "ProductionTraits", GC.getNumTraitInfos());
	return true;
}

CvPromotionInfo::CvPromotionInfo() :
m_iLayerAnimationPath(ANIMATIONPATH_NONE),
m_iPrereqPromotion(NO_PROMOTION),
m_iPrereqOrPromotion1(NO_PROMOTION),
m_iPrereqOrPromotion2(NO_PROMOTION),
m_iPrereqOrPromotion3(NO_PROMOTION), // K-Mod
m_iTechPrereq(NO_TECH),
m_iStateReligionPrereq(NO_RELIGION),
m_eRacePrereq(NO_RACE),
m_eUnitCategoryPrereq(NO_UNITCATEGORY),
m_iVisibilityChange(0),
m_iMovesChange(0),
m_iMoveDiscountChange(0),
m_iAirRangeChange(0),
m_iRangedCombatRangeChange(0),
m_iAirCombatLimitChange(0),
m_iRangedCombatStrengthChange(0),
m_iRangedCombatStrengthPercentChange(0),
m_iRangedCombatLimitChange(0),
m_iCollateralDamageLimitChange(0),
m_iCollateralDamageMaxUnitsChange(0),
m_iWorkRateModify(0),
m_iInterceptChange(0),
m_iEvasionChange(0),
m_iWithdrawalChange(0),
m_iCargoChange(0),
m_iEnslaveCountChange(0),
m_iCollateralDamageChange(0),
m_iBombardRateChange(0),
m_iFirstStrikesChange(0),
m_iChanceFirstStrikesChange(0),
m_iEnemyHealChange(0),
m_iNeutralHealChange(0),
m_iFriendlyHealChange(0),
m_iSameTileHealChange(0),
m_iAdjacentTileHealChange(0),
m_iHealingAuraRadiusChange(0),
m_iCommandAuraRadiusChange(0),
m_iCommandAuraCombatPercentChange(0),
m_iCommandAuraExperiencePercentChange(0),
m_iCommandControlPointsChange(0),
m_iCombatPercent(0),
m_iCityAttackPercent(0),
m_iCityDefensePercent(0),
m_iHillsAttackPercent(0),
m_iHillsDefensePercent(0),
m_iCommandType(NO_COMMAND),
m_iRevoltProtection(0),
m_iCollateralDamageProtection(0),
m_iPillageChange(0),
m_iGangsterPurgeChanceChange(0),
m_iBuildGoldCostModifierChange(0),
m_iUpgradeDiscount(0),
m_iExperiencePercent(0),
m_iKamikazePercent(0),
m_bLeader(false),
m_iBlitz(0), // advc.164
m_bAmphib(false),
m_bRiver(false),
m_bEnemyRoute(false),
m_bAlwaysHeal(false),
	m_bHillsDoubleMove(false),
	m_bImmuneToFirstStrikes(false),
	m_bMovementFreed(false),
	m_bPillageCulture(false),
	m_bPillageEspionage(false),
	m_bPillageMarauder(false),
	m_bPillageOnMove(false),
	m_bPillageOnVictory(false),
	m_bPillageResearch(false),
	m_bPillageEffectsOnImprovement(false),
	m_bPillageEffectsOnCombatVictory(false),
	m_piTerrainAttackPercent(NULL),
m_piTerrainDefensePercent(NULL),
m_piFeatureAttackPercent(NULL),
m_piFeatureDefensePercent(NULL),
m_piUnitCombatModifierPercent(NULL),
m_piDomainModifierPercent(NULL),
m_piRaceAttackPercent(NULL),
m_piRaceDefencePercent(NULL),
m_piUnitCategoryAttackPercent(NULL),
m_piUnitCategoryDefencePercent(NULL),
m_pbTerrainDoubleMove(NULL),
m_pbFeatureDoubleMove(NULL),
m_pbUnitCombat(NULL),
m_pvBuildsLeaveFeature(NULL)
{}

CvPromotionInfo::~CvPromotionInfo()
{
	SAFE_DELETE_ARRAY(m_piTerrainAttackPercent);
	SAFE_DELETE_ARRAY(m_piTerrainDefensePercent);
	SAFE_DELETE_ARRAY(m_piFeatureAttackPercent);
	SAFE_DELETE_ARRAY(m_piFeatureDefensePercent);
	SAFE_DELETE_ARRAY(m_piUnitCombatModifierPercent);
	SAFE_DELETE_ARRAY(m_piDomainModifierPercent);
	SAFE_DELETE_ARRAY(m_piRaceAttackPercent);
	SAFE_DELETE_ARRAY(m_piRaceDefencePercent);
	SAFE_DELETE_ARRAY(m_piUnitCategoryAttackPercent);
	SAFE_DELETE_ARRAY(m_piUnitCategoryDefencePercent);
	SAFE_DELETE_ARRAY(m_pbTerrainDoubleMove);
	SAFE_DELETE_ARRAY(m_pbFeatureDoubleMove);
	SAFE_DELETE_ARRAY(m_pbUnitCombat);
	SAFE_DELETE_ARRAY(m_pvBuildsLeaveFeature);
}

int CvPromotionInfo::getLayerAnimationPath() const
{
	return m_iLayerAnimationPath;
}

int CvPromotionInfo::getPrereqPromotion() const
{
	return m_iPrereqPromotion;
}

int CvPromotionInfo::getPrereqOrPromotion1() const
{
	return m_iPrereqOrPromotion1;
}

int CvPromotionInfo::getPrereqOrPromotion2() const
{
	return m_iPrereqOrPromotion2;
}

// K-Mod, 7/jan/11:
int CvPromotionInfo::getPrereqOrPromotion3() const
{
	return m_iPrereqOrPromotion3;
}

int CvPromotionInfo::getTechPrereq() const
{
	return m_iTechPrereq;
}

int CvPromotionInfo::getStateReligionPrereq() const
{
	return m_iStateReligionPrereq;
}

int CvPromotionInfo::getRaceAttackPercent(int i) const
{
	return (i >= 0 && i < GC.getNumRaceInfos() && m_piRaceAttackPercent != NULL) ?
		m_piRaceAttackPercent[i] : 0;
}

int CvPromotionInfo::getRaceDefencePercent(int i) const
{
	return (i >= 0 && i < GC.getNumRaceInfos() && m_piRaceDefencePercent != NULL) ?
		m_piRaceDefencePercent[i] : 0;
}

int CvPromotionInfo::getUnitCategoryAttackPercent(int i) const
{
	return (i >= 0 && i < GC.getNumUnitCategoryInfos() &&
		m_piUnitCategoryAttackPercent != NULL) ?
		m_piUnitCategoryAttackPercent[i] : 0;
}

int CvPromotionInfo::getUnitCategoryDefencePercent(int i) const
{
	return (i >= 0 && i < GC.getNumUnitCategoryInfos() &&
		m_piUnitCategoryDefencePercent != NULL) ?
		m_piUnitCategoryDefencePercent[i] : 0;
}

int CvPromotionInfo::getVisibilityChange() const
{
	return m_iVisibilityChange;
}

int CvPromotionInfo::getMovesChange() const
{
	return m_iMovesChange;
}

int CvPromotionInfo::getMoveDiscountChange() const
{
	return m_iMoveDiscountChange;
}

int CvPromotionInfo::getAirRangeChange() const
{
	return m_iAirRangeChange;
}

int CvPromotionInfo::getInterceptChange() const
{
	return m_iInterceptChange;
}

int CvPromotionInfo::getEvasionChange() const
{
	return m_iEvasionChange;
}

int CvPromotionInfo::getWithdrawalChange() const
{
	return m_iWithdrawalChange;
}

int CvPromotionInfo::getCargoChange() const
{
	return m_iCargoChange;
}

int CvPromotionInfo::getCollateralDamageChange() const
{
	return m_iCollateralDamageChange;
}

int CvPromotionInfo::getBombardRateChange() const
{
	return m_iBombardRateChange;
}

int CvPromotionInfo::getFirstStrikesChange() const
{
	return m_iFirstStrikesChange;
}

int CvPromotionInfo::getChanceFirstStrikesChange() const
{
	return m_iChanceFirstStrikesChange;
}

int CvPromotionInfo::getEnemyHealChange() const
{
	return m_iEnemyHealChange;
}

int CvPromotionInfo::getNeutralHealChange() const
{
	return m_iNeutralHealChange;
}

int CvPromotionInfo::getFriendlyHealChange() const
{
	return m_iFriendlyHealChange;
}

int CvPromotionInfo::getSameTileHealChange() const
{
	return m_iSameTileHealChange;
}

int CvPromotionInfo::getAdjacentTileHealChange() const
{
	return m_iAdjacentTileHealChange;
}

int CvPromotionInfo::getCombatPercent() const
{
	return m_iCombatPercent;
}

int CvPromotionInfo::getCityAttackPercent() const
{
	return m_iCityAttackPercent;
}

int CvPromotionInfo::getCityDefensePercent() const
{
	return m_iCityDefensePercent;
}

int CvPromotionInfo::getHillsAttackPercent() const
{
	return m_iHillsAttackPercent;
}

int CvPromotionInfo::getHillsDefensePercent() const
{
	return m_iHillsDefensePercent;
}

int CvPromotionInfo::getCommandType() const
{
	return m_iCommandType;
}

void CvPromotionInfo::setCommandType(int iNewType)
{
	m_iCommandType = iNewType;
}

int CvPromotionInfo::getRevoltProtection() const
{
	return m_iRevoltProtection;
}

int CvPromotionInfo::getCollateralDamageProtection() const
{
	return m_iCollateralDamageProtection;
}

int CvPromotionInfo::getPillageChange() const
{
	return m_iPillageChange;
}

int CvPromotionInfo::getUpgradeDiscount() const
{
	return m_iUpgradeDiscount;
}

int CvPromotionInfo::getExperiencePercent() const
{
	return m_iExperiencePercent;
}

int CvPromotionInfo::getKamikazePercent() const
{
	return m_iKamikazePercent;
}

bool CvPromotionInfo::isLeader() const
{
	return m_bLeader;
}
// <advc.164> was bool
int CvPromotionInfo::getBlitz() const
{
	return m_iBlitz;
} // </advc.164>

bool CvPromotionInfo::isAmphib() const
{
	return m_bAmphib;
}

bool CvPromotionInfo::isRiver() const
{
	return m_bRiver;
}

bool CvPromotionInfo::isEnemyRoute() const
{
	return m_bEnemyRoute;
}

bool CvPromotionInfo::isAlwaysHeal() const
{
	return m_bAlwaysHeal;
}

bool CvPromotionInfo::isHillsDoubleMove() const
{
	return m_bHillsDoubleMove;
}

bool CvPromotionInfo::isImmuneToFirstStrikes() const
{
	return m_bImmuneToFirstStrikes;
}

const TCHAR* CvPromotionInfo::getSound() const
{
	return m_szSound;
}

int CvPromotionInfo::getTerrainAttackPercent(int i) const
{
	FAssertBounds(0, GC.getNumTerrainInfos(), i);
	return m_piTerrainAttackPercent ? m_piTerrainAttackPercent[i] : 0; // advc.003t
}

int CvPromotionInfo::getTerrainDefensePercent(int i) const
{
	FAssertBounds(0, GC.getNumTerrainInfos(), i);
	return m_piTerrainDefensePercent ? m_piTerrainDefensePercent[i] : 0; // advc.003t
}

int CvPromotionInfo::getFeatureAttackPercent(int i) const
{
	FAssertBounds(0, GC.getNumFeatureInfos(), i);
	return m_piFeatureAttackPercent ? m_piFeatureAttackPercent[i] : 0; // advc.003t
}

int CvPromotionInfo::getFeatureDefensePercent(int i) const
{
	FAssertBounds(0, GC.getNumFeatureInfos(), i);
	return m_piFeatureDefensePercent ? m_piFeatureDefensePercent[i] : 0; // advc.003t
}

int CvPromotionInfo::getUnitCombatModifierPercent(int i) const
{
	FAssertBounds(0, GC.getNumUnitCombatInfos(), i);
	return m_piUnitCombatModifierPercent ? m_piUnitCombatModifierPercent[i] : 0; // advc.003t
}

int CvPromotionInfo::getDomainModifierPercent(int i) const
{
	FAssertBounds(0, NUM_DOMAIN_TYPES, i);
	return m_piDomainModifierPercent ? m_piDomainModifierPercent[i] : 0; // advc.003t
}

bool CvPromotionInfo::getTerrainDoubleMove(int i) const
{
	FAssertBounds(0, GC.getNumTerrainInfos(), i);
	return m_pbTerrainDoubleMove ? m_pbTerrainDoubleMove[i] : false;
}

bool CvPromotionInfo::getFeatureDoubleMove(int i) const
{
	FAssertBounds(0, GC.getNumFeatureInfos(), i);
	return m_pbFeatureDoubleMove ? m_pbFeatureDoubleMove[i] : false;
}

bool CvPromotionInfo::getUnitCombat(int i) const
{
	FAssertBounds(0, GC.getNumUnitCombatInfos(), i);
	return m_pbUnitCombat ? m_pbUnitCombat[i] : false;
}

bool CvPromotionInfo::isBuildLeaveFeature(int iFeature, int iBuild) const
{
	if (iFeature < 0 || iFeature >= GC.getNumFeatureInfos() ||
		iBuild < 0 || iBuild >= GC.getNumBuildInfos() ||
		m_pvBuildsLeaveFeature == NULL)
		return false;
	std::vector<int> const& aBuilds = m_pvBuildsLeaveFeature[iFeature];
	return std::find(aBuilds.begin(), aBuilds.end(), iBuild) != aBuilds.end();
}

void CvPromotionInfo::resolveBuildsLeaveFeature()
{
	if (m_pvBuildsLeaveFeature == NULL && GC.getNumFeatureInfos() > 0)
		m_pvBuildsLeaveFeature = new std::vector<int>[GC.getNumFeatureInfos()];
	for (size_t i = 0; i < m_aiPendingBuildLeaveFeature.size() &&
		i < m_aszPendingBuildLeaveFeature.size(); ++i)
	{
		int const iFeature = m_aiPendingBuildLeaveFeature[i];
		int const iBuild = GC.getInfoTypeForString(
			m_aszPendingBuildLeaveFeature[i].GetCString(), true);
		if (iFeature >= 0 && iFeature < GC.getNumFeatureInfos() &&
			iBuild >= 0 && iBuild < GC.getNumBuildInfos())
		{
			m_pvBuildsLeaveFeature[iFeature].push_back(iBuild);
		}
	}
	m_aiPendingBuildLeaveFeature.clear();
	m_aszPendingBuildLeaveFeature.clear();
}
#if ENABLE_XML_FILE_CACHE
void CvPromotionInfo::read(FDataStreamBase* stream)
{
	base_t::read(stream);
	uint uiFlag=0;
	stream->Read(&uiFlag);

	stream->Read(&m_iLayerAnimationPath);
	stream->Read(&m_iPrereqPromotion);
	stream->Read(&m_iPrereqOrPromotion1);
	stream->Read(&m_iPrereqOrPromotion2);
	stream->Read(&m_iPrereqOrPromotion3); // K-Mod
	stream->Read(&m_iTechPrereq);
	stream->Read(&m_iStateReligionPrereq);
	stream->Read(&m_iVisibilityChange);
	stream->Read(&m_iMovesChange);
	stream->Read(&m_iMoveDiscountChange);
	stream->Read(&m_iAirRangeChange);
	if ((uiFlag & PROMOTION_COMBAT_LIMIT_INFO_SAVE_FLAG) != 0)
	{
		stream->Read(&m_iAirCombatLimitChange);
		stream->Read(&m_iRangedCombatStrengthChange);
		if ((uiFlag & PROMOTION_RANGED_STRENGTH_PERCENT_INFO_SAVE_FLAG) != 0)
			stream->Read(&m_iRangedCombatStrengthPercentChange);
		else m_iRangedCombatStrengthPercentChange = 0;
		stream->Read(&m_iRangedCombatLimitChange);
		stream->Read(&m_iCollateralDamageLimitChange);
		stream->Read(&m_iCollateralDamageMaxUnitsChange);
	}
	else
	{
		m_iAirCombatLimitChange = 0;
		m_iRangedCombatStrengthChange = 0;
		m_iRangedCombatStrengthPercentChange = 0;
		m_iRangedCombatLimitChange = 0;
		m_iCollateralDamageLimitChange = 0;
		m_iCollateralDamageMaxUnitsChange = 0;
	}
	stream->Read(&m_iInterceptChange);
	stream->Read(&m_iEvasionChange);
	stream->Read(&m_iWithdrawalChange);
	stream->Read(&m_iCargoChange);
	stream->Read(&m_iEnslaveCountChange);
	stream->Read(&m_iCollateralDamageChange);
	stream->Read(&m_iBombardRateChange);
	stream->Read(&m_iFirstStrikesChange);
	stream->Read(&m_iChanceFirstStrikesChange);
	stream->Read(&m_iEnemyHealChange);
	stream->Read(&m_iNeutralHealChange);
	stream->Read(&m_iFriendlyHealChange);
	stream->Read(&m_iSameTileHealChange);
	stream->Read(&m_iAdjacentTileHealChange);
	stream->Read(&m_iCombatPercent);
	stream->Read(&m_iCityAttackPercent);
	stream->Read(&m_iCityDefensePercent);
	stream->Read(&m_iHillsAttackPercent);
	stream->Read(&m_iHillsDefensePercent);
	stream->Read(&m_iCommandType);
	stream->Read(&m_iRevoltProtection);
	stream->Read(&m_iCollateralDamageProtection);
	stream->Read(&m_iPillageChange);
	stream->Read(&m_iUpgradeDiscount);
	stream->Read(&m_iExperiencePercent);
	stream->Read(&m_iKamikazePercent);
	stream->Read(&m_bLeader);
	stream->Read(&m_iBlitz); // advc.164
	stream->Read(&m_bAmphib);
	stream->Read(&m_bRiver);
	stream->Read(&m_bEnemyRoute);
	stream->Read(&m_bAlwaysHeal);
	stream->Read(&m_bHillsDoubleMove);
	stream->Read(&m_bImmuneToFirstStrikes);
	stream->Read(&m_bMovementFreed);
	stream->ReadString(m_szSound);
	SAFE_DELETE_ARRAY(m_piTerrainAttackPercent);
	m_piTerrainAttackPercent = new int[GC.getNumTerrainInfos()];
	stream->Read(GC.getNumTerrainInfos(), m_piTerrainAttackPercent);
	SAFE_DELETE_ARRAY(m_piTerrainDefensePercent);
	m_piTerrainDefensePercent = new int[GC.getNumTerrainInfos()];
	stream->Read(GC.getNumTerrainInfos(), m_piTerrainDefensePercent);
	SAFE_DELETE_ARRAY(m_piFeatureAttackPercent);
	m_piFeatureAttackPercent = new int[GC.getNumFeatureInfos()];
	stream->Read(GC.getNumFeatureInfos(), m_piFeatureAttackPercent);
	SAFE_DELETE_ARRAY(m_piFeatureDefensePercent);
	m_piFeatureDefensePercent = new int[GC.getNumFeatureInfos()];
	stream->Read(GC.getNumFeatureInfos(), m_piFeatureDefensePercent);
	SAFE_DELETE_ARRAY(m_piUnitCombatModifierPercent);
	m_piUnitCombatModifierPercent = new int[GC.getNumUnitCombatInfos()];
	stream->Read(GC.getNumUnitCombatInfos(), m_piUnitCombatModifierPercent);
	SAFE_DELETE_ARRAY(m_piDomainModifierPercent);
	m_piDomainModifierPercent = new int[NUM_DOMAIN_TYPES];
	stream->Read(NUM_DOMAIN_TYPES, m_piDomainModifierPercent);
	SAFE_DELETE_ARRAY(m_pbTerrainDoubleMove);
	m_pbTerrainDoubleMove = new bool[GC.getNumTerrainInfos()];
	stream->Read(GC.getNumTerrainInfos(), m_pbTerrainDoubleMove);
	SAFE_DELETE_ARRAY(m_pbFeatureDoubleMove);
	m_pbFeatureDoubleMove = new bool[GC.getNumFeatureInfos()];
	stream->Read(GC.getNumFeatureInfos(), m_pbFeatureDoubleMove);
	SAFE_DELETE_ARRAY(m_pbUnitCombat);
	m_pbUnitCombat = new bool[GC.getNumUnitCombatInfos()];
	stream->Read(GC.getNumUnitCombatInfos(), m_pbUnitCombat);
	SAFE_DELETE_ARRAY(m_pvBuildsLeaveFeature);
	m_aiPendingBuildLeaveFeature.clear();
	m_aszPendingBuildLeaveFeature.clear();
	if ((uiFlag & PROMOTION_BUILD_LEAVE_FEATURE_INFO_SAVE_FLAG) != 0)
	{
		int iFeatureCount = 0;
		stream->Read(&iFeatureCount);
		m_pvBuildsLeaveFeature = new std::vector<int>[GC.getNumFeatureInfos()];
		for (int iFeature = 0; iFeature < iFeatureCount; ++iFeature)
		{
			int iBuildCount = 0;
			stream->Read(&iBuildCount);
			for (int iBuild = 0; iBuild < iBuildCount; ++iBuild)
			{
				int iBuildType = NO_BUILD;
				stream->Read(&iBuildType);
				if (iFeature >= 0 && iFeature < GC.getNumFeatureInfos())
					m_pvBuildsLeaveFeature[iFeature].push_back(iBuildType);
			}
		}
		int iPendingCount = 0;
		stream->Read(&iPendingCount);
		for (int i = 0; i < iPendingCount; ++i)
		{
			int iFeature = -1;
			CvString szBuild;
			stream->Read(&iFeature);
			stream->ReadString(szBuild);
			m_aiPendingBuildLeaveFeature.push_back(iFeature);
			m_aszPendingBuildLeaveFeature.push_back(szBuild);
		}
	}
	if ((uiFlag & PROMOTION_RANGED_COMBAT_RANGE_INFO_SAVE_FLAG) != 0)
		stream->Read(&m_iRangedCombatRangeChange);
	else m_iRangedCombatRangeChange = 0;
	if ((uiFlag & PROMOTION_HEALING_AURA_RADIUS_INFO_SAVE_FLAG) != 0)
		stream->Read(&m_iHealingAuraRadiusChange);
	else m_iHealingAuraRadiusChange = 0;
	if ((uiFlag & PROMOTION_COMMAND_AURA_INFO_SAVE_FLAG) != 0)
	{
		stream->Read(&m_iCommandAuraRadiusChange);
		stream->Read(&m_iCommandAuraCombatPercentChange);
		stream->Read(&m_iCommandAuraExperiencePercentChange);
		stream->Read(&m_iCommandControlPointsChange);
	}
	else
	{
		m_iCommandAuraRadiusChange = 0;
		m_iCommandAuraCombatPercentChange = 0;
		m_iCommandAuraExperiencePercentChange = 0;
		m_iCommandControlPointsChange = 0;
	}
	if ((uiFlag & PROMOTION_GANGSTER_PURGE_CHANCE_INFO_SAVE_FLAG) != 0)
		stream->Read(&m_iGangsterPurgeChanceChange);
	else m_iGangsterPurgeChanceChange = 0;
	if ((uiFlag & PROMOTION_GARRISON_HAPPINESS_INFO_SAVE_FLAG) != 0)
		stream->Read(&m_iGarrisonHappinessChange);
	else m_iGarrisonHappinessChange = 0;
	if ((uiFlag & PROMOTION_BUILD_GOLD_COST_MODIFIER_INFO_SAVE_FLAG) != 0)
		stream->Read(&m_iBuildGoldCostModifierChange);
	else m_iBuildGoldCostModifierChange = 0;
}

void CvPromotionInfo::write(FDataStreamBase* stream)
{
	base_t::write(stream);
	uint uiFlag = PROMOTION_COMBAT_LIMIT_INFO_SAVE_FLAG |
		PROMOTION_RANGED_STRENGTH_PERCENT_INFO_SAVE_FLAG |
		PROMOTION_RANGED_COMBAT_RANGE_INFO_SAVE_FLAG |
		PROMOTION_HEALING_AURA_RADIUS_INFO_SAVE_FLAG |
		PROMOTION_COMMAND_AURA_INFO_SAVE_FLAG |
		PROMOTION_GANGSTER_PURGE_CHANCE_INFO_SAVE_FLAG |
		PROMOTION_GARRISON_HAPPINESS_INFO_SAVE_FLAG |
		PROMOTION_BUILD_GOLD_COST_MODIFIER_INFO_SAVE_FLAG;
	if (m_pvBuildsLeaveFeature != NULL || !m_aiPendingBuildLeaveFeature.empty())
		uiFlag |= PROMOTION_BUILD_LEAVE_FEATURE_INFO_SAVE_FLAG;
	stream->Write(uiFlag);

	stream->Write(m_iLayerAnimationPath);
	stream->Write(m_iPrereqPromotion);
	stream->Write(m_iPrereqOrPromotion1);
	stream->Write(m_iPrereqOrPromotion2);
	stream->Write(m_iPrereqOrPromotion3); // K-Mod
	stream->Write(m_iTechPrereq);
	stream->Write(m_iStateReligionPrereq);
	stream->Write(m_iVisibilityChange);
	stream->Write(m_iMovesChange);
	stream->Write(m_iMoveDiscountChange);
	stream->Write(m_iAirRangeChange);
	stream->Write(m_iAirCombatLimitChange);
	stream->Write(m_iRangedCombatStrengthChange);
	stream->Write(m_iRangedCombatStrengthPercentChange);
	stream->Write(m_iRangedCombatLimitChange);
	stream->Write(m_iCollateralDamageLimitChange);
	stream->Write(m_iCollateralDamageMaxUnitsChange);
	stream->Write(m_iInterceptChange);
	stream->Write(m_iEvasionChange);
	stream->Write(m_iWithdrawalChange);
	stream->Write(m_iCargoChange);
	stream->Write(m_iEnslaveCountChange);
	stream->Write(m_iCollateralDamageChange);
	stream->Write(m_iBombardRateChange);
	stream->Write(m_iFirstStrikesChange);
	stream->Write(m_iChanceFirstStrikesChange);
	stream->Write(m_iEnemyHealChange);
	stream->Write(m_iNeutralHealChange);
	stream->Write(m_iFriendlyHealChange);
	stream->Write(m_iSameTileHealChange);
	stream->Write(m_iAdjacentTileHealChange);
	stream->Write(m_iCombatPercent);
	stream->Write(m_iCityAttackPercent);
	stream->Write(m_iCityDefensePercent);
	stream->Write(m_iHillsAttackPercent);
	stream->Write(m_iHillsDefensePercent);
	stream->Write(m_iCommandType);
	stream->Write(m_iRevoltProtection);
	stream->Write(m_iCollateralDamageProtection);
	stream->Write(m_iPillageChange);
	stream->Write(m_iUpgradeDiscount);
	stream->Write(m_iExperiencePercent);
	stream->Write(m_iKamikazePercent);
	stream->Write(m_bLeader);
	stream->Write(m_iBlitz); // advc.164
	stream->Write(m_bAmphib);
	stream->Write(m_bRiver);
	stream->Write(m_bEnemyRoute);
	stream->Write(m_bAlwaysHeal);
	stream->Write(m_bHillsDoubleMove);
	stream->Write(m_bImmuneToFirstStrikes);
	stream->Write(m_bMovementFreed);
	stream->WriteString(m_szSound);
	stream->Write(GC.getNumTerrainInfos(), m_piTerrainAttackPercent);
	stream->Write(GC.getNumTerrainInfos(), m_piTerrainDefensePercent);
	stream->Write(GC.getNumFeatureInfos(), m_piFeatureAttackPercent);
	stream->Write(GC.getNumFeatureInfos(), m_piFeatureDefensePercent);
	stream->Write(GC.getNumUnitCombatInfos(), m_piUnitCombatModifierPercent);
	stream->Write(NUM_DOMAIN_TYPES, m_piDomainModifierPercent);
	stream->Write(GC.getNumTerrainInfos(), m_pbTerrainDoubleMove);
	stream->Write(GC.getNumFeatureInfos(), m_pbFeatureDoubleMove);
	stream->Write(GC.getNumUnitCombatInfos(), m_pbUnitCombat);
	if ((uiFlag & PROMOTION_BUILD_LEAVE_FEATURE_INFO_SAVE_FLAG) != 0)
	{
		int const iFeatureCount = GC.getNumFeatureInfos();
		stream->Write(iFeatureCount);
		for (int iFeature = 0; iFeature < iFeatureCount; ++iFeature)
		{
			int const iBuildCount = m_pvBuildsLeaveFeature == NULL ? 0 :
				static_cast<int>(m_pvBuildsLeaveFeature[iFeature].size());
			stream->Write(iBuildCount);
			for (int iBuild = 0; iBuild < iBuildCount; ++iBuild)
				stream->Write(m_pvBuildsLeaveFeature[iFeature][iBuild]);
		}
		int const iPendingCount = static_cast<int>(m_aiPendingBuildLeaveFeature.size());
		stream->Write(iPendingCount);
		for (int i = 0; i < iPendingCount; ++i)
		{
			stream->Write(m_aiPendingBuildLeaveFeature[i]);
			stream->WriteString(m_aszPendingBuildLeaveFeature[i]);
		}
	}
	stream->Write(m_iRangedCombatRangeChange);
	stream->Write(m_iHealingAuraRadiusChange);
	stream->Write(m_iCommandAuraRadiusChange);
	stream->Write(m_iCommandAuraCombatPercentChange);
	stream->Write(m_iCommandAuraExperiencePercentChange);
	stream->Write(m_iCommandControlPointsChange);
	stream->Write(m_iGangsterPurgeChanceChange);
	stream->Write(m_iGarrisonHappinessChange);
	stream->Write(m_iBuildGoldCostModifierChange);
}
#endif
bool CvPromotionInfo::read(CvXMLLoadUtility* pXML)
{
	if (!base_t::read(pXML))
		return false;

	CvString szTextVal;
	pXML->GetChildXmlValByName(m_szSound, "Sound");

	pXML->SetInfoIDFromChildXmlVal(m_iLayerAnimationPath, "LayerAnimationPath");
	pXML->SetInfoIDFromChildXmlVal(m_iTechPrereq, "TechPrereq");
	pXML->SetInfoIDFromChildXmlVal(m_iStateReligionPrereq, "StateReligionPrereq");
	pXML->GetChildXmlValByName(szTextVal, "RacePrereq", "");
	m_eRacePrereq = (RaceTypes)pXML->FindInInfoClass(szTextVal);
	pXML->GetChildXmlValByName(szTextVal, "UnitCategoryPrereq", "");
	m_eUnitCategoryPrereq = (UnitCategoryTypes)pXML->FindInInfoClass(szTextVal);

	pXML->GetChildXmlValByName(&m_bLeader, "bLeader");
	if (m_bLeader)
		m_bGraphicalOnly = true;  // don't show in Civilopedia list of promotions
	pXML->GetChildXmlValByName(&m_iBlitz, "iBlitz"); // advc.164
	pXML->GetChildXmlValByName(&m_bAmphib, "bAmphib");
	pXML->GetChildXmlValByName(&m_bRiver, "bRiver");
	pXML->GetChildXmlValByName(&m_bEnemyRoute, "bEnemyRoute");
	pXML->GetChildXmlValByName(&m_bAlwaysHeal, "bAlwaysHeal");
	pXML->GetChildXmlValByName(&m_bHillsDoubleMove, "bHillsDoubleMove");
	pXML->GetChildXmlValByName(&m_bImmuneToFirstStrikes, "bImmuneToFirstStrikes");
	// Optional extension: existing promotion entries default to no movement
	// freedom unless they explicitly opt in.
	pXML->GetChildXmlValByName(&m_bMovementFreed, "bMovementFreed", false);
	pXML->GetChildXmlValByName(&m_bPillageCulture, "bPillageCulture", false);
	pXML->GetChildXmlValByName(&m_bPillageEspionage, "bPillageEspionage", false);
	pXML->GetChildXmlValByName(&m_bPillageMarauder, "bPillageMarauder", false);
	pXML->GetChildXmlValByName(&m_bPillageOnMove, "bPillageOnMove", false);
	pXML->GetChildXmlValByName(&m_bPillageOnVictory, "bPillageOnVictory", false);
	pXML->GetChildXmlValByName(&m_bPillageResearch, "bPillageResearch", false);
	pXML->GetChildXmlValByName(&m_bPillageEffectsOnImprovement,
		"bPillageEffectsOnImprovement", false);
	pXML->GetChildXmlValByName(&m_bPillageEffectsOnCombatVictory,
		"bPillageEffectsOnCombatVictory", false);
	pXML->GetChildXmlValByName(&m_iVisibilityChange, "iVisibilityChange");
	pXML->GetChildXmlValByName(&m_iMovesChange, "iMovesChange");
	pXML->GetChildXmlValByName(&m_iMoveDiscountChange, "iMoveDiscountChange");
	pXML->GetChildXmlValByName(&m_iAirRangeChange, "iAirRangeChange");
	pXML->GetChildXmlValByName(&m_iRangedCombatRangeChange,
		"iRangedCombatRangeChange", 0);
	pXML->GetChildXmlValByName(&m_iAirCombatLimitChange,
		"iAirCombatLimitChange", 0);
	pXML->GetChildXmlValByName(&m_iRangedCombatStrengthChange,
		"iRangedCombatStrengthChange", 0);
	pXML->GetChildXmlValByName(&m_iRangedCombatStrengthPercentChange,
		"iRangedCombatStrengthPercentChange", 0);
	pXML->GetChildXmlValByName(&m_iRangedCombatLimitChange,
		"iRangedCombatLimitChange", 0);
	pXML->GetChildXmlValByName(&m_iCollateralDamageLimitChange,
		"iCollateralDamageLimitChange", 0);
	pXML->GetChildXmlValByName(&m_iCollateralDamageMaxUnitsChange,
		"iCollateralDamageMaxUnitsChange", 0);
	pXML->GetChildXmlValByName(&m_iWorkRateModify, "iWorkRateModify", 0);

	m_pvBuildsLeaveFeature = new std::vector<int>[GC.getNumFeatureInfos()];
	if (gDLL->getXMLIFace()->SetToChildByTagName(pXML->GetXML(),
		"KeepFeatureBuilds"))
	{
		if (pXML->SkipToNextVal())
		{
			int const iNumChildren = gDLL->getXMLIFace()->GetNumChildren(pXML->GetXML());
			if (iNumChildren > 0 && gDLL->getXMLIFace()->SetToChild(pXML->GetXML()))
			{
				for (int i = 0; i < iNumChildren; ++i)
				{
					CvString szFeature;
					CvString szBuild;
					pXML->GetChildXmlValByName(szFeature, "FeatureType");
					pXML->GetChildXmlValByName(szBuild, "BuildType");
					int const iFeature = pXML->FindInInfoClass(szFeature);
					// BuildInfos are loaded later than promotions.  Keep the feature
					// index and BuildType name until the post-load resolver runs;
					// resolving here would assert on valid names such as BUILD_FARM.
					if (iFeature >= 0 && iFeature < GC.getNumFeatureInfos())
					{
						m_aiPendingBuildLeaveFeature.push_back(iFeature);
						m_aszPendingBuildLeaveFeature.push_back(szBuild);
					}
					if (!gDLL->getXMLIFace()->NextSibling(pXML->GetXML()))
						break;
				}
				gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
			}
		}
		gDLL->getXMLIFace()->SetToParent(pXML->GetXML());
	}
	pXML->GetChildXmlValByName(&m_iInterceptChange, "iInterceptChange");
	pXML->GetChildXmlValByName(&m_iEvasionChange, "iEvasionChange");
	pXML->GetChildXmlValByName(&m_iWithdrawalChange, "iWithdrawalChange");
	pXML->GetChildXmlValByName(&m_iCargoChange, "iCargoChange");
	pXML->GetChildXmlValByName(&m_iEnslaveCountChange, "iEnslaveCountChange", 0);
	pXML->GetChildXmlValByName(&m_iCollateralDamageChange, "iCollateralDamageChange");
	pXML->GetChildXmlValByName(&m_iBombardRateChange, "iBombardRateChange");
	pXML->GetChildXmlValByName(&m_iFirstStrikesChange, "iFirstStrikesChange");
	pXML->GetChildXmlValByName(&m_iChanceFirstStrikesChange, "iChanceFirstStrikesChange");
	pXML->GetChildXmlValByName(&m_iEnemyHealChange, "iEnemyHealChange");
	pXML->GetChildXmlValByName(&m_iNeutralHealChange, "iNeutralHealChange");
	pXML->GetChildXmlValByName(&m_iFriendlyHealChange, "iFriendlyHealChange");
	pXML->GetChildXmlValByName(&m_iSameTileHealChange, "iSameTileHealChange");
	pXML->GetChildXmlValByName(&m_iAdjacentTileHealChange, "iAdjacentTileHealChange");
	pXML->GetChildXmlValByName(&m_iHealingAuraRadiusChange,
		"iHealingAuraRadiusChange", 0);
	m_iHealingAuraRadiusChange = std::max(-3, std::min(3,
		m_iHealingAuraRadiusChange));
	pXML->GetChildXmlValByName(&m_iCommandAuraRadiusChange,
		"iCommandAuraRadiusChange", 0);
	pXML->GetChildXmlValByName(&m_iCommandAuraCombatPercentChange,
		"iCommandAuraCombatPercentChange", 0);
	pXML->GetChildXmlValByName(&m_iCommandAuraExperiencePercentChange,
		"iCommandAuraExperiencePercentChange", 0);
	pXML->GetChildXmlValByName(&m_iCommandControlPointsChange,
		"iCommandControlPointsChange", 0);
	m_iCommandAuraRadiusChange = std::max(-3, std::min(3,
		m_iCommandAuraRadiusChange));
	pXML->GetChildXmlValByName(&m_iCombatPercent, "iCombatPercent");
	pXML->GetChildXmlValByName(&m_iCityAttackPercent, "iCityAttack");
	pXML->GetChildXmlValByName(&m_iCityDefensePercent, "iCityDefense");
	pXML->GetChildXmlValByName(&m_iHillsAttackPercent, "iHillsAttack");
	pXML->GetChildXmlValByName(&m_iHillsDefensePercent, "iHillsDefense");
	pXML->GetChildXmlValByName(&m_iRevoltProtection, "iRevoltProtection");
	pXML->GetChildXmlValByName(&m_iCollateralDamageProtection, "iCollateralDamageProtection");
	pXML->GetChildXmlValByName(&m_iPillageChange, "iPillageChange");
	pXML->GetChildXmlValByName(&m_iGangsterPurgeChanceChange,
		"iGangsterPurgeChanceChange", 0);
	m_iGangsterPurgeChanceChange = std::max(0,
		m_iGangsterPurgeChanceChange);
	pXML->GetChildXmlValByName(&m_iGarrisonHappinessChange, "iGarrisonHappinessChange", 0);
	pXML->GetChildXmlValByName(&m_iBuildGoldCostModifierChange,
		"iBuildGoldCostModifierChange", 0);
	m_iBuildGoldCostModifierChange = std::max(0,
		std::min(100, m_iBuildGoldCostModifierChange));
	pXML->GetChildXmlValByName(&m_iUpgradeDiscount, "iUpgradeDiscount");
	pXML->GetChildXmlValByName(&m_iExperiencePercent, "iExperiencePercent");
	pXML->GetChildXmlValByName(&m_iKamikazePercent, "iKamikazePercent");
	pXML->SetVariableListTagPair(&m_piTerrainAttackPercent, "TerrainAttacks", GC.getNumTerrainInfos());
	pXML->SetVariableListTagPair(&m_piTerrainDefensePercent, "TerrainDefenses", GC.getNumTerrainInfos());
	pXML->SetVariableListTagPair(&m_piFeatureAttackPercent, "FeatureAttacks", GC.getNumFeatureInfos());
	pXML->SetVariableListTagPair(&m_piFeatureDefensePercent, "FeatureDefenses", GC.getNumFeatureInfos());
	pXML->SetVariableListTagPair(&m_piUnitCombatModifierPercent, "UnitCombatMods", GC.getNumUnitCombatInfos());
	pXML->SetVariableListTagPair(&m_piDomainModifierPercent, "DomainMods", NUM_DOMAIN_TYPES);
	pXML->SetVariableListTagPair(&m_piRaceAttackPercent, "RaceAttacks", GC.getNumRaceInfos());
	pXML->SetVariableListTagPair(&m_piRaceDefencePercent, "RaceDefences", GC.getNumRaceInfos());
	pXML->SetVariableListTagPair(&m_piUnitCategoryAttackPercent,
		"UnitCategoryAttacks", GC.getNumUnitCategoryInfos());
	pXML->SetVariableListTagPair(&m_piUnitCategoryDefencePercent,
		"UnitCategoryDefences", GC.getNumUnitCategoryInfos());
	pXML->SetVariableListTagPair(&m_pbTerrainDoubleMove, "TerrainDoubleMoves", GC.getNumTerrainInfos());
	pXML->SetVariableListTagPair(&m_pbFeatureDoubleMove, "FeatureDoubleMoves", GC.getNumFeatureInfos());
	pXML->SetVariableListTagPair(&m_pbUnitCombat, "UnitCombats", GC.getNumUnitCombatInfos());

	return true;
}

bool CvPromotionInfo::readPass2(CvXMLLoadUtility* pXML)
{
	CvString szTextVal;
	pXML->GetChildXmlValByName(szTextVal, "PromotionPrereq");
	m_iPrereqPromotion = GC.getInfoTypeForString(szTextVal);
	pXML->GetChildXmlValByName(szTextVal, "PromotionPrereqOr1");
	m_iPrereqOrPromotion1 = GC.getInfoTypeForString(szTextVal);
	pXML->GetChildXmlValByName(szTextVal, "PromotionPrereqOr2");
	m_iPrereqOrPromotion2 = GC.getInfoTypeForString(szTextVal);
	// K-Mod, 7/jan/11: start
	pXML->GetChildXmlValByName(szTextVal, "PromotionPrereqOr3", /* advc: */ "");
	m_iPrereqOrPromotion3 = GC.getInfoTypeForString(szTextVal); // K-Mod end

	return true;
}

CvEspionageMissionInfo::CvEspionageMissionInfo() // <kmodx>
	: m_iCost(0),
	m_bIsPassive(false),
	m_bIsTwoPhases(false),
	m_bTargetsCity(false),
	m_bSelectPlot(false),
	m_iTechPrereq(NO_TECH),
	m_iVisibilityLevel(0),
	m_bInvestigateCity(false),
	m_bSeeDemographics(false),
	m_bNoActiveMissions(false),
	m_bSeeResearch(false),
	m_bDestroyImprovement(false),
	m_iDestroyBuildingCostFactor(0),
	m_iDestroyUnitCostFactor(0),
	m_iDestroyProjectCostFactor(0),
	m_iDestroyProductionCostFactor(0),
	m_iBuyUnitCostFactor(0),
	m_iBuyCityCostFactor(0),
	m_iStolenGoldPercent(0),
	m_iCityInsertCultureAmountFactor(0),
	m_iCityInsertCultureCostFactor(0),
	m_iCityPoisonWaterCounter(0),
	m_iCityUnhappinessCounter(0),
	m_iCityRevoltCounter(0),
	m_iBuyTechCostFactor(0),
	m_iSwitchCivicCostFactor(0),
	m_iSwitchReligionCostFactor(0),
	m_iPlayerAnarchyCounter(0),
	m_iCounterespionageNumTurns(0),
	m_iCounterespionageMod(0),
	m_iDifficultyMod(0), // </kmodx>
	m_bReturnToCapital(false)
{}

bool CvEspionageMissionInfo::isTwoPhases() const
{
	return m_bIsTwoPhases;
}

bool CvEspionageMissionInfo::isTargetsCity() const
{
	return m_bTargetsCity;
}

bool CvEspionageMissionInfo::isSelectPlot() const
{
	return m_bSelectPlot;
}

int CvEspionageMissionInfo::getTechPrereq() const
{
	return m_iTechPrereq;
}

int CvEspionageMissionInfo::getVisibilityLevel() const
{
	return m_iVisibilityLevel;
}

bool CvEspionageMissionInfo::isInvestigateCity() const
{
	return m_bInvestigateCity;
}

bool CvEspionageMissionInfo::isSeeDemographics() const
{
	return m_bSeeDemographics;
}

bool CvEspionageMissionInfo::isNoActiveMissions() const
{
	return m_bNoActiveMissions;
}

bool CvEspionageMissionInfo::isSeeResearch() const
{
	return m_bSeeResearch;
}

bool CvEspionageMissionInfo::isDestroyImprovement() const
{
	return m_bDestroyImprovement;
}

int CvEspionageMissionInfo::getDestroyBuildingCostFactor() const
{
	return m_iDestroyBuildingCostFactor;
}

int CvEspionageMissionInfo::getDestroyUnitCostFactor() const
{
	return m_iDestroyUnitCostFactor;
}

int CvEspionageMissionInfo::getDestroyProjectCostFactor() const
{
	return m_iDestroyProjectCostFactor;
}

int CvEspionageMissionInfo::getDestroyProductionCostFactor() const
{
	return m_iDestroyProductionCostFactor;
}

int CvEspionageMissionInfo::getBuyUnitCostFactor() const
{
	return m_iBuyUnitCostFactor;
}

int CvEspionageMissionInfo::getBuyCityCostFactor() const
{
	return m_iBuyCityCostFactor;
}

int CvEspionageMissionInfo::getCityInsertCultureAmountFactor() const
{
	return m_iCityInsertCultureAmountFactor;
}

int CvEspionageMissionInfo::getCityInsertCultureCostFactor() const
{
	return m_iCityInsertCultureCostFactor;
}

int CvEspionageMissionInfo::getCityPoisonWaterCounter() const
{
	return m_iCityPoisonWaterCounter;
}

int CvEspionageMissionInfo::getCityUnhappinessCounter() const
{
	return m_iCityUnhappinessCounter;
}

int CvEspionageMissionInfo::getCityRevoltCounter() const
{
	return m_iCityRevoltCounter;
}

int CvEspionageMissionInfo::getBuyTechCostFactor() const
{
	return m_iBuyTechCostFactor;
}

int CvEspionageMissionInfo::getSwitchCivicCostFactor() const
{
	return m_iSwitchCivicCostFactor;
}

int CvEspionageMissionInfo::getSwitchReligionCostFactor() const
{
	return m_iSwitchReligionCostFactor;
}

int CvEspionageMissionInfo::getPlayerAnarchyCounter() const
{
	return m_iPlayerAnarchyCounter;
}

int CvEspionageMissionInfo::getCounterespionageNumTurns() const
{
	return m_iCounterespionageNumTurns;
}

int CvEspionageMissionInfo::getCounterespionageMod() const
{
	return m_iCounterespionageMod;
}

int CvEspionageMissionInfo::getDifficultyMod() const
{
	return m_iDifficultyMod;
}

bool CvEspionageMissionInfo::read(CvXMLLoadUtility* pXML)
{
	if (!base_t::read(pXML))
		return false;

	pXML->GetChildXmlValByName(&m_iCost, "iCost");
	pXML->GetChildXmlValByName(&m_bIsPassive, "bIsPassive");
	pXML->GetChildXmlValByName(&m_bIsTwoPhases, "bIsTwoPhases");
	pXML->GetChildXmlValByName(&m_bTargetsCity, "bTargetsCity");
	pXML->GetChildXmlValByName(&m_bSelectPlot, "bSelectPlot");

	pXML->SetInfoIDFromChildXmlVal(m_iTechPrereq, "TechPrereq");

	pXML->GetChildXmlValByName(&m_iVisibilityLevel, "iVisibilityLevel");
	pXML->GetChildXmlValByName(&m_bInvestigateCity, "bInvestigateCity");
	pXML->GetChildXmlValByName(&m_bSeeDemographics, "bSeeDemographics");
	pXML->GetChildXmlValByName(&m_bNoActiveMissions, "bNoActiveMissions");
	pXML->GetChildXmlValByName(&m_bSeeResearch, "bSeeResearch");

	pXML->GetChildXmlValByName(&m_bDestroyImprovement, "bDestroyImprovement");
	pXML->GetChildXmlValByName(&m_iDestroyBuildingCostFactor, "iDestroyBuildingCostFactor");
	pXML->GetChildXmlValByName(&m_iDestroyUnitCostFactor, "iDestroyUnitCostFactor");
	pXML->GetChildXmlValByName(&m_iDestroyProjectCostFactor, "iDestroyProjectCostFactor");
	pXML->GetChildXmlValByName(&m_iDestroyProductionCostFactor, "iDestroyProductionCostFactor");
	pXML->GetChildXmlValByName(&m_iBuyUnitCostFactor, "iBuyUnitCostFactor");
	pXML->GetChildXmlValByName(&m_iBuyCityCostFactor, "iBuyCityCostFactor");
	pXML->GetChildXmlValByName(&m_iStolenGoldPercent, "iStealTreasuryTypes");
	pXML->GetChildXmlValByName(&m_iCityInsertCultureAmountFactor, "iCityInsertCultureAmountFactor");
	pXML->GetChildXmlValByName(&m_iCityInsertCultureCostFactor, "iCityInsertCultureCostFactor");
	pXML->GetChildXmlValByName(&m_iCityPoisonWaterCounter, "iCityPoisonWaterCounter");
	pXML->GetChildXmlValByName(&m_iCityUnhappinessCounter, "iCityUnhappinessCounter");
	pXML->GetChildXmlValByName(&m_iCityRevoltCounter, "iCityRevoltCounter");
	pXML->GetChildXmlValByName(&m_iBuyTechCostFactor, "iBuyTechCostFactor");
	pXML->GetChildXmlValByName(&m_iSwitchCivicCostFactor, "iSwitchCivicCostFactor");
	pXML->GetChildXmlValByName(&m_iSwitchReligionCostFactor, "iSwitchReligionCostFactor");
	pXML->GetChildXmlValByName(&m_iPlayerAnarchyCounter, "iPlayerAnarchyCounter");
	pXML->GetChildXmlValByName(&m_iCounterespionageNumTurns, "iCounterespionageNumTurns");
	pXML->GetChildXmlValByName(&m_iCounterespionageMod, "iCounterespionageMod");
	pXML->GetChildXmlValByName(&m_iDifficultyMod, "iDifficultyMod");
	pXML->GetChildXmlValByName(&m_bReturnToCapital, "bReturnToCapital"); // advc.103

	return true;
}
