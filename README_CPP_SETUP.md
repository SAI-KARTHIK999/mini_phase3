# C++ Compiler Setup - Quick Start Guide

## ⚡ Fastest Setup (Windows)

**Just run this command:**
```powershell
backend\quick_setup_cpp.bat
```

This script will:
- Check if compiler is already installed
- Try automatic installation via PowerShell
- Provide manual instructions if needed

## 🔍 Check Current Status

To see if your compiler is set up:
```bash
python backend/check_cpp_compiler.py
```

## 📦 Installation Methods

### Windows - Option 1: MSYS2 (Most Reliable) ⭐

1. **Download MSYS2**: https://www.msys2.org/
2. **Install** (default: `C:\msys64`)
3. **Open MSYS2 terminal** (NOT PowerShell/CMD)
4. **Update packages**:
   ```bash
   pacman -Sy
   ```
5. **Install compiler**:
   ```bash
   pacman -S mingw-w64-x86_64-gcc
   ```
6. **Add to PATH**:
   - Press `Win + X` → System → Advanced system settings
   - Environment Variables → User variables → Path → Edit
   - New → Add: `C:\msys64\mingw64\bin`
   - OK on all dialogs
7. **Restart terminal** and verify:
   ```bash
   python backend/check_cpp_compiler.py
   ```

### Windows - Option 2: Chocolatey

If you have Chocolatey installed:
```powershell
choco install mingw -y
```
Then restart terminal.

### Windows - Option 3: TDM-GCC

1. Download: https://jmeubank.github.io/tdm-gcc/
2. Run installer
3. **Check "Add to PATH" during installation**
4. Restart terminal

### Linux

```bash
# Ubuntu/Debian
sudo apt-get update && sudo apt-get install g++

# Fedora
sudo dnf install gcc-c++

# Arch
sudo pacman -S gcc
```

### macOS

```bash
# Homebrew
brew install gcc

# Or Xcode Command Line Tools
xcode-select --install
```

## ✅ Verification

After installation:

1. **Restart your terminal** (important!)
2. **Check compiler**:
   ```bash
   python backend/check_cpp_compiler.py
   ```
3. **Check via API** (if backend is running):
   ```bash
   curl http://localhost:5001/api/health
   ```

You should see:
```
✓ C++ Compiler Found: g++
✓ C++ compiler is ready to use!
```

## 🐛 Troubleshooting

### "Compiler not found" after installation

1. **Restart terminal** - PATH changes require new session
2. **Verify PATH**:
   ```powershell
   # PowerShell
   $env:PATH
   
   # Check if g++ works
   g++ --version
   ```
3. **Run check script**:
   ```bash
   python backend/check_cpp_compiler.py
   ```

### Backend shows compiler not found

1. **Restart backend server** after installing compiler
2. **Check health endpoint**:
   ```bash
   curl http://localhost:5001/api/health
   ```
3. **Check backend startup logs** - it will show compiler status

### Windows: "The system cannot find the file specified"

This means `g++` is not in your PATH. Solutions:

1. **Verify installation location**:
   - MSYS2: `C:\msys64\mingw64\bin\g++.exe`
   - TDM-GCC: `C:\TDM-GCC-64\bin\g++.exe`
   
2. **Add to PATH manually**:
   - Find where `g++.exe` is installed
   - Add that directory to system PATH
   - Restart terminal and backend

3. **Use full path** (temporary workaround):
   - Edit `backend/app.py` and hardcode the path (not recommended)

## 📝 Notes

- The compiler path is **cached** after first detection
- Backend checks compiler on **startup** and shows status
- Both **g++** and **clang++** are supported
- **C++17** standard is required

## 🆘 Still Having Issues?

1. Run: `python backend/check_cpp_compiler.py`
2. Check backend startup logs
3. Verify compiler works outside the app: `g++ --version`
4. See detailed guide: `CPP_COMPILER_SETUP.md`

