"""
Barcode Manager - Security Patch
Addresses identified security vulnerabilities in the application.
"""

import re
import os
from pathlib import Path
from typing import Tuple, List
import secrets
import hashlib


class EnhancedSecurityManager:
    """Enhanced security manager with improved protection."""
    
    def __init__(self):
        self.allowed_directories = [
            Path.home() / "Documents" / "BarcodeManager",
            Path.home() / "Documents",
            Path.home()
        ]
        
        # Enhanced dangerous patterns
        self.dangerous_patterns = [
            r'\.\./',  # Path traversal
            r'\.\.\\',  # Windows path traversal
            r'[<>:"/\\|?*]',  # Invalid filename characters
            r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]',  # Control characters
            r'<script[^>]*>.*?</script>',  # Script tags
            r'javascript:',  # JavaScript protocol
            r'data:',  # Data protocol
            r'vbscript:',  # VBScript protocol
            r'on\w+\s*=',  # Event handlers
            r'expression\s*\(',  # CSS expressions
            r'url\s*\(',  # CSS url
            r'@import',  # CSS import
            r'/\*.*?\*/',  # CSS comments
            r'--',  # SQL comment
            r'union\s+select',  # SQL injection
            r'drop\s+table',  # SQL injection
            r'insert\s+into',  # SQL injection
            r'delete\s+from',  # SQL injection
            r'update\s+set',  # SQL injection
            r'exec\s*\(',  # SQL injection
            r'sp_',  # SQL stored procedures
            r'xp_',  # SQL extended procedures
            r'cmd\.exe',  # Command execution
            r'powershell',  # PowerShell execution
            r'bash',  # Bash execution
            r'sh\s',  # Shell execution
        ]
        
    def enhanced_sanitize_input(self, input_str: str, max_length: int = 255) -> str:
        """Enhanced input sanitization with comprehensive protection."""
        if not isinstance(input_str, str):
            return ""
            
        # Remove null bytes and control characters
        sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', input_str)
        
        # Remove dangerous patterns
        for pattern in self.dangerous_patterns:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE | re.DOTALL)
            
        # Remove HTML tags
        sanitized = re.sub(r'<[^>]+>', '', sanitized)
        
        # Remove SQL injection patterns
        sql_patterns = [
            r'union\s+select',
            r'drop\s+table',
            r'insert\s+into',
            r'delete\s+from',
            r'update\s+set',
            r'exec\s*\(',
            r'sp_',
            r'xp_',
            r'--',
            r'/\*.*?\*/',
            r';\s*$'
        ]
        
        for pattern in sql_patterns:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)
            
        # Remove JavaScript patterns
        js_patterns = [
            r'javascript:',
            r'vbscript:',
            r'data:',
            r'on\w+\s*=',
            r'expression\s*\(',
            r'url\s*\(',
            r'@import'
        ]
        
        for pattern in js_patterns:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE)
            
        # Limit length
        sanitized = sanitized[:max_length]
        
        # Remove leading/trailing whitespace
        sanitized = sanitized.strip()
        
        return sanitized
        
    def enhanced_validate_path(self, path: str, allowed_dirs: List[Path] = None) -> Tuple[bool, str]:
        """Enhanced path validation with comprehensive security checks."""
        try:
            if not path:
                return False, "Empty path"
                
            # Convert to Path object
            path_obj = Path(path)
            
            # Check for absolute paths
            if path_obj.is_absolute():
                # Only allow paths within allowed directories
                allowed_dirs = allowed_dirs or self.allowed_directories
                is_allowed = any(
                    str(path_obj.resolve()).startswith(str(allowed_dir.resolve())) 
                    for allowed_dir in allowed_dirs
                )
                if not is_allowed:
                    return False, "Path not in allowed directories"
            else:
                # Check for path traversal in relative paths
                if ".." in str(path_obj) or "~" in str(path_obj):
                    return False, "Path traversal detected"
                    
            # Check for dangerous patterns
            path_str = str(path_obj)
            for pattern in self.dangerous_patterns:
                if re.search(pattern, path_str, re.IGNORECASE):
                    return False, f"Dangerous pattern detected: {pattern}"
                    
            # Check for reserved names (Windows)
            reserved_names = [
                'CON', 'PRN', 'AUX', 'NUL',
                'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
                'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
            ]
            
            filename = path_obj.name.upper()
            if filename in reserved_names:
                return False, f"Reserved name: {filename}"
                
            # Check for dangerous extensions
            dangerous_extensions = [
                '.exe', '.bat', '.cmd', '.com', '.pif', '.scr', '.vbs', '.js', '.jar',
                '.sh', '.ps1', '.py', '.pl', '.rb', '.php', '.asp', '.jsp'
            ]
            
            if path_obj.suffix.lower() in dangerous_extensions:
                return False, f"Dangerous file extension: {path_obj.suffix}"
                
            return True, "Valid path"
            
        except Exception as e:
            return False, f"Path validation error: {str(e)}"
            
    def enhanced_validate_excel_file(self, file_path: Path) -> Tuple[bool, str]:
        """Enhanced Excel file validation with comprehensive security checks."""
        try:
            if not file_path.exists():
                return False, "File does not exist"
                
            # Check file extension
            if file_path.suffix.lower() not in ['.xlsx', '.xls']:
                return False, "Invalid file type"
                
            # Check file size (max 50MB)
            if file_path.stat().st_size > 50 * 1024 * 1024:
                return False, "File too large"
                
            # Check for dangerous content
            try:
                with open(file_path, 'rb') as f:
                    # Read first 1KB to check for dangerous content
                    header = f.read(1024)
                    
                    # Check for executable signatures
                    executable_signatures = [
                        b'MZ',  # PE executable
                        b'\x7fELF',  # ELF executable
                        b'\xfe\xed\xfa',  # Mach-O executable
                        b'#!/',  # Script shebang
                        b'@echo',  # Batch file
                        b'<script',  # HTML/JavaScript
                        b'<?php',  # PHP
                        b'#!/bin/',  # Shell script
                    ]
                    
                    for signature in executable_signatures:
                        if signature in header:
                            return False, f"Dangerous content detected: {signature}"
                            
            except Exception as e:
                return False, f"File content validation error: {str(e)}"
                
            return True, "Valid Excel file"
            
        except Exception as e:
            return False, f"File validation error: {str(e)}"
            
    def enhanced_validate_config(self, config: dict) -> bool:
        """Enhanced configuration validation."""
        try:
            # Validate required keys
            required_keys = ['excel_path', 'barcode_dir']
            for key in required_keys:
                if key not in config:
                    return False
                    
            # Validate paths
            excel_path = Path(config.get('excel_path', ''))
            barcode_dir = Path(config.get('barcode_dir', ''))
            
            # Check if paths are secure
            valid_excel, _ = self.enhanced_validate_path(str(excel_path))
            valid_barcode, _ = self.enhanced_validate_path(str(barcode_dir))
            
            if not valid_excel or not valid_barcode:
                return False
                
            # Validate numeric values
            if 'default_its_start' in config:
                try:
                    its_start = int(config['default_its_start'])
                    if its_start < 0 or its_start > 999999999:
                        return False
                except (ValueError, TypeError):
                    return False
                    
            # Validate window dimensions
            if 'window_width' in config:
                try:
                    width = int(config['window_width'])
                    if width < 400 or width > 2000:
                        return False
                except (ValueError, TypeError):
                    return False
                    
            if 'window_height' in config:
                try:
                    height = int(config['window_height'])
                    if height < 300 or height > 2000:
                        return False
                except (ValueError, TypeError):
                    return False
                    
            return True
            
        except Exception:
            return False
            
    def generate_secure_filename(self, prefix: str = "barcode") -> str:
        """Generate a secure filename with enhanced randomness."""
        timestamp = os.urandom(4).hex()  # Use os.urandom for better randomness
        random_suffix = secrets.token_hex(8)  # Longer random suffix
        return f"{prefix}_{timestamp}_{random_suffix}.png"
        
    def hash_sensitive_data(self, data: str) -> str:
        """Hash sensitive data for secure storage."""
        return hashlib.sha256(data.encode()).hexdigest()
        
    def validate_email(self, email: str) -> bool:
        """Validate email format securely."""
        if not email or len(email) > 254:
            return False
            
        # Basic email regex (not comprehensive but secure)
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(email_pattern, email))
        
    def validate_phone(self, phone: str) -> bool:
        """Validate phone number format securely."""
        if not phone:
            return False
            
        # Remove all non-digit characters
        digits_only = re.sub(r'\D', '', phone)
        
        # Check if it's a valid length (7-15 digits)
        return 7 <= len(digits_only) <= 15
        
    def sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for safe storage."""
        if not filename:
            return "unnamed"
            
        # Remove dangerous characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '', filename)
        
        # Remove control characters
        sanitized = re.sub(r'[\x00-\x1F\x7F]', '', sanitized)
        
        # Limit length
        sanitized = sanitized[:100]
        
        # Remove leading/trailing dots and spaces
        sanitized = sanitized.strip('. ')
        
        # Ensure it's not empty
        if not sanitized:
            sanitized = "unnamed"
            
        return sanitized


def apply_security_patch():
    """Apply security patch to the main application."""
    print("🔒 Applying Security Patch...")
    
    # Read the current secure_barcode_generator.py
    main_file = Path("secure_barcode_generator.py")
    if not main_file.exists():
        print("❌ Main application file not found")
        return False
        
    with open(main_file, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Apply patches
    patches = [
        # Enhanced sanitize_input method
        (
            r'def sanitize_input\(self, input_str: str, max_length: int = 255\) -> str:',
            '''def sanitize_input(self, input_str: str, max_length: int = 255) -> str:
        """Enhanced input sanitization with comprehensive protection."""
        if not isinstance(input_str, str):
            return ""
            
        # Remove null bytes and control characters
        sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', input_str)
        
        # Remove dangerous patterns
        dangerous_patterns = [
            r'\.\./',  # Path traversal
            r'\.\.\\\\',  # Windows path traversal
            r'[<>:"/\\\\|?*]',  # Invalid filename characters
            r'<script[^>]*>.*?</script>',  # Script tags
            r'javascript:',  # JavaScript protocol
            r'data:',  # Data protocol
            r'vbscript:',  # VBScript protocol
            r'on\\w+\\s*=',  # Event handlers
            r'union\\s+select',  # SQL injection
            r'drop\\s+table',  # SQL injection
            r'insert\\s+into',  # SQL injection
            r'delete\\s+from',  # SQL injection
            r'update\\s+set',  # SQL injection
            r'exec\\s*\\(',  # SQL injection
            r'--',  # SQL comment
            r'cmd\\.exe',  # Command execution
            r'powershell',  # PowerShell execution
            r'bash',  # Bash execution
        ]
        
        for pattern in dangerous_patterns:
            sanitized = re.sub(pattern, '', sanitized, flags=re.IGNORECASE | re.DOTALL)
            
        # Remove HTML tags
        sanitized = re.sub(r'<[^>]+>', '', sanitized)
        
        # Limit length
        sanitized = sanitized[:max_length]
        
        # Remove leading/trailing whitespace
        sanitized = sanitized.strip()
        
        return sanitized'''
        ),
        
        # Enhanced validate_path method
        (
            r'def validate_path\(self, path: str, allowed_dirs: list = None\) -> Tuple\[bool, str\]:',
            '''def validate_path(self, path: str, allowed_dirs: list = None) -> Tuple[bool, str]:
        """Enhanced path validation with comprehensive security checks."""
        try:
            if not path:
                return False, "Empty path"
                
            # Convert to Path object
            path_obj = Path(path)
            
            # Check for absolute paths
            if path_obj.is_absolute():
                # Only allow paths within allowed directories
                allowed_dirs = allowed_dirs or [
                    Path.home() / "Documents" / "BarcodeManager",
                    Path.home() / "Documents",
                    Path.home()
                ]
                is_allowed = any(
                    str(path_obj.resolve()).startswith(str(allowed_dir.resolve())) 
                    for allowed_dir in allowed_dirs
                )
                if not is_allowed:
                    return False, "Path not in allowed directories"
            else:
                # Check for path traversal in relative paths
                if ".." in str(path_obj) or "~" in str(path_obj):
                    return False, "Path traversal detected"
                    
            # Check for dangerous patterns
            path_str = str(path_obj)
            dangerous_patterns = [
                r'\.\./', r'\.\.\\\\', r'[<>:"/\\\\|?*]',
                r'<script', r'javascript:', r'data:', r'vbscript:',
                r'union\\s+select', r'drop\\s+table', r'insert\\s+into',
                r'delete\\s+from', r'update\\s+set', r'exec\\s*\\(',
                r'cmd\\.exe', r'powershell', r'bash'
            ]
            
            for pattern in dangerous_patterns:
                if re.search(pattern, path_str, re.IGNORECASE):
                    return False, f"Dangerous pattern detected: {pattern}"
                    
            # Check for reserved names (Windows)
            reserved_names = [
                'CON', 'PRN', 'AUX', 'NUL',
                'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
                'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9'
            ]
            
            filename = path_obj.name.upper()
            if filename in reserved_names:
                return False, f"Reserved name: {filename}"
                
            # Check for dangerous extensions
            dangerous_extensions = [
                '.exe', '.bat', '.cmd', '.com', '.pif', '.scr', '.vbs', '.js', '.jar',
                '.sh', '.ps1', '.py', '.pl', '.rb', '.php', '.asp', '.jsp'
            ]
            
            if path_obj.suffix.lower() in dangerous_extensions:
                return False, f"Dangerous file extension: {path_obj.suffix}"
                
            return True, "Valid path"
            
        except Exception as e:
            return False, f"Path validation error: {str(e)}"'''
        ),
        
        # Enhanced validate_excel_file method
        (
            r'def validate_excel_file\(self, file_path: Path\) -> Tuple\[bool, str\]:',
            '''def validate_excel_file(self, file_path: Path) -> Tuple[bool, str]:
        """Enhanced Excel file validation with comprehensive security checks."""
        try:
            if not file_path.exists():
                return False, "File does not exist"
                
            # Check file extension
            if file_path.suffix.lower() not in ['.xlsx', '.xls']:
                return False, "Invalid file type"
                
            # Check file size (max 50MB)
            if file_path.stat().st_size > 50 * 1024 * 1024:
                return False, "File too large"
                
            # Check for dangerous content
            try:
                with open(file_path, 'rb') as f:
                    # Read first 1KB to check for dangerous content
                    header = f.read(1024)
                    
                    # Check for executable signatures
                    executable_signatures = [
                        b'MZ',  # PE executable
                        b'\\x7fELF',  # ELF executable
                        b'\\xfe\\xed\\xfa',  # Mach-O executable
                        b'#!/',  # Script shebang
                        b'@echo',  # Batch file
                        b'<script',  # HTML/JavaScript
                        b'<?php',  # PHP
                        b'#!/bin/',  # Shell script
                    ]
                    
                    for signature in executable_signatures:
                        if signature in header:
                            return False, f"Dangerous content detected: {signature}"
                            
            except Exception as e:
                return False, f"File content validation error: {str(e)}"
                
            return True, "Valid Excel file"
            
        except Exception as e:
            return False, f"File validation error: {str(e)}"'''
        )
    ]
    
    # Apply patches
    for pattern, replacement in patches:
        content = re.sub(pattern, replacement, content, flags=re.MULTILINE)
        
    # Write patched content
    backup_file = main_file.with_suffix('.py.backup')
    with open(backup_file, 'w', encoding='utf-8') as f:
        f.write(content)
        
    print(f"✅ Security patch applied. Backup saved to: {backup_file}")
    return True


if __name__ == "__main__":
    apply_security_patch()
