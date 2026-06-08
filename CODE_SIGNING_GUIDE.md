# Code Signing Guide for Barcode Manager

This guide provides step-by-step instructions for digitally signing your Barcode Manager application to prevent Windows SmartScreen warnings and ensure user trust.

## Table of Contents

1. [Overview](#overview)
2. [Windows Code Signing](#windows-code-signing)
3. [macOS Code Signing](#macos-code-signing)
4. [Linux Code Signing](#linux-code-signing)
5. [Automated Signing Scripts](#automated-signing-scripts)
6. [Troubleshooting](#troubleshooting)

## Overview

Code signing is the process of digitally signing executables and installers to verify their authenticity and integrity. This helps:

- Prevent Windows SmartScreen warnings
- Build user trust
- Ensure files haven't been tampered with
- Enable automatic updates

## Windows Code Signing

### Prerequisites

1. **Code Signing Certificate**: Obtain from a trusted Certificate Authority (CA)
   - **Recommended CAs**: DigiCert, Sectigo, GlobalSign
   - **Certificate Types**: 
     - Individual Code Signing Certificate (~$200-400/year)
     - Organization Code Signing Certificate (~$300-600/year)
     - EV (Extended Validation) Certificate (~$400-800/year) - Recommended for Windows

2. **Windows SDK**: Install Windows 10/11 SDK
3. **SignTool**: Included with Windows SDK

### Step 1: Obtain Certificate

1. **Choose Certificate Type**:
   - **Standard Code Signing**: Basic validation, works for most cases
   - **EV Code Signing**: Extended validation, bypasses SmartScreen immediately

2. **Purchase Process**:
   - Visit CA website (e.g., DigiCert.com)
   - Choose "Code Signing Certificate"
   - Complete validation process
   - Download certificate file (.pfx or .p12)

### Step 2: Install Certificate

```powershell
# Install certificate in Windows Certificate Store
certlm.msc

# Or via PowerShell
$cert = Get-PfxCertificate -FilePath "path\to\your\certificate.pfx"
$cert | Import-Certificate -CertStoreLocation Cert:\LocalMachine\My
```

### Step 3: Sign Executable

```powershell
# Basic signing
signtool sign /f "certificate.pfx" /p "password" /t "http://timestamp.digicert.com" "BarcodeManager.exe"

# With additional options
signtool sign ^
    /f "certificate.pfx" ^
    /p "password" ^
    /t "http://timestamp.digicert.com" ^
    /d "Barcode Manager" ^
    /du "https://your-website.com" ^
    /v ^
    "BarcodeManager.exe"
```

### Step 4: Verify Signature

```powershell
# Verify signature
signtool verify /v /pa "BarcodeManager.exe"

# Check certificate details
signtool sign /v /d "Barcode Manager" "BarcodeManager.exe"
```

## macOS Code Signing

### Prerequisites

1. **Apple Developer Account**: $99/year
2. **Xcode**: Install from Mac App Store
3. **Developer ID Application Certificate**

### Step 1: Create Certificate

1. **Login to Apple Developer Portal**:
   - Go to https://developer.apple.com
   - Navigate to "Certificates, Identifiers & Profiles"
   - Create "Developer ID Application" certificate

2. **Download Certificate**:
   - Download .cer file
   - Double-click to install in Keychain

### Step 2: Sign Application

```bash
# Sign the application
codesign --force --verify --verbose --sign "Developer ID Application: Your Name (TEAM_ID)" BarcodeManager.app

# Verify signature
codesign --verify --verbose BarcodeManager.app
spctl --assess --verbose BarcodeManager.app
```

### Step 3: Notarize Application

```bash
# Create zip for notarization
ditto -c -k --keepParent BarcodeManager.app BarcodeManager.zip

# Submit for notarization
xcrun notarytool submit BarcodeManager.zip --keychain-profile "notarytool-profile" --wait

# Staple notarization
xcrun stapler staple BarcodeManager.app
```

## Linux Code Signing

### Prerequisites

1. **GPG Key**: Generate for signing
2. **AppImage**: For AppImage signing

### Step 1: Generate GPG Key

```bash
# Generate GPG key
gpg --full-generate-key

# Export public key
gpg --armor --export "your-email@example.com" > public-key.asc
```

### Step 2: Sign AppImage

```bash
# Sign AppImage
gpg --armor --detach-sign BarcodeManager-x86_64.AppImage

# Verify signature
gpg --verify BarcodeManager-x86_64.AppImage.asc BarcodeManager-x86_64.AppImage
```

## Automated Signing Scripts

### Windows Signing Script

```powershell
# sign_windows.ps1
param(
    [string]$CertificatePath,
    [string]$CertificatePassword,
    [string]$ExecutablePath,
    [string]$Description = "Barcode Manager",
    [string]$Website = "https://your-website.com"
)

Write-Host "Signing Windows executable..." -ForegroundColor Green

# Check if certificate exists
if (-not (Test-Path $CertificatePath)) {
    Write-Error "Certificate file not found: $CertificatePath"
    exit 1
}

# Check if executable exists
if (-not (Test-Path $ExecutablePath)) {
    Write-Error "Executable file not found: $ExecutablePath"
    exit 1
}

# Sign the executable
try {
    & signtool sign `
        /f $CertificatePath `
        /p $CertificatePassword `
        /t "http://timestamp.digicert.com" `
        /d $Description `
        /du $Website `
        /v `
        $ExecutablePath
    
    Write-Host "✓ Executable signed successfully" -ForegroundColor Green
    
    # Verify signature
    & signtool verify /v /pa $ExecutablePath
    Write-Host "✓ Signature verified" -ForegroundColor Green
    
} catch {
    Write-Error "Signing failed: $_"
    exit 1
}
```

### macOS Signing Script

```bash
#!/bin/bash
# sign_macos.sh

set -e

APP_PATH="$1"
CERTIFICATE_NAME="$2"
TEAM_ID="$3"

if [ -z "$APP_PATH" ] || [ -z "$CERTIFICATE_NAME" ] || [ -z "$TEAM_ID" ]; then
    echo "Usage: $0 <app_path> <certificate_name> <team_id>"
    echo "Example: $0 BarcodeManager.app 'Developer ID Application: Your Name' ABC123DEF4"
    exit 1
fi

echo "Signing macOS application..."

# Sign the application
codesign --force --verify --verbose --sign "$CERTIFICATE_NAME" "$APP_PATH"

# Verify signature
codesign --verify --verbose "$APP_PATH"
spctl --assess --verbose "$APP_PATH"

echo "✓ Application signed successfully"

# Notarize (optional)
read -p "Do you want to notarize the application? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Creating zip for notarization..."
    ditto -c -k --keepParent "$APP_PATH" "${APP_PATH%.app}.zip"
    
    echo "Submitting for notarization..."
    xcrun notarytool submit "${APP_PATH%.app}.zip" --keychain-profile "notarytool-profile" --wait
    
    echo "Stapling notarization..."
    xcrun stapler staple "$APP_PATH"
    
    echo "✓ Application notarized successfully"
fi
```

### Linux Signing Script

```bash
#!/bin/bash
# sign_linux.sh

set -e

APPIMAGE_PATH="$1"
GPG_KEY_ID="$2"

if [ -z "$APPIMAGE_PATH" ] || [ -z "$GPG_KEY_ID" ]; then
    echo "Usage: $0 <appimage_path> <gpg_key_id>"
    echo "Example: $0 BarcodeManager-x86_64.AppImage your-email@example.com"
    exit 1
fi

echo "Signing Linux AppImage..."

# Sign the AppImage
gpg --armor --detach-sign --default-key "$GPG_KEY_ID" "$APPIMAGE_PATH"

# Verify signature
gpg --verify "${APPIMAGE_PATH}.asc" "$APPIMAGE_PATH"

echo "✓ AppImage signed successfully"
```

## Complete Build and Sign Script

```python
#!/usr/bin/env python3
"""
Complete build and signing script for Barcode Manager
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
import argparse


class CodeSigner:
    """Handles code signing for different platforms."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.dist_dir = self.project_root / "dist"
        
    def sign_windows(self, cert_path, cert_password, exe_path):
        """Sign Windows executable."""
        print("Signing Windows executable...")
        
        cmd = [
            "signtool", "sign",
            "/f", cert_path,
            "/p", cert_password,
            "/t", "http://timestamp.digicert.com",
            "/d", "Barcode Manager",
            "/du", "https://github.com/your-repo/barcode-manager",
            "/v",
            exe_path
        ]
        
        try:
            subprocess.run(cmd, check=True)
            print("✓ Windows executable signed")
            
            # Verify signature
            subprocess.run(["signtool", "verify", "/v", "/pa", exe_path], check=True)
            print("✓ Signature verified")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Signing failed: {e}")
            return False
            
        return True
        
    def sign_macos(self, app_path, cert_name, team_id):
        """Sign macOS application."""
        print("Signing macOS application...")
        
        try:
            # Sign application
            subprocess.run([
                "codesign", "--force", "--verify", "--verbose", 
                "--sign", cert_name, app_path
            ], check=True)
            
            # Verify signature
            subprocess.run(["codesign", "--verify", "--verbose", app_path], check=True)
            subprocess.run(["spctl", "--assess", "--verbose", app_path], check=True)
            
            print("✓ macOS application signed")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Signing failed: {e}")
            return False
            
        return True
        
    def sign_linux(self, appimage_path, gpg_key_id):
        """Sign Linux AppImage."""
        print("Signing Linux AppImage...")
        
        try:
            # Sign AppImage
            subprocess.run([
                "gpg", "--armor", "--detach-sign", 
                "--default-key", gpg_key_id, appimage_path
            ], check=True)
            
            # Verify signature
            subprocess.run([
                "gpg", "--verify", f"{appimage_path}.asc", appimage_path
            ], check=True)
            
            print("✓ Linux AppImage signed")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Signing failed: {e}")
            return False
            
        return True


def main():
    """Main signing function."""
    parser = argparse.ArgumentParser(description="Sign Barcode Manager executables")
    parser.add_argument("--platform", choices=["windows", "macos", "linux"], required=True)
    parser.add_argument("--cert-path", help="Path to certificate file")
    parser.add_argument("--cert-password", help="Certificate password")
    parser.add_argument("--cert-name", help="Certificate name (macOS)")
    parser.add_argument("--team-id", help="Team ID (macOS)")
    parser.add_argument("--gpg-key", help="GPG key ID (Linux)")
    parser.add_argument("--exe-path", help="Path to executable to sign")
    
    args = parser.parse_args()
    
    signer = CodeSigner()
    
    if args.platform == "windows":
        if not all([args.cert_path, args.cert_password, args.exe_path]):
            print("Error: --cert-path, --cert-password, and --exe-path required for Windows")
            sys.exit(1)
        signer.sign_windows(args.cert_path, args.cert_password, args.exe_path)
        
    elif args.platform == "macos":
        if not all([args.cert_name, args.team_id, args.exe_path]):
            print("Error: --cert-name, --team-id, and --exe-path required for macOS")
            sys.exit(1)
        signer.sign_macos(args.exe_path, args.cert_name, args.team_id)
        
    elif args.platform == "linux":
        if not all([args.gpg_key, args.exe_path]):
            print("Error: --gpg-key and --exe-path required for Linux")
            sys.exit(1)
        signer.sign_linux(args.exe_path, args.gpg_key)


if __name__ == "__main__":
    main()
```

## Troubleshooting

### Common Issues

1. **"Certificate not found"**:
   - Ensure certificate is installed in correct store
   - Check certificate path and password

2. **"Timestamp server error"**:
   - Try different timestamp servers
   - Check internet connection

3. **"SmartScreen still shows warning"**:
   - Use EV certificate for immediate trust
   - Build reputation over time

4. **"Notarization failed"**:
   - Check Apple Developer account status
   - Verify certificate validity

### Best Practices

1. **Use EV Certificates**: For immediate SmartScreen bypass
2. **Timestamp Everything**: Use reliable timestamp servers
3. **Test Signatures**: Always verify after signing
4. **Keep Certificates Secure**: Store in secure locations
5. **Monitor Expiration**: Renew certificates before expiry

## Cost Breakdown

| Platform | Certificate Type | Annual Cost | SmartScreen Bypass |
|----------|------------------|-------------|-------------------|
| Windows | Standard Code Signing | $200-400 | No (builds reputation) |
| Windows | EV Code Signing | $400-800 | Yes (immediate) |
| macOS | Developer ID | $99 | Yes (with notarization) |
| Linux | GPG (Free) | $0 | N/A |

## Next Steps

1. **Choose Certificate**: Based on your needs and budget
2. **Set Up Environment**: Install required tools
3. **Test Signing**: Practice with test certificates
4. **Automate Process**: Use provided scripts
5. **Monitor Results**: Track SmartScreen behavior

For questions or issues, refer to the troubleshooting section or contact your certificate provider's support team.
