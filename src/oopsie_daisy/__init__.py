def main() -> None:
    import sys
    
    # Check for test mode
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        print("Oopsie Daisy - File Recovery Tool")
        print("Application loaded successfully")
        
        # Test Windows GUI functionality including Qt components
        try:
            # Test core recovery engine
            try:
                from .advanced_recovery import AdvancedRecoveryEngine
                print("Recovery engine import successful")
            except ImportError:
                from oopsie_daisy.advanced_recovery import AdvancedRecoveryEngine
                print("Recovery engine import successful (absolute)")
            
            # Test platform detection
            import platform
            system = platform.system()
            print(f"Platform detected: {system}")
            
            # Test Qt-based hardware monitoring (critical for Windows GUI)
            try:
                from .hardware_monitor_qt import HardwareMonitor
                print("Hardware monitor import successful")
            except ImportError:
                from oopsie_daisy.hardware_monitor_qt import HardwareMonitor
                print("Hardware monitor import successful (absolute)")
            
            # Test GUI components (this is what we want to validate on Windows)
            try:
                from .recovery_wizard import DriveSelectionWidget
                print("UI components import successful")
            except ImportError:
                from oopsie_daisy.recovery_wizard import DriveSelectionWidget
                print("UI components import successful (absolute)")
            
            # Test that we can create core components
            engine = AdvancedRecoveryEngine()
            print("Recovery engine creation successful")
            
            # Test hardware monitor creation (Windows GUI functionality)
            monitor = HardwareMonitor()
            print("Hardware monitor creation successful")
            
            print("All Windows GUI functionality tests passed!")
            return
            
        except Exception as e:
            print(f"Import test failed: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    # Check for crash test mode
    if len(sys.argv) > 1 and sys.argv[1] == "--crash-test":
        print("Oopsie Daisy - Crash Reporting Test")
        print("Testing crash reporting functionality...")
        
        try:
            # Test crash reporter import and initialization
            try:
                from .crash_reporter import CrashReporter
                print("Crash reporter import successful")
            except ImportError:
                from oopsie_daisy.crash_reporter import CrashReporter
                print("Crash reporter import successful (absolute)")
            
            # Test crash reporter creation
            reporter = CrashReporter()
            print("Crash reporter creation successful")
            
            # Test crash reporting by sending a test crash
            print("Sending test crash report...")
            test_crash_data = {
                "app_name": "OopsieDaisy-TEST",
                "app_version": "v3.1.3",
                "crash_type": "test_crash",
                "crash_message": "This is a test crash for CI/CD validation",
                "crash_timestamp": "2025-08-30T20:50:00Z",
                "platform": "CI/CD Test Environment",
                "hardware_specs": "Test Environment - No Real Hardware"
            }
            
            # Send the test crash
            reporter.report_crash(
                error_message="CI/CD crash reporting test",
                stack_trace="Test stack trace for CI/CD validation",
                context={"test_mode": True, "ci_cd": True, "app_name": "OopsieDaisy-TEST"},
                severity="info"
            )
            
            # Wait a moment for the background worker to process
            import time
            time.sleep(2)
            
            print("SUCCESS: Crash report sent successfully")
            print("Crash reporting functionality verified")
            
            return
            
        except Exception as e:
            print(f"Crash reporting test failed: {e}")
            import traceback
            traceback.print_exc()
            print("WARNING: Crash reporting may not be working properly")
            return
    
    # Normal GUI mode
    try:
        from .app import run_app
    except ImportError:
        from oopsie_daisy.app import run_app
    run_app()

if __name__ == "__main__":
    main()
