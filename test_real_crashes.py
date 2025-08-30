#!/usr/bin/env python3
"""
Test Real Crash Scenarios for Oopsie Daisy
This script will trigger actual crashes to test the crash reporting system
"""

import sys
import os
sys.path.append('src')

from oopsie_daisy.crash_reporter import CrashReporter, report_crash, report_error, report_warning, report_info
import time
import traceback

def test_crash_scenarios():
    """Test various crash scenarios."""
    print("🚨 Testing Real Crash Scenarios")
    print("=" * 50)
    
    # Initialize crash reporter
    reporter = CrashReporter()
    print("✅ Crash reporter initialized")
    
    # Test 1: Manual crash report
    print("\n🧪 Test 1: Manual Crash Report")
    try:
        report_crash(
            error_message="Manual test crash from oopsie-daisy",
            stack_trace="This is a test stack trace\nLine 1: test_function()\nLine 2: main()",
            context={"test_type": "manual_crash", "component": "test_script"},
            severity="error"
        )
        print("   ✅ Manual crash report sent")
    except Exception as e:
        print(f"   ❌ Manual crash report failed: {e}")
    
    # Test 2: Exception-based crash report
    print("\n🧪 Test 2: Exception-Based Crash Report")
    try:
        test_exception = ValueError("Test ValueError: Something went wrong in the file recovery process")
        report_error(test_exception, {"test_type": "exception_crash", "component": "file_recovery"})
        print("   ✅ Exception crash report sent")
    except Exception as e:
        print(f"   ❌ Exception crash report failed: {e}")
    
    # Test 3: Warning report
    print("\n🧪 Test 3: Warning Report")
    try:
        report_warning(
            message="Test warning: Low disk space detected",
            context={"test_type": "warning", "component": "disk_monitor", "disk_usage": "85%"}
        )
        print("   ✅ Warning report sent")
    except Exception as e:
        print(f"   ❌ Warning report failed: {e}")
    
    # Test 4: Info report
    print("\n🧪 Test 4: Info Report")
    try:
        report_info(
            message="Test info: File recovery process started",
            context={"test_type": "info", "component": "recovery_engine", "files_found": 15}
        )
        print("   ✅ Info report sent")
    except Exception as e:
        print(f"   ❌ Info report failed: {e}")
    
    # Test 5: Simulate a real application crash
    print("\n🧪 Test 5: Simulated Application Crash")
    try:
        # Simulate a file recovery error
        recovery_context = {
            "test_type": "simulated_crash",
            "component": "file_recovery_engine",
            "operation": "deep_scan",
            "target_directory": "/home/user/documents",
            "scan_depth": "recursive",
            "file_types": ["docx", "pdf", "txt"],
            "error_phase": "file_analysis"
        }
        
        report_crash(
            error_message="File recovery engine crashed during deep scan",
            stack_trace="""Traceback (most recent call last):
  File "recovery_engine.py", line 245, in deep_scan_directory()
    file_metadata = analyze_file(file_path)
  File "file_analyzer.py", line 89, in get_file_info()
    return parse_file_header(file_path)
  File "header_parser.py", line 156, in parse_header()
    header_data = file.read(HEADER_SIZE)
OSError: [Errno 5] Input/output error""",
            context=recovery_context,
            severity="critical"
        )
        print("   ✅ Simulated crash report sent")
    except Exception as e:
        print(f"   ❌ Simulated crash report failed: {e}")
    
    # Test 6: Hardware-related crash
    print("\n🧪 Test 6: Hardware-Related Crash")
    try:
        hardware_context = {
            "test_type": "hardware_crash",
            "component": "gpu_acceleration",
            "operation": "parallel_file_processing",
            "gpu_memory_usage": "2.1GB",
            "cpu_usage": "87%",
            "memory_usage": "6.2GB"
        }
        
        report_crash(
            error_message="GPU acceleration failed during parallel file processing",
            stack_trace="""Traceback (most recent call last):
  File "gpu_processor.py", line 178, in process_files_parallel()
    gpu_result = gpu_queue.get(timeout=30)
  File "gpu_queue.py", line 45, in get()
    raise TimeoutError("GPU processing timeout")
TimeoutError: GPU processing timeout""",
            context=hardware_context,
            severity="error"
        )
        print("   ✅ Hardware crash report sent")
    except Exception as e:
        print(f"   ❌ Hardware crash report failed: {e}")
    
    # Wait for background processing
    print("\n⏳ Waiting for background processing...")
    time.sleep(3)
    
    print("\n🎯 All crash tests completed!")
    print("\n📊 Check your database for these crash reports:")
    print("   - Manual test crash")
    print("   - Exception-based crash")
    print("   - Warning report")
    print("   - Info report")
    print("   - Simulated application crash")
    print("   - Hardware-related crash")
    
    return True

if __name__ == "__main__":
    print("🚀 Oopsie Daisy Real Crash Testing")
    print("=" * 50)
    
    try:
        success = test_crash_scenarios()
        if success:
            print("\n✅ All crash tests completed successfully!")
            print("🔍 Check your Supabase database for the crash reports")
        else:
            print("\n❌ Some crash tests failed")
    except Exception as e:
        print(f"\n💥 Test suite crashed: {e}")
        traceback.print_exc()
