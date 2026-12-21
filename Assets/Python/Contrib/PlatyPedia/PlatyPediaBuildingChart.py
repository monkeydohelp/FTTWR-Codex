from CvPythonExtensions import *
import CvUtil
import ScreenInput
gc = CyGlobalContext()

class CvPediaBuildingChart:
	def __init__(self, main):
		self.top = main

	def interfaceScreen(self):
		self.placeBuildingTable()

	def placeBuildingTable(self, bCreateScrollWidgets=True):
		screen = self.top.getScreen()
		lColumns = self.getBuildingChartColumns()
		iNameWidth = min(360, int(self.top.W_ITEMS_PANE * 0.28))
		iTableY = self.top.Y_ITEMS_PANE + 6
		iBarY = self.top.Y_ITEMS_PANE + self.top.H_ITEMS_PANE - 27
		iTableHeight = max(1, iBarY - iTableY - 7)
		iColumnStart, iColumnEnd, iMaxOffset = self.getColumnWindow(lColumns, iNameWidth)
		self.top.iBuildingChartColumnOffset = iColumnStart
		# Avoid relying on the table's native HScroll, which is not rendered
		# consistently by this theme; page visible columns with the slider below.
		if self.top.szBuildingChartTableName is None:
			self.top.szBuildingChartTableName = self.top.getNextWidgetName()
		else:
			screen.deleteWidget(self.top.szBuildingChartTableName)
		szTable = self.top.szBuildingChartTableName
		screen.addTableControlGFC(szTable, iColumnEnd - iColumnStart + 1, self.top.X_ITEMS_PANE, iTableY, self.top.W_ITEMS_PANE, iTableHeight, True, False, 30, 30, TableStyles.TABLE_STYLE_STANDARD)
		screen.setStyle(szTable, "Table_StandardCiv_Style")
		screen.enableSort(szTable)
		screen.setTableColumnHeader(szTable, 0, "", iNameWidth)
		for iColumn in xrange(iColumnStart, iColumnEnd):
			screen.setTableColumnHeader(szTable, iColumn - iColumnStart + 1, lColumns[iColumn][1], lColumns[iColumn][2])
		if bCreateScrollWidgets and iMaxOffset > 0:
			self.placeColumnSlider(iMaxOffset, iBarY)

		for i in xrange(gc.getNumBuildingInfos()):
			if gc.getDefineINT("CIVILOPEDIA_SHOW_ACTIVE_CIVS_ONLY") and CyGame().isFinalInitialized():
				if not CyGame().isBuildingEverActive(i): continue
			Info = gc.getBuildingInfo(i)
			if self.top.iSortBChart == 0:
				if not isNationalWonderClass(Info.getBuildingClassType()): continue
			elif self.top.iSortBChart == 1:
				if not isTeamWonderClass(Info.getBuildingClassType()): continue
			elif self.top.iSortBChart == 2:
				if not isWorldWonderClass(Info.getBuildingClassType()): continue

			dValues = {
				"cost": Info.getProductionCost(),
				"happiness": Info.getHappiness(),
				"health": Info.getHealth(),
				"greatPeople": Info.getGreatPeopleRateChange(),
				"defense": Info.getDefenseModifier(),
				"bombardDefense": Info.getBombardDefenseModifier(),
				"maintenance": Info.getMaintenanceModifier(),
				"tradeRoutes": Info.getTradeRoutes(),
				"freeExperience": Info.getFreeExperience(),
				"militaryProduction": Info.getMilitaryProductionModifier(),
				"freeSpecialists": Info.getFreeSpecialist(),
				"greatPeopleModifier": Info.getGreatPeopleRateModifier()
			}
			for j in xrange(YieldTypes.NUM_YIELD_TYPES):
				dValues["yieldChange%d" % j] = Info.getYieldChange(j)
				dValues["yieldModifier%d" % j] = Info.getYieldModifier(j)
			for j in xrange(CommerceTypes.NUM_COMMERCE_TYPES):
				dValues["commerceChange%d" % j] = Info.getObsoleteSafeCommerceChange(j) + Info.getCommerceChange(j)
				dValues["commerceModifier%d" % j] = Info.getCommerceModifier(j)

			iRow = screen.appendTableRow(szTable)
			screen.setTableText(szTable, 0, iRow, u"<font=4>" + self.top.color3 + Info.getDescription() + u"</color></font>", Info.getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING, i, 1, CvUtil.FONT_LEFT_JUSTIFY)
			for iColumn in xrange(iColumnStart, iColumnEnd):
				sKey = lColumns[iColumn][0]
				sCellText = u"<font=4>" + self.top.color3 + unicode(dValues[sKey]) + u"</color></font>"
				screen.setTableInt(szTable, iColumn - iColumnStart + 1, iRow, sCellText, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)

	def getColumnWindow(self, lColumns, iNameWidth):
		iAvailableWidth = max(1, self.top.W_ITEMS_PANE - iNameWidth - 12)
		iMaxOffset = len(lColumns) - 1
		iUsedWidth = lColumns[iMaxOffset][2]
		while iMaxOffset > 0 and iUsedWidth + lColumns[iMaxOffset - 1][2] <= iAvailableWidth:
			iMaxOffset -= 1
			iUsedWidth += lColumns[iMaxOffset][2]
		iColumnStart = max(0, min(self.top.iBuildingChartColumnOffset, iMaxOffset))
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
		self.top.szBuildingChartSliderName = self.top.getNextWidgetName()
		screen.addSlider(self.top.szBuildingChartSliderName, iSliderX, iBarY, iSliderWidth, 24, self.top.iBuildingChartColumnOffset, 0, iMaxOffset, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
		screen.setStyle(self.top.szBuildingChartSliderName, "GFC_Control_PediaChartSlider_Style")

	def getBuildingChartColumns(self):
		lColumns = [
			("cost", CyTranslator().getText("[ICON_PRODUCTION]", ()), 110),
			("happiness", CyTranslator().getText("[ICON_HAPPY]", ()), 100),
			("health", CyTranslator().getText("[ICON_HEALTHY]", ()), 100),
			("greatPeople", CyTranslator().getText("[ICON_GREATPEOPLE]", ()), 130)
		]
		for j in xrange(YieldTypes.NUM_YIELD_TYPES):
			lColumns.append(("yieldChange%d" % j, u"%c" % gc.getYieldInfo(j).getChar(), 100))
		for j in xrange(CommerceTypes.NUM_COMMERCE_TYPES):
			lColumns.append(("commerceChange%d" % j, u"%c" % gc.getCommerceInfo(j).getChar(), 100))
		for j in xrange(YieldTypes.NUM_YIELD_TYPES):
			lColumns.append(("yieldModifier%d" % j, u"<font=3>%s</font>" % CyTranslator().getText("TXT_KEY_PEDIA_CHART_YIELD_MODIFIER", (gc.getYieldInfo(j).getDescription(),)), 210))
		for j in xrange(CommerceTypes.NUM_COMMERCE_TYPES):
			lColumns.append(("commerceModifier%d" % j, u"<font=3>%s</font>" % CyTranslator().getText("TXT_KEY_PEDIA_CHART_COMMERCE_MODIFIER", (gc.getCommerceInfo(j).getDescription(),)), 230))
		lColumns.extend([
			("defense", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_BUILDING_CITY_DEFENSE", ()) + u"</font>", 160),
			("bombardDefense", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_BUILDING_BOMBARD_DEFENSE", ()) + u"</font>", 190),
			("maintenance", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_BUILDING_MAINTENANCE", ()) + u"</font>", 170),
			("tradeRoutes", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_BUILDING_TRADE_ROUTES", ()) + u"</font>", 160),
			("freeExperience", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_BUILDING_FREE_XP", ()) + u"</font>", 170),
			("militaryProduction", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_BUILDING_MILITARY_PRODUCTION", ()) + u"</font>", 210),
			("freeSpecialists", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_BUILDING_FREE_SPECIALISTS", ()) + u"</font>", 190),
			("greatPeopleModifier", u"<font=3>" + CyTranslator().getText("TXT_KEY_PEDIA_CHART_BUILDING_GP_RATE", ()) + u"</font>", 210)
		])
		return lColumns

	def handleInput (self, inputClass):
		return 0
