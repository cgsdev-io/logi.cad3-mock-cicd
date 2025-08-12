@echo off
REM === Usage ===
REM Create:  create_or_modify_project.bat <ProjectName> [TemplateName] [Port]
REM Modify:  create_or_modify_project.bat --modify <TargetFilePath> <ReplacementFile> [Port]
REM Delete:  create_or_modify_project.bat --delete <TargetFilePath> [Port]
REM Requirements:
REM   - Set LC3_HOME to LC3 installation root (contains logiCAD3.exe and util\com.logicals.lc3.command.jar)
REM   - Example:  setx LC3_HOME "C:\Program Files\LC3_03020"
REM Notes:
REM   - Script auto-switches to repo root (parent of /scripts).
REM   - Workspace is created under repo root: <repo_root>\<ProjectName>
REM   - log4j.xml expected at repo root.

setlocal ENABLEDELAYEDEXPANSION

REM --- Resolve repo root (parent of this script's folder) ---
set SCRIPT_DIR=%~dp0
for %%I in ("%SCRIPT_DIR%\..") do set REPO_ROOT=%%~fI
pushd "%REPO_ROOT%"

REM --- Check LC3_HOME ---
if "%LC3_HOME%"=="" (
  echo ERROR: LC3_HOME is not set. Please set LC3_HOME to your logi.CAD 3 installation folder.
  echo Example:  setx LC3_HOME "C:\Program Files\LC3_03020"
  exit /b 1
)

set LOGICAD_EXE=%LC3_HOME%\logiCAD3.exe
set CMDJAR=%LC3_HOME%\util\com.logicals.lc3.command.jar
set JAVA_EXE=%LC3_HOME%\jre\bin\java.exe

if not exist "%LOGICAD_EXE%" (
  echo ERROR: logiCAD3.exe not found at "%LOGICAD_EXE%".
  exit /b 1
)
if not exist "%CMDJAR%" (
  echo ERROR: Command JAR not found at "%CMDJAR%".
  exit /b 1
)
if not exist "%JAVA_EXE%" (
  echo ERROR: Java runtime not found at "%JAVA_EXE%".
  exit /b 1
)

REM --- Common vars ---
set LOGCONFIG=%REPO_ROOT%\log4j.xml
if not exist "%LOGCONFIG%" (
  echo WARN: log4j.xml not found at repo root. Proceeding without explicit logging config.
  set LOG4J_PARAM=
) else (
  set LOG4J_PARAM=-Dlog4j.configuration=file:%LOGCONFIG%
)

set PORT=50055
if /I "%~1"=="--modify" goto :MODIFY
if /I "%~1"=="--delete" goto :DELETE

REM =========================
REM CREATE MODE
REM =========================
if "%~1"=="" (
  echo ERROR: ProjectName is required for create mode.
  exit /b 1
)
set PROJECTNAME=%~1
set TEMPLATENAME=%~2
if "%TEMPLATENAME%"=="" set TEMPLATENAME=logi.CAD 3 Project
if not "%~3"=="" set PORT=%~3

set WORKSPACE=%REPO_ROOT%\%PROJECTNAME%
if not exist "%WORKSPACE%" mkdir "%WORKSPACE%"

echo === Starting logi.CAD 3 (port %PORT%) ===
start "" cmd /c "%LOGICAD_EXE%" -nl en -data "%WORKSPACE%" -nosplash ^
 -vmargs -Dlicenseaccepted=true -Dosgi.requiredJavaVersion=1.8 -DLC3useRTS3MetaData=true ^
 -Xms256m -Xmx6144m -Dlc3.serverport=%PORT% %LOG4J_PARAM%

REM Wait for IDE command server (increase if needed)
ping 127.0.0.1 -n 40 1>NUL

echo === Creating project "%PROJECTNAME%" with template "%TEMPLATENAME%" ===
set CREATE_CMD="%JAVA_EXE%" -jar "%CMDJAR%" -port %PORT% --createProject -projectName "%PROJECTNAME%" -targetPath "%WORKSPACE%" -templateName "%TEMPLATENAME%"

echo Executing: %CREATE_CMD%
%CREATE_CMD%
set ERRCODE=%ERRORLEVEL%

echo === Shutting down logi.CAD 3 ===
"%JAVA_EXE%" -jar "%CMDJAR%" -port %PORT% -shutdown

popd
exit /b %ERRCODE%


REM =========================
REM MODIFY MODE
REM =========================
:MODIFY
if "%~2"=="" (
  echo ERROR: TargetFilePath is required for modify mode.
  popd & exit /b 1
)
if "%~3"=="" (
  echo ERROR: ReplacementFile is required for modify mode.
  popd & exit /b 1
)
if not "%~4"=="" set PORT=%~4

echo === Starting logi.CAD 3 (port %PORT%) ===
start "" cmd /c "%LOGICAD_EXE%" -nl en -data "%REPO_ROOT%" -nosplash ^
 -vmargs -Dlicenseaccepted=true -Dosgi.requiredJavaVersion=1.8 -DLC3useRTS3MetaData=true ^
 -Xms256m -Xmx6144m -Dlc3.serverport=%PORT% %LOG4J_PARAM%

ping 127.0.0.1 -n 40 1>NUL

echo === Modifying file ===
"%JAVA_EXE%" -jar "%CMDJAR%" -port %PORT% --modifyProject -targetFilePath "%~2" -sourceFilePath "%~3" -binary
set ERRCODE=%ERRORLEVEL%

echo === Shutting down logi.CAD 3 ===
"%JAVA_EXE%" -jar "%CMDJAR%" -port %PORT% -shutdown

popd
exit /b %ERRCODE%


REM =========================
REM DELETE MODE
REM =========================
:DELETE
if "%~2"=="" (
  echo ERROR: TargetFilePath is required for delete mode.
  popd & exit /b 1
)
if not "%~3"=="" set PORT=%~3

echo === Starting logi.CAD 3 (port %PORT%) ===
start "" cmd /c "%LOGICAD_EXE%" -nl en -data "%REPO_ROOT%" -nosplash ^
 -vmargs -Dlicenseaccepted=true -Dosgi.requiredJavaVersion=1.8 -DLC3useRTS3MetaData=true ^
 -Xms256m -Xmx6144m -Dlc3.serverport=%PORT% %LOG4J_PARAM%

ping 127.0.0.1 -n 40 1>NUL

echo === Deleting file ===
"%JAVA_EXE%" -jar "%CMDJAR%" -port %PORT% --removeProjectFile -targetFilePath "%~2"
set ERRCODE=%ERRORLEVEL%

echo === Shutting down logi.CAD 3 ===
"%JAVA_EXE%" -jar "%CMDJAR%" -port %PORT% -shutdown

popd
exit /b %ERRCODE%
