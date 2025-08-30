#!/usr/bin/env python3
"""
Debug HMAC with Exact Data Format
"""

import hmac
import hashlib
import json
import requests
from datetime import datetime, timezone

def debug_hmac_exact():
    """Debug HMAC with exact data format."""
    print("🔍 Debug HMAC with Exact Data Format")
    print("=" * 50)
    
    # Use the exact secret
    secret = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
    api_url = "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
    
    print(f"🔑 Secret: {secret}")
    print(f"🌐 API: {api_url}")
    print()
    
    # Create test data with exact format
    test_data = {
        "app_name": "oopsie-daisy",
        "app_version": "v0.1.0",
        "platform": "linux",
        "crash_timestamp": "2025-08-29T06:02:00Z",  # Fixed timestamp
        "error_message": "Debug test",
        "stack_trace": "Test stack trace",
        "hardware_specs": {"test": True},
        "user_id": "test-user",
        "session_id": "test-session"
    }
    
    # Convert to JSON string with exact sorting
    data_string = json.dumps(test_data, sort_keys=True, separators=(',', ':'))
    print(f"📋 Data string: {data_string}")
    print()
    
    # Generate HMAC signature
    signature = hmac.new(
        secret.encode('utf-8'),
        data_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    print(f"🔐 Generated HMAC: sha256={signature}")
    print()
    
    # Test different signature formats
    signature_formats = [
        signature,  # Raw hex
        f"sha256={signature}",  # With prefix
        signature.upper(),  # Uppercase
        f"SHA256={signature}"  # Uppercase prefix
    ]
    
    for i, sig_format in enumerate(signature_formats):
        print(f"🧪 Test {i+1}: {sig_format[:32]}...")
        
        headers = {
            "Content-Type": "application/json",
            "X-HMAC-Signature": sig_format,
            "X-App-Name": "oopsie-daisy"
        }
        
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
                print(f"   ✅ SUCCESS! Format {i+1} works!")
                return True
            else:
                print(f"   ❌ Failed")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()
    
    return False

if __name__ == "__main__":
    success = debug_hmac_exact()
    
    if not success:
        print("💡 All signature formats failed. Check:")
        print("1. Worker logs for HMAC verification details")
        print("2. Environment variable is set correctly")
        print("3. Worker has been redeployed")


