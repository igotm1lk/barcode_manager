# Barcode Manager - Production Deployment Guide

This guide provides comprehensive instructions for deploying the Barcode Manager application in a production environment with security, reliability, and maintainability in mind.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Security Setup](#security-setup)
3. [Build Process](#build-process)
4. [Code Signing](#code-signing)
5. [Installer Creation](#installer-creation)
6. [Distribution](#distribution)
7. [Monitoring](#monitoring)
8. [Maintenance](#maintenance)
9. [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **Development Machine**: Windows 10/11, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **Python**: 3.10 or higher
- **Memory**: 8GB RAM minimum, 16GB recommended
- **Storage**: 10GB free space for build artifacts
- **Network**: Internet connection for certificate validation and updates

### Required Software

1. **Python Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install pyinstaller
   pip install auto-py-to-exe  # Optional GUI for PyInstaller
   ```

2. **Platform-Specific Tools**

   **Windows:**
   - Windows SDK (for code signing)
   - NSIS (for installer creation)
   - WiX Toolset (for MSI creation)

   **macOS:**
   - Xcode Command Line Tools
   - Apple Developer Account
   - Notarytool (for notarization)

   **Linux:**
   - build-essential
   - dpkg-dev (for DEB packages)
   - rpm-build (for RPM packages)
   - appimagetool (for AppImage)

## Security Setup

### 1. Certificate Acquisition

#### Windows Code Signing Certificate

1. **Choose Certificate Type**:
   - **Standard Code Signing**: $200-400/year
   - **EV Code Signing**: $400-800/year (recommended for immediate SmartScreen bypass)

2. **Purchase Process**:
   ```bash
   # Recommended CAs:
   # - DigiCert: https://www.digicert.com/code-signing/
   # - Sectigo: https://sectigo.com/ssl-certificates-tls/code-signing
   # - GlobalSign: https://www.globalsign.com/en/code-signing-certificate
   ```

3. **Install Certificate**:
   ```powershell
   # Install in Windows Certificate Store
   certlm.msc
   # Or via PowerShell
   $cert = Get-PfxCertificate -FilePath "certificate.pfx"
   $cert | Import-Certificate -CertStoreLocation Cert:\LocalMachine\My
   ```

#### macOS Developer Certificate

1. **Apple Developer Account**: $99/year
2. **Create Certificate**:
   - Login to https://developer.apple.com
   - Navigate to "Certificates, Identifiers & Profiles"
   - Create "Developer ID Application" certificate

#### Linux GPG Key

1. **Generate GPG Key**:
   ```bash
   gpg --full-generate-key
   gpg --armor --export "your-email@example.com" > public-key.asc
   ```

### 2. Secure Configuration

```json
{
  "signing": {
    "windows": {
      "certificate_path": "C:\\path\\to\\certificate.pfx",
      "certificate_password": "secure_password",
      "timestamp_server": "http://timestamp.digicert.com"
    },
    "macos": {
      "certificate_name": "Developer ID Application: Your Name (TEAM_ID)",
      "team_id": "ABC123DEF4",
      "keychain_profile": "notarytool-profile"
    },
    "linux": {
      "gpg_key_id": "your-email@example.com"
    }
  }
}
```

## Build Process

### 1. Automated Build Script

```bash
# Build for all platforms
python build_script.py --platform all

# Build for specific platform
python build_script.py --platform windows
python build_script.py --platform macos
python build_script.py --platform linux

# Clean build artifacts
python build_script.py --clean
```

### 2. Manual Build Steps

#### Windows Build

```bash
# Create executable
pyinstaller --onefile --windowed --name BarcodeManager --icon barcode_scanner.ico secure_barcode_generator.py

# Sign executable
python sign_executable.py --platform windows --exe-path dist/BarcodeManager.exe

# Create installer
python create_installers.py --exe-path dist/BarcodeManager.exe --platform windows
```

#### macOS Build

```bash
# Create application bundle
pyinstaller --onefile --windowed --name BarcodeManager --icon barcode_scanner.ico secure_barcode_generator.py

# Sign application
python sign_executable.py --platform macos --exe-path dist/BarcodeManager.app

# Notarize application
python sign_executable.py --platform macos --exe-path dist/BarcodeManager.app --notarize

# Create installer
python create_installers.py --exe-path dist/BarcodeManager.app --platform macos
```

#### Linux Build

```bash
# Create executable
pyinstaller --onefile --windowed --name BarcodeManager secure_barcode_generator.py

# Sign AppImage
python sign_executable.py --platform linux --exe-path dist/BarcodeManager

# Create packages
python create_installers.py --exe-path dist/BarcodeManager --platform linux
```

## Code Signing

### 1. Automated Signing

```bash
# Sign for current platform
python sign_executable.py --exe-path dist/BarcodeManager.exe

# Sign with specific certificate
python sign_executable.py --platform windows --exe-path dist/BarcodeManager.exe --cert-path certificate.pfx --cert-password password

# Setup certificate configuration
python sign_executable.py --setup --platform windows --cert-path certificate.pfx --cert-password password
```

### 2. Manual Signing

#### Windows

```powershell
# Basic signing
signtool sign /f "certificate.pfx" /p "password" /t "http://timestamp.digicert.com" "BarcodeManager.exe"

# Advanced signing
signtool sign ^
    /f "certificate.pfx" ^
    /p "password" ^
    /t "http://timestamp.digicert.com" ^
    /d "Barcode Manager" ^
    /du "https://your-website.com" ^
    /v ^
    "BarcodeManager.exe"

# Verify signature
signtool verify /v /pa "BarcodeManager.exe"
```

#### macOS

```bash
# Sign application
codesign --force --verify --verbose --sign "Developer ID Application: Your Name (TEAM_ID)" BarcodeManager.app

# Verify signature
codesign --verify --verbose BarcodeManager.app
spctl --assess --verbose BarcodeManager.app

# Notarize application
ditto -c -k --keepParent BarcodeManager.app BarcodeManager.zip
xcrun notarytool submit BarcodeManager.zip --keychain-profile "notarytool-profile" --wait
xcrun stapler staple BarcodeManager.app
```

#### Linux

```bash
# Sign AppImage
gpg --armor --detach-sign --default-key "your-email@example.com" BarcodeManager-x86_64.AppImage

# Verify signature
gpg --verify BarcodeManager-x86_64.AppImage.asc BarcodeManager-x86_64.AppImage
```

## Installer Creation

### 1. Windows Installers

#### NSIS Installer

```bash
# Create NSIS installer
python create_installers.py --exe-path dist/BarcodeManager.exe --platform windows --type nsis
```

#### MSI Installer

```bash
# Create MSI installer
python create_installers.py --exe-path dist/BarcodeManager.exe --platform windows --type msi
```

### 2. macOS Installers

#### PKG Installer

```bash
# Create PKG installer
python create_installers.py --exe-path dist/BarcodeManager.app --platform macos --type pkg
```

#### DMG Installer

```bash
# Create DMG installer
python create_installers.py --exe-path dist/BarcodeManager.app --platform macos --type dmg
```

### 3. Linux Installers

#### DEB Package

```bash
# Create DEB package
python create_installers.py --exe-path dist/BarcodeManager --platform linux --type deb
```

#### RPM Package

```bash
# Create RPM package
python create_installers.py --exe-path dist/BarcodeManager --platform linux --type rpm
```

#### AppImage

```bash
# Create AppImage
python create_installers.py --exe-path dist/BarcodeManager --platform linux --type appimage
```

## Distribution

### 1. Release Preparation

```bash
# Create release directory
mkdir -p releases/v1.0.0

# Copy installers
cp installers/*.exe releases/v1.0.0/
cp installers/*.msi releases/v1.0.0/
cp installers/*.pkg releases/v1.0.0/
cp installers/*.dmg releases/v1.0.0/
cp installers/*.deb releases/v1.0.0/
cp installers/*.rpm releases/v1.0.0/
cp installers/*.AppImage releases/v1.0.0/

# Create checksums
cd releases/v1.0.0
sha256sum * > checksums.txt
```

### 2. Distribution Channels

#### GitHub Releases

```bash
# Create GitHub release
gh release create v1.0.0 \
  --title "Barcode Manager v1.0.0" \
  --notes "Release notes here" \
  releases/v1.0.0/*
```

#### Website Distribution

```bash
# Upload to website
rsync -av releases/v1.0.0/ user@website.com:/var/www/downloads/
```

#### Package Repositories

```bash
# Upload to package repositories
# - Windows: Microsoft Store, Chocolatey
# - macOS: Mac App Store, Homebrew
# - Linux: Ubuntu PPA, Fedora COPR
```

## Monitoring

### 1. Application Monitoring

```python
# Monitor application health
import logging
import psutil

def monitor_application():
    # Check memory usage
    memory_usage = psutil.virtual_memory().percent
    if memory_usage > 80:
        logging.warning(f"High memory usage: {memory_usage}%")
    
    # Check disk space
    disk_usage = psutil.disk_usage('/').percent
    if disk_usage > 90:
        logging.warning(f"Low disk space: {disk_usage}%")
```

### 2. Security Monitoring

```python
# Monitor security events
def log_security_event(event_type: str, details: str):
    logging.warning(f"SECURITY_EVENT: {event_type} - {details}")
    
    # Alert on critical events
    if event_type == "CRITICAL":
        send_security_alert(details)
```

### 3. Performance Monitoring

```python
# Monitor application performance
import time

def monitor_performance():
    start_time = time.time()
    # Application operations
    end_time = time.time()
    
    if end_time - start_time > 30:  # 30 seconds threshold
        logging.warning(f"Slow operation: {end_time - start_time}s")
```

## Maintenance

### 1. Regular Updates

```bash
# Update dependencies
pip install --upgrade -r requirements.txt

# Check for security vulnerabilities
safety check

# Update certificates
# Renew certificates before expiration
```

### 2. Security Updates

```bash
# Scan for vulnerabilities
bandit -r . -f json -o security-report.json

# Update security patches
pip install --upgrade package-name
```

### 3. Backup and Recovery

```bash
# Create secure backup
tar -czf backup-$(date +%Y%m%d).tar.gz \
  --exclude='*.pyc' \
  --exclude='__pycache__' \
  --exclude='.git' \
  .

# Encrypt backup
gpg --symmetric --cipher-algo AES256 backup-$(date +%Y%m%d).tar.gz
```

## Troubleshooting

### Common Issues

#### 1. Code Signing Failures

**Problem**: Certificate not found
```bash
# Solution: Check certificate installation
certlm.msc  # Windows
security find-identity -v -p codesigning  # macOS
gpg --list-secret-keys  # Linux
```

**Problem**: Timestamp server error
```bash
# Solution: Try different timestamp servers
# - http://timestamp.digicert.com
# - http://timestamp.sectigo.com
# - http://timestamp.globalsign.com
```

#### 2. Build Failures

**Problem**: PyInstaller errors
```bash
# Solution: Check hidden imports
pyinstaller --hidden-import=tkinter --hidden-import=barcode secure_barcode_generator.py
```

**Problem**: Missing dependencies
```bash
# Solution: Install missing packages
pip install -r requirements.txt
```

#### 3. Installer Issues

**Problem**: NSIS compilation error
```bash
# Solution: Check NSIS installation
makensis /VERSION
```

**Problem**: WiX compilation error
```bash
# Solution: Check WiX installation
candle -?
```

### Debugging

#### 1. Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

#### 2. Check System Requirements

```bash
# Check Python version
python --version

# Check installed packages
pip list

# Check system resources
# Windows: systeminfo
# macOS: system_profiler SPHardwareDataType
# Linux: lscpu, free -h
```

#### 3. Test on Clean System

```bash
# Test on virtual machine
# Test on different operating systems
# Test with different user permissions
```

## Best Practices

### 1. Security

- Always sign executables and installers
- Use EV certificates for immediate trust
- Implement secure coding practices
- Regular security audits
- Keep dependencies updated

### 2. Reliability

- Test on multiple platforms
- Use automated testing
- Implement error handling
- Monitor application health
- Regular backups

### 3. Maintainability

- Document all processes
- Use version control
- Implement logging
- Regular updates
- User feedback collection

## Conclusion

This guide provides a comprehensive approach to deploying the Barcode Manager application in a production environment. Follow these steps carefully, and always prioritize security and reliability in your deployment process.

For additional support or questions, refer to the troubleshooting section or contact the development team.
