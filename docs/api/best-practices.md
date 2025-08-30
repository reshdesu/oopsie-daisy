# 🔧 Best Practices

**Essential guidelines for successful Crash Analytics API integration**

This guide covers best practices for integrating with the Crash Analytics API, ensuring reliable crash reporting, optimal performance, and maintainable code.

## 🚀 Getting Started Best Practices

### **1. Environment Configuration**

**✅ Do: Use environment variables for sensitive data**
```bash
# .env file
CRASH_ANALYTICS_APP_NAME=my-awesome-app
CRASH_ANALYTICS_APP_VERSION=v1.2.3
CRASH_ANALYTICS_SECRET_KEY=ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490
CRASH_ANALYTICS_ENABLED=true
CRASH_ANALYTICS_ENVIRONMENT=production
```

**❌ Don't: Hardcode secrets in source code**
```python
# BAD - Never do this
reporter = CrashReporter(
    app_name="my-app",
    secret_key="hardcoded-secret-123"  # Security risk!
)
```

**✅ Do: Validate configuration on startup**
```python
import os
from crash_analytics_api import CrashReporter

def validate_config():
    required_vars = [
        'CRASH_ANALYTICS_APP_NAME',
        'CRASH_ANALYTICS_SECRET_KEY'
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        raise ValueError(f"Missing required environment variables: {missing_vars}")
    
    return True

# Initialize only after validation
if validate_config():
    crash_reporter = CrashReporter(
        app_name=os.getenv('CRASH_ANALYTICS_APP_NAME'),
        app_version=os.getenv('CRASH_ANALYTICS_APP_VERSION'),
        secret_key=os.getenv('CRASH_ANALYTICS_SECRET_KEY')
    )
```

### **2. Application Versioning**

**✅ Do: Use semantic versioning with 'v' prefix**
```python
# Good - follows API requirements
app_version = "v1.2.3"  # ✅
app_version = "v2.0.0-beta.1"  # ✅
app_version = "v1.0.0"  # ✅

# Bad - missing 'v' prefix
app_version = "1.2.3"  # ❌ API will reject this
app_version = "2.0.0"  # ❌ API will reject this
```

**✅ Do: Automate version detection**
```python
import pkg_resources
import subprocess
import re

def get_app_version():
    """Get application version from multiple sources."""
    
    # Try package metadata first
    try:
        return f"v{pkg_resources.get_distribution('my-app').version}"
    except:
        pass
    
    # Try git tags
    try:
        result = subprocess.run(
            ['git', 'describe', '--tags', '--abbrev=0'],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            tag = result.stdout.strip()
            return tag if tag.startswith('v') else f"v{tag}"
    except:
        pass
    
    # Fallback to environment variable
    return os.getenv('CRASH_ANALYTICS_APP_VERSION', 'v1.0.0')
```

## 🔐 Security Best Practices

### **1. HMAC Signature Generation**

**✅ Do: Use consistent key sorting for JSON**
```python
import json
import hmac
import hashlib

def generate_hmac_signature(data, secret_key):
    """Generate HMAC signature with proper key sorting."""
    # Sort keys alphabetically for consistent signatures
    sorted_data = dict(sorted(data.items()))
    
    # Convert to JSON string
    data_string = json.dumps(sorted_data, separators=(',', ':'))
    
    # Generate HMAC signature
    signature = hmac.new(
        secret_key.encode('utf-8'),
        data_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    return f"sha256={signature}"

# Usage
crash_data = {
    "app_name": "my-app",
    "app_version": "v1.0.0",
    "crash_type": "error",
    "crash_message": "Something went wrong",
    "crash_timestamp": "2025-01-27T12:00:00Z",
    "platform": "python"
}

signature = generate_hmac_signature(crash_data, secret_key)
```

**❌ Don't: Skip key sorting or use different JSON serialization**
```python
# BAD - Inconsistent signatures
data_string = json.dumps(crash_data)  # Keys not sorted
signature = hmac.new(secret_key.encode(), data_string.encode(), hashlib.sha256).hexdigest()
```

### **2. Secret Management**

**✅ Do: Use secure secret storage**
```python
# Production - use secure secret management
import boto3
from google.cloud import secretmanager

def get_secret(secret_name):
    """Get secret from secure storage."""
    if os.getenv('ENVIRONMENT') == 'production':
        # AWS Secrets Manager
        if os.getenv('AWS_REGION'):
            client = boto3.client('secretsmanager')
            response = client.get_secret_value(SecretId=secret_name)
            return response['SecretString']
        
        # Google Secret Manager
        elif os.getenv('GOOGLE_CLOUD_PROJECT'):
            client = secretmanager.SecretManagerServiceClient()
            name = f"projects/{os.getenv('GOOGLE_CLOUD_PROJECT')}/secrets/{secret_name}/versions/latest"
            response = client.access_secret_version(request={"name": name})
            return response.payload.data.decode("UTF-8")
    
    # Development - use environment variables
    return os.getenv(secret_name)
```

**✅ Do: Rotate secrets regularly**
```python
import hashlib
import time

class SecretRotator:
    def __init__(self, base_secret, rotation_interval_days=90):
        self.base_secret = base_secret
        self.rotation_interval = rotation_interval_days * 24 * 60 * 60
    
    def get_current_secret(self):
        """Get current secret based on time-based rotation."""
        current_time = int(time.time())
        rotation_period = current_time // self.rotation_interval
        
        # Generate time-based secret
        time_based_secret = f"{self.base_secret}-{rotation_period}"
        return hashlib.sha256(time_based_secret.encode()).hexdigest()
    
    def get_previous_secret(self):
        """Get previous secret for backward compatibility."""
        current_time = int(time.time())
        rotation_period = (current_time // self.rotation_interval) - 1
        
        time_based_secret = f"{self.base_secret}-{rotation_period}"
        return hashlib.sha256(time_based_secret.encode()).hexdigest()
```

## 📊 Data Collection Best Practices

### **1. Hardware Information**

**✅ Do: Collect comprehensive hardware specs**
```python
import platform
import psutil
import subprocess

def get_hardware_info():
    """Collect comprehensive hardware information."""
    try:
        # Basic system info
        system_info = {
            "platform": {
                "system": platform.system(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version()
            },
            "cpu": {
                "cores": psutil.cpu_count(),
                "cores_logical": psutil.cpu_count(logical=True),
                "usage": psutil.cpu_percent(interval=1),
                "frequency": psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None
            },
            "memory": {
                "total": psutil.virtual_memory().total,
                "available": psutil.virtual_memory().available,
                "percent": psutil.virtual_memory().percent,
                "swap_total": psutil.swap_memory().total,
                "swap_used": psutil.swap_memory().used
            },
            "disk": {
                "partitions": []
            }
        }
        
        # Disk partition info
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                system_info["disk"]["partitions"].append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "filesystem": partition.fstype,
                    "total": usage.total,
                    "used": usage.used,
                    "free": usage.free
                })
            except PermissionError:
                continue
        
        # Network info
        try:
            network_info = psutil.net_if_addrs()
            system_info["network"] = {
                "interfaces": list(network_info.keys()),
                "default_gateway": get_default_gateway()
            }
        except:
            system_info["network"] = "Not available"
        
        return system_info
        
    except Exception as e:
        return f"Hardware info collection failed: {str(e)}"

def get_default_gateway():
    """Get default gateway IP address."""
    try:
        if platform.system() == "Windows":
            result = subprocess.run(['route', 'print', '0.0.0.0'], capture_output=True, text=True)
        else:
            result = subprocess.run(['ip', 'route', 'show', 'default'], capture_output=True, text=True)
        
        # Parse output to find gateway
        lines = result.stdout.split('\n')
        for line in lines:
            if 'default' in line or '0.0.0.0' in line:
                # Extract IP address (simplified parsing)
                import re
                ip_match = re.search(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', line)
                if ip_match:
                    return ip_match.group()
        return "Not found"
    except:
        return "Not available"
```

**❌ Don't: Collect sensitive or unnecessary information**
```python
# BAD - Don't collect personal information
def get_hardware_info():
    return {
        "username": os.getenv('USER'),  # ❌ Privacy risk
        "hostname": platform.node(),     # ❌ Could identify user
        "home_directory": os.path.expanduser('~'),  # ❌ Privacy risk
        "installed_software": get_installed_software()  # ❌ Too much data
    }
```

### **2. Context Information**

**✅ Do: Include relevant context for debugging**
```python
def report_crash_with_context(error, context=None):
    """Report crash with relevant context."""
    
    # Base context
    base_context = {
        "timestamp": datetime.utcnow().isoformat(),
        "environment": os.getenv('ENVIRONMENT', 'development'),
        "deployment_id": os.getenv('DEPLOYMENT_ID'),
        "instance_id": os.getenv('INSTANCE_ID'),
        "region": os.getenv('AWS_REGION') or os.getenv('GOOGLE_CLOUD_REGION')
    }
    
    # User context (anonymized)
    if context and 'user_id' in context:
        base_context["user_id_hash"] = hashlib.sha256(
            str(context['user_id']).encode()
        ).hexdigest()[:16]  # Truncated hash
    
    # Request context
    if context and 'request' in context:
        request = context['request']
        base_context.update({
            "endpoint": request.path,
            "method": request.method,
            "user_agent": request.headers.get('User-Agent', 'Unknown'),
            "ip_hash": hashlib.sha256(
                request.remote_addr.encode()
            ).hexdigest()[:16]
        })
    
    # Merge with provided context
    if context:
        base_context.update(context)
    
    return crash_reporter.report_crash(
        error_message=str(error),
        stack_trace=traceback.format_exc(),
        severity="error",
        context=base_context
    )
```

## 🚦 Performance Best Practices

### **1. Rate Limiting**

**✅ Do: Implement client-side rate limiting**
```python
import time
import threading
from collections import deque
from datetime import datetime, timedelta

class RateLimitedCrashReporter:
    def __init__(self, crash_reporter, max_reports_per_minute=10, max_burst=20):
        self.crash_reporter = crash_reporter
        self.max_reports = max_reports_per_minute
        self.max_burst = max_burst
        self.reports = deque()
        self.lock = threading.Lock()
        
    def report_crash(self, *args, **kwargs):
        now = datetime.now()
        
        with self.lock:
            # Remove old reports (older than 1 minute)
            cutoff = now - timedelta(minutes=1)
            while self.reports and self.reports[0] < cutoff:
                self.reports.popleft()
            
            # Check rate limit
            if len(self.reports) >= self.max_reports:
                print(f"⚠️ Rate limit exceeded ({self.max_reports} reports per minute)")
                return False
            
            # Check burst limit
            if len(self.reports) >= self.max_burst:
                print(f"⚠️ Burst limit exceeded ({self.max_burst} reports)")
                return False
            
            # Add current report timestamp
            self.reports.append(now)
        
        # Send the crash report
        return self.crash_reporter.report_crash(*args, **kwargs)
    
    def get_stats(self):
        """Get current rate limiting statistics."""
        with self.lock:
            now = datetime.now()
            cutoff = now - timedelta(minutes=1)
            
            # Clean old reports
            while self.reports and self.reports[0] < cutoff:
                self.reports.popleft()
            
            return {
                "reports_last_minute": len(self.reports),
                "max_reports_per_minute": self.max_reports,
                "max_burst": self.max_burst,
                "rate_limit_exceeded": len(self.reports) >= self.max_reports
            }
```

### **2. Async Processing**

**✅ Do: Use async/await for non-blocking operations**
```python
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor

class AsyncCrashReporter:
    def __init__(self, app_name, app_version, secret_key):
        self.app_name = app_name
        self.app_version = app_version
        self.secret_key = secret_key
        self.api_url = "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
        self.executor = ThreadPoolExecutor(max_workers=3)
    
    async def report_crash(self, error_message, stack_trace=None, severity="error", context=None):
        """Report crash asynchronously."""
        
        # Prepare crash data
        crash_data = {
            "app_name": self.app_name,
            "app_version": self.app_version,
            "crash_type": severity,
            "crash_message": error_message,
            "crash_timestamp": datetime.utcnow().isoformat() + "Z",
            "platform": "python",
            "hardware_specs": await self._get_hardware_info_async(),
            "context": context or {}
        }
        
        if stack_trace:
            crash_data["stack_trace"] = stack_trace
        
        # Generate HMAC signature
        signature = await self._generate_signature_async(crash_data)
        
        # Send request asynchronously
        async with aiohttp.ClientSession() as session:
            headers = {
                "Content-Type": "application/json",
                "X-HMAC-Signature": f"sha256={signature}"
            }
            
            try:
                async with session.post(
                    self.api_url,
                    json=crash_data,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        print(f"✅ Crash report sent: {result.get('id', 'unknown')}")
                        return True
                    else:
                        print(f"❌ API error: {response.status}")
                        return False
                        
            except Exception as e:
                print(f"❌ Network error: {e}")
                return False
    
    async def _get_hardware_info_async(self):
        """Get hardware info asynchronously."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._get_hardware_info_sync)
    
    async def _generate_signature_async(self, data):
        """Generate HMAC signature asynchronously."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._generate_signature_sync, data)
    
    def _get_hardware_info_sync(self):
        """Synchronous hardware info collection."""
        # Implementation from previous example
        pass
    
    def _generate_signature_sync(self, data):
        """Synchronous signature generation."""
        # Implementation from previous example
        pass
```

## 🛡️ Error Handling Best Practices

### **1. Graceful Degradation**

**✅ Do: Handle API failures gracefully**
```python
class ResilientCrashReporter:
    def __init__(self, crash_reporter, max_retries=3, retry_delay=1):
        self.crash_reporter = crash_reporter
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.local_storage = LocalCrashStorage()
    
    def report_crash(self, *args, **kwargs):
        """Report crash with retry logic and local fallback."""
        
        for attempt in range(self.max_retries + 1):
            try:
                success = self.crash_reporter.report_crash(*args, **kwargs)
                if success:
                    # Try to send any locally stored crashes
                    self._send_pending_crashes()
                    return True
                    
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                    continue
        
        # All attempts failed, store locally
        print("⚠️ Storing crash report locally")
        self.local_storage.store_crash(*args, **kwargs)
        return False
    
    def _send_pending_crashes(self):
        """Send any locally stored crash reports."""
        pending_crashes = self.local_storage.get_pending_crashes()
        
        for crash_data in pending_crashes:
            try:
                success = self.crash_reporter.report_crash(**crash_data)
                if success:
                    self.local_storage.remove_crash(crash_data['id'])
            except Exception as e:
                print(f"Failed to send pending crash: {e}")
                break

class LocalCrashStorage:
    def __init__(self, storage_file="pending_crashes.json"):
        self.storage_file = storage_file
    
    def store_crash(self, *args, **kwargs):
        """Store crash report locally."""
        crashes = self._load_crashes()
        
        crash_entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat(),
            "data": {
                "args": args,
                "kwargs": kwargs
            }
        }
        
        crashes.append(crash_entry)
        self._save_crashes(crashes)
    
    def get_pending_crashes(self):
        """Get all pending crash reports."""
        return self._load_crashes()
    
    def remove_crash(self, crash_id):
        """Remove a specific crash report."""
        crashes = self._load_crashes()
        crashes = [c for c in crashes if c['id'] != crash_id]
        self._save_crashes(crashes)
    
    def _load_crashes(self):
        """Load crashes from local storage."""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r') as f:
                    return json.load(f)
        except Exception:
            pass
        return []
    
    def _save_crashes(self, crashes):
        """Save crashes to local storage."""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(crashes, f, indent=2)
        except Exception as e:
            print(f"Failed to save crashes locally: {e}")
```

### **2. Validation and Sanitization**

**✅ Do: Validate crash data before sending**
```python
import re
from typing import Dict, Any, Optional

class CrashDataValidator:
    def __init__(self):
        self.max_message_length = 1000
        self.max_stack_trace_length = 10000
        self.max_context_size = 50  # Maximum context keys
    
    def validate_crash_data(self, data: Dict[str, Any]) -> tuple[bool, list[str]]:
        """Validate crash data and return (is_valid, errors)."""
        errors = []
        
        # Required fields
        required_fields = ['app_name', 'app_version', 'crash_type', 'crash_message', 'crash_timestamp']
        for field in required_fields:
            if field not in data or not data[field]:
                errors.append(f"Missing required field: {field}")
        
        # App version format
        if 'app_version' in data and not self._is_valid_version(data['app_version']):
            errors.append("app_version must follow semantic versioning (v1.2.3)")
        
        # Crash type validation
        if 'crash_type' in data and data['crash_type'] not in ['info', 'warning', 'error', 'critical']:
            errors.append("crash_type must be one of: info, warning, error, critical")
        
        # Message length
        if 'crash_message' in data and len(str(data['crash_message'])) > self.max_message_length:
            errors.append(f"crash_message too long (max {self.max_message_length} characters)")
        
        # Stack trace length
        if 'stack_trace' in data and len(str(data['stack_trace'])) > self.max_stack_trace_length:
            errors.append(f"stack_trace too long (max {self.max_stack_trace_length} characters)")
        
        # Context size
        if 'context' in data and isinstance(data['context'], dict):
            if len(data['context']) > self.max_context_size:
                errors.append(f"context too many keys (max {self.max_context_size})")
            
            # Validate context values
            for key, value in data['context'].items():
                if not self._is_valid_context_key(key):
                    errors.append(f"Invalid context key: {key}")
                if not self._is_valid_context_value(value):
                    errors.append(f"Invalid context value for key {key}")
        
        return len(errors) == 0, errors
    
    def _is_valid_version(self, version: str) -> bool:
        """Check if version follows semantic versioning."""
        pattern = r'^v\d+\.\d+\.\d+(-[a-zA-Z0-9.-]+)?(\+[a-zA-Z0-9.-]+)?$'
        return bool(re.match(pattern, str(version)))
    
    def _is_valid_context_key(self, key: str) -> bool:
        """Check if context key is valid."""
        # Only allow alphanumeric, underscore, and hyphen
        pattern = r'^[a-zA-Z0-9_-]+$'
        return bool(re.match(pattern, str(key)))
    
    def _is_valid_context_value(self, value: Any) -> bool:
        """Check if context value is valid."""
        # Only allow basic types
        allowed_types = (str, int, float, bool, type(None))
        return isinstance(value, allowed_types) or (
            isinstance(value, (list, dict)) and 
            all(self._is_valid_context_value(v) for v in (value if isinstance(value, list) else value.values()))
        )
    
    def sanitize_crash_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize crash data to remove sensitive information."""
        sanitized = data.copy()
        
        # Remove potentially sensitive fields
        sensitive_fields = ['password', 'token', 'secret', 'key', 'auth']
        for field in sensitive_fields:
            if field in sanitized:
                del sanitized[field]
        
        # Sanitize context
        if 'context' in sanitized and isinstance(sanitized['context'], dict):
            sanitized_context = {}
            for key, value in sanitized['context'].items():
                if not any(sensitive in key.lower() for sensitive in sensitive_fields):
                    sanitized_context[key] = value
            sanitized['context'] = sanitized_context
        
        return sanitized
```

## 📈 Monitoring and Observability

### **1. Health Checks**

**✅ Do: Implement health checks for crash reporting**
```python
import time
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class HealthStatus:
    status: str  # "healthy", "degraded", "unhealthy"
    timestamp: str
    details: Dict[str, Any]
    last_successful_report: Optional[str] = None
    last_failed_report: Optional[str] = None
    total_reports: int = 0
    successful_reports: int = 0
    failed_reports: int = 0

class CrashReporterHealth:
    def __init__(self, crash_reporter):
        self.crash_reporter = crash_reporter
        self.stats = {
            "total_reports": 0,
            "successful_reports": 0,
            "failed_reports": 0,
            "last_successful_report": None,
            "last_failed_report": None,
            "start_time": time.time()
        }
    
    def record_success(self):
        """Record a successful crash report."""
        self.stats["total_reports"] += 1
        self.stats["successful_reports"] += 1
        self.stats["last_successful_report"] = time.time()
    
    def record_failure(self):
        """Record a failed crash report."""
        self.stats["total_reports"] += 1
        self.stats["failed_reports"] += 1
        self.stats["last_failed_report"] = time.time()
    
    def get_health_status(self) -> HealthStatus:
        """Get current health status."""
        now = time.time()
        
        # Calculate success rate
        success_rate = 0
        if self.stats["total_reports"] > 0:
            success_rate = self.stats["successful_reports"] / self.stats["total_reports"]
        
        # Determine status
        if success_rate >= 0.95:
            status = "healthy"
        elif success_rate >= 0.80:
            status = "degraded"
        else:
            status = "unhealthy"
        
        # Check if reports are too old
        if self.stats["last_successful_report"]:
            time_since_last_success = now - self.stats["last_successful_report"]
            if time_since_last_success > 3600:  # 1 hour
                status = "degraded"
        
        return HealthStatus(
            status=status,
            timestamp=datetime.fromtimestamp(now).isoformat(),
            details={
                "success_rate": f"{success_rate:.2%}",
                "total_reports": self.stats["total_reports"],
                "successful_reports": self.stats["successful_reports"],
                "failed_reports": self.stats["failed_reports"],
                "uptime_seconds": now - self.stats["start_time"],
                "reports_per_minute": self._calculate_reports_per_minute()
            },
            last_successful_report=self.stats["last_successful_report"],
            last_failed_report=self.stats["last_failed_report"],
            total_reports=self.stats["total_reports"],
            successful_reports=self.stats["successful_reports"],
            failed_reports=self.stats["failed_reports"]
        )
    
    def _calculate_reports_per_minute(self) -> float:
        """Calculate reports per minute over the last hour."""
        now = time.time()
        one_hour_ago = now - 3600
        
        # This is a simplified calculation
        # In a real implementation, you'd track timestamps of individual reports
        if now - self.stats["start_time"] < 3600:
            return self.stats["total_reports"] / ((now - self.stats["start_time"]) / 60)
        else:
            # Assume reports are evenly distributed over the last hour
            return self.stats["total_reports"] / 60
```

### **2. Metrics and Logging**

**✅ Do: Log important events and metrics**
```python
import logging
import json
from datetime import datetime

class CrashReporterLogger:
    def __init__(self, name="crash_reporter", level=logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Create file handler
        file_handler = logging.FileHandler('crash_reporter.log')
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
    
    def log_crash_report(self, crash_data: Dict[str, Any], success: bool, response_time: float):
        """Log crash report attempt."""
        log_data = {
            "event": "crash_report_attempt",
            "timestamp": datetime.utcnow().isoformat(),
            "success": success,
            "response_time_ms": round(response_time * 1000, 2),
            "app_name": crash_data.get("app_name"),
            "crash_type": crash_data.get("crash_type"),
            "platform": crash_data.get("platform"),
            "has_stack_trace": "stack_trace" in crash_data,
            "context_keys": list(crash_data.get("context", {}).keys()) if crash_data.get("context") else []
        }
        
        if success:
            self.logger.info(f"Crash report sent successfully: {json.dumps(log_data)}")
        else:
            self.logger.error(f"Crash report failed: {json.dumps(log_data)}")
    
    def log_rate_limit_exceeded(self, max_reports: int):
        """Log rate limit exceeded event."""
        self.logger.warning(f"Rate limit exceeded: {max_reports} reports per minute")
    
    def log_health_check(self, health_status: HealthStatus):
        """Log health check results."""
        self.logger.info(f"Health check: {health_status.status} - {json.dumps(health_status.details)}")
    
    def log_configuration_error(self, error: str):
        """Log configuration errors."""
        self.logger.error(f"Configuration error: {error}")
    
    def log_security_event(self, event_type: str, details: Dict[str, Any]):
        """Log security-related events."""
        log_data = {
            "event": "security_event",
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "details": details
        }
        self.logger.warning(f"Security event: {json.dumps(log_data)}")
```

## 🔗 Related Documentation

- **[🔐 Authentication Guide](authentication.md)** - Learn HMAC signature generation
- **[💻 Code Examples](examples.md)** - Working examples in multiple languages
- **[🐱 Oopsie Daisy Integration](oopsie-daisy-integration.md)** - Real-world integration example
- **[📡 API Endpoints](endpoints.md)** - Complete API reference

---

**Need help implementing these best practices?** Check the [Examples](examples.md) section for working code samples, or [open an issue](https://github.com/reshdesu/crash-analytics-api/issues) for support!
