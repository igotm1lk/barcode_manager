"""
Barcode Manager - Automated Code Signing Script
Handles code signing for Windows, macOS, and Linux executables.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
import argparse
import json
import logging
from typing import Optional, Dict, Any


class CodeSigner:
    """Handles code signing for different platforms."""
    
    def __init__(self, config_file: str = "signing_config.json"):
        self.project_root = Path(__file__).parent
        self.dist_dir = self.project_root / "dist"
        self.config_file = self.project_root / config_file
        self.config = self.load_config()
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging for signing operations."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.project_root / "signing.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_config(self) -> Dict[str, Any]:
        """Load signing configuration."""
        default_config = {
            "windows": {
                "certificate_path": "",
                "certificate_password": "",
                "timestamp_server": "http://timestamp.digicert.com",
                "description": "Barcode Manager",
                "website": "https://github.com/your-repo/barcode-manager"
            },
            "macos": {
                "certificate_name": "",
                "team_id": "",
                "keychain_profile": "notarytool-profile"
            },
            "linux": {
                "gpg_key_id": "",
                "gpg_key_file": ""
            }
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                return {**default_config, **config}
            except Exception as e:
                print(f"Warning: Could not load config: {e}")
                return default_config
        else:
            self.save_config(default_config)
            return default_config
            
    def save_config(self, config: Dict[str, Any]):
        """Save signing configuration."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
            
    def sign_windows(self, exe_path: str, cert_path: str = None, cert_password: str = None) -> bool:
        """Sign Windows executable."""
        print("Signing Windows executable...")
        
        # Use provided values or config
        cert_path = cert_path or self.config["windows"]["certificate_path"]
        cert_password = cert_password or self.config["windows"]["certificate_password"]
        
        if not cert_path or not cert_password:
            print("Error: Certificate path and password required for Windows signing")
            return False
            
        if not Path(exe_path).exists():
            print(f"Error: Executable not found: {exe_path}")
            return False
            
        try:
            # Sign the executable
            cmd = [
                "signtool", "sign",
                "/f", cert_path,
                "/p", cert_password,
                "/t", self.config["windows"]["timestamp_server"],
                "/d", self.config["windows"]["description"],
                "/du", self.config["windows"]["website"],
                "/v",
                exe_path
            ]
            
            self.logger.info(f"Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Signing failed: {result.stderr}")
                return False
                
            print("✓ Windows executable signed")
            
            # Verify signature
            verify_cmd = ["signtool", "verify", "/v", "/pa", exe_path]
            verify_result = subprocess.run(verify_cmd, capture_output=True, text=True)
            
            if verify_result.returncode == 0:
                print("✓ Signature verified")
                return True
            else:
                print(f"Signature verification failed: {verify_result.stderr}")
                return False
                
        except Exception as e:
            print(f"Error signing Windows executable: {e}")
            return False
            
    def sign_macos(self, app_path: str, cert_name: str = None, team_id: str = None) -> bool:
        """Sign macOS application."""
        print("Signing macOS application...")
        
        # Use provided values or config
        cert_name = cert_name or self.config["macos"]["certificate_name"]
        team_id = team_id or self.config["macos"]["team_id"]
        
        if not cert_name:
            print("Error: Certificate name required for macOS signing")
            return False
            
        if not Path(app_path).exists():
            print(f"Error: Application not found: {app_path}")
            return False
            
        try:
            # Sign the application
            sign_cmd = [
                "codesign", "--force", "--verify", "--verbose",
                "--sign", cert_name, app_path
            ]
            
            self.logger.info(f"Running: {' '.join(sign_cmd)}")
            result = subprocess.run(sign_cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Signing failed: {result.stderr}")
                return False
                
            print("✓ macOS application signed")
            
            # Verify signature
            verify_cmd = ["codesign", "--verify", "--verbose", app_path]
            verify_result = subprocess.run(verify_cmd, capture_output=True, text=True)
            
            if verify_result.returncode == 0:
                print("✓ Signature verified")
                
                # Check with spctl
                spctl_cmd = ["spctl", "--assess", "--verbose", app_path]
                spctl_result = subprocess.run(spctl_cmd, capture_output=True, text=True)
                
                if spctl_result.returncode == 0:
                    print("✓ Application passes Gatekeeper")
                else:
                    print(f"Warning: Application may not pass Gatekeeper: {spctl_result.stderr}")
                    
                return True
            else:
                print(f"Signature verification failed: {verify_result.stderr}")
                return False
                
        except Exception as e:
            print(f"Error signing macOS application: {e}")
            return False
            
    def sign_linux(self, appimage_path: str, gpg_key_id: str = None) -> bool:
        """Sign Linux AppImage."""
        print("Signing Linux AppImage...")
        
        # Use provided values or config
        gpg_key_id = gpg_key_id or self.config["linux"]["gpg_key_id"]
        
        if not gpg_key_id:
            print("Error: GPG key ID required for Linux signing")
            return False
            
        if not Path(appimage_path).exists():
            print(f"Error: AppImage not found: {appimage_path}")
            return False
            
        try:
            # Sign the AppImage
            sign_cmd = [
                "gpg", "--armor", "--detach-sign",
                "--default-key", gpg_key_id, appimage_path
            ]
            
            self.logger.info(f"Running: {' '.join(sign_cmd)}")
            result = subprocess.run(sign_cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Signing failed: {result.stderr}")
                return False
                
            print("✓ Linux AppImage signed")
            
            # Verify signature
            verify_cmd = ["gpg", "--verify", f"{appimage_path}.asc", appimage_path]
            verify_result = subprocess.run(verify_cmd, capture_output=True, text=True)
            
            if verify_result.returncode == 0:
                print("✓ Signature verified")
                return True
            else:
                print(f"Signature verification failed: {verify_result.stderr}")
                return False
                
        except Exception as e:
            print(f"Error signing Linux AppImage: {e}")
            return False
            
    def notarize_macos(self, app_path: str) -> bool:
        """Notarize macOS application."""
        print("Notarizing macOS application...")
        
        try:
            # Create zip for notarization
            zip_path = f"{app_path}.zip"
            ditto_cmd = ["ditto", "-c", "-k", "--keepParent", app_path, zip_path]
            
            self.logger.info(f"Running: {' '.join(ditto_cmd)}")
            result = subprocess.run(ditto_cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Failed to create zip: {result.stderr}")
                return False
                
            # Submit for notarization
            notary_cmd = [
                "xcrun", "notarytool", "submit", zip_path,
                "--keychain-profile", self.config["macos"]["keychain_profile"],
                "--wait"
            ]
            
            self.logger.info(f"Running: {' '.join(notary_cmd)}")
            result = subprocess.run(notary_cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Notarization failed: {result.stderr}")
                return False
                
            print("✓ Application notarized")
            
            # Staple notarization
            staple_cmd = ["xcrun", "stapler", "staple", app_path]
            staple_result = subprocess.run(staple_cmd, capture_output=True, text=True)
            
            if staple_result.returncode == 0:
                print("✓ Notarization stapled")
                return True
            else:
                print(f"Warning: Could not staple notarization: {staple_result.stderr}")
                return True  # Notarization succeeded, stapling is optional
                
        except Exception as e:
            print(f"Error notarizing macOS application: {e}")
            return False
            
    def sign_all(self, exe_path: str) -> bool:
        """Sign executable for current platform."""
        current_platform = platform.system().lower()
        
        if current_platform == "windows":
            return self.sign_windows(exe_path)
        elif current_platform == "darwin":
            success = self.sign_macos(exe_path)
            if success:
                # Optionally notarize
                notarize = input("Do you want to notarize the application? (y/n): ").lower().strip()
                if notarize == 'y':
                    self.notarize_macos(exe_path)
            return success
        elif current_platform == "linux":
            return self.sign_linux(exe_path)
        else:
            print(f"Unsupported platform: {current_platform}")
            return False
            
    def setup_windows_certificate(self, cert_path: str, cert_password: str):
        """Setup Windows certificate in configuration."""
        self.config["windows"]["certificate_path"] = cert_path
        self.config["windows"]["certificate_password"] = cert_password
        self.save_config(self.config)
        print("✓ Windows certificate configured")
        
    def setup_macos_certificate(self, cert_name: str, team_id: str):
        """Setup macOS certificate in configuration."""
        self.config["macos"]["certificate_name"] = cert_name
        self.config["macos"]["team_id"] = team_id
        self.save_config(self.config)
        print("✓ macOS certificate configured")
        
    def setup_linux_certificate(self, gpg_key_id: str):
        """Setup Linux GPG key in configuration."""
        self.config["linux"]["gpg_key_id"] = gpg_key_id
        self.save_config(self.config)
        print("✓ Linux GPG key configured")


def main():
    """Main signing function."""
    parser = argparse.ArgumentParser(description="Sign Barcode Manager executables")
    parser.add_argument("--platform", choices=["windows", "macos", "linux", "auto"], 
                       default="auto", help="Target platform")
    parser.add_argument("--exe-path", required=True, help="Path to executable to sign")
    parser.add_argument("--cert-path", help="Path to certificate file (Windows)")
    parser.add_argument("--cert-password", help="Certificate password (Windows)")
    parser.add_argument("--cert-name", help="Certificate name (macOS)")
    parser.add_argument("--team-id", help="Team ID (macOS)")
    parser.add_argument("--gpg-key", help="GPG key ID (Linux)")
    parser.add_argument("--notarize", action="store_true", help="Notarize macOS app")
    parser.add_argument("--setup", action="store_true", help="Setup certificate configuration")
    
    args = parser.parse_args()
    
    signer = CodeSigner()
    
    if args.setup:
        print("Setting up certificate configuration...")
        
        if args.platform == "windows" or args.platform == "auto":
            if args.cert_path and args.cert_password:
                signer.setup_windows_certificate(args.cert_path, args.cert_password)
            else:
                print("Windows certificate setup requires --cert-path and --cert-password")
                
        if args.platform == "macos" or args.platform == "auto":
            if args.cert_name and args.team_id:
                signer.setup_macos_certificate(args.cert_name, args.team_id)
            else:
                print("macOS certificate setup requires --cert-name and --team-id")
                
        if args.platform == "linux" or args.platform == "auto":
            if args.gpg_key:
                signer.setup_linux_certificate(args.gpg_key)
            else:
                print("Linux GPG key setup requires --gpg-key")
                
        return
    
    # Sign executable
    if args.platform == "auto":
        success = signer.sign_all(args.exe_path)
    elif args.platform == "windows":
        success = signer.sign_windows(args.exe_path, args.cert_path, args.cert_password)
    elif args.platform == "macos":
        success = signer.sign_macos(args.exe_path, args.cert_name, args.team_id)
        if success and args.notarize:
            signer.notarize_macos(args.exe_path)
    elif args.platform == "linux":
        success = signer.sign_linux(args.exe_path, args.gpg_key)
    else:
        print(f"Unsupported platform: {args.platform}")
        success = False
        
    if success:
        print("✓ Signing completed successfully")
        sys.exit(0)
    else:
        print("✗ Signing failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
