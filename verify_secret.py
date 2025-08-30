#!/usr/bin/env python3
"""
Verify HMAC Secret and Test Different Approaches
"""

import hmac
import hashlib
import json
import requests
from datetime import datetime, timezone

# The secret we generated
SECRET = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"

def verify_secret():
    """Verify the secret value and format."""
    print("🔍 Verifying HMAC Secret")
    print("=" * 50)
    
    print(f"Secret length: {len(SECRET)} characters")
    print(f"Secret value: {SECRET}")
    print(f"Secret hex valid: {all(c in '0123456789abcdef' for c in SECRET)}")
    print(f"Secret starts with: {SECRET[:16]}...")
    print(f"Secret ends with: ...{SECRET[-16:]}")
    print()
    
    # Test HMAC generation
    test_data = "test"
    signature = hmac.new(SECRET.encode(), test_data.encode(), hashlib.sha256).hexdigest()
    print(f"Test HMAC for 'test': {signature}")
    print()

def test_simple_request():
    """Test with a very simple request."""
    print("🧪 Testing Simple Request")
    print("=" * 50)
    
    # Minimal test data
    test_data = {
        "app_name": "oopsie-daisy",
        "app_version": "v0.1.0",
        "platform": "linux",
        "crash_timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    data_string = json.dumps(test_data, sort_keys=True)
    signature = hmac.new(SECRET.encode(), data_string.encode(), hashlib.sha256).hexdigest()
    
    print(f"Data: {data_string}")
    print(f"Signature: {signature}")
    print()
    
    headers = {
        "Content-Type": "application/json",
        "X-HMAC-Signature": f"sha256={signature}",
        "X-App-Name": "oopsie-daisy"
    }
    
    try:
        response = requests.post(
            "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
            json=test_data,
            headers=headers,
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ SUCCESS! HMAC authentication working!")
        else:
            print("❌ Still failing")
            
    except Exception as e:
        print(f"Error: {e}")

def test_worker_environment():
    """Test if the worker is reading environment variables correctly."""
    print("\n🔧 Testing Worker Environment")
    print("=" * 50)
    
    # Try to access the worker's root endpoint to see if it's responding
    try:
        response = requests.get("https://crash-analytics-api.mayuresh-kinare.workers.dev/")
        print(f"Root endpoint status: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        
        # Check if we can see any environment-related info
        if "x-worker-info" in response.headers:
            print(f"Worker info: {response.headers['x-worker-info']}")
            
    except Exception as e:
        print(f"Error testing worker: {e}")

if __name__ == "__main__":
    print("🚀 HMAC Secret Verification")
    print("=" * 50)
    
    verify_secret()
    test_simple_request()
    test_worker_environment()
    
    print("\n💡 If HMAC is still failing:")
    print("1. Make sure you redeployed the worker after changing environment variables")
    print("2. Check the exact value in Cloudflare Dashboard")
    print("3. Verify there are no extra characters or spaces")
    print("4. Check worker logs for HMAC verification errors")


