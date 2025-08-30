#!/usr/bin/env python3
"""
Build script for Oopsie Daisy with Crash Reporting Configuration
This script shows how to build the package with embedded crash reporting settings
"""

import os
import subprocess
import sys
from pathlib import Path

def build_package():
    """Build the package with crash reporting configuration."""
    print("🚀 Building Oopsie Daisy Package with Crash Reporting")
    print("=" * 60)
    
    # Configuration for your crash analytics service
    crash_config = {
        "OOPSIE_DAISY_CRASH_API_URL": "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
        "OOPSIE_DAISY_CRASH_API_SECRET": "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
    }
    
    print("📋 Crash Reporting Configuration:")
    for key, value in crash_config.items():
        print(f"   {key}: {value[:50]}..." if len(value) > 50 else f"   {key}: {value}")
    
    print("\n🔧 Setting environment variables for build...")
    
    # Set environment variables for the build
    for key, value in crash_config.items():
        os.environ[key] = value
        print(f"   ✅ Set {key}")
    
    print("\n📦 Building package...")
    
    try:
        # Build using uv
        result = subprocess.run(
            ["uv", "build"],
            env=os.environ,
            check=True,
            capture_output=True,
            text=True
        )
        
        print("✅ Package built successfully!")
        print("\n📊 Build output:")
        print(result.stdout)
        
        # Show where the package was built
        dist_dir = Path("dist")
        if dist_dir.exists():
            packages = list(dist_dir.glob("*.whl"))
            if packages:
                print(f"\n📦 Package built: {packages[0].name}")
                print(f"   Location: {packages[0].absolute()}")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Build failed: {e}")
        print(f"Error output: {e.stderr}")
        return False
    except FileNotFoundError:
        print("❌ uv not found. Please install uv: pip install uv")
        return False
    
    return True

def show_usage():
    """Show how to use the built package."""
    print("\n📚 Package Usage:")
    print("=" * 40)
    print("Users can install your package and it will automatically:")
    print("   ✅ Report crashes to YOUR crash analytics service")
    print("   ✅ Work out-of-the-box with no configuration needed")
    print("   ✅ Allow users to optionally override with their own API")
    print("\nExample user installation:")
    print("   pip install oopsie-daisy-0.1.0-py3-none-any.whl")
    print("\nOptional user override (if they want their own API):")
    print("   export OOPSIE_DAISY_CRASH_API_URL_OVERRIDE=https://their-api.workers.dev/report")
    print("   export OOPSIE_DAISY_CRASH_API_SECRET_OVERRIDE=their-secret")

if __name__ == "__main__":
    print("🔒 Security Note: This script contains your crash reporting secrets")
    print("   Make sure this file is not committed to public repositories!")
    print()
    
    response = input("Continue with build? (y/N): ")
    if response.lower() in ['y', 'yes']:
        if build_package():
            show_usage()
        else:
            sys.exit(1)
    else:
        print("Build cancelled.")
