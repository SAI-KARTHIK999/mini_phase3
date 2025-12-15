@echo off
REM C++ Compiler Setup Script for Windows
REM This script helps set up MinGW-w64 for C++ compilation

echo ========================================
echo C++ Compiler Setup for Windows
echo ========================================
echo.

REM Check if g++ is already available
python backend\check_cpp_compiler.py
if %ERRORLEVEL% == 0 (
    echo.
    echo Compiler is already set up!
    pause
    exit /b 0
)

echo.
echo Compiler not found. Setting up...
echo.

REM Check if Chocolatey is available
where choco >nul 2>&1
if %ERRORLEVEL% == 0 (
    echo Found Chocolatey. Installing MinGW...
    echo.
    choco install mingw -y
    if %ERRORLEVEL% == 0 (
        echo.
        echo MinGW installed successfully!
        echo Please restart your terminal and run: python backend\check_cpp_compiler.py
        pause
        exit /b 0
    )
)

echo.
echo Chocolatey not found. Manual installation required.
echo.
echo Please follow these steps:
echo 1. Download MSYS2 from: https://www.msys2.org/
echo 2. Install MSYS2
echo 3. Open MSYS2 terminal and run: pacman -S mingw-w64-x86_64-gcc
echo 4. Add C:\msys64\mingw64\bin to your system PATH
echo 5. Restart your terminal
echo 6. Run: python backend\check_cpp_compiler.py
echo.
pause

