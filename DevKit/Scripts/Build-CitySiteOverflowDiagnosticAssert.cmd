@echo off
call "C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\vcvarsall.bat" x86
if errorlevel 1 exit /b %errorlevel%
set "TOOLKIT=C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003"
set "PSDK=C:\Program Files (x86)\Microsoft SDKs\Windows\v7.0A"
set "CIV4_PATH=C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Fallout-TTW - R\CvGameCoreDLL"
set "TARGET=Assert"
set "SHELL="
set "MAKESHELL="
cd /d "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\FTTW-R Test\CvGameCoreDLL_Source\Project"
if errorlevel 1 exit /b %errorlevel%
"C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" /NOLOGO "CUSTOM_CFLAGS=/I. /Zd /D__out_z=" "CUSTOM_LDFLAGS=/DEBUG /MAP:temp_files\Assert\CvGameCoreDLL.map" clean
if errorlevel 1 exit /b %errorlevel%
"C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" /NOLOGO "CUSTOM_CFLAGS=/I. /Zd /D__out_z=" "CUSTOM_LDFLAGS=/DEBUG /MAP:temp_files\Assert\CvGameCoreDLL.map" source_list
if errorlevel 1 exit /b %errorlevel%
"C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" /NOLOGO "CUSTOM_CFLAGS=/I. /Zd /D__out_z=" "CUSTOM_LDFLAGS=/DEBUG /MAP:temp_files\Assert\CvGameCoreDLL.map" all
if errorlevel 1 exit /b %errorlevel%
copy /Y "temp_files\Assert\CvGameCoreDLL.map" "..\..\DevKit\Reports\20261210-city-site-overflow-diagnostic.map"
if errorlevel 1 exit /b %errorlevel%
exit /b 0
