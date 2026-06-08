"""
Barcode Manager - Master Build and Deployment Script
Complete automation for building, signing, and packaging the application.
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path
import argparse
import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional


class MasterBuilder:
    """Master build system for Barcode Manager."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.build_dir = self.project_root / "build"
        self.dist_dir = self.project_root / "dist"
        self.installer_dir = self.project_root / "installers"
        self.release_dir = self.project_root / "releases"
        self.current_platform = platform.system().lower()
        self.version = "1.0.0"
        self.setup_logging()
        
    def setup_logging(self):
        """Setup comprehensive logging."""
        log_dir = self.project_root / "logs"
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / f"build_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def clean_environment(self):
        """Clean build environment."""
        self.logger.info("Cleaning build environment...")
        
        directories_to_clean = [self.build_dir, self.dist_dir, self.installer_dir]
        for directory in directories_to_clean:
            if directory.exists():
                shutil.rmtree(directory)
                self.logger.info(f"Cleaned {directory}")
                
        # Clean Python cache
        for root, dirs, files in os.walk(self.project_root):
            for dir_name in dirs:
                if dir_name == "__pycache__":
                    shutil.rmtree(Path(root) / dir_name)
                    
        self.logger.info("Environment cleaned successfully")
        
    def setup_dependencies(self):
        """Setup build dependencies."""
        self.logger.info("Setting up build dependencies...")
        
        # Install Python dependencies
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                          check=True, capture_output=True)
            self.logger.info("Python dependencies installed")
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Failed to install Python dependencies: {e}")
            return False
            
        # Install build tools
        build_tools = ["pyinstaller", "auto-py-to-exe"]
        for tool in build_tools:
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", tool], 
                              check=True, capture_output=True)
                self.logger.info(f"Installed {tool}")
            except subprocess.CalledProcessError:
                self.logger.warning(f"Failed to install {tool}")
                
        # Platform-specific tools
        if self.current_platform == "windows":
            self.setup_windows_tools()
        elif self.current_platform == "darwin":
            self.setup_macos_tools()
        elif self.current_platform == "linux":
            self.setup_linux_tools()
            
        return True
        
    def setup_windows_tools(self):
        """Setup Windows-specific build tools."""
        self.logger.info("Setting up Windows build tools...")
        
        tools = [
            ("NSIS", "NSIS.NSIS"),
            ("WiX Toolset", "WiXToolset.WiXToolset")
        ]
        
        for tool_name, package_id in tools:
            try:
                subprocess.run(["winget", "install", package_id], 
                              check=True, capture_output=True)
                self.logger.info(f"Installed {tool_name}")
            except subprocess.CalledProcessError:
                self.logger.warning(f"Failed to install {tool_name}")
                
    def setup_macos_tools(self):
        """Setup macOS-specific build tools."""
        self.logger.info("Setting up macOS build tools...")
        
        try:
            # Install Xcode Command Line Tools
            subprocess.run(["xcode-select", "--install"], 
                          check=True, capture_output=True)
            self.logger.info("Xcode Command Line Tools installed")
        except subprocess.CalledProcessError:
            self.logger.warning("Xcode Command Line Tools may already be installed")
            
    def setup_linux_tools(self):
        """Setup Linux-specific build tools."""
        self.logger.info("Setting up Linux build tools...")
        
        tools = [
            "build-essential",
            "dpkg-dev",
            "rpm-build",
            "appimagetool"
        ]
        
        for tool in tools:
            try:
                subprocess.run(["sudo", "apt-get", "install", "-y", tool], 
                              check=True, capture_output=True)
                self.logger.info(f"Installed {tool}")
            except subprocess.CalledProcessError:
                self.logger.warning(f"Failed to install {tool}")
                
    def build_application(self):
        """Build the application."""
        self.logger.info("Building application...")
        
        # Create directories
        self.dist_dir.mkdir(exist_ok=True)
        self.build_dir.mkdir(exist_ok=True)
        
        # Build with PyInstaller
        cmd = [
            "pyinstaller",
            "--onefile",
            "--windowed",
            "--name", "BarcodeManager",
            "--distpath", str(self.dist_dir),
            "--workpath", str(self.build_dir),
            "--specpath", str(self.build_dir)
        ]
        
        # Add icon if exists
        icon_path = self.project_root / "barcode_scanner.ico"
        if icon_path.exists():
            cmd.extend(["--icon", str(icon_path)])
            
        # Add data files
        data_files = [
            ("barcode_scanner.ico", "."),
            ("README.md", "."),
            ("TEST_PLAN.md", ".")
        ]
        
        for src, dst in data_files:
            src_path = self.project_root / src
            if src_path.exists():
                cmd.extend(["--add-data", f"{src_path}{os.pathsep}{dst}"])
                
        # Add hidden imports
        hidden_imports = [
            "tkinter", "tkinter.ttk", "tkinter.messagebox", "tkinter.filedialog",
            "barcode", "barcode.writer", "openpyxl", "PIL", "PIL.Image",
            "pathlib", "json", "hashlib", "secrets", "logging", "datetime",
            "re", "os", "sys", "platform"
        ]
        
        for imp in hidden_imports:
            cmd.extend(["--hidden-import", imp])
            
        # Add main script
        cmd.append("secure_barcode_generator.py")
        
        try:
            subprocess.run(cmd, check=True)
            self.logger.info("Application built successfully")
            return True
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Build failed: {e}")
            return False
            
    def sign_executable(self, exe_path: str) -> bool:
        """Sign the executable."""
        self.logger.info("Signing executable...")
        
        try:
            # Use the sign_executable.py script
            cmd = [sys.executable, "sign_executable.py", "--exe-path", exe_path]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.logger.info("Executable signed successfully")
                return True
            else:
                self.logger.error(f"Signing failed: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Signing error: {e}")
            return False
            
    def create_installers(self, exe_path: str) -> bool:
        """Create installers."""
        self.logger.info("Creating installers...")
        
        try:
            # Use the create_installers.py script
            cmd = [sys.executable, "create_installers.py", "--exe-path", exe_path]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.logger.info("Installers created successfully")
                return True
            else:
                self.logger.error(f"Installer creation failed: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Installer creation error: {e}")
            return False
            
    def create_release_package(self):
        """Create release package."""
        self.logger.info("Creating release package...")
        
        # Create release directory
        release_version_dir = self.release_dir / f"v{self.version}"
        release_version_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy executables
        if self.current_platform == "windows":
            exe_files = list(self.dist_dir.glob("*.exe"))
            for exe_file in exe_files:
                shutil.copy2(exe_file, release_version_dir)
        elif self.current_platform == "darwin":
            app_files = list(self.dist_dir.glob("*.app"))
            for app_file in app_files:
                shutil.copytree(app_file, release_version_dir / app_file.name)
        elif self.current_platform == "linux":
            exe_files = list(self.dist_dir.glob("BarcodeManager"))
            for exe_file in exe_files:
                shutil.copy2(exe_file, release_version_dir)
                
        # Copy installers
        installer_files = list(self.installer_dir.glob("*"))
        for installer_file in installer_files:
            if installer_file.is_file():
                shutil.copy2(installer_file, release_version_dir)
                
        # Copy documentation
        doc_files = ["README.md", "TEST_PLAN.md", "SECURITY_BEST_PRACTICES.md", 
                    "PRODUCTION_DEPLOYMENT_GUIDE.md", "CODE_SIGNING_GUIDE.md"]
        for doc_file in doc_files:
            doc_path = self.project_root / doc_file
            if doc_path.exists():
                shutil.copy2(doc_path, release_version_dir)
                
        # Create checksums
        checksum_file = release_version_dir / "checksums.txt"
        with open(checksum_file, 'w') as f:
            for file_path in release_version_dir.glob("*"):
                if file_path.is_file() and file_path.name != "checksums.txt":
                    try:
                        import hashlib
                        with open(file_path, 'rb') as file:
                            file_hash = hashlib.sha256(file.read()).hexdigest()
                        f.write(f"{file_hash}  {file_path.name}\n")
                    except Exception as e:
                        self.logger.warning(f"Could not create checksum for {file_path}: {e}")
                        
        # Create release notes
        release_notes = release_version_dir / "RELEASE_NOTES.md"
        with open(release_notes, 'w') as f:
            f.write(f"""# Barcode Manager v{self.version}

## Release Date
{datetime.now().strftime('%Y-%m-%d')}

## Platform
{self.current_platform.title()}

## Files Included
""")
            for file_path in release_version_dir.glob("*"):
                if file_path.is_file():
                    f.write(f"- {file_path.name}\n")
                    
        self.logger.info(f"Release package created: {release_version_dir}")
        return True
        
    def run_tests(self) -> bool:
        """Run application tests."""
        self.logger.info("Running tests...")
        
        try:
            # Run basic functionality tests
            test_script = self.project_root / "test_basic_functionality.py"
            if test_script.exists():
                result = subprocess.run([sys.executable, str(test_script)], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    self.logger.info("Tests passed")
                    return True
                else:
                    self.logger.error(f"Tests failed: {result.stderr}")
                    return False
            else:
                self.logger.warning("No test script found")
                return True
                
        except Exception as e:
            self.logger.error(f"Test error: {e}")
            return False
            
    def build_all(self, clean: bool = True, test: bool = True, sign: bool = True, 
                  installer: bool = True, release: bool = True) -> bool:
        """Complete build process."""
        self.logger.info("Starting complete build process...")
        
        success = True
        
        # Step 1: Clean environment
        if clean:
            self.clean_environment()
            
        # Step 2: Setup dependencies
        if not self.setup_dependencies():
            self.logger.error("Dependency setup failed")
            return False
            
        # Step 3: Build application
        if not self.build_application():
            self.logger.error("Application build failed")
            return False
            
        # Step 4: Run tests
        if test:
            if not self.run_tests():
                self.logger.error("Tests failed")
                success = False
                
        # Step 5: Sign executable
        if sign:
            exe_path = self.get_executable_path()
            if exe_path and exe_path.exists():
                if not self.sign_executable(str(exe_path)):
                    self.logger.error("Executable signing failed")
                    success = False
            else:
                self.logger.error("Executable not found")
                success = False
                
        # Step 6: Create installers
        if installer:
            exe_path = self.get_executable_path()
            if exe_path and exe_path.exists():
                if not self.create_installers(str(exe_path)):
                    self.logger.error("Installer creation failed")
                    success = False
            else:
                self.logger.error("Executable not found for installer creation")
                success = False
                
        # Step 7: Create release package
        if release:
            if not self.create_release_package():
                self.logger.error("Release package creation failed")
                success = False
                
        if success:
            self.logger.info("Complete build process finished successfully")
        else:
            self.logger.error("Build process completed with errors")
            
        return success
        
    def get_executable_path(self) -> Optional[Path]:
        """Get the path to the built executable."""
        if self.current_platform == "windows":
            exe_path = self.dist_dir / "BarcodeManager.exe"
        elif self.current_platform == "darwin":
            exe_path = self.dist_dir / "BarcodeManager.app"
        elif self.current_platform == "linux":
            exe_path = self.dist_dir / "BarcodeManager"
        else:
            return None
            
        return exe_path if exe_path.exists() else None
        
    def show_build_summary(self):
        """Show build summary."""
        print("\n" + "="*60)
        print("BUILD SUMMARY")
        print("="*60)
        
        # Show executable
        exe_path = self.get_executable_path()
        if exe_path:
            print(f"✓ Executable: {exe_path}")
        else:
            print("✗ Executable: Not found")
            
        # Show installers
        installer_files = list(self.installer_dir.glob("*"))
        if installer_files:
            print(f"✓ Installers: {len(installer_files)} files")
            for installer_file in installer_files:
                print(f"  - {installer_file.name}")
        else:
            print("✗ Installers: None created")
            
        # Show release package
        release_version_dir = self.release_dir / f"v{self.version}"
        if release_version_dir.exists():
            release_files = list(release_version_dir.glob("*"))
            print(f"✓ Release Package: {len(release_files)} files")
            print(f"  Location: {release_version_dir}")
        else:
            print("✗ Release Package: Not created")
            
        print("="*60)


def main():
    """Main build function."""
    parser = argparse.ArgumentParser(description="Master build system for Barcode Manager")
    parser.add_argument("--clean", action="store_true", help="Clean build environment")
    parser.add_argument("--no-test", action="store_true", help="Skip tests")
    parser.add_argument("--no-sign", action="store_true", help="Skip code signing")
    parser.add_argument("--no-installer", action="store_true", help="Skip installer creation")
    parser.add_argument("--no-release", action="store_true", help="Skip release package")
    parser.add_argument("--version", default="1.0.0", help="Version number")
    parser.add_argument("--summary", action="store_true", help="Show build summary only")
    
    args = parser.parse_args()
    
    builder = MasterBuilder()
    builder.version = args.version
    
    if args.summary:
        builder.show_build_summary()
        return
        
    # Run build process
    success = builder.build_all(
        clean=args.clean,
        test=not args.no_test,
        sign=not args.no_sign,
        installer=not args.no_installer,
        release=not args.no_release
    )
    
    # Show summary
    builder.show_build_summary()
    
    if success:
        print("\n✓ Build completed successfully!")
        sys.exit(0)
    else:
        print("\n✗ Build completed with errors!")
        sys.exit(1)


if __name__ == "__main__":
    main()
