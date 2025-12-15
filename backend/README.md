# Backend - AI Interview Bot

This folder contains the Flask backend used to accept interview video uploads, run transcription and analysis, and persist results.

Quick start (Windows PowerShell):

1. Create and activate a virtual environment

```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
```

2. Install dependencies

```powershell
pip install -r requirements.txt
# Note: 'whisper' may require additional system dependencies (ffmpeg). Install ffmpeg for Windows and ensure it's on PATH.
```

3. Run the server

```powershell
python app.py
```

## C++ Compiler Setup (Required for Code Execution)

The backend requires a C++ compiler (g++ or clang++) to compile and execute C++ code in the practice problems feature.

### Quick Check

Run the compiler check script to verify your setup:

```powershell
python backend/check_cpp_compiler.py
```

### Installation

**Windows:**
1. **Option 1 (Recommended):** Install MSYS2 from https://www.msys2.org/
   - After installation, open MSYS2 terminal and run: `pacman -S mingw-w64-x86_64-gcc`
   - Add `C:\msys64\mingw64\bin` to your system PATH
   - Restart your terminal

2. **Option 2:** Use the setup script (if Chocolatey is installed):
   ```powershell
   backend\setup_cpp_compiler.bat
   ```

3. **Option 3:** Install TDM-GCC from https://jmeubank.github.io/tdm-gcc/
   - Add `C:\TDM-GCC-64\bin` to your system PATH

**Linux:**
```bash
# Ubuntu/Debian
sudo apt-get install g++

# Fedora
sudo dnf install gcc-c++

# Arch
sudo pacman -S gcc
```

**macOS:**
```bash
# Using Homebrew
brew install gcc

# Or install Xcode Command Line Tools
xcode-select --install
```

### Verification

After installation, verify the compiler is detected:

```powershell
python backend/check_cpp_compiler.py
```

The health check endpoint also reports compiler status:
```powershell
curl http://localhost:5001/api/health
```

## Notes

- If you don't have MongoDB running locally, the app will continue in 'no-db' mode and still accept uploads and run local analysis functions.
- Large models (whisper, DeepFace) can use significant RAM and may take time to load. Consider using smaller models or running on a machine with enough resources.
- The C++ compiler is cached after first detection to improve performance.
