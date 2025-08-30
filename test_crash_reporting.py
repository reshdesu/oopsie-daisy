#!/usr/bin/env python3
"""
Test script for Oopsie Daisy crash reporting integration
Tests HMAC authentication and crash report submission
"""

import sys
import os
sys.path.append('src')

from oopsie_daisy.crash_reporter import CrashReporter
from oopsie_daisy import crash_config

def test_crash_reporting():
    """Test the crash reporting system."""
    print("🧪 Testing Oopsie Daisy Crash Reporting Integration")
    print("=" * 60)
    
    # Show current configuration
    print(f"📋 Configuration:")
    print(f"   API URL: {crash_config.CRASH_API_URL}")
    print(f"   App Name: {crash_config.CRASH_API_APP_NAME}")
    print(f"   App Version: {crash_config.APP_VERSION}")
    print(f"   HMAC Secret: {crash_config.CRASH_API_SECRET[:16]}...")
    print(f"   Crash Reporting Enabled: {crash_config.ENABLE_CRASH_REPORTING}")
    print()
    
    # Test 1: Basic crash reporter initialization
    print("🔧 Test 1: Initializing Crash Reporter")
    try:
        reporter = CrashReporter()
        print("✅ Crash reporter initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize crash reporter: {e}")
        return False
    
    # Test 2: Hardware specs collection
    print("\n🔧 Test 2: Hardware Specs Collection")
    try:
        specs = reporter.hardware_collector.collect_specs()
        print("✅ Hardware specs collected successfully")
        print(f"   Platform: {specs.get('platform', {}).get('system', 'unknown')}")
        print(f"   CPU Cores: {specs.get('cpu', {}).get('cores', 'unknown')}")
        print(f"   Memory: {specs.get('memory', {}).get('total', 'unknown')} bytes")
        print(f"   GPUs: {len(specs.get('gpu', []))} detected")
    except Exception as e:
        print(f"❌ Failed to collect hardware specs: {e}")
        return False
    
    # Test 3: Test crash report submission
    print("\n🔧 Test 3: Test Crash Report Submission")
    try:
        # Create a test error
        test_error = Exception("Test crash report from Oopsie Daisy integration test")
        test_context = {
            "test_mode": True,
            "component": "test_script",
            "user_action": "testing_integration"
        }
        
        print("   Sending test crash report...")
        reporter.report_error(test_error, context=test_context)
        print("✅ Test crash report queued successfully")
        
        # Wait a moment for background processing
        import time
        time.sleep(2)
        
    except Exception as e:
        print(f"❌ Failed to send test crash report: {e}")
        return False
    
    # Test 4: Test info and warning reporting
    print("\n🔧 Test 4: Info and Warning Reporting")
    try:
        reporter.report_info("Integration test completed successfully", {"test_phase": "completion"})
        reporter.report_warning("This is a test warning", {"test_type": "warning"})
        print("✅ Info and warning reports queued successfully")
    except Exception as e:
        print(f"❌ Failed to send info/warning reports: {e}")
        return False
    
    print("\n🎉 All tests completed successfully!")
    print("\n📊 Next steps:")
    print("   1. Check your Cloudflare Worker logs for the crash reports")
    print("   2. Verify the data appears in your Supabase database")
    print("   3. Check the local fallback storage if API is unavailable")
    
    return True

def test_api_connectivity():
    """Test basic API connectivity."""
    print("\n🌐 Testing API Connectivity")
    print("=" * 40)
    
    import requests
    
    try:
        # Test basic connectivity
        response = requests.get(crash_config.CRASH_API_URL.replace('/report', ''), timeout=5)
        print(f"✅ Basic connectivity: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"⚠️  Connectivity test failed: {e}")
        print("   This might be expected if your worker only accepts POST requests")
    
    # Test CORS preflight
    try:
        response = requests.options(crash_config.CRASH_API_URL, timeout=5)
        print(f"✅ CORS preflight: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ CORS test failed: {e}")

if __name__ == "__main__":
    print("🚀 Oopsie Daisy Crash Reporting Test Suite")
    print("=" * 60)
    
    # Check if we have the required configuration
    try:
        if not crash_config.CRASH_API_URL:
            print("❌ Please set OOPSIE_DAISY_CRASH_API_URL environment variable")
            print("   Example: export OOPSIE_DAISY_CRASH_API_URL=https://your-worker.your-subdomain.workers.dev/report")
            sys.exit(1)
        
        if not crash_config.CRASH_API_SECRET:
            print("❌ Please set OOPSIE_DAISY_CRASH_API_SECRET environment variable")
            print("   Example: export OOPSIE_DAISY_CRASH_API_SECRET=your-hmac-secret-here")
            sys.exit(1)
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        sys.exit(1)
    
    # Run tests
    success = test_crash_reporting()
    
    if success:
        test_api_connectivity()
    
    print("\n" + "=" * 60)
    if success:
        print("🎯 Test suite completed successfully!")
    else:
        print("💥 Test suite failed!")
        sys.exit(1)


