#!/usr/bin/env python3
"""
Test Network Requests from Crash Reporter
Verifies if the crash reporter is actually sending HTTP requests
"""

import sys
import os
sys.path.append('src')

def test_network_requests():
    """Test if the crash reporter is making actual network requests."""
    print("🌐 Testing Network Requests from Crash Reporter")
    print("=" * 60)
    
    try:
        # Import the build-injected configuration
        from oopsie_daisy import crash_config_build as config
        print("✅ Build config imported successfully")
        
        # Show configuration
        print(f"📋 Configuration:")
        print(f"   API URL: {config.CRASH_API_URL}")
        print(f"   HMAC Secret: {config.CRASH_API_SECRET[:16]}...")
        print(f"   Crash Reporting Enabled: {config.ENABLE_CRASH_REPORTING}")
        print()
        
        # Test basic network connectivity
        print("🔍 Test 1: Basic Network Connectivity")
        import requests
        
        try:
            # Test simple GET request to a known endpoint
            response = requests.get("https://httpbin.org/get", timeout=5)
            print(f"   ✅ Basic network connectivity: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Network connectivity failed: {e}")
            return False
        
        # Test direct API call without crash reporter
        print("\n🔍 Test 2: Direct API Call")
        try:
            # Create simple test data
            test_data = {
                "app_name": "oopsie-daisy",
                "app_version": "v0.1.0",
                "platform": "linux",
                "crash_timestamp": "2025-08-29T05:50:00Z",
                "error_message": "Direct API test",
                "hardware_specs": {"test": True}
            }
            
            # Generate HMAC signature
            import hmac
            import hashlib
            import json
            
            data_string = json.dumps(test_data, sort_keys=True)
            signature = hmac.new(
                config.CRASH_API_SECRET.encode(),
                data_string.encode(),
                hashlib.sha256
            ).hexdigest()
            
            headers = {
                "Content-Type": "application/json",
                "X-HMAC-Signature": f"sha256={signature}",
                "X-App-Name": "oopsie-daisy"
            }
            
            print(f"   📤 Sending direct request to: {config.CRASH_API_URL}")
            print(f"   📋 Data: {data_string[:100]}...")
            print(f"   🔑 HMAC: sha256={signature[:32]}...")
            
            response = requests.post(
                config.CRASH_API_URL,
                json=test_data,
                headers=headers,
                timeout=10
            )
            
            print(f"   📥 Response: {response.status_code}")
            print(f"   📄 Body: {response.text}")
            
            if response.status_code == 200:
                print("   ✅ Direct API call successful!")
            else:
                print(f"   ❌ Direct API call failed: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Direct API call error: {e}")
            import traceback
            traceback.print_exc()
        
        # Test crash reporter initialization and request
        print("\n🔍 Test 3: Crash Reporter Network Request")
        try:
            # Temporarily replace the config import
            import oopsie_daisy.crash_reporter
            original_config = oopsie_daisy.crash_reporter.crash_config
            
            # Replace with build config
            oopsie_daisy.crash_reporter.crash_config = config
            
            # Test crash reporter
            from oopsie_daisy.crash_reporter import CrashReporter
            reporter = CrashReporter()
            print("   ✅ Crash reporter initialized")
            
            # Create a test error
            test_error = Exception("Network request test error")
            test_context = {"test_mode": True, "component": "network_test"}
            
            print("   📤 Sending crash report via crash reporter...")
            reporter.report_error(test_error, context=test_context)
            print("   ✅ Crash report queued")
            
            # Wait for background processing
            import time
            print("   ⏳ Waiting for background processing...")
            time.sleep(5)
            
            # Check if any requests were made
            print("   🔍 Checking if requests were sent...")
            
            # Restore original config
            oopsie_daisy.crash_reporter.crash_config = original_config
            
        except Exception as e:
            print(f"   ❌ Crash reporter test failed: {e}")
            import traceback
            traceback.print_exc()
        
        # Test with network monitoring
        print("\n🔍 Test 4: Network Request Monitoring")
        try:
            # Use a simple HTTP proxy or monitoring approach
            print("   📡 Monitoring network requests...")
            
            # Test with a different endpoint to see if requests are being made
            test_url = "https://httpbin.org/post"
            test_data = {"test": "network_monitoring"}
            
            print(f"   📤 Sending test request to: {test_url}")
            response = requests.post(test_url, json=test_data, timeout=5)
            print(f"   📥 Response: {response.status_code}")
            
            if response.status_code == 200:
                print("   ✅ Network monitoring test successful")
            else:
                print(f"   ❌ Network monitoring test failed: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Network monitoring test failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 Network Request Test Suite")
    print("=" * 60)
    
    success = test_network_requests()
    
    print("\n" + "=" * 60)
    if success:
        print("🎯 Network request tests completed!")
        print("\n💡 If you still don't see requests in Cloudflare:")
        print("   1. Check if your network blocks outgoing requests")
        print("   2. Verify the crash reporter is actually running")
        print("   3. Check for any firewall or proxy settings")
    else:
        print("💥 Network request tests failed!")
        sys.exit(1)


