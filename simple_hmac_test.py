#!/usr/bin/env python3
"""
Simple HMAC Test - Direct POST request to test authentication
"""

import os
import hmac
import hashlib
import json
import requests
from datetime import datetime, timezone

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ .env file loaded successfully")
except ImportError:
    print("⚠️  python-dotenv not available, using system environment variables")

def test_simple_hmac():
    """Test simple HMAC authentication."""
    print("🔐 Simple HMAC Test")
    print("=" * 40)
    
    # Get values from environment using the correct variable names
    secret = os.getenv('OOPSIE_DAISY_CRASH_API_SECRET')
    api_url = os.getenv('OOPSIE_DAISY_CRASH_API_URL')
    
    if not secret:
        print("❌ OOPSIE_DAISY_CRASH_API_SECRET not found in environment")
        return
    
    if not api_url:
        print("❌ OOPSIE_DAISY_CRASH_API_URL not found in environment")
        return
    
    # Add /report endpoint if not present
    if not api_url.endswith('/report'):
        api_url = api_url + '/report'
    
    print(f"🔑 Secret: {secret[:16]}...")
    print(f"🌐 API: {api_url}")
    print()
    
    # Simple test data
    test_data = {
        "app_name": "oopsie-daisy",
        "app_version": "v0.1.0",
        "platform": "linux",
        "crash_timestamp": datetime.now(timezone.utc).isoformat(),
        "error_message": "Simple HMAC test from .env"
    }
    
    # Generate HMAC signature
    data_string = json.dumps(test_data, sort_keys=True)
    signature = hmac.new(
        secret.encode(),
        data_string.encode(),
        hashlib.sha256
    ).hexdigest()
    
    print(f"📋 Data: {data_string}")
    print(f"🔐 HMAC: sha256={signature}")
    print()
    
    # Headers
    headers = {
        "Content-Type": "application/json",
        "X-HMAC-Signature": f"sha256={signature}",
        "X-App-Name": "oopsie-daisy"
    }
    
    print("📤 Sending request...")
    
    try:
        response = requests.post(
            api_url,
            json=test_data,
            headers=headers,
            timeout=10
        )
        
        print(f"📥 Status: {response.status_code}")
        print(f"📄 Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ SUCCESS! HMAC authentication working!")
            result = response.json()
            print(f"🎉 Crash report ID: {result.get('id', 'unknown')}")
        else:
            print("❌ HMAC authentication failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_simple_hmac()
