@echo off
echo Trafik Yonetim Sistemi Baslatiliyor...
echo.

@echo off
cd /d "%~dp0"

REM Sanal ortamı aktive et
call backend\venv\Scripts\activate

cd /d "%~dp0"

echo [1/4] Python backend baslatiliyor...
start "Maestro Emulator" cmd /k "cd backend && python maestro_emulator.py"
timeout /t 2 /nobreak > nul

start "Central Control" cmd /k "cd backend && python central_control.py"
timeout /t 2 /nobreak > nul

start "Edge Emulator" cmd /k "cd backend && python edge_emulator.py"
timeout /t 3 /nobreak > nul

start "Traffic Simulator" cmd /k "cd backend && python traffic_simulator.py"
timeout /t 3 /nobreak > nul

echo [2/4] Nuxt frontend baslatiliyor...
start "Nuxt Dev Server" cmd /k "npm run dev"

echo.
echo ========================================
echo Tum servisler baslatildi!
echo ========================================
echo.
echo Maestro Emulator: localhost:5000
echo Central Control: localhost:7000
echo Edge Emulator:    localhost:6000
echo Nuxt Frontend:    localhost:3000
echo.
echo Kapatmak icin tum CMD pencerelerini kapatin.
echo.
pause