@echo off
setlocal DisableDelayedExpansion
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
set "WS_ARCHIVE=%~dp0Workspace.zip"
set "WS_TARGET=%~1"
set "WS_AUTO=0"
if not defined WS_TARGET (
    set "WS_TARGET=%USERPROFILE%\Workspace"
    set "WS_AUTO=1"
)
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -NonInteractive -Command ^
 "$ErrorActionPreference='Stop'; try {" ^
 "$z=$env:WS_ARCHIVE; $d=[IO.Path]::GetFullPath($env:WS_TARGET);" ^
 "if((Get-FileHash -LiteralPath $z -Algorithm SHA256).Hash -ne '__SHA__'){throw 'Archive checksum mismatch.'};" ^
 "if(Test-Path -LiteralPath $d){throw ('Already exists. No changes: '+$d)};" ^
 "Add-Type -AssemblyName System.IO.Compression.FileSystem;" ^
 "New-Item -ItemType Directory -Path $d -ErrorAction Stop | Out-Null;" ^
 "[IO.Compression.ZipFile]::ExtractToDirectory($z,$d);" ^
 "foreach($p in (Get-Content -LiteralPath (Join-Path $d '.ai/system/required.txt') -Encoding UTF8)){if(!(Test-Path -LiteralPath (Join-Path $d $p))){throw ('Missing: '+$p)}};" ^
 "Write-Host ('Ready: '+$d); Write-Host 'Open this folder in your AI editor. Start with 00_HOME.md.';" ^
 "if($env:WS_AUTO -eq '1'){try{Invoke-Item -LiteralPath $d}catch{Write-Host 'Please open the folder manually.'}};" ^
 "} catch {Write-Host ('STOP: '+$_.Exception.Message);exit 1}"
set "WS_RC=%ERRORLEVEL%"
if "%WS_AUTO%"=="1" pause
exit /b %WS_RC%
