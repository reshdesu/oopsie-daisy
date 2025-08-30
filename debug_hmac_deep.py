#!/usr/bin/env python3
"""
Deep Debug HMAC with Exact Crash Reporter Data Format
"""

import hmac
import hashlib
import json
import requests
from datetime import datetime, timezone
import platform
import psutil
import sys
import os
import time

def collect_hardware_specs():
    """Collect hardware specs exactly like the crash reporter."""
    system = platform.system().lower()
    machine = platform.machine()
    processor = platform.processor()
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    
    specs = {
        "platform": {
            "system": system,
            "release": platform.release(),
            "version": platform.version(),
            "machine": machine,
            "processor": processor
        },
        "python": {
            "version": python_version,
            "executable": sys.executable,
            "path": sys.path[0] if sys.path else ""
        }
    }
    
    # Collect hardware specs
    try:
        cpu_info = {
            "name": platform.processor(),
            "cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "frequency": psutil.cpu_freq().current if psutil.cpu_freq() else None
        }
        specs["cpu"] = cpu_info
    except:
        specs["cpu"] = {"error": "Failed to collect CPU info"}
    
    try:
        memory = psutil.virtual_memory()
        specs["memory"] = {
            "total": memory.total,
            "available": memory.available,
            "used": memory.used,
            "percent": memory.percent
        }
    except:
        specs["memory"] = {"error": "Failed to collect memory info"}
    
    return specs

def debug_hmac_deep():
    """Debug HMAC with exact crash reporter data format."""
    print("🔍 Deep Debug HMAC with Exact Crash Reporter Data")
    print("=" * 60)
    
    # Use the exact secret
    secret = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
    api_url = "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
    
    print(f"🔑 Secret: {secret}")
    print(f"🌐 API: {api_url}")
    print()
    
    # Create test data with EXACT same format as crash reporter
    test_data = {
        "app_name": "oopsie-daisy",
        "app_version": "v0.1.0",
        "platform": platform.system().lower(),
        "crash_timestamp": datetime.utcnow().isoformat() + "Z",
        "error_message": "Deep debug test",
        "stack_trace": "Test stack trace",
        "severity": "error",
        "hardware_specs": collect_hardware_specs(),
        "user_id": f"user_{int(time.time())}",
        "session_id": f"session_{int(time.time())}_{os.getpid()}",
        "context": {
            "app_component": "test_script",
            "user_action": "debugging",
            "recovery_mode": "test"
        }
    }
    
    print("📋 Test Data Structure:")
    print(json.dumps(test_data, indent=2))
    print()
    
    # Convert to JSON string with exact same method as crash reporter
    data_string = json.dumps(test_data, sort_keys=True)
    print(f"📋 JSON String (sort_keys=True):")
    print(data_string)
    print()
    
    # Generate HMAC signature exactly like crash reporter
    signature = hmac.new(
        secret.encode('utf-8'),
        data_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    print(f"🔐 Generated HMAC: sha256={signature}")
    print()
    
    # Test the exact signature format the crash reporter uses
    headers = {
        "Content-Type": "application/json",
        "X-HMAC-Signature": f"sha256={signature}",
        "X-App-Name": "oopsie-daisy"
    }
    
    print("🧪 Testing with crash reporter format...")
    try:
        response = requests.post(
            api_url,
            json=test_data,
            headers=headers,
            timeout=10
        )
        
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
        
        if response.status_code == 200:
            print(f"   ✅ SUCCESS! HMAC is working!")
            return True
        else:
            print(f"   ❌ Failed with status {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    return False

if __name__ == "__main__":
    success = debug_hmac_deep()
    
    if not success:
        print("\n💡 HMAC validation failed. Possible issues:")
        print("1. Worker HMAC_SECRET doesn't match your .env file")
        print("2. Data format mismatch between client and server")
        print("3. Worker needs to be redeployed")
        print("4. Check worker logs for exact error details")
