#!/usr/bin/env python3
"""
Build script for Oopsie Daisy
Handles dependency installation, testing, and distribution packaging
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# Build configuration
BUILD_DIR = Path("build")
DIST_DIR = Path("dist")
SOURCE_DIR = Path("src/oopsie_daisy")

# Crash Analytics API configuration for distribution
CRASH_API_URL = "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
CRASH_API_SECRET = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
APP_VERSION = "v0.1.0"  # Must match API validation format

def run_command(cmd, check=True, capture_output=False):
    """Run a command and handle errors."""
    print(f"Running: {cmd}")
    try:
        result = subprocess.run(cmd, shell=True, check=check, capture_output=capture_output, text=True)
        if capture_output:
            return result.stdout.strip()
        return result
    except subprocess.CalledProcessError as e:
        print(f"Command failed: {e}")
        if check:
            sys.exit(1)
        return None

def check_dependencies():
    """Check if required dependencies are available."""
    print("🔍 Checking dependencies...")
    
    # Check for uv
    try:
        subprocess.run(["uv", "--version"], check=True, capture_output=True)
        print("✅ uv is available")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ uv is not available. Please install it first:")
        print("   curl -LsSf https://astral.sh/uv/install.sh | sh")
        sys.exit(1)
    
    # Check for Python 3.12+
    python_version = sys.version_info
    if python_version < (3, 12):
        print(f"❌ Python 3.12+ required, found {python_version.major}.{python_version.minor}")
        sys.exit(1)
    print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")

def install_dependencies():
    """Install project dependencies."""
    print("📦 Installing dependencies...")
    run_command("uv sync --extra test --extra gpu")

def inject_crash_reporting_config():
    """Inject crash reporting configuration at build time."""
    print("🔐 Injecting crash reporting configuration...")
    
    # Read the crash config template
    config_template = SOURCE_DIR / "crash_config.py"
    if not config_template.exists():
        print("❌ crash_config.py not found")
        return
    
    # Create build-specific config
    build_config = SOURCE_DIR / "crash_config_build.py"
    
    with open(config_template, 'r') as f:
        content = f.read()
    
    # Replace placeholder values with actual build values
    content = content.replace(
        "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
        CRASH_API_URL
    )
    content = content.replace(
        "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490",
        CRASH_API_SECRET
    )
    content = content.replace(
        '"v0.1.0"',
        f'"{APP_VERSION}"'
    )
    
    # Add build-time indicators
    content = content.replace(
        "# For distribution: These values are set at build time or via environment variables",
        "# DISTRIBUTION BUILD: Configuration injected at build time"
    )
    
    with open(build_config, 'w') as f:
        f.write(content)
    
    print("✅ Crash reporting configuration injected")

def run_tests():
    """Run the test suite."""
    print("🧪 Running tests...")
    run_command("uv run pytest tests/ -v")

def build_package():
    """Build the distribution package."""
    print("🏗️ Building package...")
    
    # Clean build directories
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    
    # Create build directory
    BUILD_DIR.mkdir(exist_ok=True)
    
    # Copy source files
    shutil.copytree(SOURCE_DIR, BUILD_DIR / "oopsie_daisy")
    
    # Copy additional files
    shutil.copy("pyproject.toml", BUILD_DIR)
    shutil.copy("README.md", BUILD_DIR)
    
    # Create build info
    build_info = {
        "build_time": subprocess.run("date -u", shell=True, capture_output=True, text=True).stdout.strip(),
        "python_version": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "crash_api_url": CRASH_API_URL,
        "crash_api_secret_hash": CRASH_API_SECRET[:16] + "..."
    }
    
    with open(BUILD_DIR / "build_info.json", 'w') as f:
        import json
        json.dump(build_info, f, indent=2)
    
    print("✅ Package built successfully")

def create_distribution():
    """Create distribution files."""
    print("📦 Creating distribution...")
    
    # Create executable script
    dist_script = BUILD_DIR / "oopsie-daisy"
    with open(dist_script, 'w') as f:
        f.write("""#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from oopsie_daisy import main
main()
""")
    
    # Make executable
    os.chmod(dist_script, 0o755)
    
    # Create distribution archive
    import tarfile
    with tarfile.open(DIST_DIR / "oopsie-daisy.tar.gz", "w:gz") as tar:
        tar.add(BUILD_DIR, arcname="oopsie-daisy")
    
    print("✅ Distribution created: dist/oopsie-daisy.tar.gz")

def main():
    """Main build process."""
    print("🚀 Building Oopsie Daisy")
    print("=" * 50)
    
    # Check dependencies
    check_dependencies()
    
    # Install dependencies
    install_dependencies()
    
    # Inject crash reporting config
    inject_crash_reporting_config()
    
    # Run tests
    run_tests()
    
    # Build package
    build_package()
    
    # Create distribution
    create_distribution()
    
    print("\n🎉 Build completed successfully!")
    print(f"📦 Distribution: {DIST_DIR / 'oopsie-daisy.tar.gz'}")
    print(f"🔐 Crash API: {CRASH_API_URL}")
    print(f"🔑 HMAC Secret: {CRASH_API_SECRET[:16]}...")

if __name__ == "__main__":
    main()