"""
Version management for Oopsie Daisy
Automatically reads version from pyproject.toml and other sources
"""

import os
import re
from pathlib import Path
from typing import Optional

def get_version_from_pyproject() -> Optional[str]:
    """Extract version from pyproject.toml file."""
    try:
        # Get the project root directory (where pyproject.toml is located)
        project_root = Path(__file__).parent.parent.parent
        
        pyproject_path = project_root / "pyproject.toml"
        if not pyproject_path.exists():
            return None
            
        with open(pyproject_path, 'r') as f:
            content = f.read()
            
        # Extract version using regex
        version_match = re.search(r'version\s*=\s*["\']([^"\']+)["\']', content)
        if version_match:
            version = version_match.group(1)
            # Ensure it has the 'v' prefix for API compatibility
            if not version.startswith('v'):
                version = f"v{version}"
            return version
            
    except Exception as e:
        print(f"Warning: Could not read version from pyproject.toml: {e}")
    
    return None

def get_version_from_git() -> Optional[str]:
    """Extract version from git tags."""
    try:
        import subprocess
        project_root = Path(__file__).parent.parent.parent
        
        # Get the latest git tag
        result = subprocess.run(
            ['git', 'describe', '--tags', '--abbrev=0'],
            cwd=project_root,
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            version = result.stdout.strip()
            # Ensure it has the 'v' prefix
            if not version.startswith('v'):
                version = f"v{version}"
            return version
            
    except Exception as e:
        # Git not available or other error - this is normal
        pass
    
    return None

def get_version_from_env() -> Optional[str]:
    """Get version from environment variable."""
    return os.getenv('OOPSIE_DAISY_APP_VERSION')

def get_app_version() -> str:
    """
    Get the application version from multiple sources in order of preference:
    1. Environment variable (OOPSIE_DAISY_APP_VERSION)
    2. Git tag (latest tag)
    3. pyproject.toml
    4. Fallback to default
    """
    # Try environment variable first
    version = get_version_from_env()
    if version:
        return version
    
    # Try git tag
    version = get_version_from_git()
    if version:
        return version
    
    # Try pyproject.toml
    version = get_version_from_pyproject()
    if version:
        return version
    
    # Fallback to default
    return "v0.1.0"

def get_version_info() -> dict:
    """Get comprehensive version information."""
    version = get_app_version()
    
    info = {
        "version": version,
        "source": "unknown"
    }
    
    # Determine the source
    if get_version_from_env():
        info["source"] = "environment"
    elif get_version_from_git():
        info["source"] = "git_tag"
    elif get_version_from_pyproject():
        info["source"] = "pyproject_toml"
    else:
        info["source"] = "fallback"
    
    return info

# Export the main version
__version__ = get_app_version()

if __name__ == "__main__":
    print(f"App Version: {get_app_version()}")
    print(f"Version Info: {get_version_info()}")
