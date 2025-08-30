"""
Crash Reporter for Oopsie Daisy - Integrates with Crash Analytics API

This module provides comprehensive crash reporting for the Oopsie Daisy file recovery tool,
integrating with the universal crash analytics service while maintaining privacy and reliability.
"""

import json
import hashlib
import hmac
import platform
import psutil
import requests
import time
import os
import sys
import logging
from datetime import datetime
from typing import Dict, Optional, Any, List
from pathlib import Path
import traceback
import threading
import queue

# Import configuration
from . import crash_config

# Configuration for Crash Analytics API
CRASH_API_URL = crash_config.CRASH_API_URL
CRASH_API_SECRET = crash_config.CRASH_API_SECRET
CRASH_API_APP_NAME = crash_config.CRASH_API_APP_NAME

# Local fallback storage
LOCAL_CRASH_DIR = crash_config.LOCAL_CRASH_DIR
LOCAL_CRASH_FILE = crash_config.LOCAL_CRASH_FILE

class HardwareSpecsCollector:
    """Collects comprehensive hardware specifications for crash reporting."""
    
    def __init__(self):
        self.system = platform.system().lower()
        self.machine = platform.machine()
        self.processor = platform.processor()
        self.python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        
    def collect_specs(self) -> Dict[str, Any]:
        """Collect complete hardware specifications."""
        specs = {
            "platform": {
                "system": self.system,
                "release": platform.release(),
                "version": platform.version(),
                "machine": self.machine,
                "processor": self.processor
            },
            "python": {
                "version": self.python_version,
                "executable": sys.executable,
                "path": sys.path[0] if sys.path else ""
            }
        }
        
        # Collect hardware specs based on configuration
        if crash_config.COLLECT_HARDWARE_SPECS:
            if crash_config.COLLECT_CPU_TEMP:
                specs["cpu"] = self._collect_cpu_specs()
            if crash_config.COLLECT_MEMORY_INFO:
                specs["memory"] = self._collect_memory_specs()
            if crash_config.COLLECT_GPU_INFO:
                specs["gpu"] = self._collect_gpu_specs()
            if crash_config.COLLECT_STORAGE_INFO:
                specs["storage"] = self._collect_storage_specs()
        
        return specs
    
    def _collect_cpu_specs(self) -> Dict[str, Any]:
        """Collect CPU specifications."""
        try:
            cpu_info = {
                "name": platform.processor(),
                "cores": psutil.cpu_count(logical=False),
                "logical_cores": psutil.cpu_count(logical=True),
                "frequency": psutil.cpu_freq().current if psutil.cpu_freq() else None
            }
            
            # Try to get more detailed CPU info on Linux
            if self.system == "linux":
                try:
                    with open("/proc/cpuinfo", "r") as f:
                        for line in f:
                            if line.startswith("model name"):
                                cpu_info["model"] = line.split(":")[1].strip()
                                break
                except:
                    pass
                    
        except Exception as e:
            cpu_info = {"error": str(e)}
            
        return cpu_info
    
    def _collect_memory_specs(self) -> Dict[str, Any]:
        """Collect memory specifications."""
        try:
            memory = psutil.virtual_memory()
            return {
                "total": memory.total,
                "available": memory.available,
                "used": memory.used,
                "percent": memory.percent
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _collect_gpu_specs(self) -> List[Dict[str, Any]]:
        """Collect GPU specifications."""
        gpus = []
        
        try:
            # Try to get NVIDIA GPU info
            if self.system == "linux":
                try:
                    result = os.popen("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader,nounits").read()
                    for line in result.strip().split('\n'):
                        if line:
                            parts = line.split(', ')
                            if len(parts) >= 3:
                                gpus.append({
                                    "vendor": "nvidia",
                                    "name": parts[0],
                                    "memory_mb": int(parts[1]) if parts[1].isdigit() else None,
                                    "driver": parts[2]
                                })
                except:
                    pass
                    
            # Try to get AMD GPU info
            try:
                result = os.popen("lspci | grep -i 'vga\\|3d' | grep -i amd").read()
                if result.strip():
                    gpus.append({
                        "vendor": "amd",
                        "name": result.strip(),
                        "detected": True
                    })
            except:
                pass
                
            # Try to get Intel GPU info
            try:
                result = os.popen("lspci | grep -i 'vga\\|3d' | grep -i intel").read()
                if result.strip():
                    gpus.append({
                        "vendor": "intel",
                        "name": result.strip(),
                        "detected": True
                    })
            except:
                pass
                
        except Exception as e:
            gpus.append({"error": str(e)})
            
        return gpus
    
    def _collect_storage_specs(self) -> Dict[str, Any]:
        """Collect storage specifications."""
        try:
            partitions = []
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    partitions.append({
                        "device": partition.device,
                        "mountpoint": partition.mountpoint,
                        "filesystem": partition.fstype,
                        "total_gb": usage.total // (1024**3),
                        "free_gb": usage.free // (1024**3),
                        "used_gb": usage.used // (1024**3)
                    })
                except:
                    continue
                    
            return {"partitions": partitions}
        except Exception as e:
            return {"error": str(e)}


class CrashReporter:
    """Main crash reporter that integrates with Crash Analytics API."""
    
    def __init__(self, app_name: str = CRASH_API_APP_NAME, app_version: str = None):
        self.app_name = app_name
        self.app_version = app_version or crash_config.APP_VERSION
        self.hardware_collector = HardwareSpecsCollector()
        self.session_id = self._generate_session_id()
        self.user_id = self._generate_user_id()
        
        # Check if crash reporting is enabled
        if not crash_config.ENABLE_CRASH_REPORTING:
            return
        
        # Ensure local crash directory exists
        LOCAL_CRASH_DIR.mkdir(parents=True, exist_ok=True)
        
        # Background thread for sending crashes
        self.crash_queue = queue.Queue()
        self.worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker_thread.start()
        
        # Try to send any pending crashes from previous sessions
        self._send_pending_crashes()
        
        # Setup logging
        self._setup_logging()
    
    def _setup_logging(self):
        """Setup logging for crash reporter."""
        if not crash_config.LOG_CRASH_REPORTS:
            return
            
        # Create logger
        self.logger = logging.getLogger('oopsie_daisy_crash_reporter')
        self.logger.setLevel(logging.INFO)
        
        # Prevent duplicate handlers
        if self.logger.handlers:
            return
            
        # Console handler
        if crash_config.LOG_TO_CONSOLE:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
        
        # File handler
        if crash_config.LOG_TO_FILE:
            try:
                file_handler = logging.FileHandler(crash_config.LOG_FILE_PATH)
                file_handler.setLevel(logging.INFO)
                formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
                file_handler.setFormatter(formatter)
                self.logger.addHandler(file_handler)
            except Exception as e:
                print(f"Failed to setup file logging: {e}")
    
    def _generate_session_id(self) -> str:
        """Generate a unique session ID."""
        return f"session_{int(time.time())}_{os.getpid()}"
    
    def _generate_user_id(self) -> str:
        """Generate a unique user ID based on hardware fingerprint."""
        try:
            # Create a hardware fingerprint
            fingerprint = f"{platform.machine()}_{platform.processor()}_{platform.system()}"
            return hashlib.md5(fingerprint.encode()).hexdigest()[:16]
        except:
            return f"user_{int(time.time())}"
    
    def _generate_hmac_signature(self, data: str) -> str:
        """Generate HMAC signature for API authentication."""
        try:
            signature = hmac.new(
                CRASH_API_SECRET.encode(),
                data.encode(),
                hashlib.sha256
            ).hexdigest()
            return f"sha256={signature}"
        except Exception as e:
            print(f"HMAC generation error: {e}")
            return ""
    
    def report_crash(self, error_message: str, stack_trace: str = None, 
                    context: Dict[str, Any] = None, severity: str = "error") -> None:
        """
        Report a crash to the Crash Analytics API.
        
        Args:
            error_message: The error message or description
            stack_trace: Full stack trace if available
            context: Additional context information
            severity: Error severity (error, warning, info)
        """
        # Check if crash reporting is enabled
        if not crash_config.ENABLE_CRASH_REPORTING:
            return
            
        if not stack_trace:
            stack_trace = traceback.format_exc()
        
        # Add default context
        if context is None:
            context = {}
        context.update(crash_config.DEFAULT_CONTEXT)
        
        # Get current time in user's local timezone
        from datetime import timezone
        local_time = datetime.now().astimezone()
        
        crash_data = {
            "app_name": self.app_name,
            "app_version": self.app_version,
            "platform": self.hardware_collector.system,
            "crash_timestamp": local_time.isoformat(),
            "error_message": error_message,
            "stack_trace": stack_trace,
            "severity": severity,
            "hardware_specs": self.hardware_collector.collect_specs(),
            "user_id": self.user_id if crash_config.COLLECT_USER_ID else None,
            "session_id": self.session_id if crash_config.COLLECT_SESSION_ID else None,
            "context": context
        }
        
        # Add to queue for background processing
        self.crash_queue.put(crash_data)
        
        # Log the crash report
        if hasattr(self, 'logger') and self.logger:
            self.logger.info(f"Crash report queued: {severity} - {error_message[:100]}")
    
    def _worker_loop(self):
        """Background worker that processes crash reports."""
        while True:
            try:
                crash_data = self.crash_queue.get(timeout=1)
                self._send_crash_report(crash_data)
                self.crash_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Crash reporter worker error: {e}")
    
    def _send_crash_report(self, crash_data: Dict[str, Any]) -> bool:
        """Send crash report to the API."""
        try:
            # Prepare headers
            headers = {
                "Content-Type": "application/json",
                "X-App-Name": self.app_name
            }
            
            # Generate HMAC signature from JSON string
            data_string = json.dumps(crash_data, sort_keys=True)
            signature = self._generate_hmac_signature(data_string)
            if signature:
                headers["X-HMAC-Signature"] = signature
            
            # Send to API with raw data (not json=) to match signature
            response = requests.post(
                CRASH_API_URL,
                data=data_string,  # Send raw JSON string, not parsed data
                headers=headers,
                timeout=crash_config.API_TIMEOUT
            )
            
            if response.status_code == 200:
                success_msg = f"Crash report sent successfully: {response.json().get('id', 'unknown')}"
                print(success_msg)
                if hasattr(self, 'logger') and self.logger:
                    self.logger.info(success_msg)
                return True
            else:
                error_msg = f"API error: {response.status_code} - {response.text}"
                print(error_msg)
                if hasattr(self, 'logger') and self.logger:
                    self.logger.error(error_msg)
                # Store locally for retry
                self._store_crash_locally(crash_data)
                return False
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Network error sending crash report: {e}"
            print(error_msg)
            if hasattr(self, 'logger') and self.logger:
                self.logger.error(error_msg)
            # Store locally for retry
            self._store_crash_locally(crash_data)
            return False
        except Exception as e:
            error_msg = f"Unexpected error sending crash report: {e}"
            print(error_msg)
            if hasattr(self, 'logger') and self.logger:
                self.logger.error(error_msg)
            # Store locally for retry
            self._store_crash_locally(crash_data)
            return False
    
    def _store_crash_locally(self, crash_data: Dict[str, Any]) -> None:
        """Store crash report locally for later retry."""
        try:
            # Load existing crashes
            crashes = []
            if LOCAL_CRASH_FILE.exists():
                try:
                    with open(LOCAL_CRASH_FILE, 'r') as f:
                        crashes = json.load(f)
                except:
                    crashes = []
            
            # Add new crash
            crashes.append({
                "timestamp": time.time(),
                "data": crash_data
            })
            
            # Keep only last crashes to prevent disk space issues
            if len(crashes) > crash_config.MAX_LOCAL_CRASHES:
                crashes = crashes[-crash_config.MAX_LOCAL_CRASHES:]
            
            # Save back to file
            with open(LOCAL_CRASH_FILE, 'w') as f:
                json.dump(crashes, f, indent=2)
                
        except Exception as e:
            print(f"Error storing crash locally: {e}")
    
    def _send_pending_crashes(self) -> None:
        """Send any pending crashes from local storage."""
        if not LOCAL_CRASH_FILE.exists():
            return
            
        try:
            with open(LOCAL_CRASH_FILE, 'r') as f:
                crashes = json.load(f)
            
            if not crashes:
                return
            
            print(f"Found {len(crashes)} pending crash reports, attempting to send...")
            
            # Filter out old crashes (older than 24 hours) and update timestamps
            current_time = time.time()
            valid_crashes = []
            
            for crash in crashes:
                crash_time = crash.get("timestamp", 0)
                # If crash is older than 23 hours, update timestamp and mark as valid
                if current_time - crash_time < 23 * 3600:  # 23 hours in seconds
                    valid_crashes.append(crash)
                else:
                    # Update timestamp for old crashes to make them valid
                    crash["timestamp"] = current_time
                    # Also update the crash data timestamp if it exists
                    if "data" in crash and "crash_timestamp" in crash["data"]:
                        from datetime import timezone
                        local_time = datetime.now().astimezone()
                        crash["data"]["crash_timestamp"] = local_time.isoformat()
                    valid_crashes.append(crash)
            
            if not valid_crashes:
                print("No valid pending crashes to send")
                return
            
            # Try to send each valid crash
            successful_sends = []
            for crash in valid_crashes:
                if self._send_crash_report(crash["data"]):
                    successful_sends.append(crash)
            
            # Remove successfully sent crashes
            if successful_sends:
                remaining_crashes = [c for c in valid_crashes if c not in successful_sends]
                with open(LOCAL_CRASH_FILE, 'w') as f:
                    json.dump(remaining_crashes, f, indent=2)
                print(f"Sent {len(successful_sends)} pending crash reports")
                
        except Exception as e:
            print(f"Error processing pending crashes: {e}")
    
    def report_error(self, error: Exception, context: Dict[str, Any] = None) -> None:
        """Convenience method to report an exception."""
        self.report_crash(
            error_message=str(error),
            stack_trace=traceback.format_exc(),
            context=context,
            severity="error"
        )
    
    def report_warning(self, message: str, context: Dict[str, Any] = None) -> None:
        """Report a warning."""
        self.report_crash(
            error_message=message,
            context=context,
            severity="warning"
        )
    
    def report_info(self, message: str, context: Dict[str, Any] = None) -> None:
        """Report informational message."""
        self.report_crash(
            error_message=message,
            context=context,
            severity="info"
        )


# Global crash reporter instance
_crash_reporter = None

def get_crash_reporter() -> CrashReporter:
    """Get the global crash reporter instance."""
    global _crash_reporter
    if _crash_reporter is None:
        _crash_reporter = CrashReporter()
    return _crash_reporter

def report_crash(error_message: str, stack_trace: str = None, 
                context: Dict[str, Any] = None, severity: str = "error") -> None:
    """Global function to report crashes."""
    get_crash_reporter().report_crash(error_message, stack_trace, context, severity)

def report_error(error: Exception, context: Dict[str, Any] = None) -> None:
    """Global function to report exceptions."""
    get_crash_reporter().report_error(error, context)

def report_warning(message: str, context: Dict[str, Any] = None) -> None:
    """Global function to report warnings."""
    get_crash_reporter().report_warning(message, context)

def report_info(message: str, context: Dict[str, Any] = None) -> None:
    """Global function to report info messages."""
    get_crash_reporter().report_info(message, context)
