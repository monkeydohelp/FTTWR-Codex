@echo off
call "C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003\vcvars32.bat"
if errorlevel 1 exit /b %errorlevel%
set "TOOLKIT=C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003"
set "PSDK=C:\Program Files (x86)\Microsoft SDKs\Windows\v7.0A"
set "CIV4_PATH=C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL"
set SHELL=
set MAKESHELL=
set "TARGET=Assert"
cd /d "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\FTTW-R Test\CvGameCoreDLL_Source\Project"
if errorlevel 1 exit /b %errorlevel%
"C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" clean /NOLOGO
if errorlevel 1 exit /b %errorlevel%
"C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" source_list /NOLOGO
exit /b %errorlevel%
