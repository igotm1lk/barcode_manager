

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path
import json
import argparse


class BuildManager:
    """Manages the build process for different platforms."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.build_dir = self.project_root / "build"
        self.dist_dir = self.project_root / "dist"
        self.spec_file = self.project_root / "barcode_manager.spec"
        self.current_platform = platform.system().lower()
        
    def setup_build_environment(self):
        """Setup the build environment."""
        print("Setting up build environment...")
        
        # Create build directories
        self.build_dir.mkdir(exist_ok=True)
        self.dist_dir.mkdir(exist_ok=True)
        
        # Install PyInstaller if not present
        try:
            import PyInstaller
            print(f"✓ PyInstaller {PyInstaller.__version__} found")
        except ImportError:
            print("Installing PyInstaller...")
            subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
            
        # Install additional build dependencies
        build_deps = [
            "pyinstaller",
            "auto-py-to-exe",  # GUI for PyInstaller
            "cx-freeze",       # Alternative to PyInstaller
            "py2app",          # macOS app creation
            "py2exe"           # Windows exe creation
        ]
        
        for dep in build_deps:
            try:
                __import__(dep.replace("-", "_"))
                print(f"✓ {dep} found")
            except ImportError:
                print(f"Installing {dep}...")
                subprocess.run([sys.executable, "-m", "pip", "install", dep], check=True)
                
    def create_spec_file(self):
        """Create PyInstaller spec file for the application."""
        spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

# Get the project root directory
project_root = Path(__file__).parent

# Define the main script
main_script = project_root / "secure_barcode_generator.py"

# Define data files to include
datas = [
    (str(project_root / "barcode_scanner.ico"), "."),
    (str(project_root / "requirements.txt"), "."),
    (str(project_root / "README.md"), "."),
    (str(project_root / "TEST_PLAN.md"), "."),
]

# Define hidden imports
hiddenimports = [
    'tkinter',
    'tkinter.ttk',
    'tkinter.messagebox',
    'tkinter.filedialog',
    'barcode',
    'barcode.writer',
    'openpyxl',
    'PIL',
    'PIL.Image',
    'PIL.ImageTk',
    'pathlib',
    'json',
    'hashlib',
    'secrets',
    'logging',
    'datetime',
    're',
    'os',
    'sys',
    'platform'
]

# Define binaries (platform-specific)
binaries = []

# Platform-specific configurations
if sys.platform == "win32":
    # Windows-specific settings
    icon_path = project_root / "barcode_scanner.ico"
    if icon_path.exists():
        icon = str(icon_path)
    else:
        icon = None
        
    a = Analysis(
        [str(main_script)],
        pathex=[str(project_root)],
        binaries=binaries,
        datas=datas,
        hiddenimports=hiddenimports,
        hookspath=[],
        hooksconfig={{}},
        runtime_hooks=[],
        excludes=[],
        win_no_prefer_redirects=False,
        win_private_assemblies=False,
        cipher=None,
        noarchive=False,
    )
    
    pyz = PYZ(a.pure, a.zipped_data, cipher=None)
    
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='BarcodeManager',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=icon,
        version_file=None
    )
    
elif sys.platform == "darwin":
    # macOS-specific settings
    icon_path = project_root / "barcode_scanner.ico"
    if icon_path.exists():
        icon = str(icon_path)
    else:
        icon = None
        
    a = Analysis(
        [str(main_script)],
        pathex=[str(project_root)],
        binaries=binaries,
        datas=datas,
        hiddenimports=hiddenimports,
        hookspath=[],
        hooksconfig={{}},
        runtime_hooks=[],
        excludes=[],
        win_no_prefer_redirects=False,
        win_private_assemblies=False,
        cipher=None,
        noarchive=False,
    )
    
    pyz = PYZ(a.pure, a.zipped_data, cipher=None)
    
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='BarcodeManager',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=icon,
        version_file=None
    )
    
    app = BUNDLE(
        exe,
        name='BarcodeManager.app',
        icon=icon,
        bundle_identifier='com.barcodemanager.app',
        info_plist={{
            'CFBundleName': 'Barcode Manager',
            'CFBundleDisplayName': 'Barcode Manager',
            'CFBundleVersion': '1.0.0',
            'CFBundleShortVersionString': '1.0.0',
            'CFBundleIdentifier': 'com.barcodemanager.app',
            'NSHighResolutionCapable': True,
            'LSMinimumSystemVersion': '10.13.0'
        }}
    )
    
else:
    # Linux-specific settings
    a = Analysis(
        [str(main_script)],
        pathex=[str(project_root)],
        binaries=binaries,
        datas=datas,
        hiddenimports=hiddenimports,
        hookspath=[],
        hooksconfig={{}},
        runtime_hooks=[],
        excludes=[],
        win_no_prefer_redirects=False,
        win_private_assemblies=False,
        cipher=None,
        noarchive=False,
    )
    
    pyz = PYZ(a.pure, a.zipped_data, cipher=None)
    
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='BarcodeManager',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=None,
        version_file=None
    )
'''
        
        with open(self.spec_file, 'w') as f:
            f.write(spec_content)
            
        print(f"✓ Created spec file: {self.spec_file}")
        
    def build_windows(self):
        """Build for Windows."""
        print("Building for Windows...")
        
        try:
            # Build with PyInstaller
            cmd = [
                "pyinstaller",
                "--onefile",
                "--windowed",
                "--name", "BarcodeManager",
                "--icon", "barcode_scanner.ico",
                "--add-data", "barcode_scanner.ico;.",
                "--add-data", "requirements.txt;.",
                "--add-data", "README.md;.",
                "--hidden-import", "tkinter",
                "--hidden-import", "barcode",
                "--hidden-import", "openpyxl",
                "--hidden-import", "PIL",
                "secure_barcode_generator.py"
            ]
            
            subprocess.run(cmd, check=True)
            print("✓ Windows build completed")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Windows build failed: {e}")
            return False
            
        return True
        
    def build_macos(self):
        """Build for macOS."""
        print("Building for macOS...")
        
        try:
            # Build with PyInstaller
            cmd = [
                "pyinstaller",
                "--onefile",
                "--windowed",
                "--name", "BarcodeManager",
                "--icon", "barcode_scanner.ico",
                "--add-data", "barcode_scanner.ico:.",
                "--add-data", "requirements.txt:.",
                "--add-data", "README.md:.",
                "--hidden-import", "tkinter",
                "--hidden-import", "barcode",
                "--hidden-import", "openpyxl",
                "--hidden-import", "PIL",
                "secure_barcode_generator.py"
            ]
            
            subprocess.run(cmd, check=True)
            print("✓ macOS build completed")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ macOS build failed: {e}")
            return False
            
        return True
        
    def build_linux(self):
        """Build for Linux."""
        print("Building for Linux...")
        
        try:
            # Build with PyInstaller
            cmd = [
                "pyinstaller",
                "--onefile",
                "--windowed",
                "--name", "BarcodeManager",
                "--add-data", "requirements.txt:.",
                "--add-data", "README.md:.",
                "--hidden-import", "tkinter",
                "--hidden-import", "barcode",
                "--hidden-import", "openpyxl",
                "--hidden-import", "PIL",
                "secure_barcode_generator.py"
            ]
            
            subprocess.run(cmd, check=True)
            print("✓ Linux build completed")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Linux build failed: {e}")
            return False
            
        return True
        
    def create_installer_windows(self):
        """Create Windows installer using NSIS."""
        print("Creating Windows installer...")
        
        try:
            # Install NSIS if not present
            subprocess.run(["winget", "install", "NSIS.NSIS"], check=True)
        except:
            print("Please install NSIS manually for Windows installer creation")
            return False
            
        # Create NSIS script
        nsis_script = self.project_root / "installer.nsi"
        nsis_content = f'''
!define APPNAME "Barcode Manager"
!define COMPANYNAME "Barcode Manager"
!define DESCRIPTION "Secure barcode generation and management application"
!define VERSIONMAJOR 1
!define VERSIONMINOR 0
!define VERSIONBUILD 0
!define HELPURL "https://github.com/your-repo/barcode-manager"
!define UPDATEURL "https://github.com/your-repo/barcode-manager"
!define ABOUTURL "https://github.com/your-repo/barcode-manager"
!define INSTALLSIZE 50000

RequestExecutionLevel admin
InstallDir "$PROGRAMFILES\\${{APPNAME}}"
Name "${{APPNAME}}"
outFile "BarcodeManagerSetup.exe"

!include LogicLib.nsh

page directory
page instfiles

!macro VerifyUserIsAdmin
UserInfo::GetAccountType
pop $0
${{If}} $0 != "admin"
    messageBox mb_iconstop "Administrator rights required!"
    setErrorLevel 740
    quit
${{EndIf}}
!macroend

function .onInit
    setShellVarContext all
    !insertmacro VerifyUserIsAdmin
functionEnd

section "install"
    setOutPath $INSTDIR
    file "dist\\BarcodeManager.exe"
    file "barcode_scanner.ico"
    file "README.md"
    file "TEST_PLAN.md"
    
    writeUninstaller "$INSTDIR\\uninstall.exe"
    
    createDirectory "$SMPROGRAMS\\${{APPNAME}}"
    createShortCut "$SMPROGRAMS\\${{APPNAME}}\\${{APPNAME}}.lnk" "$INSTDIR\\BarcodeManager.exe" "" "$INSTDIR\\barcode_scanner.ico"
    createShortCut "$SMPROGRAMS\\${{APPNAME}}\\Uninstall.lnk" "$INSTDIR\\uninstall.exe"
    
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "DisplayName" "${{APPNAME}}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "UninstallString" "$INSTDIR\\uninstall.exe"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "InstallLocation" "$INSTDIR"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "Publisher" "${{COMPANYNAME}}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "HelpLink" "${{HELPURL}}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "URLUpdateInfo" "${{UPDATEURL}}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "URLInfoAbout" "${{ABOUTURL}}"
    writeRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "DisplayVersion" "${{VERSIONMAJOR}}.${{VERSIONMINOR}}.${{VERSIONBUILD}}"
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "VersionMajor" ${{VERSIONMAJOR}}
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "VersionMinor" ${{VERSIONMINOR}}
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "NoModify" 1
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "NoRepair" 1
    writeRegDWORD HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}" "EstimatedSize" ${{INSTALLSIZE}}
sectionEnd

section "uninstall"
    delete "$INSTDIR\\BarcodeManager.exe"
    delete "$INSTDIR\\barcode_scanner.ico"
    delete "$INSTDIR\\README.md"
    delete "$INSTDIR\\TEST_PLAN.md"
    delete "$INSTDIR\\uninstall.exe"
    
    delete "$SMPROGRAMS\\${{APPNAME}}\\${{APPNAME}}.lnk"
    delete "$SMPROGRAMS\\${{APPNAME}}\\Uninstall.lnk"
    rmDir "$SMPROGRAMS\\${{APPNAME}}"
    rmDir "$INSTDIR"
    
    deleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APPNAME}}"
sectionEnd
'''
        
        with open(nsis_script, 'w') as f:
            f.write(nsis_content)
            
        # Compile NSIS script
        try:
            subprocess.run(["makensis", str(nsis_script)], check=True)
            print("✓ Windows installer created")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ Windows installer creation failed: {e}")
            return False
            
    def create_installer_linux(self):
        """Create Linux AppImage and .deb package."""
        print("Creating Linux packages...")
        
        # Create AppImage
        try:
            # Install appimagetool if not present
            subprocess.run(["sudo", "apt-get", "install", "-y", "appimagetool"], check=True)
            
            # Create AppDir structure
            appdir = self.build_dir / "BarcodeManager.AppDir"
            appdir.mkdir(exist_ok=True)
            
            # Copy executable
            shutil.copy2(self.dist_dir / "BarcodeManager", appdir / "BarcodeManager")
            
            # Create AppRun script
            apprun_content = '''#!/bin/bash
cd "$(dirname "$0")"
./BarcodeManager "$@"
'''
            with open(appdir / "AppRun", 'w') as f:
                f.write(apprun_content)
            os.chmod(appdir / "AppRun", 0o755)
            
            # Create desktop file
            desktop_content = '''[Desktop Entry]
Name=Barcode Manager
Comment=Secure barcode generation and management
Exec=BarcodeManager
Icon=barcode_scanner
Terminal=false
Type=Application
Categories=Office;
'''
            with open(appdir / "BarcodeManager.desktop", 'w') as f:
                f.write(desktop_content)
                
            # Create AppImage
            subprocess.run(["appimagetool", str(appdir), "BarcodeManager-x86_64.AppImage"], check=True)
            print("✓ Linux AppImage created")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Linux AppImage creation failed: {e}")
            
        # Create .deb package
        try:
            # Create debian directory structure
            deb_dir = self.build_dir / "barcode-manager_1.0.0_amd64"
            deb_dir.mkdir(exist_ok=True)
            
            # Create DEBIAN directory
            debian_dir = deb_dir / "DEBIAN"
            debian_dir.mkdir(exist_ok=True)
            
            # Create control file
            control_content = '''Package: barcode-manager
Version: 1.0.0
Section: office
Priority: optional
Architecture: amd64
Depends: python3-tk
Maintainer: Barcode Manager Team
Description: Secure barcode generation and management application
 A secure, production-ready application for generating barcodes
 and managing product data with Excel integration.
'''
            with open(debian_dir / "control", 'w') as f:
                f.write(control_content)
                
            # Create usr/bin directory
            usr_bin = deb_dir / "usr" / "bin"
            usr_bin.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.dist_dir / "BarcodeManager", usr_bin / "barcode-manager")
            os.chmod(usr_bin / "barcode-manager", 0o755)
            
            # Create .deb package
            subprocess.run(["dpkg-deb", "--build", str(deb_dir)], check=True)
            print("✓ Linux .deb package created")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Linux .deb package creation failed: {e}")
            
    def clean_build(self):
        """Clean build artifacts."""
        print("Cleaning build artifacts...")
        
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
            
        if self.dist_dir.exists():
            shutil.rmtree(self.dist_dir)
            
        if self.spec_file.exists():
            self.spec_file.unlink()
            
        print("✓ Build artifacts cleaned")
        
    def build_all(self):
        """Build for all platforms."""
        print("Building for all platforms...")
        
        self.setup_build_environment()
        self.create_spec_file()
        
        success = True
        
        if self.current_platform == "windows":
            success &= self.build_windows()
            success &= self.create_installer_windows()
        elif self.current_platform == "darwin":
            success &= self.build_macos()
        elif self.current_platform == "linux":
            success &= self.build_linux()
            success &= self.create_installer_linux()
            
        if success:
            print("✓ All builds completed successfully")
        else:
            print("✗ Some builds failed")
            
        return success


def main():
    """Main build function."""
    parser = argparse.ArgumentParser(description="Build Barcode Manager for different platforms")
    parser.add_argument("--platform", choices=["windows", "macos", "linux", "all"], 
                       default="all", help="Target platform")
    parser.add_argument("--clean", action="store_true", help="Clean build artifacts")
    parser.add_argument("--installer", action="store_true", help="Create installer packages")
    
    args = parser.parse_args()
    
    builder = BuildManager()
    
    if args.clean:
        builder.clean_build()
        return
        
    if args.platform == "all":
        builder.build_all()
    elif args.platform == "windows":
        builder.setup_build_environment()
        builder.create_spec_file()
        builder.build_windows()
        if args.installer:
            builder.create_installer_windows()
    elif args.platform == "macos":
        builder.setup_build_environment()
        builder.create_spec_file()
        builder.build_macos()
    elif args.platform == "linux":
        builder.setup_build_environment()
        builder.create_spec_file()
        builder.build_linux()
        if args.installer:
            builder.create_installer_linux()


if __name__ == "__main__":
    main()
