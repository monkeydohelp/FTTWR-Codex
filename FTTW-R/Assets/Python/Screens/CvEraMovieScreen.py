## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
from CvPythonExtensions import *
import PyHelpers
import CvUtil
import ScreenInput
import CvScreenEnums
import string

PyPlayer = PyHelpers.PyPlayer
PyInfo = PyHelpers.PyInfo

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

class CvEraMovieScreen:
	"Wonder Movie Screen"
	def interfaceScreen (self, iEra):
		
		# K-Mod note: I've taken out all reference to X_SCREEN and Y_SCREEN, and instead set it up to be automatically centered. (I haven't left the old code in. I've just deleted it.)
		self.W_SCREEN = 775
		self.H_SCREEN = 660
		self.Y_TITLE = 20

		self.X_EXIT = self.W_SCREEN/2 - 50
		self.Y_EXIT = self.H_SCREEN - 50
		self.W_EXIT = 120
		self.H_EXIT = 30

		if (CyInterface().noTechSplash()):
			return 0

		# advc: Unused (and was incorrect; fixed)
		#player = gc.getPlayer(CyGame().getActivePlayer())

		screen = CyGInterfaceScreen( "EraMovieScreen" + str(iEra), CvScreenEnums.ERA_MOVIE_SCREEN)
		#screen.setDimensions(screen.centerX(0), screen.centerY(0), self.W_SCREEN, self.H_SCREEN) # This doesn't work. Those 'center' functions assume a particular window size. (not original code)
		screen.setDimensions(screen.getXResolution()/2-self.W_SCREEN/2, screen.getYResolution()/2-self.H_SCREEN/2 - 70, self.W_SCREEN, self.H_SCREEN) # K-Mod
		screen.addPanel("EraMoviePanel", "", "", true, true, 0, 0, self.W_SCREEN, self.H_SCREEN, PanelStyles.PANEL_STYLE_MAIN)

		screen.showWindowBackground(True)
		screen.setRenderInterfaceOnly(False);
		screen.setSound("AS2D_NEW_ERA")
		screen.showScreen(PopupStates.POPUPSTATE_MINIMIZED, False)

		# Header...
		szHeader = localText.getText("TXT_KEY_ERA_SPLASH_SCREEN", (gc.getEraInfo(iEra).getTextKey(), ))
		szHeaderId = "EraTitleHeader" + str(iEra)
		screen.setText(szHeaderId, "Background", szHeader, CvUtil.FONT_CENTER_JUSTIFY,
			       self.W_SCREEN / 2, self.Y_TITLE, 0, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		screen.setButtonGFC("EraExit" + str(iEra), localText.getText("TXT_KEY_MAIN_MENU_OK", ()), "", self.X_EXIT, self.Y_EXIT, self.W_EXIT, self.H_EXIT, WidgetTypes.WIDGET_CLOSE_SCREEN, -1, -1, ButtonStyles.BUTTON_STYLE_STANDARD )

		# Era splash art. Medieval is not used by FTTW-R, so retain its original image.
		dEraArt = {
			0: "Art/Movies/Era/Era-FTTWR-Emergence.dds",
			1: "Art/Movies/Era/Era-FTTWR-Founding.dds",
			2: "Art/Movies/Era/Era02-Medeivial.dds",
			3: "Art/Movies/Era/Era-FTTWR-Reclamation.dds",
			4: "Art/Movies/Era/Era-FTTWR-WastelandPowers.dds",
			5: "Art/Movies/Era/Era-FTTWR-WarNeverChanges.dds",
			6: "Art/Movies/Era/Era-FTTWR-WastelandRenaissance.dds"
		}
		szMovie = dEraArt.get(iEra, "Art/Movies/Era/Era05-Modern.dds")

		# Display the square art without stretching it to the old 4:3 movie frame.
		screen.addDDSGFC("EraMovieMovie" + str(iEra), szMovie, 131, 50, 512, 512, WidgetTypes.WIDGET_GENERAL, -1, -1 )

		return 0

	# Will handle the input for this screen...
	def handleInput (self, inputClass):
		return 0

	def update(self, fDelta):
		return

