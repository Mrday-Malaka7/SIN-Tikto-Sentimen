@echo off
setlocal

set PYTHONUTF8=1

set APP=%1
if "%APP%"=="" set APP=main

if exist "env_sintel\Scripts\python.exe" (
	"env_sintel\Scripts\python.exe" run_sentinel.py --app %APP%
) else (
	python run_sentinel.py --app %APP%
)

endlocal
