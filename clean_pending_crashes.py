#!/usr/bin/env python3
"""
Clean up old pending crashes and start fresh
"""

import os
import sys
sys.path.append('src')

from oopsie_daisy.crash_config import LOCAL_CRASH_FILE

def clean_pending_crashes():
    """Clean up old pending crashes."""
    print("🧹 Cleaning up old pending crashes")
    print("=" * 40)
    
    if LOCAL_CRASH_FILE.exists():
        try:
            # Backup the old file first
            backup_file = LOCAL_CRASH_FILE.with_suffix('.json.backup')
            import shutil
            shutil.copy2(LOCAL_CRASH_FILE, backup_file)
            print(f"📁 Backed up old crashes to: {backup_file}")
            
            # Remove the old file
            LOCAL_CRASH_FILE.unlink()
            print("🗑️  Removed old pending crashes file")
            
            print("✅ Cleanup completed! You can now start fresh with crash reporting.")
            
        except Exception as e:
            print(f"❌ Error during cleanup: {e}")
    else:
        print("✅ No pending crashes file found - already clean!")

if __name__ == "__main__":
    print("🚀 Oopsie Daisy Crash Cleanup Utility")
    print("=" * 40)
    
    response = input("This will remove all pending crash reports. Continue? (y/N): ")
    if response.lower() in ['y', 'yes']:
        clean_pending_crashes()
    else:
        print("Cleanup cancelled.")
