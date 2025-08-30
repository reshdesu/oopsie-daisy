#!/usr/bin/env python3
"""
Debug HMAC Authentication Issues
Tests different HMAC signature formats to identify the problem
"""

import hmac
import hashlib
import json
import requests
from datetime import datetime, timezone

# Test configuration
API_URL = "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
HMAC_SECRET = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"

def test_hmac_formats():
    """Test different HMAC signature formats."""
    print("🔍 Debugging HMAC Authentication Issues")
    print("=" * 60)
    
    # Test data
    test_data = {
        "app_name": "oopsie-daisy",
        "app_version": "v0.1.0",
        "platform": "linux",
        "crash_timestamp": datetime.now(timezone.utc).isoformat(),
        "error_message": "Debug HMAC test",
        "stack_trace": "Test stack trace",
        "hardware_specs": {"test": True},
        "user_id": "debug-user",
        "session_id": "debug-session"
    }
    
    data_string = json.dumps(test_data, sort_keys=True)
    print(f"📋 Test data: {data_string[:100]}...")
    print(f"🔑 HMAC Secret: {HMAC_SECRET[:16]}...")
    print()
    
    # Test different signature formats
    signatures = {}
    
    # Format 1: Raw hex
    signatures["raw_hex"] = hmac.new(
        HMAC_SECRET.encode(),
        data_string.encode(),
        hashlib.sha256
    ).hexdigest()
    
    # Format 2: With sha256= prefix
    signatures["sha256_prefix"] = f"sha256={signatures['raw_hex']}"
    
    # Format 3: With different case
    signatures["uppercase"] = signatures["raw_hex"].upper()
    
    # Format 4: With different case prefix
    signatures["uppercase_prefix"] = f"SHA256={signatures['raw_hex']}"
    
    print("🔐 Testing different HMAC signature formats:")
    for format_name, signature in signatures.items():
        print(f"   {format_name}: {signature[:32]}...")
    
    print()
    
    # Test each format
    for format_name, signature in signatures.items():
        print(f"🧪 Testing {format_name}...")
        
        headers = {
            "Content-Type": "application/json",
            "X-HMAC-Signature": signature,
            "X-App-Name": "oopsie-daisy"
        }
        
        try:
            response = requests.post(
                API_URL,
                json=test_data,
                headers=headers,
                timeout=10
            )
            
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ SUCCESS! Format '{format_name}' works!")
                print(f"   Response: {result}")
                return format_name, signature
            else:
                print(f"   ❌ Failed: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()
    
    return None, None

def test_with_known_working_secret():
    """Test with a known working HMAC secret (if available)."""
    print("🔍 Testing with alternative HMAC secrets...")
    print("=" * 60)
    
    # Common test secrets
    test_secrets = [
        "test-secret-key-123",
        "debug-hmac-secret",
        "oopsie-daisy-secret",
        HMAC_SECRET  # Our generated secret
    ]
    
    test_data = {
        "app_name": "oopsie-daisy",
        "app_version": "v0.1.0",
        "platform": "linux",
        "crash_timestamp": datetime.now(timezone.utc).isoformat(),
        "error_message": "Alternative secret test",
        "hardware_specs": {"test": True}
    }
    
    data_string = json.dumps(test_data, sort_keys=True)
    
    for i, secret in enumerate(test_secrets):
        print(f"🧪 Testing secret {i+1}: {secret[:16]}...")
        
        signature = hmac.new(
            secret.encode(),
            data_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        headers = {
            "Content-Type": "application/json",
            "X-HMAC-Signature": f"sha256={signature}",
            "X-App-Name": "oopsie-daisy"
        }
        
        try:
            response = requests.post(
                API_URL,
                json=test_data,
                headers=headers,
                timeout=10
            )
            
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                print(f"   ✅ SUCCESS! Secret {i+1} works!")
                return secret
            else:
                print(f"   ❌ Failed: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        print()
    
    return None

if __name__ == "__main__":
    print("🚀 HMAC Authentication Debug Tool")
    print("=" * 60)
    
    # Test different signature formats
    working_format, working_signature = test_hmac_formats()
    
    if working_format:
        print(f"🎉 Found working format: {working_format}")
        print(f"🔑 Working signature: {working_signature[:32]}...")
    else:
        print("❌ No working signature format found")
        print("\n🔍 Trying alternative secrets...")
        
        working_secret = test_with_known_working_secret()
        if working_secret:
            print(f"🎉 Found working secret: {working_secret[:16]}...")
        else:
            print("❌ No working configuration found")
            print("\n💡 Next steps:")
            print("   1. Check your Cloudflare Worker HMAC_SECRET environment variable")
            print("   2. Verify the secret matches: ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490")
            print("   3. Check worker logs for HMAC verification errors")


