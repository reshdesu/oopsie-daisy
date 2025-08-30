"""
Tests for System Error Reporter

Tests the system-level error detection and reporting functionality.
"""

import pytest
import tempfile
import os
import platform
import subprocess
from unittest.mock import patch, MagicMock
from pathlib import Path

from oopsie_daisy.system_error_reporter import SystemErrorReporter


class TestSystemErrorReporter:
    """Test the SystemErrorReporter class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.reporter = SystemErrorReporter()
    
    def test_init(self):
        """Test reporter initialization."""
        assert self.reporter.app_name == "oopsie-daisy"
        assert self.reporter.app_version.startswith("v")
        assert "crash-analytics-api" in self.reporter.api_url
    
    def test_check_system_compatibility_linux(self):
        """Test system compatibility check on Linux."""
        with patch('platform.system', return_value='Linux'):
            with patch('platform.machine', return_value='x86_64'):
                result = self.reporter.check_system_compatibility()
                assert result["compatible"] is True
                assert len(result["issues"]) == 0
    
    def test_check_system_compatibility_wrong_os(self):
        """Test system compatibility check with wrong OS."""
        with patch('platform.system', return_value='Windows'):
            result = self.reporter.check_system_compatibility()
            assert result["compatible"] is False
            assert any("Unsupported operating system" in issue for issue in result["issues"])
    
    def test_check_system_compatibility_wrong_arch(self):
        """Test system compatibility check with wrong architecture."""
        with patch('platform.system', return_value='Linux'):
            with patch('platform.machine', return_value='arm64'):
                result = self.reporter.check_system_compatibility()
                assert result["compatible"] is False
                assert any("Unsupported architecture" in issue for issue in result["issues"])
    
    def test_check_system_compatibility_old_python(self):
        """Test system compatibility check with old Python version."""
        with patch('sys.version_info', (3, 7, 0)):
            with patch('platform.system', return_value='Linux'):
                with patch('platform.machine', return_value='x86_64'):
                    result = self.reporter.check_system_compatibility()
                    assert result["compatible"] is False
                    assert any("Python version too old" in issue for issue in result["issues"])
    
    @patch('subprocess.run')
    def test_check_dependencies_fuse_missing(self, mock_run):
        """Test dependency check with missing FUSE."""
        # Mock which command to return non-zero (not found)
        mock_run.return_value.returncode = 1
        mock_run.return_value.stdout = ""
        mock_run.return_value.stderr = ""
        
        result = self.reporter.check_dependencies()
        assert result["all_good"] is False
        assert any("FUSE not found" in error for error in result["errors"])
    
    @patch('subprocess.run')
    def test_check_dependencies_fuse_available(self, mock_run):
        """Test dependency check with FUSE available."""
        # Mock subprocess.run to return different values for different calls
        def mock_run_side_effect(*args, **kwargs):
            mock_result = MagicMock()
            if 'which' in args[0]:
                mock_result.returncode = 0
                mock_result.stdout = "/usr/bin/fusermount"
            elif 'lsmod' in args[0]:
                mock_result.returncode = 0
                mock_result.stdout = "fuse 12345 0"
            elif 'ldconfig' in args[0]:
                mock_result.returncode = 0
                mock_result.stdout = "libfuse.so.2\nlibc.so.6\nlibdl.so.2"
            else:
                mock_result.returncode = 0
                mock_result.stdout = ""
            mock_result.stderr = ""
            return mock_result
        
        mock_run.side_effect = mock_run_side_effect
        
        result = self.reporter.check_dependencies()
        # Should be good if FUSE is found
        assert result["all_good"] is True
        assert len(result["errors"]) == 0
    
    @patch('subprocess.run')
    def test_check_dependencies_missing_library(self, mock_run):
        """Test dependency check with missing library."""
        # Mock ldconfig to return empty (no libraries found)
        mock_run.return_value.returncode = 0
        mock_run.return_value.stdout = ""
        mock_run.return_value.stderr = ""
        
        result = self.reporter.check_dependencies()
        assert result["all_good"] is False
        assert any("Required library not found" in error for error in result["errors"])
    
    def test_check_appimage_format_missing_file(self):
        """Test AppImage format check with missing file."""
        result = self.reporter.check_appimage_format("/nonexistent/file.AppImage")
        assert result["valid"] is False
        assert any("does not exist" in issue for issue in result["issues"])
    
    def test_check_appimage_format_not_executable(self):
        """Test AppImage format check with non-executable file."""
        with tempfile.NamedTemporaryFile(suffix='.AppImage', delete=False) as f:
            temp_path = f.name
        
        try:
            # Remove execute permission
            os.chmod(temp_path, 0o644)
            
            result = self.reporter.check_appimage_format(temp_path)
            assert result["valid"] is False
            assert any("not executable" in issue for issue in result["issues"])
        finally:
            os.unlink(temp_path)
    
    @patch('subprocess.run')
    def test_check_appimage_format_wrong_file_type(self, mock_run):
        """Test AppImage format check with wrong file type."""
        with tempfile.NamedTemporaryFile(suffix='.AppImage', delete=False) as f:
            temp_path = f.name
        
        try:
            os.chmod(temp_path, 0o755)
            
            # Mock file command to return non-ELF
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = "text file"
            mock_run.return_value.stderr = ""
            
            result = self.reporter.check_appimage_format(temp_path)
            assert result["valid"] is False
            assert any("not a valid ELF executable" in issue for issue in result["issues"])
        finally:
            os.unlink(temp_path)
    
    @patch('requests.post')
    def test_report_system_error_success(self, mock_post):
        """Test successful system error reporting."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"id": "test_id"}
        mock_post.return_value = mock_response
        
        result = self.reporter.report_system_error("test_error", "test details")
        assert result is True
        mock_post.assert_called_once()
    
    @patch('requests.post')
    def test_report_system_error_api_failure(self, mock_post):
        """Test system error reporting with API failure."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_post.return_value = mock_response
        
        result = self.reporter.report_system_error("test_error", "test details")
        assert result is False
    
    @patch('requests.post')
    def test_report_system_error_network_failure(self, mock_post):
        """Test system error reporting with network failure."""
        mock_post.side_effect = Exception("Network error")
        
        result = self.reporter.report_system_error("test_error", "test details")
        assert result is False
    
    def test_generate_user_id(self):
        """Test user ID generation."""
        user_id = self.reporter._generate_user_id()
        assert len(user_id) == 16
        assert user_id.isalnum()
    
    def test_generate_hmac_signature(self):
        """Test HMAC signature generation."""
        data = '{"test": "data"}'
        signature = self.reporter._generate_hmac_signature(data)
        assert signature.startswith("sha256=")
        assert len(signature) > 10
    
    @patch('oopsie_daisy.system_error_reporter.SystemErrorReporter.report_system_error')
    def test_run_preflight_checks_all_good(self, mock_report):
        """Test preflight checks when everything is good."""
        with patch('platform.system', return_value='Linux'):
            with patch('platform.machine', return_value='x86_64'):
                with patch('subprocess.run') as mock_run:
                    mock_run.return_value.returncode = 0
                    mock_run.return_value.stdout = "/usr/bin/fusermount\nlibfuse.so.2\nlibc.so.6\nlibdl.so.2"
                    
                    result = self.reporter.run_preflight_checks()
                    assert result is True
                    mock_report.assert_not_called()
    
    @patch('oopsie_daisy.system_error_reporter.SystemErrorReporter.report_system_error')
    def test_run_preflight_checks_with_errors(self, mock_report):
        """Test preflight checks when there are errors."""
        with patch('platform.system', return_value='Windows'):
            result = self.reporter.run_preflight_checks()
            assert result is False
            mock_report.assert_called()
    
    @patch('oopsie_daisy.system_error_reporter.SystemErrorReporter.report_system_error')
    def test_run_preflight_checks_with_appimage_path(self, mock_report):
        """Test preflight checks with AppImage path."""
        with patch('platform.system', return_value='Linux'):
            with patch('platform.machine', return_value='x86_64'):
                with patch('subprocess.run') as mock_run:
                    # Mock subprocess.run to return different values for different calls
                    def mock_run_side_effect(*args, **kwargs):
                        mock_result = MagicMock()
                        if 'which' in args[0]:
                            mock_result.returncode = 0
                            mock_result.stdout = "/usr/bin/fusermount"
                        elif 'lsmod' in args[0]:
                            mock_result.returncode = 0
                            mock_result.stdout = "fuse 12345 0"
                        elif 'ldconfig' in args[0]:
                            mock_result.returncode = 0
                            mock_result.stdout = "libfuse.so.2\nlibc.so.6\nlibdl.so.2"
                        else:
                            mock_result.returncode = 0
                            mock_result.stdout = ""
                        mock_result.stderr = ""
                        return mock_result
                    
                    mock_run.side_effect = mock_run_side_effect
                    
                    # Mock the AppImage format check to pass
                    with patch.object(self.reporter, 'check_appimage_format', return_value={"valid": True, "issues": []}):
                        result = self.reporter.run_preflight_checks("/test/path.AppImage")
                        assert result is True
                        mock_report.assert_not_called()


class TestSystemErrorReporterIntegration:
    """Integration tests for SystemErrorReporter."""
    
    def test_real_system_compatibility(self):
        """Test with real system information."""
        reporter = SystemErrorReporter()
        result = reporter.check_system_compatibility()
        
        # Should work on Linux x86_64
        if platform.system() == 'Linux' and platform.machine() in ['x86_64', 'amd64']:
            assert result["compatible"] is True
        else:
            # Should fail on other systems
            assert result["compatible"] is False
    
    def test_real_dependency_check(self):
        """Test with real system dependencies."""
        reporter = SystemErrorReporter()
        result = reporter.check_dependencies()
        
        # On a real Linux system, some dependencies should be available
        if platform.system() == 'Linux':
            # At least some basic libraries should be available
            assert len(result["errors"]) < 10  # Shouldn't have too many errors
    
    def test_error_reporting_structure(self):
        """Test that error reports have the correct structure."""
        reporter = SystemErrorReporter()
        
        # Mock the API call to capture the data structure
        with patch('requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_post.return_value = mock_response
            
            reporter.report_system_error("test_error", "test details", "error")
            
            # Verify the call was made
            mock_post.assert_called_once()
            
            # Get the data that was sent
            call_args = mock_post.call_args
            data_string = call_args[1]['data']
            data = eval(data_string)  # Convert JSON string back to dict
            
            # Check required fields
            assert "app_name" in data
            assert "app_version" in data
            assert "error_type" in data
            assert "error_category" in data
            assert "error_details" in data
            assert "severity" in data
            assert "timestamp" in data
            assert "system_info" in data
            assert "session_id" in data
            assert "user_id" in data
            
            # Check specific values
            assert data["app_name"] == "oopsie-daisy"
            assert data["error_type"] == "system_error"
            assert data["error_category"] == "test_error"
            assert data["error_details"] == "test details"
            assert data["severity"] == "error"


if __name__ == "__main__":
    pytest.main([__file__])
