@echo off
setlocal
set "MODROOT=C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\FTTW-R Test"
set "PROJECT=%MODROOT%\CvGameCoreDLL_Source\Project"
set "TOOLKIT=C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003"
set "PSDK=C:\Program Files (x86)\Microsoft SDKs\Windows\v7.0A"
set "CIV4_PATH=C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL"
set "JOM=C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL\bin\jom.exe"
set "TARGET=Assert"
set "SHELL="
set "MAKESHELL="
set "YOURMOD="
set "YOURMOD2="
set "YOURLOGS="
call "%TOOLKIT%\vcvars32.bat"
if errorlevel 1 exit /b %errorlevel%
set "INCLUDE=%MODROOT%\CvGameCoreDLL_Source;%TOOLKIT%\include;%PSDK%\Include;%PSDK%\Include\mfc;C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\include;%INCLUDE%"
cd /d "%PROJECT%"
if errorlevel 1 exit /b %errorlevel%
echo Building source list without optional fastdep
"%JOM%" source_list /NOLOGO
if errorlevel 1 exit /b %errorlevel%
echo Building precompiled header
"%JOM%" precompile /NOLOGO
if errorlevel 1 exit /b %errorlevel%
echo Building Assert target
"%JOM%" build /NOLOGO
exit /b %errorlevel%