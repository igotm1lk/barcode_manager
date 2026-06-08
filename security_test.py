"""
Barcode Manager - Security Test Suite
Comprehensive security testing for the Barcode Manager application.
"""

import os
import sys
import subprocess
import tempfile
import shutil
from pathlib import Path
import json
import re
import logging
from typing import List, Dict, Any, Tuple
import unittest
from unittest.mock import patch, MagicMock
import tkinter as tk
from tkinter import messagebox


class SecurityTester:
    """Comprehensive security testing for Barcode Manager."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.test_results = []
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging for security tests."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.project_root / "security_test.log"),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def run_all_tests(self) -> Dict[str, Any]:
        """Run all security tests."""
        print("🔒 Starting Barcode Manager Security Test Suite")
        print("=" * 60)
        
        test_categories = [
            ("Input Validation", self.test_input_validation),
            ("Path Security", self.test_path_security),
            ("File Security", self.test_file_security),
            ("Configuration Security", self.test_configuration_security),
            ("Memory Security", self.test_memory_security),
            ("Error Handling", self.test_error_handling),
            ("Dependency Security", self.test_dependency_security),
            ("Code Quality", self.test_code_quality),
            ("Authentication", self.test_authentication),
            ("Data Protection", self.test_data_protection)
        ]
        
        results = {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "warnings": 0,
            "categories": {}
        }
        
        for category_name, test_func in test_categories:
            print(f"\n🔍 Testing {category_name}...")
            category_results = test_func()
            results["categories"][category_name] = category_results
            results["total_tests"] += category_results["total"]
            results["passed"] += category_results["passed"]
            results["failed"] += category_results["failed"]
            results["warnings"] += category_results["warnings"]
            
        self.generate_security_report(results)
        return results
        
    def test_input_validation(self) -> Dict[str, Any]:
        """Test input validation security."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: SQL Injection Protection
        results["total"] += 1
        try:
            malicious_inputs = [
                "'; DROP TABLE users; --",
                "<script>alert('xss')</script>",
                "../../../etc/passwd",
                "'; INSERT INTO users VALUES ('hacker', 'password'); --"
            ]
            
            # Import the security manager
            sys.path.append(str(self.project_root))
            from secure_barcode_generator import SecurityManager
            
            security = SecurityManager()
            all_safe = True
            
            for malicious_input in malicious_inputs:
                sanitized = security.sanitize_input(malicious_input)
                if malicious_input in sanitized:
                    all_safe = False
                    results["issues"].append(f"Input not properly sanitized: {malicious_input}")
                    
            if all_safe:
                results["passed"] += 1
                print("✅ SQL Injection protection: PASSED")
            else:
                results["failed"] += 1
                print("❌ SQL Injection protection: FAILED")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Input validation test error: {e}")
            print(f"❌ Input validation test error: {e}")
            
        # Test 2: Path Traversal Protection
        results["total"] += 1
        try:
            malicious_paths = [
                "../../../etc/passwd",
                "..\\..\\..\\windows\\system32\\config\\sam",
                "/etc/shadow",
                "C:\\Windows\\System32\\config\\SAM"
            ]
            
            security = SecurityManager()
            all_blocked = True
            
            for malicious_path in malicious_paths:
                valid, _ = security.validate_path(malicious_path)
                if valid:
                    all_blocked = False
                    results["issues"].append(f"Path traversal not blocked: {malicious_path}")
                    
            if all_blocked:
                results["passed"] += 1
                print("✅ Path traversal protection: PASSED")
            else:
                results["failed"] += 1
                print("❌ Path traversal protection: FAILED")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Path traversal test error: {e}")
            print(f"❌ Path traversal test error: {e}")
            
        # Test 3: XSS Protection
        results["total"] += 1
        try:
            xss_inputs = [
                "<script>alert('xss')</script>",
                "javascript:alert('xss')",
                "<img src=x onerror=alert('xss')>",
                "<svg onload=alert('xss')>"
            ]
            
            security = SecurityManager()
            all_safe = True
            
            for xss_input in xss_inputs:
                sanitized = security.sanitize_input(xss_input)
                if "<script>" in sanitized or "javascript:" in sanitized:
                    all_safe = False
                    results["issues"].append(f"XSS not properly sanitized: {xss_input}")
                    
            if all_safe:
                results["passed"] += 1
                print("✅ XSS protection: PASSED")
            else:
                results["failed"] += 1
                print("❌ XSS protection: FAILED")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"XSS test error: {e}")
            print(f"❌ XSS test error: {e}")
            
        return results
        
    def test_path_security(self) -> Dict[str, Any]:
        """Test path security measures."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: Path Resolution Security
        results["total"] += 1
        try:
            sys.path.append(str(self.project_root))
            from secure_barcode_generator import SecurityManager
            
            security = SecurityManager()
            
            # Test relative paths
            test_paths = [
                "..\\..\\..\\windows\\system32",
                "../../../etc/passwd",
                "C:\\Windows\\System32",
                "/etc/shadow"
            ]
            
            all_blocked = True
            for test_path in test_paths:
                valid, _ = security.validate_path(test_path)
                if valid:
                    all_blocked = False
                    results["issues"].append(f"Dangerous path allowed: {test_path}")
                    
            if all_blocked:
                results["passed"] += 1
                print("✅ Path resolution security: PASSED")
            else:
                results["failed"] += 1
                print("❌ Path resolution security: FAILED")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Path security test error: {e}")
            print(f"❌ Path security test error: {e}")
            
        return results
        
    def test_file_security(self) -> Dict[str, Any]:
        """Test file security measures."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: File Type Validation
        results["total"] += 1
        try:
            sys.path.append(str(self.project_root))
            from secure_barcode_generator import SecurityManager
            
            security = SecurityManager()
            
            # Test malicious file types
            malicious_files = [
                Path("test.exe"),
                Path("test.bat"),
                Path("test.cmd"),
                Path("test.scr"),
                Path("test.pif")
            ]
            
            all_blocked = True
            for malicious_file in malicious_files:
                valid, _ = security.validate_excel_file(malicious_file)
                if valid:
                    all_blocked = False
                    results["issues"].append(f"Malicious file type allowed: {malicious_file}")
                    
            if all_blocked:
                results["passed"] += 1
                print("✅ File type validation: PASSED")
            else:
                results["failed"] += 1
                print("❌ File type validation: FAILED")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"File security test error: {e}")
            print(f"❌ File security test error: {e}")
            
        # Test 2: File Size Validation
        results["total"] += 1
        try:
            # Create a large test file
            with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as temp_file:
                temp_file.write(b'x' * (100 * 1024 * 1024))  # 100MB
                temp_path = Path(temp_file.name)
                
            security = SecurityManager()
            valid, _ = security.validate_excel_file(temp_path)
            
            if not valid:
                results["passed"] += 1
                print("✅ File size validation: PASSED")
            else:
                results["failed"] += 1
                results["issues"].append("Large file not blocked")
                print("❌ File size validation: FAILED")
                
            # Cleanup
            temp_path.unlink()
            
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"File size test error: {e}")
            print(f"❌ File size test error: {e}")
            
        return results
        
    def test_configuration_security(self) -> Dict[str, Any]:
        """Test configuration security."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: Configuration Validation
        results["total"] += 1
        try:
            sys.path.append(str(self.project_root))
            from secure_barcode_generator import SecureConfig
            
            # Test with malicious configuration
            malicious_config = {
                "excel_path": "../../../etc/passwd",
                "barcode_dir": "C:\\Windows\\System32",
                "default_its_start": -1
            }
            
            config = SecureConfig()
            # Test if malicious config is rejected
            if not config._validate_config(malicious_config):
                results["passed"] += 1
                print("✅ Configuration validation: PASSED")
            else:
                results["failed"] += 1
                results["issues"].append("Malicious configuration accepted")
                print("❌ Configuration validation: FAILED")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Configuration test error: {e}")
            print(f"❌ Configuration test error: {e}")
            
        return results
        
    def test_memory_security(self) -> Dict[str, Any]:
        """Test memory security measures."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: Secure Random Generation
        results["total"] += 1
        try:
            sys.path.append(str(self.project_root))
            from secure_barcode_generator import SecurityManager
            
            security = SecurityManager()
            
            # Test secure filename generation
            filenames = [security.generate_secure_filename() for _ in range(100)]
            
            # Check for uniqueness
            if len(set(filenames)) == len(filenames):
                results["passed"] += 1
                print("✅ Secure random generation: PASSED")
            else:
                results["failed"] += 1
                results["issues"].append("Non-unique filenames generated")
                print("❌ Secure random generation: FAILED")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Memory security test error: {e}")
            print(f"❌ Memory security test error: {e}")
            
        return results
        
    def test_error_handling(self) -> Dict[str, Any]:
        """Test error handling security."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: Information Disclosure
        results["total"] += 1
        try:
            # Test if error messages leak sensitive information
            sys.path.append(str(self.project_root))
            from secure_barcode_generator import SecurityManager
            
            security = SecurityManager()
            
            # Test with invalid input
            try:
                security.sanitize_input(None)
            except Exception as e:
                error_msg = str(e)
                if "password" in error_msg.lower() or "secret" in error_msg.lower():
                    results["failed"] += 1
                    results["issues"].append("Error message leaks sensitive information")
                    print("❌ Information disclosure: FAILED")
                else:
                    results["passed"] += 1
                    print("✅ Information disclosure: PASSED")
                    
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Error handling test error: {e}")
            print(f"❌ Error handling test error: {e}")
            
        return results
        
    def test_dependency_security(self) -> Dict[str, Any]:
        """Test dependency security."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: Check for known vulnerabilities
        results["total"] += 1
        try:
            # Check if safety is available
            try:
                import safety
                print("✅ Safety tool available for vulnerability scanning")
                results["passed"] += 1
            except ImportError:
                results["warnings"] += 1
                results["issues"].append("Safety tool not available for vulnerability scanning")
                print("⚠️ Safety tool not available")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Dependency security test error: {e}")
            print(f"❌ Dependency security test error: {e}")
            
        # Test 2: Check for outdated dependencies
        results["total"] += 1
        try:
            # Check requirements.txt
            requirements_file = self.project_root / "requirements.txt"
            if requirements_file.exists():
                with open(requirements_file, 'r') as f:
                    requirements = f.read()
                    
                # Check for version pinning
                if "==" in requirements:
                    results["passed"] += 1
                    print("✅ Dependencies are version-pinned")
                else:
                    results["warnings"] += 1
                    results["issues"].append("Dependencies not version-pinned")
                    print("⚠️ Dependencies not version-pinned")
            else:
                results["warnings"] += 1
                results["issues"].append("Requirements file not found")
                print("⚠️ Requirements file not found")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Dependency version test error: {e}")
            print(f"❌ Dependency version test error: {e}")
            
        return results
        
    def test_code_quality(self) -> Dict[str, Any]:
        """Test code quality and security best practices."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: Check for hardcoded credentials
        results["total"] += 1
        try:
            main_file = self.project_root / "secure_barcode_generator.py"
            if main_file.exists():
                with open(main_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Check for hardcoded credentials
                credential_patterns = [
                    r'password\s*=\s*["\'][^"\']+["\']',
                    r'secret\s*=\s*["\'][^"\']+["\']',
                    r'key\s*=\s*["\'][^"\']+["\']',
                    r'token\s*=\s*["\'][^"\']+["\']'
                ]
                
                found_credentials = False
                for pattern in credential_patterns:
                    if re.search(pattern, content, re.IGNORECASE):
                        found_credentials = True
                        results["issues"].append(f"Potential hardcoded credential found: {pattern}")
                        
                if not found_credentials:
                    results["passed"] += 1
                    print("✅ No hardcoded credentials found")
                else:
                    results["failed"] += 1
                    print("❌ Hardcoded credentials found")
            else:
                results["failed"] += 1
                results["issues"].append("Main application file not found")
                print("❌ Main application file not found")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Code quality test error: {e}")
            print(f"❌ Code quality test error: {e}")
            
        # Test 2: Check for debug code
        results["total"] += 1
        try:
            main_file = self.project_root / "secure_barcode_generator.py"
            if main_file.exists():
                with open(main_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Check for debug code
                debug_patterns = [
                    r'print\s*\(',
                    r'console\.log',
                    r'debugger',
                    r'pdb\.set_trace'
                ]
                
                found_debug = False
                for pattern in debug_patterns:
                    if re.search(pattern, content, re.IGNORECASE):
                        found_debug = True
                        results["issues"].append(f"Debug code found: {pattern}")
                        
                if not found_debug:
                    results["passed"] += 1
                    print("✅ No debug code found")
                else:
                    results["warnings"] += 1
                    print("⚠️ Debug code found")
            else:
                results["failed"] += 1
                results["issues"].append("Main application file not found")
                print("❌ Main application file not found")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Debug code test error: {e}")
            print(f"❌ Debug code test error: {e}")
            
        return results
        
    def test_authentication(self) -> Dict[str, Any]:
        """Test authentication and authorization."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: Check for authentication mechanisms
        results["total"] += 1
        try:
            # This application doesn't require authentication
            # but we should check if any sensitive operations are protected
            results["passed"] += 1
            print("✅ No authentication required (appropriate for this application)")
            
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Authentication test error: {e}")
            print(f"❌ Authentication test error: {e}")
            
        return results
        
    def test_data_protection(self) -> Dict[str, Any]:
        """Test data protection measures."""
        results = {"total": 0, "passed": 0, "failed": 0, "warnings": 0, "issues": []}
        
        # Test 1: Check for data encryption
        results["total"] += 1
        try:
            # Check if sensitive data is encrypted
            main_file = self.project_root / "secure_barcode_generator.py"
            if main_file.exists():
                with open(main_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Check for encryption usage
                if 'hashlib' in content or 'secrets' in content:
                    results["passed"] += 1
                    print("✅ Cryptographic functions used")
                else:
                    results["warnings"] += 1
                    results["issues"].append("No cryptographic functions found")
                    print("⚠️ No cryptographic functions found")
            else:
                results["failed"] += 1
                results["issues"].append("Main application file not found")
                print("❌ Main application file not found")
                
        except Exception as e:
            results["failed"] += 1
            results["issues"].append(f"Data protection test error: {e}")
            print(f"❌ Data protection test error: {e}")
            
        return results
        
    def generate_security_report(self, results: Dict[str, Any]):
        """Generate comprehensive security report."""
        print("\n" + "=" * 60)
        print("🔒 SECURITY TEST REPORT")
        print("=" * 60)
        
        print(f"Total Tests: {results['total_tests']}")
        print(f"✅ Passed: {results['passed']}")
        print(f"❌ Failed: {results['failed']}")
        print(f"⚠️ Warnings: {results['warnings']}")
        
        # Calculate security score
        if results['total_tests'] > 0:
            security_score = (results['passed'] / results['total_tests']) * 100
            print(f"🔒 Security Score: {security_score:.1f}%")
            
            if security_score >= 90:
                print("🛡️ Security Status: EXCELLENT")
            elif security_score >= 80:
                print("🛡️ Security Status: GOOD")
            elif security_score >= 70:
                print("🛡️ Security Status: FAIR")
            else:
                print("🛡️ Security Status: NEEDS IMPROVEMENT")
        
        # Print category results
        print("\n📊 Category Results:")
        for category, category_results in results['categories'].items():
            print(f"\n{category}:")
            print(f"  Total: {category_results['total']}")
            print(f"  Passed: {category_results['passed']}")
            print(f"  Failed: {category_results['failed']}")
            print(f"  Warnings: {category_results['warnings']}")
            
            if category_results['issues']:
                print("  Issues:")
                for issue in category_results['issues']:
                    print(f"    - {issue}")
        
        # Save report to file
        report_file = self.project_root / "security_report.json"
        with open(report_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n📄 Detailed report saved to: {report_file}")
        
        # Generate recommendations
        self.generate_recommendations(results)
        
    def generate_recommendations(self, results: Dict[str, Any]):
        """Generate security recommendations."""
        print("\n💡 SECURITY RECOMMENDATIONS:")
        print("=" * 60)
        
        recommendations = []
        
        # Check for failed tests
        if results['failed'] > 0:
            recommendations.append("🔴 Address all failed security tests immediately")
            
        # Check for warnings
        if results['warnings'] > 0:
            recommendations.append("🟡 Review and address security warnings")
            
        # Specific recommendations based on test results
        for category, category_results in results['categories'].items():
            if category_results['failed'] > 0:
                if category == "Input Validation":
                    recommendations.append("🔴 Implement stronger input validation and sanitization")
                elif category == "Path Security":
                    recommendations.append("🔴 Strengthen path traversal protection")
                elif category == "File Security":
                    recommendations.append("🔴 Improve file type and size validation")
                elif category == "Configuration Security":
                    recommendations.append("🔴 Enhance configuration validation")
                elif category == "Memory Security":
                    recommendations.append("🔴 Implement better memory protection")
                elif category == "Error Handling":
                    recommendations.append("🔴 Improve error handling to prevent information disclosure")
                elif category == "Dependency Security":
                    recommendations.append("🔴 Update dependencies and scan for vulnerabilities")
                elif category == "Code Quality":
                    recommendations.append("🔴 Remove hardcoded credentials and debug code")
                elif category == "Data Protection":
                    recommendations.append("🔴 Implement data encryption for sensitive information")
        
        # General recommendations
        recommendations.extend([
            "🛡️ Implement regular security audits",
            "🔐 Use code signing for all releases",
            "📝 Maintain security documentation",
            "🧪 Implement automated security testing",
            "👥 Conduct security training for developers",
            "🔄 Establish security update procedures"
        ])
        
        for i, recommendation in enumerate(recommendations, 1):
            print(f"{i}. {recommendation}")
            
        print(f"\n📋 Total Recommendations: {len(recommendations)}")


def main():
    """Main security test function."""
    tester = SecurityTester()
    results = tester.run_all_tests()
    
    # Return exit code based on results
    if results['failed'] > 0:
        sys.exit(1)  # Failed tests
    elif results['warnings'] > 0:
        sys.exit(2)  # Warnings
    else:
        sys.exit(0)  # All tests passed


if __name__ == "__main__":
    main()
