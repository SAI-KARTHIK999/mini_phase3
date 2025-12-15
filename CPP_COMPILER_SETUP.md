# C++ Compiler Setup Guide

This guide helps you set up a C++ compiler for the interview practice platform's code execution feature.

## Quick Check

To check if your C++ compiler is already set up:

```bash
python backend/check_cpp_compiler.py
```

## Installation Instructions

### Windows

#### Option 1: MSYS2 (Recommended)

1. Download and install MSYS2 from: https://www.msys2.org/
2. Open MSYS2 terminal (not PowerShell/CMD)
3. Update package database:
   ```bash
   pacman -Sy
   ```
4. Install MinGW-w64:
   ```bash
   pacman -S mingw-w64-x86_64-gcc
   ```
5. Add to System PATH:
   - Open System Properties → Environment Variables
   - Add `C:\msys64\mingw64\bin` to your PATH
   - Restart your terminal/PowerShell
6. Verify installation:
   ```bash
   python backend/check_cpp_compiler.py
   ```

#### Option 2: Chocolatey (If Installed)

```powershell
choco install mingw
```

Then restart your terminal and verify:
```powershell
python backend/check_cpp_compiler.py
```

#### Option 3: TDM-GCC

1. Download from: https://jmeubank.github.io/tdm-gcc/
2. Install TDM-GCC
3. Add `C:\TDM-GCC-64\bin` to your system PATH
4. Restart terminal and verify

### Linux

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install g++
```

#### Fedora
```bash
sudo dnf install gcc-c++
```

#### Arch Linux
```bash
sudo pacman -S gcc
```

#### openSUSE
```bash
sudo zypper install gcc-c++
```

### macOS

#### Option 1: Homebrew (Recommended)
```bash
brew install gcc
```

#### Option 2: Xcode Command Line Tools
```bash
xcode-select --install
```

## Verification

After installation, verify the compiler is working:

```bash
python backend/check_cpp_compiler.py
```

You should see:
```
✓ C++ Compiler Found: g++
Version Info: g++ (GCC) x.x.x
✓ C++ compiler is ready to use!
```

## Health Check

The backend health endpoint also reports compiler status:

```bash
curl http://localhost:5001/api/health
```

Look for:
```json
{
  "cpp_compiler_available": true,
  "cpp_compiler_path": "g++"
}
```

## Troubleshooting

### Compiler Not Found After Installation

1. **Restart your terminal** - PATH changes require a new terminal session
2. **Verify PATH** - Check that the compiler directory is in your PATH:
   ```bash
   # Windows PowerShell
   $env:PATH
   
   # Linux/Mac
   echo $PATH
   ```
3. **Test compiler directly**:
   ```bash
   g++ --version
   ```
4. **Run check script**:
   ```bash
   python backend/check_cpp_compiler.py
   ```

### Compiler Found But Code Won't Compile

1. Check compiler version supports C++17:
   ```bash
   g++ --version
   ```
   You need GCC 7.0+ or Clang 5.0+

2. Test compilation manually:
   ```bash
   echo '#include <iostream>
   int main() { std::cout << "Hello"; return 0; }' > test.cpp
   g++ -std=c++17 test.cpp -o test
   ./test
   ```

### Windows-Specific Issues

- **MSYS2 PATH**: Make sure you added `C:\msys64\mingw64\bin` (not `C:\msys64\usr\bin`)
- **Multiple Installations**: If you have multiple MinGW installations, ensure the correct one is first in PATH
- **Antivirus**: Some antivirus software may block compiler execution. Add an exception if needed.

## Support

If you continue to have issues:

1. Run the check script and note the output
2. Check the backend logs when running code
3. Verify the compiler works outside the application
4. Check the `/api/health` endpoint for compiler status

## Notes

- The compiler path is cached after first detection for performance
- The backend automatically detects compilers in common installation locations
- Both g++ and clang++ are supported
- C++17 standard is required for code execution

