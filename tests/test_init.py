#!/usr/bin/env python3
"""
Unit tests for the main module initialization.
"""

import pytest
from unittest.mock import patch, MagicMock
from oopsie_daisy import main


class TestMain:
    """Test suite for main module."""
    
    @patch('oopsie_daisy.app.run_app')
    def test_main_function_calls_run_app(self, mock_run_app):
        """Test that main() calls run_app()."""
        main()
        mock_run_app.assert_called_once()
    
    def test_main_function_exists(self):
        """Test that main function is properly defined."""
        assert callable(main)
        assert main.__doc__ is None  # Simple function without docstring
    
    @patch('sys.argv', ['oopsie_daisy', '--test'])
    def test_main_function_test_mode(self):
        """Test that main() handles --test flag correctly."""
        with patch('builtins.print') as mock_print:
            main()
            # Should not call run_app in test mode
            mock_print.assert_called()
    
    @patch('sys.argv', ['oopsie_daisy', '--crash-test'])
    @patch('oopsie_daisy.crash_reporter.CrashReporter')
    def test_main_function_crash_test_mode(self, mock_crash_reporter_class):
        """Test that main() handles --crash-test flag correctly."""
        # Mock the crash reporter
        mock_reporter = MagicMock()
        mock_crash_reporter_class.return_value = mock_reporter
        
        with patch('builtins.print') as mock_print:
            main()
            
            # Verify crash reporter was created
            mock_crash_reporter_class.assert_called_once()
            
            # Verify report_crash was called
            mock_reporter.report_crash.assert_called_once()
            
            # Check that the correct parameters were passed
            call_args = mock_reporter.report_crash.call_args
            assert call_args[1]['error_message'] == "CI/CD crash reporting test"
            assert call_args[1]['severity'] == "info"
            assert call_args[1]['context']['test_mode'] is True
            assert call_args[1]['context']['ci_cd'] is True
            assert call_args[1]['context']['app_name'] == "OopsieDaisy-TEST"