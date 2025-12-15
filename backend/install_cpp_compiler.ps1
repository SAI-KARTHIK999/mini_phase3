# PowerShell script to automatically install and configure MinGW-w64 for C++ compilation
# Run this script as Administrator for best results

param(
    [switch]$Force,
    [string]$InstallPath = "$env:LOCALAPPDATA\MinGW-w64"
)

$ErrorActionPreference = "Stop"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "C++ Compiler Auto-Installer" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if compiler already exists
Write-Host "Checking for existing C++ compiler..." -ForegroundColor Yellow
$existingCompiler = python backend\check_cpp_compiler.py 2>&1
if ($LASTEXITCODE -eq 0 -and -not $Force) {
    Write-Host "✓ C++ compiler is already installed!" -ForegroundColor Green
    Write-Host $existingCompiler
    exit 0
}

Write-Host "Compiler not found. Proceeding with installation..." -ForegroundColor Yellow
Write-Host ""

# Check if Chocolatey is available
Write-Host "Checking for Chocolatey package manager..." -ForegroundColor Yellow
$chocoAvailable = $false
try {
    $chocoVersion = choco --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        $chocoAvailable = $true
        Write-Host "✓ Chocolatey found: $chocoVersion" -ForegroundColor Green
    }
} catch {
    Write-Host "✗ Chocolatey not found" -ForegroundColor Red
}

if ($chocoAvailable) {
    Write-Host ""
    Write-Host "Installing MinGW via Chocolatey..." -ForegroundColor Yellow
    try {
        choco install mingw -y --force
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ MinGW installed successfully via Chocolatey!" -ForegroundColor Green
            Write-Host ""
            Write-Host "Please restart your terminal and run: python backend\check_cpp_compiler.py" -ForegroundColor Cyan
            exit 0
        }
    } catch {
        Write-Host "✗ Chocolatey installation failed: $_" -ForegroundColor Red
    }
}

# Alternative: Try to download and extract MinGW-w64
Write-Host ""
Write-Host "Attempting to download MinGW-w64..." -ForegroundColor Yellow

$downloadUrl = "https://github.com/brechtsanders/winlibs_mingw/releases/download/13.2.0-16.0.6-11.0.0-ucrt-r1/winlibs-x86_64-posix-seh-gcc-13.2.0-mingw-w64ucrt-11.0.0-r1.7z"
$zipPath = "$env:TEMP\mingw-w64.7z"
$extractPath = $InstallPath

try {
    # Check if 7-Zip is available
    $7zipPath = $null
    $7zipLocations = @(
        "C:\Program Files\7-Zip\7z.exe",
        "C:\Program Files (x86)\7-Zip\7z.exe",
        "$env:ProgramFiles\7-Zip\7z.exe"
    )
    
    foreach ($location in $7zipLocations) {
        if (Test-Path $location) {
            $7zipPath = $location
            break
        }
    }
    
    if (-not $7zipPath) {
        Write-Host "✗ 7-Zip is required to extract MinGW-w64" -ForegroundColor Red
        Write-Host ""
        Write-Host "Please install 7-Zip from: https://www.7-zip.org/" -ForegroundColor Yellow
        Write-Host "Or use one of these manual installation methods:" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "OPTION 1: Install MSYS2 (Recommended)" -ForegroundColor Cyan
        Write-Host "  1. Download from: https://www.msys2.org/" -ForegroundColor White
        Write-Host "  2. Install MSYS2" -ForegroundColor White
        Write-Host "  3. Open MSYS2 terminal and run: pacman -S mingw-w64-x86_64-gcc" -ForegroundColor White
        Write-Host "  4. Add C:\msys64\mingw64\bin to your PATH" -ForegroundColor White
        Write-Host ""
        Write-Host "OPTION 2: Install via Chocolatey" -ForegroundColor Cyan
        Write-Host "  choco install mingw -y" -ForegroundColor White
        Write-Host ""
        Write-Host "OPTION 3: Install TDM-GCC" -ForegroundColor Cyan
        Write-Host "  Download from: https://jmeubank.github.io/tdm-gcc/" -ForegroundColor White
        exit 1
    }
    
    Write-Host "Downloading MinGW-w64 (this may take a few minutes)..." -ForegroundColor Yellow
    $ProgressPreference = 'SilentlyContinue'
    Invoke-WebRequest -Uri $downloadUrl -OutFile $zipPath -UseBasicParsing
    
    if (-not (Test-Path $zipPath)) {
        throw "Download failed"
    }
    
    Write-Host "Extracting MinGW-w64..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force -Path $extractPath | Out-Null
    
    & $7zipPath x "$zipPath" -o"$extractPath" -y | Out-Null
    
    # Find the bin directory
    $binPath = Get-ChildItem -Path $extractPath -Recurse -Directory -Filter "bin" | 
               Where-Object { Test-Path (Join-Path $_.FullName "g++.exe") } | 
               Select-Object -First 1
    
    if ($binPath) {
        $gppPath = Join-Path $binPath.FullName "g++.exe"
        Write-Host "✓ MinGW-w64 extracted to: $extractPath" -ForegroundColor Green
        Write-Host "✓ Found g++ at: $gppPath" -ForegroundColor Green
        
        # Add to PATH for current session
        $env:Path += ";$($binPath.FullName)"
        
        Write-Host ""
        Write-Host "Adding to system PATH..." -ForegroundColor Yellow
        
        # Try to add to system PATH
        try {
            $currentPath = [Environment]::GetEnvironmentVariable("Path", "User")
            if ($currentPath -notlike "*$($binPath.FullName)*") {
                [Environment]::SetEnvironmentVariable("Path", "$currentPath;$($binPath.FullName)", "User")
                Write-Host "✓ Added to user PATH" -ForegroundColor Green
            }
        } catch {
            Write-Host "⚠ Could not add to system PATH automatically" -ForegroundColor Yellow
            Write-Host "  Please manually add this to your PATH:" -ForegroundColor Yellow
            Write-Host "  $($binPath.FullName)" -ForegroundColor Cyan
        }
        
        Write-Host ""
        Write-Host "✓ Installation complete!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Please restart your terminal and run:" -ForegroundColor Cyan
        Write-Host "  python backend\check_cpp_compiler.py" -ForegroundColor White
        
        # Clean up
        Remove-Item $zipPath -ErrorAction SilentlyContinue
        
        exit 0
    } else {
        throw "Could not find g++.exe in extracted files"
    }
    
} catch {
    Write-Host "✗ Automatic installation failed: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please use manual installation:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "OPTION 1: Install MSYS2 (Recommended)" -ForegroundColor Cyan
    Write-Host "  1. Download from: https://www.msys2.org/" -ForegroundColor White
    Write-Host "  2. Install MSYS2" -ForegroundColor White
    Write-Host "  3. Open MSYS2 terminal and run: pacman -S mingw-w64-x86_64-gcc" -ForegroundColor White
    Write-Host "  4. Add C:\msys64\mingw64\bin to your PATH" -ForegroundColor White
    Write-Host ""
    Write-Host "OPTION 2: Install via Chocolatey" -ForegroundColor Cyan
    Write-Host "  choco install mingw -y" -ForegroundColor White
    Write-Host ""
    Write-Host "OPTION 3: Install TDM-GCC" -ForegroundColor Cyan
    Write-Host "  Download from: https://jmeubank.github.io/tdm-gcc/" -ForegroundColor White
    exit 1
}

