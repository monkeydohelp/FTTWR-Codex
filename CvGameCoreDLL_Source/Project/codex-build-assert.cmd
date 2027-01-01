@echo off
call "C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003\vcvars32.bat"
if errorlevel 1 exit /b %errorlevel%
set "TOOLKIT=C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003"
set "PSDK=C:\Program Files (x86)\Microsoft SDKs\Windows\v7.0A"
set "CIV4_PATH=C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL"
set "FASTDEP_FULL_PATH="C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL\bin\fastdep.exe""
set "TARGET=Assert"
set SHELL=
set MAKESHELL=
set "YOURMOD="
set "YOURMOD2="
set "YOURLOGS="
cd /d "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\FTTW-R Test\CvGameCoreDLL_Source\Project"
if errorlevel 1 exit /b %errorlevel%
"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL\bin\jom.exe" fastdep /NOLOGO
if errorlevel 1 exit /b %errorlevel%
"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL\bin\jom.exe" precompile /NOLOGO
if errorlevel 1 exit /b %errorlevel%
"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL\bin\jom.exe" build /NOLOGO
exit /b %errorlevel%
