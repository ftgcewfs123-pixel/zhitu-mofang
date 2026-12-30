@echo off
setlocal
set "ROOT=%~dp0"
set "EXE=%ROOT%智图魔方.exe"
if not exist "%EXE%" set "EXE=%ROOT%ZhituMofang.exe"
if not exist "%EXE%" (
  echo 未找到启动程序。
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%ROOT%create_shortcut.ps1" -ExePath "%EXE%" -Name "智图魔方"
if errorlevel 1 (
  echo 创建快捷方式失败。
  pause
  exit /b 1
)
echo 已在桌面创建“智图魔方”快捷方式。
pause
