@echo off
REM Quick C++ Compiler Setup Script
REM This script provides the easiest way to set up C++ compiler on Windows

echo ========================================
echo C++ Compiler Quick Setup
echo ========================================
echo.

REM Check if compiler already exists
python backend\check_cpp_compiler.py >nul 2>&1
if %ERRORLEVEL% == 0 (
    echo Compiler is already installed!
    python backend\check_cpp_compiler.py
    pause
    exit /b 0
)

echo Compiler not found. Starting setup...
echo.

REM Try PowerShell script first (more powerful)
where powershell >nul 2>&1
if %ERRORLEVEL% == 0 (
    echo Attempting automatic installation via PowerShell...
    echo.
    powershell -ExecutionPolicy Bypass -File "backend\install_cpp_compiler.ps1"
    if %ERRORLEVEL% == 0 (
        echo.
        echo Setup complete! Please restart your terminal.
        pause
        exit /b 0
    )
    echo.
    echo Automatic installation failed or was skipped.
    echo.
)

REM Fall back to manual instructions
echo ========================================
echo Manual Installation Required
echo ========================================
echo.
echo Please choose one of these options:
echo.
echo OPTION 1: MSYS2 (Recommended - Most Reliable)
echo ----------------------------------------
echo 1. Download MSYS2 from: https://www.msys2.org/
echo 2. Install MSYS2 (default location: C:\msys64)
echo 3. Open MSYS2 terminal (NOT PowerShell/CMD)
echo 4. Run: pacman -Sy
echo 5. Run: pacman -S mingw-w64-x86_64-gcc
echo 6. Add C:\msys64\mingw64\bin to your system PATH:
echo    - Press Win+X, select "System"
echo    - Click "Advanced system settings"
echo    - Click "Environment Variables"
echo    - Under "User variables", select "Path" and click "Edit"
echo    - Click "New" and add: C:\msys64\mingw64\bin
echo    - Click OK on all dialogs
echo 7. Close and restart your terminal
echo 8. Run: python backend\check_cpp_compiler.py
echo.
echo OPTION 2: Chocolatey (If you have it installed)
echo ----------------------------------------
echo Run in PowerShell as Administrator:
echo   choco install mingw -y
echo Then restart terminal and verify.
echo.
echo OPTION 3: TDM-GCC (Simple Installer)
echo ----------------------------------------
echo 1. Download from: https://jmeubank.github.io/tdm-gcc/
echo 2. Run the installer
echo 3. During installation, check "Add to PATH"
echo 4. Restart terminal and verify
echo.
echo After installation, run: python backend\check_cpp_compiler.py
echo.
pause

