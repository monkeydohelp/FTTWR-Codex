from CvPythonExtensions import *
import CvUtil
import ScreenInput
import CvScreenEnums
gc = CyGlobalContext()

class CvPediaUnitChart:
	def __init__(self, main):
		self.iGroup = -1
		self.top = main

	def placeAllUnitsChart(self):
		self.iGroup = -2
		self.top.iUnitChartGroup = self.iGroup
		self.placeUnitTable()

	def interfaceScreen(self, iGroup):
		self.iGroup = iGroup
		self.top.iUnitChartGroup = self.iGroup
		self.top.deleteAllWidgets()				
		screen = self.top.getScreen()
		if not screen.isActive():
			self.top.setPediaCommonWidgets()

		if self.iGroup == -1:
			szHeader = CyTranslator().getText("TXT_PEDIA_NON_COMBAT", ())
		elif self.iGroup == -2:
			szHeader = CyTranslator().getText("TXT_KEY_PEDIA_ALL_GROUPS", ())
		else:
			szHeader = gc.getUnitCombatInfo(self.iGroup).getDescription().upper()
		szHeader = u"<font=4b>" + self.top.color4 + CyTranslator().getText(self.top.sUnitCombatIcon, ()) + szHeader + " " + CyTranslator().getText(self.top.sUnitCombatIcon, ()) + "</color></font>"
		screen.setLabel(self.top.getNextWidgetName(), "Background", szHeader, CvUtil.FONT_CENTER_JUSTIFY, screen.getXResolution()/2, self.top.Y_TITLE, 0, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		
		screen.setText(self.top.getNextWidgetName(), "Background", self.top.MENU_TEXT, CvUtil.FONT_CENTER_JUSTIFY, screen.getXResolution()/2, screen.getYResolution() - 42, 0, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_PEDIA_MAIN, self.top.PLATYPEDIA_UNIT_GROUP, -1)
		self.placeUnitTable()
		self.placeLinks(self.top.iLastScreen == CvScreenEnums.PEDIA_UNIT_CHART and screen.isActive())
		self.top.iLastScreen = CvScreenEnums.PEDIA_UNIT_CHART
		
	def placeUnitTable(self, bCreateScrollWidgets=True):
		screen = self.top.getScreen()
		lColumns = self.getUnitChartColumns()
		iNameWidth = min(360, int(self.top.W_ITEMS_PANE * 0.28))
		iTableY = self.top.Y_ITEMS_PANE + 6
		iBarY = self.top.Y_ITEMS_PANE + self.top.H_ITEMS_PANE - 27
		iTableHeight = max(1, iBarY - iTableY - 7)
		iColumnStart, iColumnEnd, iMaxOffset = self.getColumnWindow(lColumns, iNameWidth)
		self.top.iUnitChartColumnOffset = iColumnStart
		# Avoid relying on the table's native HScroll, which is not rendered
		# consistently by this theme; page visible columns with the slider below.
		if self.top.szUnitChartTableName is None:
			self.top.szUnitChartTableName = self.top.getNextWidgetName()
		else:
			screen.deleteWidget(self.top.szUnitChartTableName)
		szTable = self.top.szUnitChartTableName
		screen.addTableControlGFC(szTable, iColumnEnd - iColumnStart + 1, self.top.X_ITEMS_PANE, iTableY, self.top.W_ITEMS_PANE, iTableHeight, True, False, 26, 26, TableStyles.TABLE_STYLE_STANDARD)
		screen.setStyle(szTable, "Table_StandardCiv_Style")
		screen.enableSort(szTable)
		screen.setTableColumnHeader(szTable, 0, "", iNameWidth)
		for iColumn in xrange(iColumnStart, iColumnEnd):
			screen.setTableColumnHeader(szTable, iColumn - iColumnStart + 1, lColumns[iColumn][1], lColumns[iColumn][2])
		if bCreateScrollWidgets and iMaxOffset > 0:
			self.placeColumnSlider(iMaxOffset, iBarY)

		for j in xrange(gc.getNumUnitInfos()):
			if gc.getDefineINT("CIVILOPEDIA_SHOW_ACTIVE_CIVS_ONLY") and CyGame().isFinalInitialized():
				if not CyGame().isUnitEverActive(j): continue
			UnitInfo = gc.getUnitInfo(j)
			if (self.iGroup == UnitInfo.getUnitCombatType() or self.iGroup == -2):
				if UnitInfo.getDomainType() == DomainTypes.DOMAIN_AIR:
					iStrength = UnitInfo.getAirCombat()
					iBomb = UnitInfo.getBombRate()
					iWithdrawal = UnitInfo.getEvasionProbability()
				else:
					iStrength = UnitInfo.getCombat()
					iBomb = UnitInfo.getBombardRate()
					iWithdrawal = UnitInfo.getWithdrawalProbability()
				
				if UnitInfo.getProductionCost() < 0:
					iCost = CyTranslator().getText("TXT_KEY_NON_APPLICABLE", ())
				else:
					iCost = UnitInfo.getProductionCost()
				iUnitCombat = UnitInfo.getUnitCombatType()
				if iUnitCombat < 0:
					sUnitCombat = CyTranslator().getText("TXT_PEDIA_NON_COMBAT", ())
				else:
					sUnitCombat = gc.getUnitCombatInfo(iUnitCombat).getDescription()
				sDomain = gc.getDomainInfo(UnitInfo.getDomainType()).getDescription()
				iRow = screen.appendTableRow(szTable)
				screen.setTableText(szTable, 0, iRow, u"<font=4>" + self.top.color3 + UnitInfo.getDescription() + u"</color></font>", UnitInfo.getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_UNIT, j, 1, CvUtil.FONT_LEFT_JUSTIFY)
				iRange = UnitInfo.getRangedCombatRange()
				if UnitInfo.getDomainType() == DomainTypes.DOMAIN_AIR:
					iRange = UnitInfo.getAirRange()
				if UnitInfo.hasRangedCombatCapability():
					iRangedLimit = UnitInfo.getRangedCombatLimit()
				else:
					iRangedLimit = CyTranslator().getText("TXT_KEY_NON_APPLICABLE", ())
				if UnitInfo.getRangedCombatCanCounterFire():
					sCounterFire = u"Yes"
				else:
					sCounterFire = u"No"
				dValues = {
					"class": sUnitCombat,
					"domain": sDomain,
					"strength": iStrength,
					"ranged": UnitInfo.getRangedCombatStrength(),
					"moves": UnitInfo.getMoves(),
					"cost": iCost,
					"range": iRange,
					"withdrawal": iWithdrawal,
					"bombard": iBomb,
					"collateral": UnitInfo.getCollateralDamage(),
					"collateralLimit": UnitInfo.getCollateralDamageLimit(),
					"collateralTargets": UnitInfo.getCollateralDamageMaxUnits(),
					"rangedLimit": iRangedLimit,
					"counterFire": sCounterFire,
					"firstStrikes": UnitInfo.getFirstStrikes(),
					"chanceFirstStrikes": UnitInfo.getChanceFirstStrikes(),
					"combatLimit": UnitInfo.getCombatLimit(),
					"interception": UnitInfo.getInterceptionProbability(),
					"cityAttack": UnitInfo.getCityAttackModifier(),
					"cityDefense": UnitInfo.getCityDefenseModifier()
				}
				for iColumn in xrange(iColumnStart, iColumnEnd):
					iValue = dValues[lColumns[iColumn][0]]
					sCellText = u"<font=4>" + self.top.color3 + unicode(iValue) + u"</color></font>"
					if isinstance(iValue, basestring):
						screen.setTableText(szTable, iColumn - iColumnStart + 1, iRow, sCellText, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
					else:
						screen.setTableInt(szTable, iColumn - iColumnStart + 1, iRow, sCellText, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)

	def getColumnWindow(self, lColumns, iNameWidth):
		iAvailableWidth = max(1, self.top.W_ITEMS_PANE - iNameWidth - 12)
		iMaxOffset = len(lColumns) - 1
		iUsedWidth = lColumns[iMaxOffset][2]
		while iMaxOffset > 0 and iUsedWidth + lColumns[iMaxOffset - 1][2] <= iAvailableWidth:
			iMaxOffset -= 1
			iUsedWidth += lColumns[iMaxOffset][2]
		iColumnStart = max(0, min(self.top.iUnitChartColumnOffset, iMaxOffset))
		iColumnEnd = iColumnStart
		iUsedWidth = 0
		while iColumnEnd < len(lColumns):
			iColumnWidth = lColumns[iColumnEnd][2]
			if iColumnEnd > iColumnStart and iUsedWidth + iColumnWidth > iAvailableWidth:
				break
			iUsedWidth += iColumnWidth
			iColumnEnd += 1
		return iColumnStart, iColumnEnd, iMaxOffset

	def placeColumnSlider(self, iMaxOffset, iBarY):
		screen = self.top.getScreen()
		iSliderX = self.top.X_ITEMS_PANE + 118
		iSliderWidth = max(1, self.top.W_ITEMS_PANE - 130)
		szLabel = self.top.getNextWidgetName()
		screen.setLabel(szLabel, "Background", u"<font=2>Scroll columns</font>", CvUtil.FONT_LEFT_JUSTIFY, self.top.X_ITEMS_PANE, iBarY + 3, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		self.top.szUnitChartSliderName = self.top.getNextWidgetName()
		screen.addSlider(self.top.szUnitChartSliderName, iSliderX, iBarY, iSliderWidth, 24, self.top.iUnitChartColumnOffset, 0, iMaxOffset, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
		screen.setStyle(self.top.szUnitChartSliderName, "GFC_Control_PediaChartSlider_Style")

	def getUnitChartColumns(self):
		return [
			("class", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_UNIT_CHART_CLASS", ()) + u"</font>", 230),
			("domain", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_DOMAIN", ()) + u"</font>", 160),
			("strength", u"%c" % CyGame().getSymbolID(FontSymbols.STRENGTH_CHAR), 95),
			("ranged", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_UNIT_CHART_RANGED", ()) + u"</font>", 115),
			("moves", u"%c" % CyGame().getSymbolID(FontSymbols.MOVES_CHAR), 95),
			("cost", u"%c" % gc.getYieldInfo(YieldTypes.YIELD_PRODUCTION).getChar(), 115),
			("range", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_AIR_RANGE", ()) + u"</font>", 105),
			("withdrawal", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_UNIT_CHART_WITHDRAW_EVADE", ()) + u"</font>", 190),
			("bombard", u"<font=3>" + CyTranslator().getText("TXT_KEY_MISSION_BOMBARD", ()) + u"</font>", 120),
			("collateral", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_COLLATERAL", ()) + u"</font>", 130),
			("collateralLimit", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_COLLATERAL_LIMIT", ()) + u"</font>", 170),
			("collateralTargets", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_COLLATERAL_TARGETS", ()) + u"</font>", 180),
			("rangedLimit", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_RANGED_LIMIT", ()) + u"</font>", 160),
			("counterFire", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_COUNTER_FIRE", ()) + u"</font>", 150),
			("firstStrikes", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_FIRST_STRIKES", ()) + u"</font>", 130),
			("chanceFirstStrikes", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_CHANCE_FIRST_STRIKES", ()) + u"</font>", 190),
			("combatLimit", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_COMBAT_LIMIT", ()) + u"</font>", 150),
			("interception", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_INTERCEPTION", ()) + u"</font>", 150),
			("cityAttack", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_CITY_ATTACK", ()) + u"</font>", 150),
			("cityDefense", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_CITY_DEFENSE", ()) + u"</font>", 150)
		]

	def placeLinks(self, bRedraw):
		screen = self.top.getScreen()
		if bRedraw:
			screen.show("PlatyTable")
			return
		screen.addTableControlGFC("PlatyTable", 1, self.top.X_PANEL, 55, self.top.W_PANEL, screen.getYResolution() - 110, False, False, 26, 26, TableStyles.TABLE_STYLE_STANDARD);
		screen.enableSelect("PlatyTable", True)
		screen.setTableColumnHeader("PlatyTable", 0, "", self.top.W_PANEL)

		iRow = screen.appendTableRow("PlatyTable")
		if self.iGroup == -2:
			screen.selectRow("PlatyTable", iRow, True)
		sText = "<font=4>" + self.top.color3 + CyTranslator().getText("TXT_KEY_PEDIA_ALL_GROUPS", ()) + "</font></color>"
		screen.setTableText("PlatyTable", 0, iRow, sText, ",Art/Interface/Buttons/Promotions/Combat5.dds,Art/Interface/Buttons/Warlords_Atlas_1.dds,5,10", WidgetTypes.WIDGET_PYTHON, 6781, -2, CvUtil.FONT_LEFT_JUSTIFY )
		iRow = screen.appendTableRow("PlatyTable")
		if self.iGroup == -1:
			screen.selectRow("PlatyTable", iRow, True)
		sText = "<font=4>" + self.top.color3 + CyTranslator().getText("TXT_PEDIA_NON_COMBAT", ()) + "</font></color>"
		screen.setTableText("PlatyTable", 0, iRow, sText, CyArtFileMgr().getInterfaceArtInfo("INTERFACE_BUTTONS_CANCEL").getPath(), WidgetTypes.WIDGET_PYTHON, 6781, -1, CvUtil.FONT_LEFT_JUSTIFY )

		listSorted = self.top.sortUnitGroups(0)
		self.top.placePediaLinks(listSorted, CyTranslator().getText(self.top.sUnitCombatIcon, ()), self.iGroup, WidgetTypes.WIDGET_PEDIA_JUMP_TO_UNIT_COMBAT, -1)

	def handleInput (self, inputClass):
		return 0
