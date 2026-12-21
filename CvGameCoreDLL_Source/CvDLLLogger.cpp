// advc: New class; see CvDLLLogger.h.

#include "CvGameCoreDLL.h"
#include "CvGame.h"
#include "CvPlayer.h"
#include "CvCity.h"
#include "CvUnit.h"
#include "CvSelectionGroup.h"
#include "CvSelectionGroupAI.h"
#include "CvUnitAI.h"
#include "CvTeamAI.h"
#include "CvInfo_Build.h"
#include "CvPlotGroup.h"
#include "LinkedListTraversal.h"
// <advc.mapstat>
#include "CvMap.h"
#include "CvArea.h"
#include "CvInfo_Terrain.h"
// </advc.mapstat>
#include "AgentIterator.h" // advc.tsl
#include <algorithm>
#include <cstring>
#include <vector>

struct AIUnitMixEntry
{
	int m_iUnitType;
	int m_iCategory;
	int m_iUnitAI;
};

static bool AIUnitMixEntryLess(AIUnitMixEntry const& kLeft,
	AIUnitMixEntry const& kRight)
{
	if (kLeft.m_iUnitType != kRight.m_iUnitType)
		return kLeft.m_iUnitType < kRight.m_iUnitType;
	return kLeft.m_iUnitAI < kRight.m_iUnitAI;
}

static bool AIUnitMixEntrySame(AIUnitMixEntry const& kLeft,
	AIUnitMixEntry const& kRight)
{
	return (kLeft.m_iUnitType == kRight.m_iUnitType &&
		kLeft.m_iUnitAI == kRight.m_iUnitAI);
}

static double AIPerfWallMilliseconds(unsigned __int64 uiTicks,
	unsigned __int64 uiFrequency)
{
	if (uiFrequency == 0)
		return 0.0;
	return 1000.0 * static_cast<double>(uiTicks) /
			static_cast<double>(uiFrequency);
}

static double AIPerfCpuMilliseconds(unsigned __int64 uiTicks)
{
	return static_cast<double>(uiTicks) / 10000.0;
}

CvDLLLogger::CvDLLLogger(bool bEnabled, bool bRandEnabled)
	: m_uiAIPerfFrequency(0), m_bAIPerfLogInitialized(false),
	m_bAIUnitMixLogInitialized(false),
	m_iUnitOrderTraceDepth(0), m_bEnabled(bEnabled), m_bRandEnabled(bRandEnabled)
{
	LARGE_INTEGER liFrequency;
	if (QueryPerformanceFrequency(&liFrequency))
		m_uiAIPerfFrequency = liFrequency.QuadPart;
	m_szAIPerfLogFile[0] = '\0';
	m_szAIUnitMixLogFile[0] = '\0';
	std::memset(m_aAIPerfTurn, 0, sizeof(m_aAIPerfTurn));
}

void CvDLLLogger::initAIPerfLog()
{
	if (m_bAIPerfLogInitialized)
		return;
	SYSTEMTIME kTime;
	GetLocalTime(&kTime);
	std::sprintf(m_szAIPerfLogFile,
			"AIPerf_%04d%02d%02d_%02d%02d%02d_%03d.csv",
			kTime.wYear, kTime.wMonth, kTime.wDay, kTime.wHour,
			kTime.wMinute, kTime.wSecond, kTime.wMilliseconds);
	gDLL->logMsg(m_szAIPerfLogFile,
			"game_turn,elapsed_turns,player_id,civilization_id,leader_id,cities,units,selection_groups,active_window_wall_ms,active_window_cpu_ms,turn_total_wall_ms,turn_total_cpu_ms,do_turn_ms,do_turn_units_ms,ai_turn_pre_ms,ai_turn_pre_calls,ai_units_pre_ms,ai_units_pre_calls,ai_units_post_ms,ai_units_post_calls,ai_turn_post_ms,ai_turn_post_calls,found_values_ms,found_values_calls,resource_capacity_cache_ms,resource_capacity_cache_calls,selection_group_ai_update_ms,selection_group_ai_update_calls,unit_ai_update_ms,unit_ai_update_calls,power_up_ai_ms,power_up_ai_calls,composition_snapshot_ms,composition_snapshot_calls,ai_autoplay,autorun\n",
			false, false);
	m_bAIPerfLogInitialized = true;
}

void CvDLLLogger::initAIUnitMixLog()
{
	if (m_bAIUnitMixLogInitialized)
		return;
	SYSTEMTIME kTime;
	GetLocalTime(&kTime);
	std::sprintf(m_szAIUnitMixLogFile,
			"AIUnitMix_%04d%02d%02d_%02d%02d%02d_%03d.csv",
			kTime.wYear, kTime.wMonth, kTime.wDay, kTime.wHour,
			kTime.wMinute, kTime.wSecond, kTime.wMilliseconds);
	gDLL->logMsg(m_szAIUnitMixLogFile,
			"record_kind,game_turn,elapsed_turns,player_id,civilization_id,leader_id,city_id,city_x,city_y,plot_group_id,unit_type,unit_type_id,category_id,unit_ai_role_id,unit_count,recruit_tier,recruit_sources,recruit_available\n",
			false, false);
	m_bAIUnitMixLogInitialized = true;
}

unsigned __int64 CvDLLLogger::getAIPerfCpuTicks() const
{
	FILETIME ftCreation, ftExit, ftKernel, ftUser;
	if (!GetThreadTimes(GetCurrentThread(), &ftCreation, &ftExit,
			&ftKernel, &ftUser))
		return 0;
	ULARGE_INTEGER uiKernel, uiUser;
	uiKernel.LowPart = ftKernel.dwLowDateTime;
	uiKernel.HighPart = ftKernel.dwHighDateTime;
	uiUser.LowPart = ftUser.dwLowDateTime;
	uiUser.HighPart = ftUser.dwHighDateTime;
	return uiKernel.QuadPart + uiUser.QuadPart;
}

void CvDLLLogger::recordAIUnitMix(PlayerTypes ePlayer)
{
	if (ePlayer < 0 || ePlayer >= MAX_PLAYERS)
		return;
	CvGame const& kGame = GC.getGame();
	// A five-turn sample keeps the diagnostic's logging cost bounded.
	if (kGame.getGameTurn() % 5 != 0)
		return;
	AIPerfScope kPerfScope(*this, ePlayer, AI_PERF_COMPOSITION_SNAPSHOT);
	initAIUnitMixLog();
	CvPlayer const& kPlayer = GET_PLAYER(ePlayer);
	std::vector<AIUnitMixEntry> aUnitMix;
	int iUnitIter = 0;
	for (CvUnit* pUnit = kPlayer.firstUnit(&iUnitIter); pUnit != NULL;
		pUnit = kPlayer.nextUnit(&iUnitIter))
	{
		AIUnitMixEntry kEntry;
		kEntry.m_iUnitType = (int)pUnit->getUnitType();
		kEntry.m_iCategory = (int)pUnit->getUnitCategoryType();
		kEntry.m_iUnitAI = (int)pUnit->AI_getUnitAIType();
		aUnitMix.push_back(kEntry);
	}
	std::sort(aUnitMix.begin(), aUnitMix.end(), AIUnitMixEntryLess);
	for (int iFirst = 0; iFirst < (int)aUnitMix.size();)
	{
		int iEnd = iFirst + 1;
		while (iEnd < (int)aUnitMix.size() &&
			AIUnitMixEntrySame(aUnitMix[iFirst], aUnitMix[iEnd]))
		{
			++iEnd;
		}
		char szOut[512];
		TCHAR const* szUnitType =
				GC.getUnitInfo((UnitTypes)aUnitMix[iFirst].m_iUnitType).getType();
		if (szUnitType == NULL)
			szUnitType = "UNKNOWN_UNIT_TYPE";
		std::sprintf(szOut,
				"UNIT,%d,%d,%d,%d,%d,-1,-1,-1,-1,%s,%d,%d,%d,%d,-1,-1,-1\n",
				kGame.getGameTurn(), kGame.getElapsedGameTurns(), (int)ePlayer,
				(int)kPlayer.getCivilizationType(), (int)kPlayer.getLeaderType(),
				szUnitType, aUnitMix[iFirst].m_iUnitType,
				aUnitMix[iFirst].m_iCategory, aUnitMix[iFirst].m_iUnitAI,
				iEnd - iFirst);
		gDLL->logMsg(m_szAIUnitMixLogFile, szOut, false, false);
		iFirst = iEnd;
	}
	int iCityIter = 0;
	for (CvCity* pCity = kPlayer.firstCity(&iCityIter); pCity != NULL;
		pCity = kPlayer.nextCity(&iCityIter))
	{
		CvPlotGroup* pGroup = pCity->plotGroup(ePlayer);
		int const iPlotGroup = (pGroup == NULL ? -1 : pGroup->getID());
		for (int iTier = 0; iTier < 3; ++iTier)
		{
			char szOut[256];
			std::sprintf(szOut,
					"RECRUIT,%d,%d,%d,%d,%d,%d,%d,%d,%d,,,,,0,%d,%d,%d\n",
					kGame.getGameTurn(), kGame.getElapsedGameTurns(),
					(int)ePlayer, (int)kPlayer.getCivilizationType(),
					(int)kPlayer.getLeaderType(), pCity->getID(),
					pCity->getX(), pCity->getY(), iPlotGroup, iTier,
					pCity->getResurrectionManpowerSourceCount(iTier),
					pCity->getResurrectionManpowerAvailable(iTier));
			gDLL->logMsg(m_szAIUnitMixLogFile, szOut, false, false);
		}
	}
}

void CvDLLLogger::beginAIPerfTurn(PlayerTypes ePlayer, bool bAIControlled)
{
	if (!bAIControlled || ePlayer < 0 || ePlayer >= MAX_PLAYERS ||
		m_uiAIPerfFrequency == 0)
		return;
	AIPerfTurnStats& kTurn = m_aAIPerfTurn[ePlayer];
	if (kTurn.m_bActive)
		endAIPerfTurn(ePlayer);
	std::memset(&kTurn, 0, sizeof(kTurn));
	LARGE_INTEGER liNow;
	if (!QueryPerformanceCounter(&liNow))
		return;
	kTurn.m_bActive = true;
	kTurn.m_uiStartTicks = liNow.QuadPart;
	kTurn.m_uiStartCpuTicks = getAIPerfCpuTicks();
	initAIPerfLog();
}

void CvDLLLogger::markAIPerfActiveWindowEnd(PlayerTypes ePlayer)
{
	if (ePlayer < 0 || ePlayer >= MAX_PLAYERS)
		return;
	AIPerfTurnStats& kTurn = m_aAIPerfTurn[ePlayer];
	if (!kTurn.m_bActive || kTurn.m_bActiveWindowCaptured)
		return;
	LARGE_INTEGER liNow;
	if (QueryPerformanceCounter(&liNow))
	{
		kTurn.m_uiActiveWindowEndTicks = liNow.QuadPart;
		kTurn.m_uiActiveWindowEndCpuTicks = getAIPerfCpuTicks();
		kTurn.m_bActiveWindowCaptured = true;
	}
}

void CvDLLLogger::endAIPerfTurn(PlayerTypes ePlayer)
{
	if (ePlayer < 0 || ePlayer >= MAX_PLAYERS)
		return;
	AIPerfTurnStats& kTurn = m_aAIPerfTurn[ePlayer];
	if (!kTurn.m_bActive)
		return;
	recordAIUnitMix(ePlayer);
	LARGE_INTEGER liNow;
	if (!QueryPerformanceCounter(&liNow))
	{
		kTurn.m_bActive = false;
		return;
	}
	unsigned __int64 uiActiveEnd = kTurn.m_uiActiveWindowEndTicks;
	unsigned __int64 uiActiveCpuEnd = kTurn.m_uiActiveWindowEndCpuTicks;
	if (!kTurn.m_bActiveWindowCaptured)
	{
		uiActiveEnd = liNow.QuadPart;
		uiActiveCpuEnd = getAIPerfCpuTicks();
	}
	unsigned __int64 const uiEndCpu = getAIPerfCpuTicks();
	CvPlayer const& kPlayer = GET_PLAYER(ePlayer);
	CvGame const& kGame = GC.getGame();
	AIPerfPhaseStats const* pStats = kTurn.m_aPhase;
	char szOut[2048];
	std::sprintf(szOut,
			"%d,%d,%d,%d,%d,%d,%d,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f,"
			"%.3f,%d,%.3f,%d,%.3f,%d,%.3f,%d,%.3f,%d,%.3f,%d,"
			"%.3f,%d,%.3f,%d,%.3f,%d,%.3f,%d,%d,%d\n",
			kGame.getGameTurn(), kGame.getElapsedGameTurns(), (int)ePlayer,
			(int)kPlayer.getCivilizationType(), (int)kPlayer.getLeaderType(),
			kPlayer.getNumCities(), kPlayer.getNumUnits(),
			kPlayer.getNumSelectionGroups(),
			AIPerfWallMilliseconds(uiActiveEnd - kTurn.m_uiStartTicks,
					m_uiAIPerfFrequency),
			AIPerfCpuMilliseconds(uiActiveCpuEnd >= kTurn.m_uiStartCpuTicks ?
					uiActiveCpuEnd - kTurn.m_uiStartCpuTicks : 0),
			AIPerfWallMilliseconds(liNow.QuadPart - kTurn.m_uiStartTicks,
					m_uiAIPerfFrequency),
			AIPerfCpuMilliseconds(uiEndCpu >= kTurn.m_uiStartCpuTicks ?
					uiEndCpu - kTurn.m_uiStartCpuTicks : 0),
			AIPerfWallMilliseconds(pStats[AI_PERF_PLAYER_DO_TURN].m_uiElapsedTicks,
					m_uiAIPerfFrequency),
			AIPerfWallMilliseconds(pStats[AI_PERF_PLAYER_DO_TURN_UNITS].m_uiElapsedTicks,
					m_uiAIPerfFrequency),
			AIPerfWallMilliseconds(pStats[AI_PERF_AI_DO_TURN_PRE].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_AI_DO_TURN_PRE].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_AI_DO_TURN_UNITS_PRE].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_AI_DO_TURN_UNITS_PRE].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_AI_DO_TURN_UNITS_POST].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_AI_DO_TURN_UNITS_POST].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_AI_DO_TURN_POST].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_AI_DO_TURN_POST].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_FOUND_VALUES].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_FOUND_VALUES].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_RESOURCE_CAPACITY_CACHE].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_RESOURCE_CAPACITY_CACHE].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_SELECTION_GROUP_UPDATE].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_SELECTION_GROUP_UPDATE].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_UNIT_AI_UPDATE].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_UNIT_AI_UPDATE].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_POWER_UP_AI].m_uiElapsedTicks,
					m_uiAIPerfFrequency), pStats[AI_PERF_POWER_UP_AI].m_iCalls,
			AIPerfWallMilliseconds(pStats[AI_PERF_COMPOSITION_SNAPSHOT].m_uiElapsedTicks,
					m_uiAIPerfFrequency),
			pStats[AI_PERF_COMPOSITION_SNAPSHOT].m_iCalls,
			kGame.getAIAutoPlay(), gDLL->GetAutorun() ? 1 : 0);
	gDLL->logMsg(m_szAIPerfLogFile, szOut, false, false);
	kTurn.m_bActive = false;
}

bool CvDLLLogger::startAIPerfScope(PlayerTypes ePlayer, AIPerfPhase ePhase,
	unsigned __int64& uiStartTicks)
{
	if (ePlayer < 0 || ePlayer >= MAX_PLAYERS ||
		ePhase >= AI_PERF_NUM_PHASES || !m_aAIPerfTurn[ePlayer].m_bActive)
		return false;
	LARGE_INTEGER liNow;
	if (!QueryPerformanceCounter(&liNow))
		return false;
	uiStartTicks = liNow.QuadPart;
	return true;
}

void CvDLLLogger::recordAIPerfScope(PlayerTypes ePlayer, AIPerfPhase ePhase,
	unsigned __int64 uiStartTicks)
{
	if (ePlayer < 0 || ePlayer >= MAX_PLAYERS ||
		ePhase >= AI_PERF_NUM_PHASES || !m_aAIPerfTurn[ePlayer].m_bActive)
		return;
	LARGE_INTEGER liNow;
	if (!QueryPerformanceCounter(&liNow))
		return;
	unsigned __int64 const uiNowTicks =
			static_cast<unsigned __int64>(liNow.QuadPart);
	if (uiNowTicks < uiStartTicks)
		return;
	AIPerfPhaseStats& kStats = m_aAIPerfTurn[ePlayer].m_aPhase[ePhase];
	kStats.m_uiElapsedTicks += uiNowTicks - uiStartTicks;
	++kStats.m_iCalls;
}

CvDLLLogger::AIPerfScope::AIPerfScope(CvDLLLogger& kLogger,
	PlayerTypes ePlayer, AIPerfPhase ePhase)
: m_pLogger(NULL), m_ePlayer(ePlayer), m_ePhase(ePhase), m_uiStartTicks(0)
{
	if (kLogger.startAIPerfScope(ePlayer, ePhase, m_uiStartTicks))
		m_pLogger = &kLogger;
}

CvDLLLogger::AIPerfScope::~AIPerfScope()
{
	if (m_pLogger != NULL)
		m_pLogger->recordAIPerfScope(m_ePlayer, m_ePhase, m_uiStartTicks);
}

// Cut from CvRandom::getInt
void CvDLLLogger::logRandomNumber(const TCHAR* szMsg, unsigned short usNum,
	unsigned int uiSeed, int iData1, int iData2,
	CvString const* pszFileName) // advc.007b
{
	FAssert(isEnabledRand()); // Caller should handle this, for performance reasons.
	if (szMsg == NULL)
		return;
	int const iTurnSlice = GC.getGame().getTurnSlice();
	if (iTurnSlice <= 0)
		return;
	TCHAR szOut[1024];
	// <advc.007>
	CvString szData;
	if (iData1 > MIN_INT)
	{
		if(iData2 == MIN_INT)
			szData.Format(" (%d)", iData1);
		else szData.Format(" (%d, %d)", iData1, iData2);
	}
	bool bNetworkMP = GC.getGame().isNetworkMultiPlayer();
	/*  Don't show iTurnSlice in singleplayer b/c that makes it harder to
		compare log files. */
	int iOn = iTurnSlice;
	if (!bNetworkMP)
		iOn = GC.getGame().getGameTurn(); // (any more useful info to put here?)
	// The second and last %s are new
	std::sprintf(szOut, "Rand = %u / %hu (%s%s) on %s%d\n", uiSeed, usNum,
			szMsg, szData.c_str(), bNetworkMP ? "" : "t", iOn);
	// <advc.007b>
	if (pszFileName != NULL)
		gDLL->logMsg(pszFileName->c_str(), szOut, false, false);
	else // </advc.007b>
	if (GC.getDefineBOOL(CvGlobals::PER_PLAYER_MESSAGE_CONTROL_LOG) && bNetworkMP)
	{
		CvString logName = CvString::format("MPLog%d.log",
				(int)GC.getGame().getActivePlayer());
		gDLL->logMsg(logName.c_str(), szOut, false, false);
	}
	else // </advc.007>
		gDLL->messageControlLog(szOut);
}

// Cut from CvPlayer::setTurnActive
void CvDLLLogger::logTurnActive(PlayerTypes ePlayer)
{
	if (!isEnabled()) // || gDLL->getChtLvl() <= 0) // advc.007
		return;
	TCHAR szOut[1024];
	std::sprintf(szOut, "Player %d Turn ON\n", ePlayer);
	gDLL->messageControlLog(szOut);
}

// Cut from CvCity::init
void CvDLLLogger::logCityBuilt(CvCity const& kCity)
{
	if (!isEnabled()) //|| gDLL->getChtLvl() <= 0) // advc.007
		return;
	TCHAR szOut[1024];
	std::sprintf(szOut, "Player %d City %d built at %d:%d\n", kCity.getOwner(),
			kCity.getID(), kCity.getX(), kCity.getY());
	gDLL->messageControlLog(szOut);
}

// Cut from CvUnit::setCombatUnit
void CvDLLLogger::logCombat(CvUnit const& kAttacker, CvUnit const& kDefender)
{
	if (!isEnabled()) //|| gDLL->getChtLvl() <= 0) // advc.007
		return;
	char szOut[1024];
	std::sprintf( szOut, "*** KOMBAT!\n     ATTACKER: Player %d Unit %d (%S's %S), CombatStrength=%d\n"
		"     DEFENDER: Player %d Unit %d (%S's %S), CombatStrength=%d\n",
			kAttacker.getOwner(), kAttacker.getID(), GET_PLAYER(kAttacker.getOwner()).getName(), kAttacker.getName().GetCString(), kAttacker.currCombatStr(NULL, NULL),
			kDefender.getOwner(), kDefender.getID(), GET_PLAYER(kDefender.getOwner()).getName(), kDefender.getName().GetCString(), kDefender.currCombatStr(kDefender.plot(), &kAttacker));
	gDLL->messageControlLog(szOut);
}

// <fttwr.unitloopdiag>
// Scope order logging to the final unit updates immediately before the loop watchdog.
bool CvDLLLogger::beginUnitOrderTrace(CvSelectionGroup const& kGroup,
	int iAttempt)
{
	if (m_iUnitOrderTraceDepth >= UNIT_ORDER_TRACE_MAX_DEPTH)
		return false;
	if (kGroup.AI().AI_getHeadUnit() == NULL)
		return false;
	UnitOrderTraceContext& kContext =
			m_aUnitOrderTrace[m_iUnitOrderTraceDepth++];
	kContext.iGroupID = kGroup.getID();
	kContext.iOwner = kGroup.getOwner();
	kContext.iAttempt = iAttempt;
	return true;
}

void CvDLLLogger::endUnitOrderTrace(bool bPushed)
{
	if (bPushed && m_iUnitOrderTraceDepth > 0)
		m_iUnitOrderTraceDepth--;
}

void CvDLLLogger::logUnitMissionPush(CvSelectionGroup const& kGroup,
	MissionTypes eMission, int iData1, int iData2, MovementFlags eFlags,
	bool bAppend, bool bManual, MissionAITypes eMissionAI,
	CvPlot const* pMissionAIPlot, CvUnit const* pMissionAIUnit,
	bool bModified)
{
	if (m_iUnitOrderTraceDepth <= 0)
		return;
	UnitOrderTraceContext const& kContext =
			m_aUnitOrderTrace[m_iUnitOrderTraceDepth - 1];
	if (kContext.iGroupID != kGroup.getID() ||
		kContext.iOwner != (int)kGroup.getOwner())
		return;
	CvUnitAI const* pUnit = kGroup.AI().AI_getHeadUnit();
	if (pUnit == NULL)
		return;
	CvPlot const* pPlot = pUnit->plot();
	int iBuild = -1;
	int iBuildCanBuild = -1;
	if (eMission == MISSION_BUILD &&
		pUnit->AI_getUnitAIType() == UNITAI_WORKER)
	{
		iBuild = iData1;
		if (pPlot != NULL && iBuild >= 0 && iBuild < GC.getNumBuildInfos())
			iBuildCanBuild = pUnit->canBuild(*pPlot,
				(BuildTypes)iBuild, false, false);
	}
	CvPlayer const& kOwner = GET_PLAYER(kGroup.getOwner());
	char szOut[1024];
	std::sprintf(szOut,
			"  unit-order attempt=%d turn=%d slice=%d owner=%d group=%d unit=%d type=%d ai=%d from=%d,%d moves=%d activity=%d mission=%d data=%d,%d flags=%d append=%d manual=%d modified=%d missionAI=%d target=%d,%d targetUnit=%d currentBuild=%d buildId=%d buildCanBuild=%d gold=%d queueBefore=%d\n",
			kContext.iAttempt, GC.getGame().getGameTurn(),
			GC.getGame().getTurnSlice(), (int)kGroup.getOwner(),
			kGroup.getID(), pUnit->getID(), (int)pUnit->getUnitType(),
			(int)pUnit->AI_getUnitAIType(), pUnit->getX(), pUnit->getY(),
			pUnit->movesLeft(), (int)kGroup.getActivityType(),
			(int)eMission, iData1, iData2,
			(int)eFlags, (int)bAppend, (int)bManual, (int)bModified,
			(int)eMissionAI,
			(pMissionAIPlot != NULL ? pMissionAIPlot->getX() : -1),
			(pMissionAIPlot != NULL ? pMissionAIPlot->getY() : -1),
			(pMissionAIUnit != NULL ? pMissionAIUnit->getID() : -1),
			(int)pUnit->getBuildType(), iBuild, iBuildCanBuild,
			kOwner.getGold(), kGroup.getLengthMissionQueue());
	gDLL->logMsg("UnitStuck.log", szOut, false, false);
	if (isEnabled())
		gDLL->messageControlLog(szOut);
}

// Record the final unit AI-update steps before the loop watchdog fires.
void CvDLLLogger::logUnitStuckStep(CvSelectionGroup const& kGroup,
	int iAttempt, int iMaxAttempts, bool bAfterAIUpdate, bool bShouldAbort)
{
	CvUnitAI const* pUnit = kGroup.AI().AI_getHeadUnit();
	if (pUnit == NULL)
		return;

	CvSelectionGroupAI const& kAIGroup = kGroup.AI();
	CvPlot const* pMissionAIPlot = kAIGroup.AI_getMissionAIPlot();
	CLLNode<MissionData>* pMissionNode = kGroup.headMissionQueueNode();
	int iQueuedMissionType = (pMissionNode != NULL ?
			(int)pMissionNode->m_data.eMissionType : -1);
	int iQueuedMissionData1 = (pMissionNode != NULL ?
			pMissionNode->m_data.iData1 : -1);
	int iQueuedMissionData2 = (pMissionNode != NULL ?
			pMissionNode->m_data.iData2 : -1);
	CvPlayer const& kOwner = GET_PLAYER(kGroup.getOwner());
	char szOut[1024];
	std::sprintf(szOut,
			"  unit-loop step turn=%d slice=%d attempt=%d/%d stage=%s result=%d owner=%d group=%d unit=%d type=%d ai=%d at=%d,%d moves=%d canMove=%d activity=%d build=%d missionAI=%d target=%d,%d queued=%d firstMission=%d,%d,%d gold=%d\n",
			GC.getGame().getGameTurn(), GC.getGame().getTurnSlice(),
			iAttempt, iMaxAttempts, (bAfterAIUpdate ? "after" : "before"),
			(bAfterAIUpdate ? (int)bShouldAbort : -1),
			(int)kGroup.getOwner(), kGroup.getID(),
			pUnit->getID(), (int)pUnit->getUnitType(),
			(int)pUnit->AI_getUnitAIType(), pUnit->getX(), pUnit->getY(),
			pUnit->movesLeft(), pUnit->canMove(),
			(int)kGroup.getActivityType(), (int)pUnit->getBuildType(),
			(pMissionAIPlot != NULL ? pMissionAIPlot->getX() : -1),
			(pMissionAIPlot != NULL ? pMissionAIPlot->getY() : -1),
			kGroup.getLengthMissionQueue(), iQueuedMissionType,
			iQueuedMissionData1, iQueuedMissionData2, kOwner.getGold());
	gDLL->logMsg("UnitStuck.log", szOut, false, false);
	if (isEnabled())
		gDLL->messageControlLog(szOut);
}
// </fttwr.unitloopdiag>

// Cut from CvSelectionGroupAI::AI_update
void CvDLLLogger::logUnitStuck(CvSelectionGroup const& kGroup,
	int iAttempts, int iMaxAttempts)
{
	char szOut[1024];
	CvSelectionGroupAI const& kAIGroup = kGroup.AI();
	CvPlot const* pMissionAIPlot = kAIGroup.AI_getMissionAIPlot();
	CvUnitAI const* pMissionAIUnit = kAIGroup.AI_getMissionAIUnit();
	int const iMissionQueueLength = kGroup.getLengthMissionQueue();
	std::sprintf(szOut,
			"Unit stuck in loop: turn=%d slice=%d owner=%d (%S) group=%d units=%d plot=%d,%d activity=%d attempts=%d/%d\n",
			GC.getGame().getGameTurn(), GC.getGame().getTurnSlice(),
			(int)kGroup.getOwner(), GET_PLAYER(kGroup.getOwner()).getName(),
			kGroup.getID(), kGroup.getNumUnits(),
			kGroup.getX(), kGroup.getY(), (int)kGroup.getActivityType(),
			iAttempts, iMaxAttempts);
	gDLL->logMsg("UnitStuck.log", szOut, false, false);
	if (isEnabled())
		gDLL->messageControlLog(szOut);
	std::sprintf(szOut,
			"  group AI: missionAI=%d targetPlot=%d,%d targetUnit=%d owner=%d at=%d,%d queuedMissions=%d\n",
			(int)kAIGroup.AI_getMissionAIType(),
			(pMissionAIPlot != NULL ? pMissionAIPlot->getX() : -1),
			(pMissionAIPlot != NULL ? pMissionAIPlot->getY() : -1),
			(pMissionAIUnit != NULL ? pMissionAIUnit->getID() : -1),
			(pMissionAIUnit != NULL ? (int)pMissionAIUnit->getOwner() : -1),
			(pMissionAIUnit != NULL ? pMissionAIUnit->getX() : -1),
			(pMissionAIUnit != NULL ? pMissionAIUnit->getY() : -1),
			iMissionQueueLength);
	gDLL->logMsg("UnitStuck.log", szOut, false, false);
	if (isEnabled())
		gDLL->messageControlLog(szOut);

	// Keep this diagnostic bounded if a malformed queue is unexpectedly large.
	int const iMaxLoggedMissions = 12;
	int iMissionIndex = 0;
	for (CLLNode<MissionData>* pMissionNode = kGroup.headMissionQueueNode();
		pMissionNode != NULL && iMissionIndex < iMaxLoggedMissions;
		pMissionNode = kGroup.nextMissionQueueNode(pMissionNode), iMissionIndex++)
	{
		MissionData const& kMission = pMissionNode->m_data;
		int const iBuild = (kMission.eMissionType == MISSION_BUILD ?
			kMission.iData1 : -1);
		std::sprintf(szOut,
				"  queued[%d] mission=%d data=%d,%d flags=%d pushTurn=%d modified=%d build=%d\n",
			iMissionIndex, (int)kMission.eMissionType,
				kMission.iData1, kMission.iData2, (int)kMission.eFlags,
			kMission.iPushTurn, (int)kMission.bModified, iBuild);
		gDLL->logMsg("UnitStuck.log", szOut, false, false);
		if (isEnabled())
			gDLL->messageControlLog(szOut);
	}
	if (iMissionQueueLength > iMaxLoggedMissions)
	{
		std::sprintf(szOut, "  queued missions truncated: logged=%d total=%d\n",
				iMaxLoggedMissions, iMissionQueueLength);
		gDLL->logMsg("UnitStuck.log", szOut, false, false);
		if (isEnabled())
			gDLL->messageControlLog(szOut);
	}

	FOR_EACH_UNIT_IN(pUnit, kGroup)
	{
		std::sprintf(szOut,
				"  unit=%d type=%d ai=%d at=%d,%d moves=%d/%d canMove=%d damage=%d name=%S\n",
				pUnit->getID(), (int)pUnit->getUnitType(),
				(int)pUnit->AI_getUnitAIType(),
				pUnit->getX(), pUnit->getY(), pUnit->movesLeft(),
				pUnit->maxMoves(), pUnit->canMove(), pUnit->getDamage(),
				pUnit->getName().GetCString());
		gDLL->logMsg("UnitStuck.log", szOut, false, false);
		if (isEnabled())
			gDLL->messageControlLog(szOut);
	}

	// <fttwr.workerbuilddiag> Capture build gates only when a worker trips the
	// stuck-group assert; this does not influence worker decisions.
	CvUnitAI const* pWorker = kAIGroup.AI_getHeadUnit();
	if (pWorker != NULL && pWorker->AI_getUnitAIType() == UNITAI_WORKER &&
		kAIGroup.AI_getMissionAIType() == MISSIONAI_BUILD && pMissionAIPlot != NULL)
	{
		CvPlayer const& kOwner = GET_PLAYER(kGroup.getOwner());
		CvTeamAI const& kTeam = GET_TEAM(kOwner.getTeam());
		std::sprintf(szOut,
				"  worker-build target=(%d,%d) ownerGold=%d plotOwner=%d feature=%d improvement=%d route=%d\n",
				pMissionAIPlot->getX(), pMissionAIPlot->getY(), kOwner.getGold(),
				(int)pMissionAIPlot->getOwner(), (int)pMissionAIPlot->getFeatureType(),
				(int)pMissionAIPlot->getImprovementType(),
				(int)pMissionAIPlot->getRouteType());
		gDLL->logMsg("UnitStuck.log", szOut, false, false);
		if (isEnabled())
			gDLL->messageControlLog(szOut);

		int iBuildsLogged = 0;
		int const iMaxBuildsLogged = 64;
		FOR_EACH_ENUM(Build)
		{
			CvBuildInfo const& kBuild = GC.getInfo(eLoopBuild);
			if (!pWorker->getUnitInfo().getBuilds(eLoopBuild))
				continue;
			if (iBuildsLogged >= iMaxBuildsLogged)
			{
				std::sprintf(szOut,
						"  worker build candidates truncated at %d\n", iMaxBuildsLogged);
				gDLL->logMsg("UnitStuck.log", szOut, false, false);
				if (isEnabled())
					gDLL->messageControlLog(szOut);
				break;
			}
			iBuildsLogged++;

			TechTypes const eBuildTech = kBuild.getTechPrereq();
			bool const bBuildTech = eBuildTech == NO_TECH ||
				kTeam.isHasTech(eBuildTech);
			ImprovementTypes const eImprovement = kBuild.getImprovement();
			TechTypes eImprovementTech = NO_TECH;
			if (eImprovement != NO_IMPROVEMENT)
			{
				eImprovementTech = GC.getInfo(eImprovement).getPrereqTech();
			}
			bool const bImprovementTech = eImprovementTech == NO_TECH ||
				kTeam.isHasTech(eImprovementTech);
			TechTypes eFeatureTech = NO_TECH;
			bool bFeatureTech = true;
			if (pMissionAIPlot->isFeature())
			{
				eFeatureTech = kBuild.getFeatureTech(
						pMissionAIPlot->getFeatureType());
				bFeatureTech = kTeam.isHasTech(eFeatureTech);
			}

			bool const bPlotAllows = pMissionAIPlot->canBuild(eLoopBuild,
					kOwner.getID(), false, false);
			bool const bCivic = pWorker->isCivicPrereqMet();
			bool const bDomain = pWorker->isValidDomainForAction(*pMissionAIPlot);
			int const iCost = kOwner.getBuildCost(*pMissionAIPlot, eLoopBuild);
			int const iGold = std::max(0, kOwner.getGold());
			bool const bGold = iGold >= iCost;
			bool const bUnitCanBuild = pWorker->canBuild(*pMissionAIPlot,
					eLoopBuild, false, false);
			std::sprintf(szOut,
					"  worker buildId=%d supported=1 plot=%d civic=%d domain=%d buildTechId=%d buildTechOK=%d improvementId=%d improvementTechId=%d improvementTechOK=%d featureTechId=%d featureTechOK=%d gold=%d/%d affordable=%d progress=%d canBuild=%d\n",
					(int)eLoopBuild, bPlotAllows, bCivic, bDomain,
					(int)eBuildTech, bBuildTech, (int)eImprovement,
					(int)eImprovementTech, bImprovementTech,
					(int)eFeatureTech, bFeatureTech, iGold,
					iCost, bGold, pMissionAIPlot->getBuildProgress(eLoopBuild),
					bUnitCanBuild);
			gDLL->logMsg("UnitStuck.log", szOut, false, false);
			if (isEnabled())
				gDLL->messageControlLog(szOut);
		}
	}
	// </fttwr.workerbuilddiag>
}

// <advc.mapstat>
// Don't really want to include sstream in the header. Hence free functions.
namespace
{
void appendPercentage(std::ostringstream& os, char const* szLabel, int iAbsolute, int iTotal)
{
	FAssert(iAbsolute <= iTotal);
	if (iAbsolute <= 0)
		return;
	os.precision(1);
	os << szLabel << ": " << std::fixed << (100 * iAbsolute / (float)iTotal) <<
			"%% (" << iAbsolute << ")\n";
}

void appendPercentage(std::ostringstream& os, wchar const* szLabel, int iAbsolute, int iTotal)
{
	CvWString szWide(szLabel);
	CvString szNarrow(szWide);
	appendPercentage(os, szNarrow.c_str(), iAbsolute, iTotal);
}
}

void CvDLLLogger::logMapStats(bool bAfterNormalization)
{
	if (!isEnabled() || !GC.getDefineBOOL("LOG_MAP_STATS"))
		return;
	std::ostringstream out;
	out << "\nMap stats";
	if (bAfterNormalization)
		out << " after normalization";
	out << ":\n\n";
	/*  As for map settings - will have to go to the Victory screen
		and maybe take a screenshot. */
	std::vector<int> plotTypeCounts;
	plotTypeCounts.resize(NUM_PLOT_TYPES);
	std::vector<int> landTerrainCounts;
	landTerrainCounts.resize(GC.getNumTerrainInfos());
	std::vector<int> waterTerrainCounts;
	waterTerrainCounts.resize(GC.getNumTerrainInfos());
	std::vector<int> landFeatureCounts;
	landFeatureCounts.resize(GC.getNumFeatureInfos());
	std::vector<int> waterFeatureCounts;
	waterFeatureCounts.resize(GC.getNumFeatureInfos());
	std::vector<int> landResourceCounts;
	landResourceCounts.resize(GC.getNumBonusInfos());
	std::vector<int> waterResourceCounts;
	waterResourceCounts.resize(GC.getNumBonusInfos());
	int iRiverPlots = 0;
	int iResourceTotal = 0;
	CvMap const& kMap = GC.getMap();
	for (int i = 0; i < kMap.numPlots(); i++)
	{
		CvPlot const& kPlot = kMap.getPlotByIndex(i);
		plotTypeCounts[kPlot.getPlotType()]++;
		BonusTypes eBonus = kPlot.getBonusType();
		if (eBonus != NO_BONUS)
			iResourceTotal++;
		if (kPlot.isWater())
		{
			waterTerrainCounts[kPlot.getTerrainType()]++;
			waterFeatureCounts[kPlot.getFeatureType()]++;
			if (eBonus != NO_BONUS)
				waterResourceCounts[eBonus]++;
		}
		else
		{
			landTerrainCounts[kPlot.getTerrainType()]++;
			landFeatureCounts[kPlot.getFeatureType()]++;
			if (eBonus != NO_BONUS)
				landResourceCounts[eBonus]++;
			if (kPlot.isRiver())
				iRiverPlots++;
		}
	}
	int iTotal = kMap.numPlots();
	out << "Total tile count: " << iTotal << " (" << kMap.getGridWidth()
			<< "x" << kMap.getGridHeight() << ")\n";
	int iWater = plotTypeCounts[PLOT_OCEAN];
	int iLand = iTotal - iWater;
	FAssert(iLand > 0);
	appendPercentage(out, "Land", iLand, iTotal);
	float fResourcesPerPlayer = iResourceTotal / (float)GC.getGame().getCivPlayersEverAlive();
	out.precision(2);
	out << "Resource total: " << iResourceTotal << " (" << std::fixed << fResourcesPerPlayer <<
			" per player)\n";
	for (int iPass = 0; iPass < 2; iPass++)
	{
		bool const bWater = (iPass == 1);
		out << (bWater ? "Water" : "Land") << " breakdown:\n";
		if (!bWater)
		{
			appendPercentage(out, "Hills", plotTypeCounts[PLOT_HILLS], iLand);
			appendPercentage(out, "Peak", plotTypeCounts[PLOT_PEAK], iLand);
		}
		int iTiles = (bWater ? iWater : iLand);
		std::vector<int>& terrainCounts = (bWater ? waterTerrainCounts : landTerrainCounts);
		std::vector<int>& featureCounts = (bWater ? waterFeatureCounts : landFeatureCounts);
		std::vector<int>& resourceCounts = (bWater ? waterResourceCounts : landResourceCounts);
		for (size_t i = 0; i < terrainCounts.size(); i++)
		{
			CvTerrainInfo const& kTerrain = GC.getInfo((TerrainTypes)i);
			appendPercentage(out, kTerrain.getDescription(), terrainCounts[i], iTiles);
		}
		for (size_t i = 0; i < featureCounts.size(); i++)
		{
			CvFeatureInfo const& kFeature = GC.getInfo((FeatureTypes)i);
			appendPercentage(out, kFeature.getDescription(), featureCounts[i], iTiles);
		}
		int iResources = 0;
		for (size_t i = 0; i < resourceCounts.size(); i++)
			iResources += resourceCounts[i];
		out << "Resources: " << iResources << "\n";
		for (size_t i = 0; i < resourceCounts.size(); i++)
		{
			if (resourceCounts[i] <= 0)
				continue;
			CvBonusInfo const& kBonus = GC.getInfo((BonusTypes)i);
			CvWString szWide(kBonus.getDescription());
			CvString szNarrow(szWide);
			out << szNarrow.c_str() << ": " << resourceCounts[i] << "\n";
		}
	}
	appendPercentage(out, "River plots", iRiverPlots, iLand);
	std::vector<int> majorLandmassSizes;
	int iIslands = 0;
	int iLargeIslands = 0;
	int iContinents = 0;
	FOR_EACH_AREA(pArea)
	{
		if (pArea->isWater())
			continue;
		int iSize = pArea->getNumTiles();
		if (iSize >= NUM_CITY_PLOTS)
		{
			majorLandmassSizes.push_back(iSize);
			if (iSize >= 3 * NUM_CITY_PLOTS)
				iContinents++;
			else iLargeIslands++;
		}
		else iIslands++;
	}
	out << "Continents: " << iContinents << ", large islands: " << iLargeIslands <<
			", islands: " << iIslands << "\n";
	std::sort(majorLandmassSizes.rbegin(), majorLandmassSizes.rend());
	if (!majorLandmassSizes.empty())
		out << "Major landmass sizes:\n";
	for (size_t i = 0; i < majorLandmassSizes.size(); i++)
	{
		out << majorLandmassSizes[i];
		if (i + 1 < majorLandmassSizes.size())
			out << ", ";
	}
	out << std::endl;
	gDLL->messageControlLog(const_cast<char*>(out.str().c_str()));
} // </advc.mapstat>

// advc.tsl:
void CvDLLLogger::logCivLeaders()
{
	if (!isEnabled())
		return;
	CvWString szCivNames;
	bool bFirst = true;
	for (PlayerIter<CIV_ALIVE> it; it.hasNext(); ++it)
	{
		setListHelp(szCivNames, L"\nCiv leaders on map: ",
				GC.getInfo(it->getLeaderType()).getDescription(),
				L", ", bFirst);
	}
	szCivNames.append(NEWLINE);
	gDLL->messageControlLog(const_cast<char*>(CvString(szCivNames).c_str()));
}
