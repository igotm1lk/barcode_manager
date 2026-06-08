
import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path
import argparse
import json
import tempfile
import logging
from typing import Dict, Any, List, Optional


class InstallerCreator:
    """Creates installers for different platforms."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.dist_dir = self.project_root / "dist"
        self.installer_dir = self.project_root / "installers"
        self.installer_dir.mkdir(exist_ok=True)
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging for installer creation."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.project_root / "installer.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def create_windows_nsis_installer(self, exe_path: str) -> bool:
        """Create Windows NSIS installer."""
        print("Creating Windows NSIS installer...")
        
        try:
            # Check if NSIS is installed
            subprocess.run(["makensis", "/VERSION"], check=True, capture_output=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("NSIS not found. Installing...")
            try:
                subprocess.run(["winget", "install", "NSIS.NSIS"], check=True)
            except subprocess.CalledProcessError:
                print("Please install NSIS manually from https://nsis.sourceforge.io/")
                return False
                
        # Create NSIS script
        nsis_script = self.installer_dir / "barcode_manager.nsi"
        nsis_content = f'''!define APPNAME "Barcode Manager"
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
    file "{exe_path}"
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
            print("✓ Windows NSIS installer created")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ NSIS installer creation failed: {e}")
            return False
            
    def create_windows_msi_installer(self, exe_path: str) -> bool:
        """Create Windows MSI installer using WiX Toolset."""
        print("Creating Windows MSI installer...")
        
        try:
            # Check if WiX is installed
            subprocess.run(["candle", "-?"], check=True, capture_output=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("WiX Toolset not found. Installing...")
            try:
                subprocess.run(["winget", "install", "WiXToolset.WiXToolset"], check=True)
            except subprocess.CalledProcessError:
                print("Please install WiX Toolset manually from https://wixtoolset.org/")
                return False
                
        # Create WiX source file
        wxs_file = self.installer_dir / "barcode_manager.wxs"
        wxs_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<Wix xmlns="http://schemas.microsoft.com/wix/2006/wi">
  <Product Id="*" Name="Barcode Manager" Language="1033" Version="1.0.0.0" Manufacturer="Barcode Manager" UpgradeCode="PUT-GUID-HERE">
    <Package InstallerVersion="200" Compressed="yes" InstallScope="perMachine" />
    
    <MajorUpgrade DowngradeErrorMessage="A newer version of [ProductName] is already installed." />
    <MediaTemplate />
    
    <Feature Id="ProductFeature" Title="Barcode Manager" Level="1">
      <ComponentGroupRef Id="ProductComponents" />
    </Feature>
  </Product>
  
  <Fragment>
    <Directory Id="TARGETDIR" Name="SourceDir">
      <Directory Id="ProgramFilesFolder">
        <Directory Id="INSTALLFOLDER" Name="BarcodeManager" />
      </Directory>
      <Directory Id="ProgramMenuFolder">
        <Directory Id="ProgramMenuDir" Name="Barcode Manager" />
      </Directory>
    </Directory>
  </Fragment>
  
  <Fragment>
    <ComponentGroup Id="ProductComponents" Directory="INSTALLFOLDER">
      <Component Id="MainExecutable" Guid="PUT-GUID-HERE">
        <File Id="BarcodeManager.exe" Source="{exe_path}" KeyPath="yes" />
        <File Id="barcode_scanner.ico" Source="barcode_scanner.ico" />
        <File Id="README.md" Source="README.md" />
        <File Id="TEST_PLAN.md" Source="TEST_PLAN.md" />
      </Component>
    </ComponentGroup>
  </Fragment>
</Wix>
'''
        
        with open(wxs_file, 'w') as f:
            f.write(wxs_content)
            
        try:
            # Compile WiX source
            subprocess.run(["candle", str(wxs_file)], check=True)
            
            # Link to create MSI
            wixobj_file = wxs_file.with_suffix('.wixobj')
            msi_file = self.installer_dir / "BarcodeManager.msi"
            subprocess.run(["light", str(wixobj_file), "-out", str(msi_file)], check=True)
            
            print("✓ Windows MSI installer created")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ MSI installer creation failed: {e}")
            return False
            
    def create_macos_pkg_installer(self, app_path: str) -> bool:
        """Create macOS PKG installer."""
        print("Creating macOS PKG installer...")
        
        try:
            # Create package using pkgbuild
            pkg_file = self.installer_dir / "BarcodeManager.pkg"
            
            # Create component package
            subprocess.run([
                "pkgbuild",
                "--root", str(Path(app_path).parent),
                "--identifier", "com.barcodemanager.app",
                "--version", "1.0.0",
                "--install-location", "/Applications",
                str(pkg_file)
            ], check=True)
            
            print("✓ macOS PKG installer created")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ PKG installer creation failed: {e}")
            return False
            
    def create_macos_dmg_installer(self, app_path: str) -> bool:
        """Create macOS DMG installer."""
        print("Creating macOS DMG installer...")
        
        try:
            # Create temporary directory for DMG contents
            with tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                
                # Copy application
                shutil.copytree(app_path, temp_path / "BarcodeManager.app")
                
                # Create Applications symlink
                os.symlink("/Applications", temp_path / "Applications")
                
                # Create DMG
                dmg_file = self.installer_dir / "BarcodeManager.dmg"
                subprocess.run([
                    "hdiutil", "create",
                    "-srcfolder", str(temp_path),
                    "-volname", "Barcode Manager",
                    "-fs", "HFS+",
                    "-fsargs", "-c c=64,a=16,e=16",
                    str(dmg_file)
                ], check=True)
                
            print("✓ macOS DMG installer created")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ DMG installer creation failed: {e}")
            return False
            
    def create_linux_deb_package(self, exe_path: str) -> bool:
        """Create Linux DEB package."""
        print("Creating Linux DEB package...")
        
        try:
            # Create package directory structure
            package_name = "barcode-manager"
            version = "1.0.0"
            arch = "amd64"
            
            package_dir = self.installer_dir / f"{package_name}_{version}_{arch}"
            package_dir.mkdir(exist_ok=True)
            
            # Create DEBIAN directory
            debian_dir = package_dir / "DEBIAN"
            debian_dir.mkdir(exist_ok=True)
            
            # Create control file
            control_content = f'''Package: {package_name}
Version: {version}
Section: office
Priority: optional
Architecture: {arch}
Depends: python3-tk
Maintainer: Barcode Manager Team <team@barcodemanager.com>
Description: Secure barcode generation and management application
 A secure, production-ready application for generating barcodes
 and managing product data with Excel integration.
 .
 Features:
  - Code128 barcode generation
  - Excel integration with hyperlinks
  - Secure input validation
  - Cross-platform support
  - Modern GUI interface
'''
            
            with open(debian_dir / "control", 'w') as f:
                f.write(control_content)
                
            # Create usr/bin directory
            usr_bin = package_dir / "usr" / "bin"
            usr_bin.mkdir(parents=True, exist_ok=True)
            shutil.copy2(exe_path, usr_bin / "barcode-manager")
            os.chmod(usr_bin / "barcode-manager", 0o755)
            
            # Create usr/share/applications directory
            usr_share_apps = package_dir / "usr" / "share" / "applications"
            usr_share_apps.mkdir(parents=True, exist_ok=True)
            
            # Create desktop file
            desktop_content = '''[Desktop Entry]
Name=Barcode Manager
Comment=Secure barcode generation and management
Exec=barcode-manager
Icon=barcode-manager
Terminal=false
Type=Application
Categories=Office;
'''
            
            with open(usr_share_apps / "barcode-manager.desktop", 'w') as f:
                f.write(desktop_content)
                
            # Create usr/share/icons directory
            usr_share_icons = package_dir / "usr" / "share" / "icons" / "hicolor" / "48x48" / "apps"
            usr_share_icons.mkdir(parents=True, exist_ok=True)
            
            # Copy icon if exists
            icon_path = self.project_root / "barcode_scanner.ico"
            if icon_path.exists():
                shutil.copy2(icon_path, usr_share_icons / "barcode-manager.ico")
                
            # Create DEB package
            subprocess.run(["dpkg-deb", "--build", str(package_dir)], check=True)
            
            print("✓ Linux DEB package created")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ DEB package creation failed: {e}")
            return False
            
    def create_linux_rpm_package(self, exe_path: str) -> bool:
        """Create Linux RPM package."""
        print("Creating Linux RPM package...")
        
        try:
            # Create RPM spec file
            spec_file = self.installer_dir / "barcode-manager.spec"
            spec_content = '''Name: barcode-manager
Version: 1.0.0
Release: 1%{?dist}
Summary: Secure barcode generation and management application

License: MIT
URL: https://github.com/your-repo/barcode-manager
Source0: %{name}-%{version}.tar.gz

BuildArch: x86_64
Requires: python3-tk

%description
A secure, production-ready application for generating barcodes
and managing product data with Excel integration.

%prep
%setup -q

%build
# No build step needed for Python application

%install
rm -rf $RPM_BUILD_ROOT
mkdir -p $RPM_BUILD_ROOT/usr/bin
mkdir -p $RPM_BUILD_ROOT/usr/share/applications
mkdir -p $RPM_BUILD_ROOT/usr/share/icons/hicolor/48x48/apps

install -m 755 barcode-manager $RPM_BUILD_ROOT/usr/bin/
install -m 644 barcode-manager.desktop $RPM_BUILD_ROOT/usr/share/applications/
install -m 644 barcode-manager.ico $RPM_BUILD_ROOT/usr/share/icons/hicolor/48x48/apps/

%files
/usr/bin/barcode-manager
/usr/share/applications/barcode-manager.desktop
/usr/share/icons/hicolor/48x48/apps/barcode-manager.ico

%changelog
* $(date +'%a %b %d %Y') Barcode Manager Team <team@barcodemanager.com> - 1.0.0-1
- Initial release
'''
            
            with open(spec_file, 'w') as f:
                f.write(spec_content)
                
            # Create source tarball
            source_dir = self.installer_dir / "barcode-manager-1.0.0"
            source_dir.mkdir(exist_ok=True)
            
            shutil.copy2(exe_path, source_dir / "barcode-manager")
            os.chmod(source_dir / "barcode-manager", 0o755)
            
            # Create desktop file
            desktop_content = '''[Desktop Entry]
Name=Barcode Manager
Comment=Secure barcode generation and management
Exec=barcode-manager
Icon=barcode-manager
Terminal=false
Type=Application
Categories=Office;
'''
            
            with open(source_dir / "barcode-manager.desktop", 'w') as f:
                f.write(desktop_content)
                
            # Copy icon
            icon_path = self.project_root / "barcode_scanner.ico"
            if icon_path.exists():
                shutil.copy2(icon_path, source_dir / "barcode-manager.ico")
                
            # Create tarball
            subprocess.run([
                "tar", "-czf", "barcode-manager-1.0.0.tar.gz", "-C", str(self.installer_dir), "barcode-manager-1.0.0"
            ], check=True)
            
            # Build RPM
            subprocess.run(["rpmbuild", "-ba", str(spec_file)], check=True)
            
            print("✓ Linux RPM package created")
            return True
        except subprocess.CalledProcessError as e:
            print(f"✗ RPM package creation failed: {e}")
            return False
            
    def create_linux_appimage(self, exe_path: str) -> bool:
        """Create Linux AppImage."""
        print("Creating Linux AppImage...")
        
        try:
            # Create AppDir structure
            appdir = self.installer_dir / "BarcodeManager.AppDir"
            appdir.mkdir(exist_ok=True)
            
            # Copy executable
            shutil.copy2(exe_path, appdir / "BarcodeManager")
            os.chmod(appdir / "BarcodeManager", 0o755)
            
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
Icon=barcode-manager
Terminal=false
Type=Application
Categories=Office;
'''
            with open(appdir / "BarcodeManager.desktop", 'w') as f:
                f.write(desktop_content)
                
            # Copy icon
            icon_path = self.project_root / "barcode_scanner.ico"
            if icon_path.exists():
                shutil.copy2(icon_path, appdir / "barcode-manager.ico")
                
            # Create AppImage using appimagetool
            try:
                subprocess.run(["appimagetool", str(appdir), "BarcodeManager-x86_64.AppImage"], check=True)
                print("✓ Linux AppImage created")
                return True
            except subprocess.CalledProcessError:
                print("appimagetool not found. Please install it manually.")
                return False
                
        except Exception as e:
            print(f"✗ AppImage creation failed: {e}")
            return False
            
    def create_all_installers(self, exe_path: str) -> bool:
        """Create installers for all platforms."""
        current_platform = platform.system().lower()
        success = True
        
        if current_platform == "windows":
            success &= self.create_windows_nsis_installer(exe_path)
            success &= self.create_windows_msi_installer(exe_path)
        elif current_platform == "darwin":
            success &= self.create_macos_pkg_installer(exe_path)
            success &= self.create_macos_dmg_installer(exe_path)
        elif current_platform == "linux":
            success &= self.create_linux_deb_package(exe_path)
            success &= self.create_linux_rpm_package(exe_path)
            success &= self.create_linux_appimage(exe_path)
            
        return success


def main():
    """Main installer creation function."""
    parser = argparse.ArgumentParser(description="Create installers for Barcode Manager")
    parser.add_argument("--exe-path", required=True, help="Path to executable to package")
    parser.add_argument("--platform", choices=["windows", "macos", "linux", "all"], 
                       default="all", help="Target platform")
    parser.add_argument("--type", choices=["nsis", "msi", "pkg", "dmg", "deb", "rpm", "appimage", "all"],
                       default="all", help="Installer type")
    
    args = parser.parse_args()
    
    creator = InstallerCreator()
    
    if args.platform == "all":
        success = creator.create_all_installers(args.exe_path)
    elif args.platform == "windows":
        if args.type == "nsis" or args.type == "all":
            creator.create_windows_nsis_installer(args.exe_path)
        if args.type == "msi" or args.type == "all":
            creator.create_windows_msi_installer(args.exe_path)
    elif args.platform == "macos":
        if args.type == "pkg" or args.type == "all":
            creator.create_macos_pkg_installer(args.exe_path)
        if args.type == "dmg" or args.type == "all":
            creator.create_macos_dmg_installer(args.exe_path)
    elif args.platform == "linux":
        if args.type == "deb" or args.type == "all":
            creator.create_linux_deb_package(args.exe_path)
        if args.type == "rpm" or args.type == "all":
            creator.create_linux_rpm_package(args.exe_path)
        if args.type == "appimage" or args.type == "all":
            creator.create_linux_appimage(args.exe_path)
    
    print("✓ Installer creation completed")


if __name__ == "__main__":
    main()
