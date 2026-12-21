#pragma once

#ifndef CV_DLL_LOGGER_H
#define CV_DLL_LOGGER_H

class CvSelectionGroup;

enum AIPerfPhase
{
	AI_PERF_PLAYER_DO_TURN = 0,
	AI_PERF_PLAYER_DO_TURN_UNITS,
	AI_PERF_AI_DO_TURN_PRE,
	AI_PERF_AI_DO_TURN_UNITS_PRE,
	AI_PERF_AI_DO_TURN_UNITS_POST,
	AI_PERF_AI_DO_TURN_POST,
	AI_PERF_FOUND_VALUES,
	AI_PERF_RESOURCE_CAPACITY_CACHE,
	AI_PERF_SELECTION_GROUP_UPDATE,
	AI_PERF_UNIT_AI_UPDATE,
	AI_PERF_POWER_UP_AI,
	AI_PERF_COMPOSITION_SNAPSHOT,
	AI_PERF_NUM_PHASES
};

/*  advc: New class. Encapsulates calls to messageControlLog (CvDLLUtilityIFaceBase).
	The log is enabled through "MessageLog" in CivilizationIV.ini. "LoggingEnabled"
	doesn't matter -- and this probably can't be changed b/c the DLL can't check if
	LoggingEnabled is set. (CvGlobals::m_bLogging only says whether MessageLog is set.) */
class CvDLLLogger : private boost::noncopyable
{
public:
	CvDLLLogger(bool bEnabled, bool bRandEnabled);
	void beginAIPerfTurn(PlayerTypes ePlayer, bool bAIControlled);
	void markAIPerfActiveWindowEnd(PlayerTypes ePlayer);
	void endAIPerfTurn(PlayerTypes ePlayer);
	class AIPerfScope
	{
	public:
		AIPerfScope(CvDLLLogger& kLogger, PlayerTypes ePlayer,
				AIPerfPhase ePhase);
		~AIPerfScope();
	private:
		AIPerfScope(AIPerfScope const&);
		CvDLLLogger* m_pLogger;
		PlayerTypes m_ePlayer;
		AIPerfPhase m_ePhase;
		unsigned __int64 m_uiStartTicks;
	};
	// Requires "RandLog" to be set in addition to "MessageLog"
	void logRandomNumber(const TCHAR* szMsg, unsigned short usNum, unsigned int uiSeed,
			int iData1, int iData2, /* advc.007b: */ CvString const* pszFileName = NULL);
	void logTurnActive(PlayerTypes ePlayer);
	void logCityBuilt(CvCity const& kCity);
	void logCombat(CvUnit const& kAttacker, CvUnit const& kDefender);
	void logUnitStuckStep(CvSelectionGroup const& kGroup, int iAttempt,
			int iMaxAttempts, bool bAfterAIUpdate, bool bShouldAbort);
	bool beginUnitOrderTrace(CvSelectionGroup const& kGroup, int iAttempt);
	void endUnitOrderTrace(bool bPushed);
	void logUnitMissionPush(CvSelectionGroup const& kGroup,
			MissionTypes eMission, int iData1, int iData2,
			MovementFlags eFlags, bool bAppend, bool bManual,
			MissionAITypes eMissionAI, CvPlot const* pMissionAIPlot,
			CvUnit const* pMissionAIUnit, bool bModified);
	void logUnitStuck(CvSelectionGroup const& kGroup, int iAttempts, int iMaxAttempts);
	void logMapStats(bool bAfterNormalization = false); // advc.mapstat
	void logCivLeaders(); // advc.tsl

private:
	struct AIPerfPhaseStats
	{
		unsigned __int64 m_uiElapsedTicks;
		int m_iCalls;
	};
	struct AIPerfTurnStats
	{
		bool m_bActive;
		bool m_bActiveWindowCaptured;
		unsigned __int64 m_uiStartTicks;
		unsigned __int64 m_uiActiveWindowEndTicks;
		unsigned __int64 m_uiStartCpuTicks;
		unsigned __int64 m_uiActiveWindowEndCpuTicks;
		AIPerfPhaseStats m_aPhase[AI_PERF_NUM_PHASES];
	};
	bool startAIPerfScope(PlayerTypes ePlayer, AIPerfPhase ePhase,
			unsigned __int64& uiStartTicks);
	void recordAIPerfScope(PlayerTypes ePlayer, AIPerfPhase ePhase,
			unsigned __int64 uiStartTicks);
	void initAIPerfLog();
	void initAIUnitMixLog();
	void recordAIUnitMix(PlayerTypes ePlayer);
	unsigned __int64 getAIPerfCpuTicks() const;
	unsigned __int64 m_uiAIPerfFrequency;
	bool m_bAIPerfLogInitialized;
	char m_szAIPerfLogFile[64];
	bool m_bAIUnitMixLogInitialized;
	char m_szAIUnitMixLogFile[64];
	AIPerfTurnStats m_aAIPerfTurn[MAX_PLAYERS];
	enum { UNIT_ORDER_TRACE_MAX_DEPTH = 8 };
	struct UnitOrderTraceContext
	{
		int iGroupID;
		int iOwner;
		int iAttempt;
	};
	UnitOrderTraceContext m_aUnitOrderTrace[UNIT_ORDER_TRACE_MAX_DEPTH];
	int m_iUnitOrderTraceDepth;
	bool m_bEnabled;
	bool m_bRandEnabled;

	/*	Generally, the public log... functions should handle the is-enabled checks,
		but, for CvRandom, I'd like to avoid the overhead of calling a non-inline
		function when the RandLog is disabled. */
	friend class CvRandom;

	bool isEnabled() const
	{
		return m_bEnabled;
	}
	bool isEnabledRand() const
	{
		return m_bRandEnabled;
	}
};

#endif
