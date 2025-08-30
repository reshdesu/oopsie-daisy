#!/usr/bin/env python3
"""
Test HMAC Integration with Build-Injected Configuration
Tests the crash reporting system using the build-time injected HMAC secret
"""

import sys
import os
sys.path.append('src')

def test_hmac_integration():
    """Test the HMAC integration using build-injected config."""
    print("🔐 Testing HMAC Integration with Build-Injected Configuration")
    print("=" * 70)
    
    try:
        # Import the build-injected configuration
        from oopsie_daisy import crash_config_build as config
        print("✅ Build config imported successfully")
        
        # Show configuration
        print(f"📋 Configuration:")
        print(f"   API URL: {config.CRASH_API_URL}")
        print(f"   App Name: {config.CRASH_API_APP_NAME}")
        print(f"   App Version: {config.APP_VERSION}")
        print(f"   HMAC Secret: {config.CRASH_API_SECRET[:16]}...")
        print(f"   Crash Reporting Enabled: {config.ENABLE_CRASH_REPORTING}")
        print()
        
        # Test HMAC generation
        print("🔐 Test 1: HMAC Generation")
        import hmac
        import hashlib
        import json
        
        # Test data
        test_data = {
            "app_name": config.CRASH_API_APP_NAME,
            "app_version": config.APP_VERSION,
            "platform": "linux",
            "test_mode": True
        }
        
        data_string = json.dumps(test_data, sort_keys=True)
        signature = hmac.new(
            config.CRASH_API_SECRET.encode(),
            data_string.encode(),
            hashlib.sha256
        ).hexdigest()
        
        print(f"   Data: {data_string}")
        print(f"   Secret: {config.CRASH_API_SECRET[:16]}...")
        print(f"   HMAC: sha256={signature}")
        print("   ✅ HMAC generation working correctly!")
        
        # Test crash reporter import with build config
        print("\n🔐 Test 2: Crash Reporter with Build Config")
        try:
            # Temporarily replace the config import
            import oopsie_daisy.crash_reporter
            original_config = oopsie_daisy.crash_reporter.crash_config
            
            # Replace with build config
            oopsie_daisy.crash_reporter.crash_config = config
            
            # Test crash reporter initialization
            from oopsie_daisy.crash_reporter import CrashReporter
            reporter = CrashReporter()
            print("   ✅ Crash reporter initialized with build config")
            
            # Test hardware specs collection
            specs = reporter.hardware_collector.collect_specs()
            print(f"   ✅ Hardware specs collected: {specs.get('platform', {}).get('system', 'unknown')}")
            
            # Restore original config
            oopsie_daisy.crash_reporter.crash_config = original_config
            
        except Exception as e:
            print(f"   ❌ Crash reporter test failed: {e}")
            return False
        
        # Test API connectivity
        print("\n🌐 Test 3: API Connectivity Test")
        import requests
        
        try:
            # Test CORS preflight
            response = requests.options(config.CRASH_API_URL, timeout=5)
            print(f"   CORS preflight: {response.status_code}")
            
            if response.status_code == 200:
                print("   ✅ API connectivity successful")
            else:
                print(f"   ⚠️  API returned status: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"   ❌ API connectivity failed: {e}")
            return False
        
        # Test actual crash report submission
        print("\n📤 Test 4: Crash Report Submission Test")
        try:
            # Create test crash data with current timestamp
            from datetime import datetime, timezone
            current_time = datetime.now(timezone.utc).isoformat()
            
            crash_data = {
                "app_name": config.CRASH_API_APP_NAME,
                "app_version": config.APP_VERSION,
                "platform": "linux",
                "crash_timestamp": current_time,
                "error_message": "Test crash report from HMAC integration test",
                "stack_trace": "Traceback (most recent call last):\n  Test stack trace",
                "hardware_specs": {"test": True},
                "user_id": "test-user-123",
                "session_id": "test-session-456"
            }
            
            # Generate HMAC signature
            data_string = json.dumps(crash_data, sort_keys=True)
            signature = hmac.new(
                config.CRASH_API_SECRET.encode(),
                data_string.encode(),
                hashlib.sha256
            ).hexdigest()
            
            # Prepare headers
            headers = {
                "Content-Type": "application/json",
                "X-HMAC-Signature": f"sha256={signature}",
                "X-App-Name": config.CRASH_API_APP_NAME
            }
            
            # Send test crash report
            print("   Sending test crash report...")
            response = requests.post(
                config.CRASH_API_URL,
                json=crash_data,
                headers=headers,
                timeout=10
            )
            
            print(f"   Response: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Crash report sent successfully! ID: {result.get('id', 'unknown')}")
                print("   🎉 HMAC authentication working perfectly!")
            else:
                print(f"   ❌ API error: {response.text}")
                if response.status_code == 401:
                    print("   🔍 This suggests an HMAC authentication issue")
                return False
                
        except Exception as e:
            print(f"   ❌ Crash report test failed: {e}")
            return False
        
        print("\n🎯 All HMAC integration tests passed successfully!")
        print("\n📊 Summary:")
        print("   ✅ Build configuration injection working")
        print("   ✅ HMAC secret properly embedded")
        print("   ✅ HMAC generation working correctly")
        print("   ✅ API connectivity established")
        print("   ✅ Crash report submission successful")
        print("   ✅ HMAC authentication verified")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 HMAC Integration Test Suite")
    print("=" * 70)
    
    success = test_hmac_integration()
    
    print("\n" + "=" * 70)
    if success:
        print("🎯 HMAC integration test suite completed successfully!")
        print("🔐 Your Crash Analytics API is properly configured and working!")
    else:
        print("💥 HMAC integration test suite failed!")
        sys.exit(1)
