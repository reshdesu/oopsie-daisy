"""
Tests for Version Module

Tests the version detection and management functionality.
"""

import pytest
import os
import subprocess
from unittest.mock import patch, MagicMock
from pathlib import Path

from oopsie_daisy import version


class TestVersionDetection:
    """Test version detection functionality."""
    
    def test_get_git_version_success(self):
        """Test successful git version detection."""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = "v3.1.17\n"
            
            result = version.get_git_version()
            assert result == "v3.1.17"
    
    def test_get_git_version_no_git(self):
        """Test git version detection when git is not available."""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value.returncode = 1
            mock_run.return_value.stdout = ""
            
            result = version.get_git_version()
            assert result is None
    
    def test_get_git_version_git_error(self):
        """Test git version detection when git command fails."""
        with patch('subprocess.run') as mock_run:
            mock_run.side_effect = FileNotFoundError("git not found")
            
            result = version.get_git_version()
            assert result is None
    
    def test_get_git_version_no_tags(self):
        """Test git version detection when no tags exist."""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = ""
            
            result = version.get_git_version()
            assert result is None
    
    def test_get_git_version_multiple_tags(self):
        """Test git version detection with multiple tags."""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = "v3.1.17\nv3.1.16\nv3.1.15\n"
            
            result = version.get_git_version()
            assert result == "v3.1.17"
    
    def test_get_git_version_invalid_tags(self):
        """Test git version detection with invalid tags."""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = "invalid-tag\nanother-invalid\n"
            
            result = version.get_git_version()
            assert result is None
    
    def test_get_git_version_mixed_tags(self):
        """Test git version detection with mixed valid and invalid tags."""
        with patch('subprocess.run') as mock_run:
            mock_run.return_value.returncode = 0
            mock_run.return_value.stdout = "invalid-tag\nv3.1.17\nanother-invalid\n"
            
            result = version.get_git_version()
            assert result == "v3.1.17"


class TestPyProjectVersion:
    """Test pyproject.toml version detection."""
    
    def test_get_pyproject_version_success(self):
        """Test successful pyproject.toml version detection."""
        with patch('pathlib.Path.exists', return_value=True):
            with patch('builtins.open', create=True) as mock_open:
                mock_open.return_value.__enter__.return_value.read.return_value = """
                [project]
                version = "3.1.17"
                """
                
                result = version.get_pyproject_version()
                assert result == "v3.1.17"
    
    def test_get_pyproject_version_file_not_found(self):
        """Test pyproject.toml version detection when file doesn't exist."""
        with patch('pathlib.Path.exists', return_value=False):
            result = version.get_pyproject_version()
            assert result is None
    
    def test_get_pyproject_version_no_version(self):
        """Test pyproject.toml version detection when no version is specified."""
        with patch('pathlib.Path.exists', return_value=True):
            with patch('builtins.open', create=True) as mock_open:
                mock_open.return_value.__enter__.return_value.read.return_value = """
                [project]
                name = "oopsie-daisy"
                """
                
                result = version.get_pyproject_version()
                assert result is None
    
    def test_get_pyproject_version_invalid_toml(self):
        """Test pyproject.toml version detection with invalid TOML."""
        with patch('pathlib.Path.exists', return_value=True):
            with patch('builtins.open', create=True) as mock_open:
                mock_open.return_value.__enter__.return_value.read.return_value = """
                [project
                version = "3.1.17"
                """
                
                result = version.get_pyproject_version()
                assert result is None
    
    def test_get_pyproject_version_file_error(self):
        """Test pyproject.toml version detection when file read fails."""
        with patch('pathlib.Path.exists', return_value=True):
            with patch('builtins.open', side_effect=IOError("File read error")):
                result = version.get_pyproject_version()
                assert result is None


class TestEnvironmentVersion:
    """Test environment variable version detection."""
    
    def test_get_env_version_success(self):
        """Test successful environment version detection."""
        with patch.dict(os.environ, {'OOPSIE_DAISY_VERSION': 'v3.1.17'}):
            result = version.get_env_version()
            assert result == "v3.1.17"
    
    def test_get_env_version_not_set(self):
        """Test environment version detection when not set."""
        with patch.dict(os.environ, {}, clear=True):
            result = version.get_env_version()
            assert result is None
    
    def test_get_env_version_invalid_format(self):
        """Test environment version detection with invalid format."""
        with patch.dict(os.environ, {'OOPSIE_DAISY_VERSION': 'invalid-version'}):
            result = version.get_env_version()
            assert result is None


class TestVersionValidation:
    """Test version validation functionality."""
    
    def test_is_valid_version_format_valid(self):
        """Test version validation with valid formats."""
        valid_versions = [
            "v1.0.0",
            "v2.1.3",
            "v10.20.30",
            "v0.1.0",
            "v3.1.17"
        ]
        
        for version_str in valid_versions:
            assert version.is_valid_version_format(version_str) is True
    
    def test_is_valid_version_format_invalid(self):
        """Test version validation with invalid formats."""
        invalid_versions = [
            "1.0.0",      # Missing v prefix
            "v1.0",       # Missing patch version
            "v1",         # Missing minor and patch
            "v1.0.0.0",   # Too many components
            "v1.0.0a",    # Invalid suffix
            "v1.0.0-beta", # Invalid suffix
            "invalid",
            "",
            None
        ]
        
        for version_str in invalid_versions:
            assert version.is_valid_version_format(version_str) is False
    
    def test_parse_version_components_valid(self):
        """Test version component parsing with valid versions."""
        test_cases = [
            ("v1.0.0", (1, 0, 0)),
            ("v2.1.3", (2, 1, 3)),
            ("v10.20.30", (10, 20, 30)),
            ("v0.1.0", (0, 1, 0))
        ]
        
        for version_str, expected in test_cases:
            result = version.parse_version_components(version_str)
            assert result == expected
    
    def test_parse_version_components_invalid(self):
        """Test version component parsing with invalid versions."""
        invalid_versions = [
            "1.0.0",
            "v1.0",
            "v1",
            "invalid",
            "",
            None
        ]
        
        for version_str in invalid_versions:
            result = version.parse_version_components(version_str)
            assert result is None


class TestAppVersion:
    """Test main app version detection."""
    
    def test_get_app_version_git_first(self):
        """Test app version detection with git version available."""
        with patch('oopsie_daisy.version.get_git_version', return_value="v3.1.17"):
            with patch('oopsie_daisy.version.get_pyproject_version', return_value="v3.1.16"):
                with patch('oopsie_daisy.version.get_env_version', return_value="v3.1.15"):
                    result = version.get_app_version()
                    assert result == "v3.1.17"
    
    def test_get_app_version_pyproject_fallback(self):
        """Test app version detection with pyproject fallback."""
        with patch('oopsie_daisy.version.get_git_version', return_value=None):
            with patch('oopsie_daisy.version.get_pyproject_version', return_value="v3.1.16"):
                with patch('oopsie_daisy.version.get_env_version', return_value="v3.1.15"):
                    result = version.get_app_version()
                    assert result == "v3.1.16"
    
    def test_get_app_version_env_fallback(self):
        """Test app version detection with environment fallback."""
        with patch('oopsie_daisy.version.get_git_version', return_value=None):
            with patch('oopsie_daisy.version.get_pyproject_version', return_value=None):
                with patch('oopsie_daisy.version.get_env_version', return_value="v3.1.15"):
                    result = version.get_app_version()
                    assert result == "v3.1.15"
    
    def test_get_app_version_default_fallback(self):
        """Test app version detection with default fallback."""
        with patch('oopsie_daisy.version.get_git_version', return_value=None):
            with patch('oopsie_daisy.version.get_pyproject_version', return_value=None):
                with patch('oopsie_daisy.version.get_env_version', return_value=None):
                    result = version.get_app_version()
                    assert result == "v0.1.0"
    
    def test_get_app_version_invalid_versions_skipped(self):
        """Test app version detection skips invalid versions."""
        with patch('oopsie_daisy.version.get_git_version', return_value="invalid"):
            with patch('oopsie_daisy.version.get_pyproject_version', return_value="v3.1.16"):
                with patch('oopsie_daisy.version.get_env_version', return_value="v3.1.15"):
                    result = version.get_app_version()
                    assert result == "v3.1.16"


class TestVersionComparison:
    """Test version comparison functionality."""
    
    def test_compare_versions_equal(self):
        """Test version comparison with equal versions."""
        assert version.compare_versions("v1.0.0", "v1.0.0") == 0
        assert version.compare_versions("v2.1.3", "v2.1.3") == 0
    
    def test_compare_versions_greater(self):
        """Test version comparison with greater versions."""
        assert version.compare_versions("v2.0.0", "v1.0.0") > 0
        assert version.compare_versions("v1.1.0", "v1.0.0") > 0
        assert version.compare_versions("v1.0.1", "v1.0.0") > 0
    
    def test_compare_versions_less(self):
        """Test version comparison with lesser versions."""
        assert version.compare_versions("v1.0.0", "v2.0.0") < 0
        assert version.compare_versions("v1.0.0", "v1.1.0") < 0
        assert version.compare_versions("v1.0.0", "v1.0.1") < 0
    
    def test_compare_versions_invalid(self):
        """Test version comparison with invalid versions."""
        assert version.compare_versions("invalid", "v1.0.0") is None
        assert version.compare_versions("v1.0.0", "invalid") is None
        assert version.compare_versions("invalid", "invalid") is None


class TestVersionIntegration:
    """Integration tests for version module."""
    
    def test_version_module_imports(self):
        """Test that all version functions are importable."""
        from oopsie_daisy.version import (
            get_git_version,
            get_pyproject_version,
            get_env_version,
            is_valid_version_format,
            parse_version_components,
            compare_versions,
            get_app_version
        )
        
        # All functions should be callable
        assert callable(get_git_version)
        assert callable(get_pyproject_version)
        assert callable(get_env_version)
        assert callable(is_valid_version_format)
        assert callable(parse_version_components)
        assert callable(compare_versions)
        assert callable(get_app_version)
    
    def test_version_format_consistency(self):
        """Test that version format is consistent across detection methods."""
        # All version detection methods should return the same format
        test_version = "v3.1.17"
        
        assert version.is_valid_version_format(test_version)
        components = version.parse_version_components(test_version)
        assert components == (3, 1, 17)
    
    def test_version_fallback_chain(self):
        """Test that version fallback chain works correctly."""
        # Test the complete fallback chain
        with patch('oopsie_daisy.version.get_git_version', return_value=None):
            with patch('oopsie_daisy.version.get_pyproject_version', return_value=None):
                with patch('oopsie_daisy.version.get_env_version', return_value=None):
                    result = version.get_app_version()
                    assert result == "v0.1.0"
        
        # Test with only git version available
        with patch('oopsie_daisy.version.get_git_version', return_value="v3.1.17"):
            with patch('oopsie_daisy.version.get_pyproject_version', return_value=None):
                with patch('oopsie_daisy.version.get_env_version', return_value=None):
                    result = version.get_app_version()
                    assert result == "v3.1.17"


if __name__ == "__main__":
    pytest.main([__file__])
