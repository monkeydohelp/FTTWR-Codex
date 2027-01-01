## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
from CvPythonExtensions import *
import CvUtil
import ScreenInput
import CvScreenEnums
import string
import CvScreensInterface
import CivicSpawnHelp

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

class CvCivicsScreen:
	"Civics Screen"

	def __init__(self):
		self.SCREEN_NAME = "CivicsScreen"
		self.CANCEL_NAME = "CivicsCancel"
		self.EXIT_NAME = "CivicsExit"
		self.TITLE_NAME = "CivicsTitleHeader"
		self.BUTTON_NAME = "CivicsScreenButton"
		self.TEXT_NAME = "CivicsScreenText"
		self.AREA_NAME = "CivicsScreenArea"
		self.HELP_AREA_NAME = "CivicsScreenHelpArea"
		self.HELP_IMAGE_NAME = "CivicsScreenCivicOptionImage"
		self.DEBUG_DROPDOWN_ID =  "CivicsDropdownWidget"
		self.BACKGROUND_ID = "CivicsBackground"
		self.HELP_HEADER_NAME = "CivicsScreenHeaderName"

		self.H_SCREEN = 768
		# advc.002b: (Original horizontal constants moved into interfaceScreen.)
		# Almost the same value as HEADINGS_WIDTH (199) used to be;
		# now only used for the panels that list the civics.
		# Looks better to keep those in panels that fit snugly.
		self.CIVIC_LIST_PANEL_WIDTH = 200

		self.HEADINGS_TOP = 70
		self.HEADINGS_SPACING = 5
		self.HEADINGS_BOTTOM = 280
		self.HELP_TOP = 350
		self.HELP_BOTTOM = 610
		self.TEXT_MARGIN = 15
		self.BUTTON_SIZE = 24
		self.BIG_BUTTON_SIZE = 64
		self.BOTTOM_LINE_TOP = 630
		self.BOTTOM_LINE_HEIGHT = 60

		self.Y_EXIT = 726
		self.Y_CANCEL = 726

		self.Y_SCREEN = 396
		self.Z_SCREEN = -6.1
		self.Y_TITLE = 8		
		self.Z_TEXT = self.Z_SCREEN - 0.2

		self.CivicsScreenInputMap = {
			self.BUTTON_NAME		: self.CivicsButton,
			self.TEXT_NAME			: self.CivicsButton,
			self.EXIT_NAME			: self.Revolution,
			self.CANCEL_NAME		: self.Cancel,
			}

		self.iActivePlayer = -1

		self.m_paeCurrentCivics = []
		self.m_paeDisplayCivics = []
		self.m_paeOriginalCivics = []
		self.m_aiCivicTableRows = []
		self.iSelectedCivic = -1

	def getScreen(self):
		return CyGInterfaceScreen(self.SCREEN_NAME, CvScreenEnums.CIVICS_SCREEN)

	def setActivePlayer(self, iPlayer):
		if iPlayer < 0 or iPlayer >= gc.getMAX_PLAYERS():
			return False
		self.iActivePlayer = iPlayer
		activePlayer = gc.getPlayer(iPlayer)

		self.m_paeCurrentCivics = []
		self.m_paeDisplayCivics = []
		self.m_paeOriginalCivics = []
		self.iSelectedCivic = -1
		for i in range (gc.getNumCivicOptionInfos()):
			self.m_paeCurrentCivics.append(activePlayer.getCivics(i));
			self.m_paeDisplayCivics.append(activePlayer.getCivics(i));
			self.m_paeOriginalCivics.append(activePlayer.getCivics(i));
		return True

	def interfaceScreen (self):

		screen = self.getScreen()
		if screen.isActive():
			return
		screen.setRenderInterfaceOnly(True);
		screen.showScreen( PopupStates.POPUPSTATE_IMMEDIATE, False)

		# Fallout-TTW's advisor uses the full resolution so the civic list,
		# change summary, and old/new comparison panes remain visible together.
		iScreenWidth = screen.getXResolution()
		iScreenHeight = screen.getYResolution()
		self.BOTTOM_LINE_HEIGHT = 60
		self.BOTTOM_LINE_TOP = iScreenHeight - self.BOTTOM_LINE_HEIGHT - 55 - 10
		self.CIVIC_TABLE_X = 20
		self.BOTTOM_LINE_WIDTH = iScreenWidth - self.CIVIC_TABLE_X * 2
		self.CIVIC_TABLE_WIDTH = iScreenWidth / 5
		self.CIVIC_TABLE_Y = 70
		self.CIVIC_TABLE_HEIGHT = self.BOTTOM_LINE_TOP - self.CIVIC_TABLE_Y - 20
		self.CHANGES_TABLE_X = self.CIVIC_TABLE_X + self.CIVIC_TABLE_WIDTH + 10
		self.ORIGINAL_CIVIC_X = self.CHANGES_TABLE_X + self.CIVIC_TABLE_WIDTH + 20
		self.COMPARISON_WIDTH = (iScreenWidth - self.ORIGINAL_CIVIC_X - 30) / 2
		self.X_SCREEN = iScreenWidth / 2
		self.X_EXIT = iScreenWidth - 30
		self.Y_EXIT = iScreenHeight - 42
		self.Y_CANCEL = iScreenHeight - 35
		self.Z_TEXT = -6.3

		# Cover the game world with the same opaque dark panel used by the
		# advisor panes, so the Fallout terminal background is not transparent.
		# Overscan the rounded panel so its transparent corner pixels stay
		# outside the viewport and the game HUD cannot show through at the edges.
		screen.addPanel("CivicsTerminalBackdrop", u"", u"", True, False, -32, -32, iScreenWidth + 64, iScreenHeight + 64, PanelStyles.PANEL_STYLE_MAIN)
		screen.addPanel( "CivicsTopPanel", u"", u"", True, False, 0, 0, iScreenWidth, 55, PanelStyles.PANEL_STYLE_TOPBAR )
		screen.addPanel( "CivicsBottomPanel", u"", u"", True, False, 0, iScreenHeight - 55, iScreenWidth, 55, PanelStyles.PANEL_STYLE_BOTTOMBAR )
		screen.showWindowBackground(False)
		screen.setText(self.CANCEL_NAME, "Background", u"<font=4>" + localText.getText("TXT_KEY_SCREEN_CANCEL", ()).upper() + u"</font>", CvUtil.FONT_CENTER_JUSTIFY, iScreenWidth / 2, self.Y_CANCEL, -6.3, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, 1, 0)

		# Header...
		screen.setText(self.TITLE_NAME, "Background", u"<font=4b>" + localText.getText("TXT_KEY_CIVICS_SCREEN_TITLE", ()).upper() + u"</font>", CvUtil.FONT_CENTER_JUSTIFY, self.X_SCREEN, 8, -6.3, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		
		self.setActivePlayer(gc.getGame().getActivePlayer())						

		if (CyGame().isDebugMode()):
			self.szDropdownName = self.DEBUG_DROPDOWN_ID
			screen.addDropDownBoxGFC(self.szDropdownName, 22, 12, 300, WidgetTypes.WIDGET_GENERAL, -1, -1, FontTypes.GAME_FONT)
			for j in range(gc.getMAX_PLAYERS()):
				if (gc.getPlayer(j).isAlive()):
					screen.addPullDownString(self.szDropdownName, gc.getPlayer(j).getName(), j, j, False )

		screen.addPanel("CivicsBottomLine", "", "", True, True, self.CIVIC_TABLE_X, self.BOTTOM_LINE_TOP, self.BOTTOM_LINE_WIDTH, self.BOTTOM_LINE_HEIGHT, PanelStyles.PANEL_STYLE_MAIN)

		# Draw Contents
		self.drawContents()

		return 0

	# Draw the contents...
	def drawContents(self):
		self.drawComparison()
		self.drawCivics()
		self.drawChanges()
		self.updateAnarchy()

	def drawCivics(self):
		screen = self.getScreen()
		pPlayer = gc.getPlayer(self.iActivePlayer)
		screen.addTableControlGFC("CivicsTable", 1, self.CIVIC_TABLE_X + 10, self.CIVIC_TABLE_Y + 30, self.CIVIC_TABLE_WIDTH, self.CIVIC_TABLE_HEIGHT - 20, False, False, 24, 24, TableStyles.TABLE_STYLE_EMPTY)
		screen.setTableColumnHeader("CivicsTable", 0, "", self.CIVIC_TABLE_WIDTH)
		iMaxRow = (gc.getNumCivicOptionInfos() * 2 - 1) + gc.getNumCivicInfos()
		self.m_aiCivicTableRows = [-1] * iMaxRow
		for i in range(iMaxRow):
			screen.appendTableRow("CivicsTable")

		iRow = 0
		for i in range(gc.getNumCivicOptionInfos()):
			sColor = localText.getText("[COLOR_SELECTED_TEXT]", ())
			screen.setTableText("CivicsTable", 0, iRow, sColor + "<font=3>" + gc.getCivicOptionInfo(i).getDescription() + "</font></color>", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			iRow += 1
			for j in range(gc.getNumCivicInfos()):
				if gc.getCivicInfo(j).getCivicOptionType() != i:
					continue
				sColor = ""
				if not pPlayer.canDoCivics(j):
					sColor = localText.getText("[COLOR_WARNING_TEXT]", ())
				if self.m_paeDisplayCivics[i] == j or self.iSelectedCivic == j:
					sColor = localText.getText("[COLOR_HIGHLIGHT_TEXT]", ())
				if pPlayer.isCivic(j):
					sColor = localText.getText("[COLOR_POSITIVE_TEXT]", ())
				screen.setTableText("CivicsTable", 0, iRow, sColor + "<font=3>" + gc.getCivicInfo(j).getDescription() + "</font></color>", gc.getCivicInfo(j).getButton(), WidgetTypes.WIDGET_PYTHON, 8205, j, CvUtil.FONT_LEFT_JUSTIFY)
				self.m_aiCivicTableRows[iRow] = j
				iRow += 1
			if i < gc.getNumCivicOptionInfos() - 1:
				iRow += 1

	def drawChanges(self):
		screen = self.getScreen()
		screen.addTableControlGFC("ChangesTable", 1, self.CHANGES_TABLE_X, self.CIVIC_TABLE_Y + 30, self.CIVIC_TABLE_WIDTH, self.CIVIC_TABLE_HEIGHT - 20, False, False, 24, 24, TableStyles.TABLE_STYLE_EMPTY)
		screen.setTableColumnHeader("ChangesTable", 0, "", self.CIVIC_TABLE_WIDTH)
		bFirst = True
		pPlayer = gc.getPlayer(self.iActivePlayer)
		for i in range(gc.getNumCivicOptionInfos()):
			iCivic = self.m_paeDisplayCivics[i]
			if pPlayer.isCivic(iCivic):
				continue
			if bFirst:
				bFirst = False
			else:
				screen.appendTableRow("ChangesTable")
			iRow = screen.appendTableRow("ChangesTable")
			sColor = localText.getText("[COLOR_SELECTED_TEXT]", ())
			screen.setTableText("ChangesTable", 0, iRow, sColor + "<font=3>" + gc.getCivicOptionInfo(i).getDescription() + "</font></color>", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			iRow = screen.appendTableRow("ChangesTable")
			iOriginalCivic = pPlayer.getCivics(i)
			sColor = localText.getText("[COLOR_POSITIVE_TEXT]", ())
			screen.setTableText("ChangesTable", 0, iRow, sColor + "<font=3>" + gc.getCivicInfo(iOriginalCivic).getDescription() + "</font></color>", gc.getCivicInfo(iOriginalCivic).getButton(), WidgetTypes.WIDGET_PYTHON, 8206, iOriginalCivic, CvUtil.FONT_LEFT_JUSTIFY)
			iRow = screen.appendTableRow("ChangesTable")
			sColor = localText.getText("[COLOR_HIGHLIGHT_TEXT]", ())
			screen.setTableText("ChangesTable", 0, iRow, sColor + "<font=3>" + gc.getCivicInfo(iCivic).getDescription() + "</font></color>", gc.getCivicInfo(iCivic).getButton(), WidgetTypes.WIDGET_PYTHON, 8206, iCivic, CvUtil.FONT_LEFT_JUSTIFY)

	def getCivicHelpText(self, iCivic, iCivicOption, pPlayer):
		if ((gc.getCivicInfo(iCivic).getUpkeep() != -1) and not pPlayer.isNoCivicUpkeep(iCivicOption)):
			szHelpText = gc.getUpkeepInfo(gc.getCivicInfo(iCivic).getUpkeep()).getDescription()
		else:
			szHelpText = localText.getText("TXT_KEY_CIVICS_SCREEN_NO_UPKEEP", ())
		szHelpText += CyGameTextMgr().parseCivicInfo(iCivic, False, True, True)
		szHelpText += CivicSpawnHelp.getCivicSpawnHelp(iCivic)
		szHelpText += CivicSpawnHelp.getCivicSlaveryHelp(iCivic)
		return szHelpText

	def drawComparison(self):
		screen = self.getScreen()
		pPlayer = gc.getPlayer(self.iActivePlayer)
		self.NEW_CIVIC_X = self.ORIGINAL_CIVIC_X + self.COMPARISON_WIDTH + 10
		screen.addPanel("CivicsBottomLine", "", "", True, True, self.CIVIC_TABLE_X, self.BOTTOM_LINE_TOP, self.BOTTOM_LINE_WIDTH, self.BOTTOM_LINE_HEIGHT, PanelStyles.PANEL_STYLE_MAIN)
		screen.addPanel("CivicPanel", "", "", True, True, self.CIVIC_TABLE_X, self.CIVIC_TABLE_Y, self.CIVIC_TABLE_WIDTH * 2 + 20, self.CIVIC_TABLE_HEIGHT + 20, PanelStyles.PANEL_STYLE_MAIN)
		screen.addPanel("ComparisonPanel1", "", "", True, True, self.ORIGINAL_CIVIC_X, self.CIVIC_TABLE_Y, self.COMPARISON_WIDTH, self.CIVIC_TABLE_HEIGHT + 20, PanelStyles.PANEL_STYLE_MAIN)
		screen.addPanel("ComparisonPanel2", "", "", True, True, self.NEW_CIVIC_X, self.CIVIC_TABLE_Y, self.COMPARISON_WIDTH, self.CIVIC_TABLE_HEIGHT + 20, PanelStyles.PANEL_STYLE_MAIN)
		screen.setLabel("CivicsTableLabel", "Background", u"<font=3b>" + localText.getText("TXT_KEY_PEDIA_CATEGORY_CIVIC", ()) + u"</font>", CvUtil.FONT_CENTER_JUSTIFY, self.ORIGINAL_CIVIC_X + self.COMPARISON_WIDTH / 2, self.CIVIC_TABLE_Y + 10, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setLabel("ChangesTableLabel", "Background", u"<font=3b>Change Doctrines</font>", CvUtil.FONT_CENTER_JUSTIFY, self.NEW_CIVIC_X + self.COMPARISON_WIDTH / 2, self.CIVIC_TABLE_Y + 10, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		iCivicOption = 0
		if self.iSelectedCivic > -1:
			iCivicOption = gc.getCivicInfo(self.iSelectedCivic).getCivicOptionType()
		iOriginalCivic = pPlayer.getCivics(iCivicOption)
		szHelpText = self.getCivicHelpText(iOriginalCivic, iCivicOption, pPlayer)
		screen.setLabel("OriginalCivicName", "Background", u"<font=3>" + gc.getCivicInfo(iOriginalCivic).getDescription().upper() + u"</font>", CvUtil.FONT_CENTER_JUSTIFY, self.ORIGINAL_CIVIC_X + self.COMPARISON_WIDTH / 2, self.CIVIC_TABLE_Y + self.BIG_BUTTON_SIZE + 40, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setImageButton("OriginalCivicButton", gc.getCivicInfo(iOriginalCivic).getButton(), self.ORIGINAL_CIVIC_X + self.COMPARISON_WIDTH / 2 - self.BIG_BUTTON_SIZE / 2, self.CIVIC_TABLE_Y + 40, self.BIG_BUTTON_SIZE, self.BIG_BUTTON_SIZE, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, iOriginalCivic, 1)
		screen.addMultilineText("OriginalCivicEffects", szHelpText, self.ORIGINAL_CIVIC_X + 5, self.CIVIC_TABLE_Y + self.BIG_BUTTON_SIZE + 60, self.COMPARISON_WIDTH - 7, self.CIVIC_TABLE_HEIGHT - self.BIG_BUTTON_SIZE - 40, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)

		iNewCivic = self.m_paeDisplayCivics[iCivicOption]
		# The clicked civic is the preview target even if its prerequisite has
		# not been researched. m_paeDisplayCivics remains the actionable choice,
		# so unavailable civics are never submitted in a revolution.
		if (self.iSelectedCivic >= 0 and
				gc.getCivicInfo(self.iSelectedCivic).getCivicOptionType() == iCivicOption):
			iNewCivic = self.iSelectedCivic
		szHelpText = self.getCivicHelpText(iNewCivic, iCivicOption, pPlayer)
		screen.setLabel("NewCivicName", "Background", u"<font=3>" + gc.getCivicInfo(iNewCivic).getDescription().upper() + u"</font>", CvUtil.FONT_CENTER_JUSTIFY, self.NEW_CIVIC_X + self.COMPARISON_WIDTH / 2, self.CIVIC_TABLE_Y + self.BIG_BUTTON_SIZE + 40, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setImageButton("NewCivicButton", gc.getCivicInfo(iNewCivic).getButton(), self.NEW_CIVIC_X + self.COMPARISON_WIDTH / 2 - self.BIG_BUTTON_SIZE / 2, self.CIVIC_TABLE_Y + 40, self.BIG_BUTTON_SIZE, self.BIG_BUTTON_SIZE, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, iNewCivic, 1)
		screen.addMultilineText("NewCivicEffects", szHelpText, self.NEW_CIVIC_X + 5, self.CIVIC_TABLE_Y + self.BIG_BUTTON_SIZE + 60, self.COMPARISON_WIDTH - 7, self.CIVIC_TABLE_HEIGHT - self.BIG_BUTTON_SIZE - 40, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)

	def drawCivicOptionButtons(self, iCivicOption):

		activePlayer = gc.getPlayer(self.iActivePlayer)
		screen = self.getScreen()
		
		for j in range(gc.getNumCivicInfos()):

			if (gc.getCivicInfo(j).getCivicOptionType() == iCivicOption):										
				screen.setState(self.getCivicsButtonName(j), self.m_paeCurrentCivics[iCivicOption] == j)
							
				if (self.m_paeDisplayCivics[iCivicOption] == j):
					#screen.setState(self.getCivicsButtonName(j), True)
					screen.show(self.getCivicsButtonName(j))
				elif (activePlayer.canDoCivics(j)):
					#screen.setState(self.getCivicsButtonName(j), False)
					screen.show(self.getCivicsButtonName(j))
				else:
					screen.hide(self.getCivicsButtonName(j))
								
	# Will draw the radio buttons (and revolution)
	def drawAllButtons(self):				

		for i in range(gc.getNumCivicOptionInfos()):
		
			#fX = self.HEADINGS_SPACING + (self.HEADINGS_WIDTH + self.HEADINGS_SPACING) * i
			# <advc.002b>
			iDeltaWidths = self.HEADINGS_WIDTH - self.CIVIC_LIST_PANEL_WIDTH
			fX = iDeltaWidths / 2 + self.HEADINGS_SPACING + (self.CIVIC_LIST_PANEL_WIDTH + self.HEADINGS_SPACING + iDeltaWidths) * i # </advc.002b>
			fY = self.HEADINGS_TOP
			
			szAreaID = self.AREA_NAME + str(i)
			screen = self.getScreen()
			screen.addPanel(szAreaID, "", "", True, True,
					# advc.002b: CIVIC_LIST_PANEL_WIDTH instead of HEADINGS_WIDTH
					fX, fY, self.CIVIC_LIST_PANEL_WIDTH, self.HEADINGS_BOTTOM - self.HEADINGS_TOP,
					PanelStyles.PANEL_STYLE_MAIN)

			screen.setLabel("", "Background", 
					u"<font=3>" + gc.getCivicOptionInfo(i).getDescription().upper() + u"</font>",
					CvUtil.FONT_CENTER_JUSTIFY,
					# advc.002b: CIVIC_LIST_PANEL_WIDTH instead of HEADINGS_WIDTH
					fX + self.CIVIC_LIST_PANEL_WIDTH / 2, self.HEADINGS_TOP + self.TEXT_MARGIN, 0,
					FontTypes.GAME_FONT,
					WidgetTypes.WIDGET_GENERAL, -1, -1 )

			fY += self.TEXT_MARGIN
			
			for j in range(gc.getNumCivicInfos()):
				if (gc.getCivicInfo(j).getCivicOptionType() == i):										
					fY += 2 * self.TEXT_MARGIN

					screen.addCheckBoxGFC(self.getCivicsButtonName(j), gc.getCivicInfo(j).getButton(), ArtFileMgr.getInterfaceArtInfo("BUTTON_HILITE_SQUARE").getPath(), fX + self.BUTTON_SIZE/2, fY, self.BUTTON_SIZE, self.BUTTON_SIZE, WidgetTypes.WIDGET_GENERAL, -1, -1, ButtonStyles.BUTTON_STYLE_LABEL)

					screen.setText(self.getCivicsTextName(j), "", gc.getCivicInfo(j).getDescription(), CvUtil.FONT_LEFT_JUSTIFY, fX + self.BUTTON_SIZE + self.TEXT_MARGIN, fY, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

			self.drawCivicOptionButtons(i)
							
	def highlight(self, iCivic):
		iCivicOption = gc.getCivicInfo(iCivic).getCivicOptionType()
		if self.m_paeDisplayCivics[iCivicOption] != iCivic:
			self.m_paeDisplayCivics[iCivicOption] = iCivic
			self.drawCivicOptionButtons(iCivicOption)
			return True
		return False
		
	def unHighlight(self, iCivic):		
		iCivicOption = gc.getCivicInfo(iCivic).getCivicOptionType()
		if self.m_paeDisplayCivics[iCivicOption] != self.m_paeCurrentCivics[iCivicOption]:
			self.m_paeDisplayCivics[iCivicOption] = self.m_paeCurrentCivics[iCivicOption]
			self.drawCivicOptionButtons(iCivicOption)
			return True
		return False
		
	def select(self, iCivic):
		activePlayer = gc.getPlayer(self.iActivePlayer)
		if (not activePlayer.canDoCivics(iCivic)):
			# If you can't even do this, get out....
			return 0
			
		iCivicOption = gc.getCivicInfo(iCivic).getCivicOptionType()
		
		# Set the previous widget
		iCivicPrev = self.m_paeCurrentCivics[iCivicOption]
		
		# Switch the widgets
		self.m_paeCurrentCivics[iCivicOption] = iCivic
		
		# Unighlight the previous widget
		self.unHighlight(iCivicPrev)
		self.getScreen().setState(self.getCivicsButtonName(iCivicPrev), False)

		# highlight the new widget
		self.highlight(iCivic)		
		self.getScreen().setState(self.getCivicsButtonName(iCivic), True)
		
		return 0

	def CivicsButton(self, inputClass):
	
		if (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED) :
			if (inputClass.getFlags() & MouseFlags.MOUSE_RBUTTONUP):
				CvScreensInterface.pediaJumpToCivic((inputClass.getID(), ))
			else:
				# Select button
				self.select(inputClass.getID())
				self.drawHelpText(gc.getCivicInfo(inputClass.getID()).getCivicOptionType())
				self.updateAnarchy()
		elif (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CURSOR_MOVE_ON) :
			# Highlight this button
			if self.highlight(inputClass.getID()):
				self.drawHelpText(gc.getCivicInfo(inputClass.getID()).getCivicOptionType())
				self.updateAnarchy()
		elif (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CURSOR_MOVE_OFF) :
			if self.unHighlight(inputClass.getID()):
				self.drawHelpText(gc.getCivicInfo(inputClass.getID()).getCivicOptionType())
				self.updateAnarchy()

		return 0

		
	def drawHelpText(self, iCivicOption):
		
		activePlayer = gc.getPlayer(self.iActivePlayer)
		iCivic = self.m_paeDisplayCivics[iCivicOption]

		szPaneID = "CivicsHelpTextBackground" + str(iCivicOption)
		screen = self.getScreen()

		szHelpText = u""

		# Upkeep string
		if ((gc.getCivicInfo(iCivic).getUpkeep() != -1) and not activePlayer.isNoCivicUpkeep(iCivicOption)):
			szHelpText = gc.getUpkeepInfo(gc.getCivicInfo(iCivic).getUpkeep()).getDescription()
		else:
			szHelpText = localText.getText("TXT_KEY_CIVICS_SCREEN_NO_UPKEEP", ())

		szHelpText += CyGameTextMgr().parseCivicInfo(iCivic, False, True, True)
		szHelpText += CivicSpawnHelp.getCivicSpawnHelp(iCivic)
		szHelpText += CivicSpawnHelp.getCivicSlaveryHelp(iCivic)

		fX = self.HEADINGS_SPACING  + (self.HEADINGS_WIDTH + self.HEADINGS_SPACING) * iCivicOption

		screen.setLabel(self.HELP_HEADER_NAME + str(iCivicOption), "Background",  u"<font=3>" + gc.getCivicInfo(self.m_paeDisplayCivics[iCivicOption]).getDescription().upper() + u"</font>", CvUtil.FONT_CENTER_JUSTIFY, fX + self.HEADINGS_WIDTH/2, self.HELP_TOP + self.TEXT_MARGIN, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

		fY = self.HELP_TOP - self.BIG_BUTTON_SIZE
		szHelpImageID = self.HELP_IMAGE_NAME + str(iCivicOption)		
		screen.setImageButton(szHelpImageID, gc.getCivicInfo(iCivic).getButton(), fX + self.HEADINGS_WIDTH/2 - self.BIG_BUTTON_SIZE/2, fY, self.BIG_BUTTON_SIZE, self.BIG_BUTTON_SIZE, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, iCivic, 1)

		fY = self.HELP_TOP + 3 * self.TEXT_MARGIN
		szHelpAreaID = self.HELP_AREA_NAME + str(iCivicOption)		
		screen.addMultilineText(szHelpAreaID, szHelpText, fX+5, fY, self.HEADINGS_WIDTH-7, self.HELP_BOTTOM - fY-2, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)				
		
		
	# Will draw the help text
	def drawAllHelpText(self):
		for i in range (gc.getNumCivicOptionInfos()):		

			fX = self.HEADINGS_SPACING  + (self.HEADINGS_WIDTH + self.HEADINGS_SPACING) * i

			szPaneID = "CivicsHelpTextBackground" + str(i)
			screen = self.getScreen()
			screen.addPanel(szPaneID, "", "", True, True, fX, self.HELP_TOP, self.HEADINGS_WIDTH, self.HELP_BOTTOM - self.HELP_TOP, PanelStyles.PANEL_STYLE_MAIN)

			self.drawHelpText(i)


	# Will Update the maintenance/anarchy/etc
	def updateAnarchy(self):

		screen = self.getScreen()

		activePlayer = gc.getPlayer(self.iActivePlayer)

		bChange = False
		i = 0
		while (i  < gc.getNumCivicOptionInfos() and not bChange):
			if (self.m_paeCurrentCivics[i] != self.m_paeOriginalCivics[i]):
				bChange = True
			i += 1		
		
		# Make the revolution button
		screen.deleteWidget(self.EXIT_NAME)
		if (activePlayer.canRevolution(0) and bChange):			
			screen.setText(self.EXIT_NAME, "Background", u"<font=4>" + localText.getText("TXT_KEY_CONCEPT_REVOLUTION", ( )).upper() + u"</font>", CvUtil.FONT_RIGHT_JUSTIFY, self.X_EXIT, self.Y_EXIT, self.Z_TEXT, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_REVOLUTION, 1, 0)
			screen.show(self.CANCEL_NAME)
		else:
			screen.setText(self.EXIT_NAME, "Background", u"<font=4>" + localText.getText("TXT_KEY_PEDIA_SCREEN_EXIT", ( )).upper() + u"</font>", CvUtil.FONT_RIGHT_JUSTIFY, self.X_EXIT, self.Y_EXIT, self.Z_TEXT, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, 1, -1)
			screen.hide(self.CANCEL_NAME)

		# Anarchy
		iTurns = activePlayer.getCivicAnarchyLength(self.m_paeDisplayCivics);
		
		if (activePlayer.canRevolution(0)):
			szText = localText.getText("TXT_KEY_ANARCHY_TURNS", (iTurns, ))
		else:
			szText = CyGameTextMgr().setRevolutionHelp(self.iActivePlayer)

		screen.setLabel("CivicsRevText", "Background", u"<font=3>" + szText + u"</font>", CvUtil.FONT_CENTER_JUSTIFY, self.X_SCREEN, self.BOTTOM_LINE_TOP + self.TEXT_MARGIN//2, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		# Maintenance		
		#szText = localText.getText("TXT_KEY_CIVIC_SCREEN_UPKEEP", (activePlayer.getCivicUpkeep(self.m_paeDisplayCivics, True), ))
		szText = localText.getText("TXT_KEY_CIVIC_SCREEN_UPKEEP", (activePlayer.getCivicUpkeep(self.m_paeDisplayCivics, True)*(100+activePlayer.calculateInflationRate())/100, )) # K-Mod
		screen.setLabel("CivicsUpkeepText", "Background", u"<font=3>" + szText + u"</font>", CvUtil.FONT_CENTER_JUSTIFY, self.X_SCREEN, self.BOTTOM_LINE_TOP + self.BOTTOM_LINE_HEIGHT - 2 * self.TEXT_MARGIN, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		
	# Revolution!!!
	def Revolution(self, inputClass):

		activePlayer = gc.getPlayer(self.iActivePlayer)

		if (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED) :
			# advc.001d: Clause added to prevent revolution when viewing another civ's civics through the Debug menu
			if self.iActivePlayer == gc.getGame().getActivePlayer() and activePlayer.canRevolution(0):
				messageControl = CyMessageControl()
				messageControl.sendUpdateCivics(self.m_paeDisplayCivics)			
			screen = self.getScreen()
			screen.hideScreen()


	def Cancel(self, inputClass):
		screen = self.getScreen()
		if (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED) :
			for i in range (gc.getNumCivicOptionInfos()):
				self.m_paeCurrentCivics[i] = self.m_paeOriginalCivics[i]
				self.m_paeDisplayCivics[i] = self.m_paeOriginalCivics[i]
			self.iSelectedCivic = -1
			
			self.drawContents()
			
	def getCivicsButtonName(self, iCivic):
		szName = self.BUTTON_NAME + str(iCivic)
		return szName

	def getCivicsTextName(self, iCivic):
		szName = self.TEXT_NAME + str(iCivic)
		return szName

	# Will handle the input for this screen...
	def setCivicPreview(self, iCivic):
		if iCivic < 0 or iCivic >= gc.getNumCivicInfos():
			return 0
		if self.iActivePlayer < 0 or self.iActivePlayer >= gc.getMAX_PLAYERS():
			iActivePlayer = gc.getGame().getActivePlayer()
			if iActivePlayer < 0 or iActivePlayer >= gc.getMAX_PLAYERS():
				return 0
			self.setActivePlayer(iActivePlayer)
		pPlayer = gc.getPlayer(self.iActivePlayer)
		iCivicOption = gc.getCivicInfo(iCivic).getCivicOptionType()
		self.iSelectedCivic = iCivic
		# Keep civic browsing/preview available even when the player cannot
		# currently start a revolution. The Revolution button remains gated by
		# canRevolution in updateAnarchy().
		if pPlayer.canDoCivics(iCivic):
			self.m_paeDisplayCivics[iCivicOption] = iCivic
			self.m_paeCurrentCivics[iCivicOption] = iCivic
		self.drawContents()
		return 1

	def handleInput(self, inputClass):
		# Civ4 table controls report their selected row through getData(), while
		# getData1/getData2 remain zero even when a cell was created with a
		# WIDGET_PYTHON payload. Route the row through the map built in drawCivics.
		if (inputClass.getFunctionName() == "CivicsTable" and
				inputClass.getNotifyCode() in (NotifyCode.NOTIFY_LISTBOX_ITEM_SELECTED, 11)):
			iRow = inputClass.getData()
			if iRow >= 0 and iRow < len(self.m_aiCivicTableRows):
				iCivic = self.m_aiCivicTableRows[iRow]
				if iCivic >= 0:
					return self.setCivicPreview(iCivic)
			return 0

		# The table cells carry explicit WIDGET_PYTHON payloads (8205: choose a
		# civic; 8206: restore the current civic). Do not treat generic listbox
		# selection notifications as clicks: their data fields are not stable
		# across Civ4 table controls and can otherwise swallow the real event.
		if (inputClass.getData1() in (8205, 8206) and
				(inputClass.getButtonType() == WidgetTypes.WIDGET_PYTHON or
				inputClass.getNotifyCode() in (NotifyCode.NOTIFY_CLICKED,
						NotifyCode.NOTIFY_LISTBOX_ITEM_SELECTED))):
			if self.iActivePlayer < 0 or self.iActivePlayer >= gc.getMAX_PLAYERS():
				# A prior invalid debug-dropdown event could leave this persistent
				# screen object with -1. Recover from the actual active player so
				# subsequent civic clicks are not silently swallowed.
				iActivePlayer = gc.getGame().getActivePlayer()
				if iActivePlayer < 0 or iActivePlayer >= gc.getMAX_PLAYERS():
					return 0
				self.setActivePlayer(iActivePlayer)
			pPlayer = gc.getPlayer(self.iActivePlayer)
			iCivic = inputClass.getData2()
			if iCivic < 0 or iCivic >= gc.getNumCivicInfos():
				return 1
			if inputClass.getData1() == 8205:
				return self.setCivicPreview(iCivic)
			else:
				iCivicOption = gc.getCivicInfo(iCivic).getCivicOptionType()
				iOriginalCivic = pPlayer.getCivics(iCivicOption)
				self.iSelectedCivic = iOriginalCivic
				self.m_paeDisplayCivics[iCivicOption] = iOriginalCivic
				self.m_paeCurrentCivics[iCivicOption] = iOriginalCivic
				self.drawContents()
			return 1
		elif (inputClass.getFunctionName() == self.DEBUG_DROPDOWN_ID):
			screen = self.getScreen()
			iIndex = screen.getSelectedPullDownID(self.DEBUG_DROPDOWN_ID)
			if iIndex >= 0:
				iPlayer = screen.getPullDownData(self.DEBUG_DROPDOWN_ID, iIndex)
				if iPlayer >= 0 and iPlayer < gc.getMAX_PLAYERS():
					self.setActivePlayer(iPlayer)
					self.drawContents()
			return 1
		elif (self.CivicsScreenInputMap.has_key(inputClass.getFunctionName())):	
			'Calls function mapped in CvCivicsScreen'
			# only get from the map if it has the key		

			# get bound function from map and call it
			self.CivicsScreenInputMap.get(inputClass.getFunctionName())(inputClass)
			return 1
		return 0
		
	def update(self, fDelta):
		return




