#!/usr/bin/env python3
"""
Test minimal payload formats to see what the API expects
"""

import hmac
import hashlib
import json
import requests
from datetime import datetime, timezone

def test_minimal_payload():
    """Test with minimal payload to see what the API expects."""
    print("🧪 Testing Minimal Payload Formats")
    print("=" * 50)
    
    secret = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
    api_url = "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
    
    # Test 1: Minimal required fields only
    minimal_data = {
        "app_name": "oopsie-daisy",
        "app_version": "v0.1.0",
        "platform": "linux",
        "error_message": "test"
    }
    
    print("📋 Test 1: Minimal required fields")
    print(json.dumps(minimal_data, indent=2))
    
    data_string = json.dumps(minimal_data, sort_keys=True)
    signature = hmac.new(
        secret.encode('utf-8'),
        data_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    headers = {
        "Content-Type": "application/json",
        "X-HMAC-Signature": f"sha256={signature}",
        "X-App-Name": "oopsie-daisy"
    }
    
    try:
        response = requests.post(api_url, json=minimal_data, headers=headers, timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
        if response.status_code == 200:
            print("   ✅ SUCCESS with minimal payload!")
            return True
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # Test 2: Try without X-App-Name header
    print("📋 Test 2: Without X-App-Name header")
    headers_no_app = {
        "Content-Type": "application/json",
        "X-HMAC-Signature": f"sha256={signature}"
    }
    
    try:
        response = requests.post(api_url, json=minimal_data, headers=headers_no_app, timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print()
    
    # Test 3: Try different signature format
    print("📋 Test 3: Different signature format")
    headers_raw = {
        "Content-Type": "application/json",
        "X-HMAC-Signature": signature,  # Raw signature without sha256= prefix
        "X-App-Name": "oopsie-daisy"
    }
    
    try:
        response = requests.post(api_url, json=minimal_data, headers=headers_raw, timeout=10)
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.text}")
        if response.status_code == 200:
            print("   ✅ SUCCESS with raw signature!")
            return True
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    return False

if __name__ == "__main__":
    success = test_minimal_payload()
    
    if not success:
        print("\n💡 All minimal payload tests failed.")
        print("The issue might be:")
        print("1. HMAC secret mismatch")
        print("2. API expecting different data format")
        print("3. Worker needs redeployment")
        print("4. Check worker logs for exact requirements")
