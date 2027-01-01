from CvPythonExtensions import *
import CvUtil
import ScreenInput
import CvScreenEnums
gc = CyGlobalContext()

# Lower bound for the scan range, even when the current XML/DLL assignments
# use fewer glyph IDs. Raise this to inspect additional atlas character slots.
MIN_FONT_DISPLAY_MAX_ID = 1023

# Keep the DLL's semantic symbol names associated with their actual IDs.
# Several entries are assigned to non-contiguous atlas slots.
FONT_SYMBOL_NAMES = (
	(FontSymbols.HAPPY_CHAR, "HAPPY_CHAR"),
	(FontSymbols.UNHAPPY_CHAR, "UNHAPPY_CHAR"),
	(FontSymbols.HEALTHY_CHAR, "HEALTHY_CHAR"),
	(FontSymbols.UNHEALTHY_CHAR, "UNHEALTHY_CHAR"),
	(FontSymbols.BULLET_CHAR, "BULLET_CHAR"),
	(FontSymbols.STRENGTH_CHAR, "STRENGTH_CHAR"),
	(FontSymbols.MOVES_CHAR, "MOVES_CHAR"),
	(FontSymbols.RELIGION_CHAR, "RELIGION_CHAR"),
	(FontSymbols.STAR_CHAR, "STAR_CHAR"),
	(FontSymbols.SILVER_STAR_CHAR, "SILVER_STAR_CHAR"),
	(FontSymbols.TRADE_CHAR, "TRADE_CHAR"),
	(FontSymbols.DEFENSE_CHAR, "DEFENSE_CHAR"),
	(FontSymbols.GREAT_PEOPLE_CHAR, "GREAT_PEOPLE_CHAR"),
	(FontSymbols.BAD_GOLD_CHAR, "BAD_GOLD_CHAR"),
	(FontSymbols.BAD_FOOD_CHAR, "BAD_FOOD_CHAR (hunger)"),
	(FontSymbols.EATEN_FOOD_CHAR, "EATEN_FOOD_CHAR"),
	(FontSymbols.GOLDEN_AGE_CHAR, "GOLDEN_AGE_CHAR"),
	(FontSymbols.ANGRY_POP_CHAR, "ANGRY_POP_CHAR"),
	(FontSymbols.OPEN_BORDERS_CHAR, "OPEN_BORDERS_CHAR"),
	(FontSymbols.DEFENSIVE_PACT_CHAR, "DEFENSIVE_PACT_CHAR"),
	(FontSymbols.MAP_CHAR, "MAP_CHAR"),
	(FontSymbols.OCCUPATION_CHAR, "OCCUPATION_CHAR"),
	(FontSymbols.POWER_CHAR, "POWER_CHAR"),
	(FontSymbols.CITIZEN_CHAR, "CITIZEN_CHAR"),
	(FontSymbols.GREAT_GENERAL_CHAR, "GREAT_GENERAL_CHAR"),
	(FontSymbols.AIRPORT_CHAR, "AIRPORT_CHAR"),
	(FontSymbols.WORST_ATTITUDE_CHAR, "WORST_ATTITUDE_CHAR"),
)

# advc.gfd: Main class of Nightinggale's GameFont Display component
class GameFontDisplay:
	def __init__(self):
		return

	def interfaceScreen(self):
		screen = CyGInterfaceScreen("GameFontDisplayScreen", CvScreenEnums.GAMEFONT_DISPLAY_SCREEN)

		nScreenWidth = screen.getXResolution()
		nScreenHeight = screen.getYResolution()

		screen.addPanel( "MainBG", u"", u"", True, False, -10, -10, screen.getXResolution() + 20, screen.getYResolution() + 20, PanelStyles.PANEL_STYLE_MAIN )
		screen.showScreen(PopupStates.POPUPSTATE_IMMEDIATE, False)

		szTableName = "GameFontTable"

		nTableWidth = 56 * 4 + 500 + 20
		nTableHeight = nScreenHeight
		iButtonSize = 20

		screen.addTableControlGFC(szTableName, 5, ((nScreenWidth - nTableWidth) / 2) + 10, 0, nTableWidth, nTableHeight, True, False, iButtonSize, iButtonSize, TableStyles.TABLE_STYLE_STANDARD )
		screen.setTableColumnHeader( szTableName, 0, "<font=2>ID</font>", 56)
		screen.setTableColumnHeader( szTableName, 1, "<font=2>Small</font>", 56)
		screen.setTableColumnHeader( szTableName, 2, "<font=2>Big</font>", 56)
		screen.setTableColumnHeader( szTableName, 3, "<font=2>Button</font>", 56)
		screen.setTableColumnHeader( szTableName, 4, "<font=2>Type</font>", 500)

		# Find the highest glyph actually assigned by the running DLL. Older code
		# assumed the symbols lived at 8193+, which makes an empty range when the
		# Fallout atlas/runtime assigns them low IDs (e.g. the 112/113 entries).
		iMaxID = 0
		for iSymbol, szName in FONT_SYMBOL_NAMES:
			iMaxID = max(iMaxID, CyGame().getSymbolID(iSymbol))
		for iLoopIndex in range(YieldTypes.NUM_YIELD_TYPES):
			iMaxID = max(iMaxID, gc.getYieldInfo(iLoopIndex).getChar())
		for iLoopIndex in range(CommerceTypes.NUM_COMMERCE_TYPES):
			iMaxID = max(iMaxID, gc.getCommerceInfo(iLoopIndex).getChar())
		for iLoopIndex in range(gc.getNumReligionInfos()):
			infoPointer = gc.getReligionInfo(iLoopIndex)
			iMaxID = max(iMaxID, infoPointer.getChar(), infoPointer.getHolyCityChar())
		for iLoopIndex in range(gc.getNumCorporationInfos()):
			infoPointer = gc.getCorporationInfo(iLoopIndex)
			iMaxID = max(iMaxID, infoPointer.getChar(), infoPointer.getHeadquarterChar())
		for iLoopIndex in range(gc.getNumBonusInfos()):
			iMaxID = max(iMaxID, gc.getBonusInfo(iLoopIndex).getChar())
		# Include unassigned low-ID atlas slots for manual inspection.
		iMaxID = max(iMaxID, MIN_FONT_DISPLAY_MAX_ID)
		# Preserve the base glyph range and the extended Unicode block, without
		# iterating through the unused gap between them.
		if iMaxID > 8192:
			aIDs = range(281) + range(8193, iMaxID + 1)
		else:
			aIDs = range(iMaxID + 1)
		for iLine in range(len(aIDs)):
			iID = aIDs[iLine]
			screen.appendTableRow(szTableName)
			# Generic-symbol rows have no matching bonus/religion button, so give
			# every row an explicit height instead of relying on table defaults.
			screen.setTableRowHeight(szTableName, iLine, iButtonSize)
			screen.setTableInt(szTableName, 0, iLine , "<font=2>" + unicode(iID) + "</font>", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY )
			screen.setTableInt(szTableName, 1, iLine , "<font=2>" + (u" %c" %  (iID)) + "</font>", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY )
			screen.setTableInt(szTableName, 2, iLine , "<font=4>" + (u" %c" %  (iID)) + "</font>", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY )

			infoPointer = self.getInfoPointerFromGameFont(iID)

			if infoPointer != None:
				if isinstance(infoPointer, str):
					screen.setTableInt(szTableName, 4, iLine , "<font=2>" + infoPointer + "</font>", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY )
				else:
					szButton = infoPointer.getButton()
					if szButton != "" and szButton != "Art/Interface/Buttons/Buildings/BombShelters.dds":
						screen.setTableRowHeight(szTableName, iLine, iButtonSize)
						screen.setTableText(szTableName, 3, iLine, "", szButton, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY);
					screen.setTableInt(szTableName, 4, iLine , "<font=2>" + infoPointer.getType() + "</font>", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY )



	def getInfoPointerFromGameFont(self, iIndex):
		for iLoopIndex in range(gc.getNumReligionInfos()):
			infoPointer = gc.getReligionInfo(iLoopIndex)
			if infoPointer.getChar() == iIndex:
				return infoPointer

		for iLoopIndex in range(gc.getNumCorporationInfos()):
			infoPointer = gc.getCorporationInfo(iLoopIndex)
			if infoPointer.getChar() == iIndex:
				return infoPointer

		for iLoopIndex in range(gc.getNumBonusInfos()):
			infoPointer = gc.getBonusInfo(iLoopIndex)
			if infoPointer.getChar() == iIndex:
				return infoPointer
		# advc.002f: BULL symbols and WORST_ATTITUDE_CHAR
		for iSymbol, szName in FONT_SYMBOL_NAMES:
			if iIndex == CyGame().getSymbolID(iSymbol):
				return szName

		return None

	def handleInput (self, inputClass):
		return 0

	def update(self, fDelta):
		return 1
