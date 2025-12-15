#!/usr/bin/env python3
"""
C++ Compiler Check and Setup Script
Checks if a C++ compiler is available and provides installation instructions.
"""

import os
import sys
import subprocess
import glob
import platform

def find_compiler():
    """Find available C++ compiler."""
    compiler_candidates = ["g++", "g++.exe", "clang++", "clang++.exe"]
    
    # On Windows, check common MinGW installation paths
    if os.name == "nt":
        common_paths = [
            r"C:\MinGW\bin\g++.exe",
            r"C:\MinGW-w64\bin\g++.exe",
            r"C:\msys64\mingw64\bin\g++.exe",
            r"C:\msys64\ucrt64\bin\g++.exe",
            r"C:\msys64\clang64\bin\g++.exe",
            r"C:\TDM-GCC-64\bin\g++.exe",
            r"C:\mingw64\bin\g++.exe",
        ]
        
        # Check Program Files
        program_files_paths = [
            r"C:\Program Files\mingw-w64\*\mingw64\bin\g++.exe",
            r"C:\Program Files (x86)\mingw-w64\*\mingw64\bin\g++.exe",
        ]
        for pattern in program_files_paths:
            matches = glob.glob(pattern)
            common_paths.extend(matches)
        
        # Check user AppData
        user_profile = os.environ.get('USERPROFILE', '')
        if user_profile:
            appdata_paths = [
                os.path.join(user_profile, r"AppData\Local\Programs\mingw-w64\*\mingw64\bin\g++.exe"),
            ]
            for pattern in appdata_paths:
                matches = glob.glob(pattern)
                common_paths.extend(matches)
        
        for path in common_paths:
            if os.path.exists(path):
                compiler_candidates.insert(0, path)
    
    # Test each compiler
    for compiler in compiler_candidates:
        try:
            test_result = subprocess.run(
                [compiler, "--version"],
                capture_output=True,
                timeout=5,
                text=True,
                shell=os.name == "nt" and not os.path.isabs(compiler)
            )
            output = (test_result.stdout or "") + (test_result.stderr or "")
            if any(keyword in output.lower() for keyword in ["g++", "clang", "gcc", "gnu"]):
                return compiler
        except:
            continue
    
    return None

def print_installation_instructions():
    """Print installation instructions based on the operating system."""
    print("\n" + "="*70)
    print("C++ COMPILER INSTALLATION INSTRUCTIONS")
    print("="*70)
    
    if os.name == "nt":  # Windows
        print("\nFor Windows, you have several options:\n")
        print("OPTION 1: Install MinGW-w64 (Recommended)")
        print("-" * 70)
        print("1. Download MinGW-w64 from: https://www.mingw-w64.org/downloads/")
        print("   Or use MSYS2: https://www.msys2.org/")
        print("2. Install MSYS2, then run in MSYS2 terminal:")
        print("   pacman -S mingw-w64-x86_64-gcc")
        print("3. Add to PATH: C:\\msys64\\mingw64\\bin")
        print("\nOPTION 2: Use Chocolatey (if installed)")
        print("-" * 70)
        print("   choco install mingw")
        print("\nOPTION 3: Use TDM-GCC")
        print("-" * 70)
        print("   Download from: https://jmeubank.github.io/tdm-gcc/")
        print("   Install and add to PATH: C:\\TDM-GCC-64\\bin")
        print("\nAfter installation, restart this script to verify.")
    else:  # Linux/Mac
        print("\nFor Linux/Mac:\n")
        if platform.system() == "Darwin":  # macOS
            print("OPTION 1: Install via Homebrew (Recommended)")
            print("-" * 70)
            print("   brew install gcc")
            print("\nOPTION 2: Install Xcode Command Line Tools")
            print("-" * 70)
            print("   xcode-select --install")
        else:  # Linux
            print("Install g++ using your package manager:")
            print("-" * 70)
            print("   Ubuntu/Debian: sudo apt-get install g++")
            print("   Fedora:        sudo dnf install gcc-c++")
            print("   Arch:          sudo pacman -S gcc")
            print("   openSUSE:      sudo zypper install gcc-c++")
    
    print("\n" + "="*70)

def main():
    print("C++ Compiler Check")
    print("="*70)
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Architecture: {platform.machine()}")
    print()
    
    compiler = find_compiler()
    
    if compiler:
        print(f"✓ C++ Compiler Found: {compiler}")
        print()
        try:
            # Get version info
            result = subprocess.run(
                [compiler, "--version"],
                capture_output=True,
                timeout=5,
                text=True
            )
            version_output = (result.stdout or result.stderr or "").split('\n')[0]
            print(f"Version Info: {version_output}")
            print()
            print("✓ C++ compiler is ready to use!")
            return 0
        except Exception as e:
            print(f"⚠ Warning: Found compiler but couldn't get version: {e}")
            return 1
    else:
        print("✗ C++ Compiler NOT Found")
        print()
        print("The C++ compiler (g++ or clang++) is required to compile and run C++ code.")
        print_installation_instructions()
        return 1

if __name__ == "__main__":
    sys.exit(main())

