"""
System Error Reporter for Oopsie Daisy

This module detects and reports system-level errors that occur before the main application starts,
such as missing dependencies, AppImage format issues, and other pre-launch failures.
"""

import json
import hashlib
import hmac
import platform
import subprocess
import os
import sys
import requests
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

# Import configuration
from . import crash_config

class SystemErrorReporter:
    """Reports system-level errors that occur before application startup."""
    
    def __init__(self):
        self.app_name = crash_config.CRASH_API_APP_NAME
        self.app_version = crash_config.APP_VERSION
        self.api_url = crash_config.CRASH_API_URL
        self.api_secret = crash_config.CRASH_API_SECRET
        
    def check_dependencies(self) -> Dict[str, Any]:
        """Check for required system dependencies."""
        errors = []
        warnings = []
        
        # Check for FUSE
        try:
            result = subprocess.run(['which', 'fusermount'], capture_output=True, text=True)
            if result.returncode != 0:
                errors.append("FUSE not found: fusermount command not available")
            else:
                # Check if FUSE module is loaded
                result = subprocess.run(['lsmod'], capture_output=True, text=True)
                if 'fuse' not in result.stdout:
                    warnings.append("FUSE module not loaded")
        except Exception as e:
            errors.append(f"Error checking FUSE: {e}")
        
        # Check for required libraries
        required_libs = ['libfuse.so.2', 'libc.so.6', 'libdl.so.2']
        for lib in required_libs:
            try:
                result = subprocess.run(['ldconfig', '-p'], capture_output=True, text=True)
                if lib not in result.stdout:
                    errors.append(f"Required library not found: {lib}")
            except Exception as e:
                errors.append(f"Error checking library {lib}: {e}")
        
        # Check AppImage runtime
        try:
            result = subprocess.run(['which', 'appimaged'], capture_output=True, text=True)
            if result.returncode != 0:
                warnings.append("AppImage daemon not installed (optional)")
        except Exception:
            warnings.append("Could not check for AppImage daemon")
        
        return {
            "errors": errors,
            "warnings": warnings,
            "all_good": len(errors) == 0
        }
    
    def check_appimage_format(self, appimage_path: str) -> Dict[str, Any]:
        """Check if AppImage format is valid."""
        issues = []
        
        try:
            # Check if file exists and is executable
            if not os.path.exists(appimage_path):
                issues.append("AppImage file does not exist")
                return {"valid": False, "issues": issues}
            
            if not os.access(appimage_path, os.X_OK):
                issues.append("AppImage file is not executable")
            
            # Check file type
            result = subprocess.run(['file', appimage_path], capture_output=True, text=True)
            if 'ELF' not in result.stdout:
                issues.append("AppImage is not a valid ELF executable")
            
            # Check for AppRun script
            try:
                result = subprocess.run([appimage_path, '--appimage-extract'], 
                                      capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    # Check if AppRun exists in extracted content
                    extracted_dir = Path("squashfs-root")
                    if extracted_dir.exists():
                        apprun_path = extracted_dir / "AppRun"
                        if not apprun_path.exists():
                            issues.append("AppRun script missing from AppImage")
                        elif not os.access(apprun_path, os.X_OK):
                            issues.append("AppRun script is not executable")
                        
                        # Check if main binary exists
                        binary_path = extracted_dir / "usr" / "bin" / "oopsie-daisy"
                        if not binary_path.exists():
                            issues.append("Main binary missing from AppImage")
                        elif not os.access(binary_path, os.X_OK):
                            issues.append("Main binary is not executable")
                        
                        # Clean up extracted files
                        import shutil
                        shutil.rmtree(extracted_dir, ignore_errors=True)
                else:
                    issues.append("AppImage extraction failed")
            except subprocess.TimeoutExpired:
                issues.append("AppImage extraction timed out")
            except Exception as e:
                issues.append(f"Error checking AppImage contents: {e}")
                
        except Exception as e:
            issues.append(f"Error checking AppImage format: {e}")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues
        }
    
    def check_system_compatibility(self) -> Dict[str, Any]:
        """Check system compatibility."""
        issues = []
        
        # Check architecture
        if platform.machine() not in ['x86_64', 'amd64']:
            issues.append(f"Unsupported architecture: {platform.machine()}")
        
        # Check OS
        if platform.system() != 'Linux':
            issues.append(f"Unsupported operating system: {platform.system()}")
        
        # Check Python version
        if sys.version_info < (3, 8):
            issues.append(f"Python version too old: {sys.version}")
        
        # Check available disk space
        try:
            statvfs = os.statvfs('.')
            free_space_gb = (statvfs.f_frsize * statvfs.f_bavail) / (1024**3)
            if free_space_gb < 1:
                issues.append(f"Insufficient disk space: {free_space_gb:.2f} GB available")
        except Exception as e:
            issues.append(f"Could not check disk space: {e}")
        
        return {
            "compatible": len(issues) == 0,
            "issues": issues
        }
    
    def report_system_error(self, error_type: str, details: str, severity: str = "error") -> bool:
        """Report a system-level error to the crash analytics API."""
        try:
            # Collect system information
            system_info = {
                "platform": platform.system(),
                "release": platform.release(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python_version": sys.version,
                "current_dir": os.getcwd(),
                "user": os.getenv('USER', 'unknown'),
                "home": os.getenv('HOME', 'unknown')
            }
            
            # Create error report
            error_data = {
                "app_name": self.app_name,
                "app_version": self.app_version,
                "error_type": "system_error",
                "error_category": error_type,
                "error_details": details,
                "severity": severity,
                "timestamp": datetime.now().isoformat(),
                "system_info": system_info,
                "session_id": f"system_{int(time.time())}",
                "user_id": self._generate_user_id()
            }
            
            # Generate HMAC signature
            data_string = json.dumps(error_data, sort_keys=True)
            signature = self._generate_hmac_signature(data_string)
            
            # Send to API
            headers = {
                "Content-Type": "application/json",
                "X-App-Name": self.app_name,
                "X-Error-Type": "system_error"
            }
            
            if signature:
                headers["X-HMAC-Signature"] = signature
            
            response = requests.post(
                self.api_url,
                data=data_string,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"System error reported successfully: {error_type}")
                return True
            else:
                print(f"Failed to report system error: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"Error reporting system error: {e}")
            return False
    
    def _generate_user_id(self) -> str:
        """Generate a unique user ID based on hardware fingerprint."""
        try:
            fingerprint = f"{platform.machine()}_{platform.processor()}_{platform.system()}"
            return hashlib.md5(fingerprint.encode()).hexdigest()[:16]
        except:
            return f"user_{int(time.time())}"
    
    def _generate_hmac_signature(self, data: str) -> str:
        """Generate HMAC signature for API authentication."""
        try:
            signature = hmac.new(
                self.api_secret.encode(),
                data.encode(),
                hashlib.sha256
            ).hexdigest()
            return f"sha256={signature}"
        except Exception as e:
            print(f"HMAC generation error: {e}")
            return ""
    
    def run_preflight_checks(self, appimage_path: Optional[str] = None) -> bool:
        """Run all preflight checks and report any issues."""
        print("🔍 Running system compatibility checks...")
        
        all_good = True
        
        # Check system compatibility
        compat_check = self.check_system_compatibility()
        if not compat_check["compatible"]:
            for issue in compat_check["issues"]:
                self.report_system_error("system_compatibility", issue, "error")
                all_good = False
        
        # Check dependencies
        deps_check = self.check_dependencies()
        if not deps_check["all_good"]:
            for error in deps_check["errors"]:
                self.report_system_error("missing_dependency", error, "error")
                all_good = False
            for warning in deps_check["warnings"]:
                self.report_system_error("dependency_warning", warning, "warning")
        
        # Check AppImage format if path provided
        if appimage_path:
            format_check = self.check_appimage_format(appimage_path)
            if not format_check["valid"]:
                for issue in format_check["issues"]:
                    self.report_system_error("appimage_format", issue, "error")
                    all_good = False
        
        if all_good:
            print("✅ All system checks passed")
        else:
            print("❌ System checks failed - see error reports above")
        
        return all_good
