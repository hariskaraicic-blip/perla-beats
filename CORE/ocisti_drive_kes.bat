@echo off
REM ============================================================
REM  WE DO CORE!  -  ciscenje Google Drive kesa
REM  Oslobadja ~124 GB na C:
REM
REM  SIGURNO: provjereno prije pisanja skripte
REM    - mirror_item = 0 redova  (Mirror iskljucen)
REM    - pending_uploads = 0     (nista ne ceka upload)
REM    - queued_uploads = 0
REM  Svi fajlovi su na cloudu. Ovo brise SAMO lokalne kopije.
REM ============================================================

echo.
echo   WE DO CORE!  -  ciscenje Drive kesa
echo   ====================================
echo.

echo   [1/4] Gasim Google Drive...
taskkill /F /IM GoogleDriveFS.exe >nul 2>&1
timeout /t 5 /nobreak >nul
echo         ugasen.
echo.

echo   [2/4] Brisem keс nalog 1 (~50 GB)...
rd /s /q "%LOCALAPPDATA%\Google\DriveFS\100396865021708805064\content_cache" 2>nul
echo         gotovo.

echo   [3/4] Brisem kes nalog 2 (~73 GB)...
rd /s /q "%LOCALAPPDATA%\Google\DriveFS\118230433575260173797\content_cache" 2>nul
echo         gotovo.
echo.

echo   [4/4] Palim Google Drive nazad...
start "" "C:\Program Files\Google\Drive File Stream\launch.bat"
timeout /t 8 /nobreak >nul
echo         pokrenut.
echo.

echo   ====================================
echo   GOTOVO. Novo stanje diska C:
echo.
powershell -NoProfile -Command "$d=Get-PSDrive C; $f=[math]::Round($d.Free/1GB,1); $u=[math]::Round($d.Used/1GB,1); $p=[math]::Round($d.Used/($d.Used+$d.Free)*100,1); Write-Host \"     Slobodno: $f GB   Zauzeto: $u GB   ($p%%)\" -ForegroundColor Green"
echo.
echo   Fajlovi NISU obrisani - svi su na cloudu.
echo   Skidaju se automatski kad ih otvoris.
echo.
pause
