#pragma once

#ifndef FTTWR_CAPACITY_CONTRACT_H
#define FTTWR_CAPACITY_CONTRACT_H

// FTTWR-DLL-ACB-001: shared AdvCiv contract identifiers.  These values are
// intentionally stable, bounded, and deterministic for save/multiplayer
// compatibility; resource identities resolve through XML BonusTypes.
// XML-declared capacity costs are deliberately bounded in the first generic
// schema.  The bound keeps the native unit/lease ABI simple while allowing a
// unit to consume several independent resource ledgers.
enum
{
	FTTWR_PROJECT_FAMILY_NONE = -1,
	FTTWR_PROJECT_FAMILY_ORDINARY = 0,
	FTTWR_PROJECT_FAMILY_EXCEPTIONAL = 1,
	FTTWR_PROJECT_FAMILY_ROBOT = 2,
	FTTWR_PROJECT_FAMILY_MUTANT_FEV = 3,
	FTTWR_PROJECT_FAMILY_REVIEW = 4,
	FTTWR_RECRUIT_TIER_NONE = 0,
	FTTWR_RECRUIT_TIER_BASIC = 1,
	FTTWR_RECRUIT_TIER_ELITE = 2,
	// Keep the historical value/name as an alias: queue entries and cached unit
	// info persist this identity.  Logical order is Recruit, Veteran, Elite.
	FTTWR_RECRUIT_TIER_ADVANCED = FTTWR_RECRUIT_TIER_ELITE,
	FTTWR_RECRUIT_TIER_VETERAN = 3,
	FTTWRP1_MAX_CAPACITY_COSTS = 4,
	FTTWRP1_MAX_BUILDING_BONUS_GRANTS = 4,
	FTTWRP1_MAX_POWERUP_UNITCOMBATS = 8,
	FTTWRP1_MAX_POWERUP_THRESHOLDS = 16,
	FTTWRP1_MAX_POWERUP_PRIORITIES = 32,
	// Building output rules use the same XML-resolved bonus identities as
	// unit capacity costs.  Keep the first candidate bounded and cache-safe;
	// adding a new resource does not require a new native enum entry.
	FTTWRP1_LEGACY_MAX_BONUS_OUTPUTS = 8,
	FTTWRP1_MAX_BONUS_OUTPUTS = 16,
	FTTWR_BONUS_OUTPUT_NONE = 0,
	FTTWR_BONUS_OUTPUT_UNIT_EXPERIENCE = 1,
	// ResourceCapacity output channels are encoded in the existing output-type
	// integer so the XML-cache record remains append-free and save-compatible
	// with the first candidate.  The low values are reserved for legacy/native
	// channels; typed yield/commerce channels occupy disjoint ranges.
	RESOURCE_CAPACITY_OUTPUT_YIELD_BASE = 1000,
	RESOURCE_CAPACITY_OUTPUT_COMMERCE_BASE = 2000,
	RESOURCE_CAPACITY_OUTPUT_INDEX_LIMIT = 100,
	FTTWR_UNIT_INFO_SAVE_FLAG = 0x00000001,
	FTTWR_BUILDING_INFO_SAVE_FLAG = 0x00000001,
	// Optional compatibility maps are appended only when this bit is present;
	// caches written before the compatibility port remain readable.
	FTTWR_BUILDING_INFO_COMPATIBILITY_FLAG = 0x00000002,
	// The normalized output array carries an explicit scope.  This bit marks
	// caches written after legacy XML was folded into that single array.
	RESOURCE_CAPACITY_OUTPUT_SCOPE_SAVE_FLAG = 0x00000004,
	// Later cache records widen the scoped output array from eight to sixteen;
	// old records retain their eight-slot layout and remain readable.
	RESOURCE_CAPACITY_OUTPUT_SIZE_SAVE_FLAG = 0x00001000,
	CIVIC_PREREQ_INFO_SAVE_FLAG = 0x00000008,
	// Appended CivicInfo specialist health/happiness maps are present only when
	// this bit is set, so caches written before the extension remain readable.
	CIVIC_SPECIALIST_OUTPUT_INFO_SAVE_FLAG = 0x00002000,
	// Civic specialist experience maps are a separate append so earlier civic
	// output caches remain readable without consuming an XP-map payload.
	CIVIC_SPECIALIST_EXPERIENCE_INFO_SAVE_FLAG = 0x00008000,
	// Civic improvement-pillage Gold is appended only when this bit is present,
	// keeping older XML-info caches readable with a zero default.
	CIVIC_IMPROVEMENT_PILLAGE_GOLD_INFO_SAVE_FLAG = 0x00100000,
	// Civic unit-combat strength modifiers are appended only when this bit is
	// present, preserving older XML-info caches.
	CIVIC_UNIT_COMBAT_STRENGTH_INFO_SAVE_FLAG = 0x04000000,
	// The non-capital placement restriction is appended to building-info caches
	// so older records continue to load with the default (not restricted) rule.
	BUILDING_NON_CAPITAL_INFO_SAVE_FLAG = 0x00010000,
	// The capital-only placement restriction is appended to building-info
	// caches so older records continue to load with the unrestricted default.
	BUILDING_CAPITAL_ONLY_INFO_SAVE_FLAG = 0x00080000,
	// Optional extra direct building resource grants are appended only when this
	// flag is present, preserving compatibility with earlier XML-info caches.
	BUILDING_FREE_BONUS_GRANTS_INFO_SAVE_FLAG = 0x00020000,
	// A civic-gated bonus grant may stay off while an alternative civic
	// keeps the building constructible; older caches default to no gate.
	BUILDING_FREE_BONUS_GRANT_CIVIC_SAVE_FLAG = 0x00200000,
	// Power Up building categories, threshold schedule, and Gold multiplier are
	// appended only when this flag is present, preserving older XML caches.
	BUILDING_POWERUP_INFO_SAVE_FLAG = 0x00400000,
	// Promotion-priority lists are appended separately so building-info caches
	// written before the AI configuration remain readable.
	BUILDING_POWERUP_PRIORITY_SAVE_FLAG = 0x00800000,
	// Power Up civic gates, threshold increment, and curated promotion pool are
	// appended separately to preserve older building-info cache layouts.
	BUILDING_POWERUP_CONFIG_SAVE_FLAG = 0x02000000,
	// City-local specialist changes are appended only when this bit is present,
	// keeping older building XML-cache records readable.
	BUILDING_LOCAL_SPECIALIST_OUTPUT_INFO_SAVE_FLAG = 0x01000000,
	// Extra independent unit building-prerequisite OR groups are appended only
	// when this bit is present, keeping older XML-info caches readable.
	UNIT_OR_BUILDING_CLASS_GROUPS_INFO_SAVE_FLAG = 0x00040000,
	// Vault settlement metadata is appended to unit/building XML caches only
	// when this bit is present, preserving compatibility with older caches.
	VAULT_PREREQ_INFO_SAVE_FLAG = 0x00000010,
	// Building political-authority/religion founding metadata is appended only
	// when this bit is present, preserving compatibility with older caches.
	FOUND_RELIGION_INFO_SAVE_FLAG = 0x00000020,
	// Building workable-radius metadata is appended only when this bit is
	// present, preserving compatibility with older XML-info caches.
	WORKABLE_RADIUS_INFO_SAVE_FLAG = 0x00000040,
	// Building culture-flip-resistance metadata is appended only when the bit
	// is present, preserving compatibility with older XML-info caches.
	CULTURE_FLIP_RESISTANCE_INFO_SAVE_FLAG = 0x00000080,
	// Promotion-level air/ranged/collateral ceiling metadata is appended only
	// when this bit is present, preserving compatibility with older XML-info
	// caches.
	PROMOTION_COMBAT_LIMIT_INFO_SAVE_FLAG = 0x00000100,
	// The ranged-strength percentage modifier is a later optional append to the
	// promotion record; older combat-limit caches therefore remain readable.
	PROMOTION_RANGED_STRENGTH_PERCENT_INFO_SAVE_FLAG = 0x00000200,
	// Promotion KeepFeatureBuilds entries are appended as deferred BuildType
	// names, preserving compatibility with caches written before that mechanic.
	PROMOTION_BUILD_LEAVE_FEATURE_INFO_SAVE_FLAG = 0x00000400,
	// The generic ranged-range promotion modifier is appended to promotion
	// cache records only when this bit is present.
	PROMOTION_RANGED_COMBAT_RANGE_INFO_SAVE_FLAG = 0x00004000,
	// Building ResourceCapacity costs are appended to building-info caches
	// only when this bit is present; older XML caches receive zero-cost defaults.
	BUILDING_RESOURCE_CAPACITY_COST_INFO_SAVE_FLAG = 0x00000800,
	CIVILIZATION_VAULT_INFO_SAVE_FLAG = 0x00000010
};

// Unit-info caches append optional fields only when their bit is present.  A
// cache written before population capacity existed therefore remains readable
// and receives the neutral zero-cost default.
enum
{
	FTTWR_UNIT_INFO_POPULATION_FLAG = 0x00000002,
	FTTWR_UNIT_INFO_RANGED_LIMIT_FLAG = 0x00000004,
	// Join-city population fields are appended only when this bit is present,
	// so older unit-info XML caches receive the neutral defaults.
	FTTWR_UNIT_INFO_JOIN_CITY_POPULATION_FLAG = 0x00000008,
	// ResourceCapacityCosts can be permanently consumed on successful training
	// instead of becoming a lease owned by the resulting unit.
	FTTWR_UNIT_INFO_RESOURCE_CONSUMPTION_FLAG = 0x00000020,
	// The optional medical aura radius is appended to unit-info caches only when
	// present, so older XML caches retain the zero-radius default.
	FTTWR_UNIT_INFO_HEALING_AURA_RADIUS_FLAG = 0x00000040,
	// Reusable command/experience aura parameters are appended to unit caches.
	FTTWR_UNIT_INFO_COMMAND_AURA_FLAG = 0x00000080,
	FTTWR_UNIT_INFO_GANGSTER_PURGE_CHANCE_FLAG = 0x00000100,
	FTTWR_UNIT_INFO_GARRISON_HAPPINESS_FLAG = 0x00000200,
	// Optional unit-level reduction to Gold costs for field builds.
	FTTWR_UNIT_INFO_BUILD_GOLD_COST_MODIFIER_FLAG = 0x00000400,
	// Optional local building XP bonus for a specific trained unit type.
	FTTWR_UNIT_INFO_TRAINING_EXPERIENCE_FLAG = 0x00000800,
	// Promotion healing-radius changes are appended only when this bit is set.
	PROMOTION_HEALING_AURA_RADIUS_INFO_SAVE_FLAG = 0x00008000,
	// Command/experience aura promotion modifiers are appended only when set.
	PROMOTION_COMMAND_AURA_INFO_SAVE_FLAG = 0x00010000,
	// Optional purge chance promotion modifiers are appended only when this bit
	// is present, preserving older promotion-info cache records.
	PROMOTION_GANGSTER_PURGE_CHANCE_INFO_SAVE_FLAG = 0x00020000,
	PROMOTION_GARRISON_HAPPINESS_INFO_SAVE_FLAG = 0x00040000,
	// Optional promotion-level reduction to Gold costs for field builds.
	PROMOTION_BUILD_GOLD_COST_MODIFIER_INFO_SAVE_FLAG = 0x00080000
};

// Convert the stable saved tier identity to the player-facing hierarchy.
// Do not renumber the identities: tier 2 is the former Advanced/Elite ledger,
// while tier 3 is Veteran.
inline int FTTWRRecruitTierRank(int iTier)
{
	if (iTier == FTTWR_RECRUIT_TIER_BASIC)
		return 1;
	if (iTier == FTTWR_RECRUIT_TIER_VETERAN)
		return 2;
	if (iTier == FTTWR_RECRUIT_TIER_ELITE)
		return 3;
	return 0;
}

inline int FTTWRRecruitTierAtRank(int iRank)
{
	if (iRank == 1)
		return FTTWR_RECRUIT_TIER_BASIC;
	if (iRank == 2)
		return FTTWR_RECRUIT_TIER_VETERAN;
	if (iRank == 3)
		return FTTWR_RECRUIT_TIER_ELITE;
	return FTTWR_RECRUIT_TIER_NONE;
}

// Public mechanic-named aliases for output channels.  The FTTWR-prefixed
// values above are retained only as binary/source provenance for the staged
// candidate; XML and UI code should use ResourceCapacity names.
enum
{
	RESOURCE_CAPACITY_OUTPUT_NONE = FTTWR_BONUS_OUTPUT_NONE,
	RESOURCE_CAPACITY_OUTPUT_UNIT_EXPERIENCE = FTTWR_BONUS_OUTPUT_UNIT_EXPERIENCE,
	RESOURCE_CAPACITY_OUTPUT_HEALTH = 2,
	RESOURCE_CAPACITY_OUTPUT_HAPPINESS = 3,
	RESOURCE_CAPACITY_OUTPUT_DOMAIN_NONE = 0,
	RESOURCE_CAPACITY_OUTPUT_DOMAIN_UNIT_EXPERIENCE = 1,
	RESOURCE_CAPACITY_OUTPUT_DOMAIN_YIELD = 2,
	RESOURCE_CAPACITY_OUTPUT_DOMAIN_COMMERCE = 3,
	RESOURCE_CAPACITY_OUTPUT_DOMAIN_HEALTH = 4,
	RESOURCE_CAPACITY_OUTPUT_DOMAIN_HAPPINESS = 5,
	// Scope is part of the generic output rule, not a mod-specific field.
	// CITY preserves the normal connected/available-copy behavior; VICINITY
	// preserves the legacy nearby-bonus behavior without consuming a copy.
	RESOURCE_CAPACITY_OUTPUT_SCOPE_CITY = 0,
	RESOURCE_CAPACITY_OUTPUT_SCOPE_VICINITY = 1
};

// These helpers intentionally use only integer ranges so this contract can be
// included by the XML-info classes before the generated enum-count macros are
// available.  The decoded index is the native YieldTypes or CommerceTypes
// value for the corresponding domain.
inline int resourceCapacityOutputDomain(int iOutputType)
{
	if (iOutputType == RESOURCE_CAPACITY_OUTPUT_UNIT_EXPERIENCE)
		return RESOURCE_CAPACITY_OUTPUT_DOMAIN_UNIT_EXPERIENCE;
	if (iOutputType == RESOURCE_CAPACITY_OUTPUT_HEALTH)
		return RESOURCE_CAPACITY_OUTPUT_DOMAIN_HEALTH;
	if (iOutputType == RESOURCE_CAPACITY_OUTPUT_HAPPINESS)
		return RESOURCE_CAPACITY_OUTPUT_DOMAIN_HAPPINESS;
	if (iOutputType >= RESOURCE_CAPACITY_OUTPUT_YIELD_BASE &&
		iOutputType < RESOURCE_CAPACITY_OUTPUT_YIELD_BASE +
		RESOURCE_CAPACITY_OUTPUT_INDEX_LIMIT)
		return RESOURCE_CAPACITY_OUTPUT_DOMAIN_YIELD;
	if (iOutputType >= RESOURCE_CAPACITY_OUTPUT_COMMERCE_BASE &&
		iOutputType < RESOURCE_CAPACITY_OUTPUT_COMMERCE_BASE +
		RESOURCE_CAPACITY_OUTPUT_INDEX_LIMIT)
		return RESOURCE_CAPACITY_OUTPUT_DOMAIN_COMMERCE;
	return RESOURCE_CAPACITY_OUTPUT_DOMAIN_NONE;
}

inline int resourceCapacityOutputIndex(int iOutputType)
{
	if (resourceCapacityOutputDomain(iOutputType) ==
		RESOURCE_CAPACITY_OUTPUT_DOMAIN_YIELD)
		return iOutputType - RESOURCE_CAPACITY_OUTPUT_YIELD_BASE;
	if (resourceCapacityOutputDomain(iOutputType) ==
		RESOURCE_CAPACITY_OUTPUT_DOMAIN_COMMERCE)
		return iOutputType - RESOURCE_CAPACITY_OUTPUT_COMMERCE_BASE;
	return -1;
}

#endif
