# C++ Compiler Setup - Complete Instructions

## 🚀 Quick Start

**For Windows users, the fastest way:**

1. **Run the quick setup script:**
   ```powershell
   backend\quick_setup_cpp.bat
   ```

2. **Or use PowerShell (more automated):**
   ```powershell
   powershell -ExecutionPolicy Bypass -File backend\install_cpp_compiler.ps1
   ```

3. **Restart your terminal** after installation

4. **Verify it works:**
   ```bash
   python backend/check_cpp_compiler.py
   ```

## 📋 What Was Added

To help you set up the C++ compiler, I've created:

1. **`backend/quick_setup_cpp.bat`** - Main setup script (start here!)
2. **`backend/install_cpp_compiler.ps1`** - Advanced PowerShell installer
3. **`backend/check_cpp_compiler.py`** - Compiler verification tool
4. **`backend/setup_cpp_compiler.bat`** - Alternative setup script
5. **`README_CPP_SETUP.md`** - Quick reference guide
6. **`CPP_COMPILER_SETUP.md`** - Detailed setup guide

## 🔧 Manual Installation (If Scripts Don't Work)

### Windows - MSYS2 Method (Recommended)

1. **Download MSYS2**: https://www.msys2.org/
2. **Install** to default location (`C:\msys64`)
3. **Open MSYS2 terminal** (important: use MSYS2 terminal, not PowerShell!)
4. **Run these commands:**
   ```bash
   pacman -Sy
   pacman -S mingw-w64-x86_64-gcc
   ```
5. **Add to Windows PATH:**
   - Press `Win + X` → System
   - Advanced system settings → Environment Variables
   - Under "User variables", select "Path" → Edit
   - New → Add: `C:\msys64\mingw64\bin`
   - Click OK on all dialogs
6. **Close ALL terminals** and open a new one
7. **Verify:**
   ```bash
   python backend/check_cpp_compiler.py
   ```

### Alternative: TDM-GCC (Easier but less common)

1. Download: https://jmeubank.github.io/tdm-gcc/
2. Run installer
3. **Important:** Check "Add to PATH" during installation
4. Restart terminal

## ✅ Verification Steps

After installation:

1. **Check compiler directly:**
   ```bash
   g++ --version
   ```
   Should show version info.

2. **Run check script:**
   ```bash
   python backend/check_cpp_compiler.py
   ```
   Should show: `✓ C++ Compiler Found`

3. **Start backend and check logs:**
   ```bash
   python backend/app.py
   ```
   Should show: `✓ C++ Compiler Found: g++`

4. **Check health endpoint:**
   ```bash
   curl http://localhost:5001/api/health
   ```
   Should show: `"cpp_compiler_available": true`

## 🐛 Common Issues

### Issue: "Compiler not found" after installation

**Solution:**
- **Restart your terminal** - This is the #1 cause!
- PATH changes only take effect in new terminal sessions
- Close ALL terminal windows and open a new one

### Issue: "The system cannot find the file specified"

**Solution:**
- Verify `g++` is in PATH: `g++ --version` in terminal
- If that fails, PATH wasn't set correctly
- Re-add the bin directory to PATH (see manual installation step 5)
- Restart terminal again

### Issue: Scripts don't work

**Solution:**
- Use manual MSYS2 installation (most reliable)
- Or install TDM-GCC with "Add to PATH" checked
- Then verify with check script

### Issue: Backend still shows compiler not found

**Solution:**
1. Make sure compiler works in terminal: `g++ --version`
2. **Restart the backend server** after installing compiler
3. Check backend startup logs for compiler status

## 📝 Important Notes

- **Always restart terminal** after PATH changes
- **Restart backend server** after installing compiler
- The compiler path is **cached** - restart backend to refresh
- Backend checks compiler on **startup** and shows status

## 🎯 Success Indicators

You'll know it's working when:

1. ✅ `g++ --version` works in terminal
2. ✅ `python backend/check_cpp_compiler.py` shows success
3. ✅ Backend startup shows: `✓ C++ Compiler Found`
4. ✅ `/api/health` shows: `"cpp_compiler_available": true`
5. ✅ Code execution works in the practice interface

## 🆘 Still Need Help?

1. Run: `python backend/check_cpp_compiler.py` and share the output
2. Check: `g++ --version` in your terminal
3. Verify PATH contains the compiler directory
4. Check backend startup logs for compiler detection messages

The backend will now show helpful messages on startup if the compiler is missing!

