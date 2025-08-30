"""
Configuration for Crash Reporter

This file contains all the configuration settings for the crash reporting system.
Modify these values to point to your actual Crash Analytics API deployment.
"""

import os
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not available

# Try to import local configuration overrides
try:
    from . import crash_config_local as local_config
    LOCAL_CONFIG_AVAILABLE = True
except ImportError:
    LOCAL_CONFIG_AVAILABLE = False

# Crash Analytics API Configuration
# DISTRIBUTION BUILD: Configuration injected at build time
# Users can override with environment variables if they want to use their own API

CRASH_API_URL = os.getenv(
    "OOPSIE_DAISY_CRASH_API_URL", 
    "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"  # Default API for distribution
)

CRASH_API_SECRET = os.getenv(
    "OOPSIE_DAISY_CRASH_API_SECRET", 
    "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"  # Default HMAC secret for distribution
)

# To get these values:
# 1. Deploy your Crash Analytics API to Cloudflare Workers
# 2. Get the URL from your worker deployment
# 3. Get the HMAC secret from your wrangler.toml or Cloudflare dashboard
# 4. Set them as environment variables or update the defaults above

CRASH_API_APP_NAME = os.getenv(
    "OOPSIE_DAISY_CRASH_APP_NAME", 
    "oopsie-daisy"
)

# App Version (should match your pyproject.toml and API validation)
APP_VERSION = "v0.1.0"

# Crash Reporting Settings
# ALWAYS ON: Crash reporting is enabled by default to help improve the app
# Users can disable if they prefer, but it's recommended to keep enabled
ENABLE_CRASH_REPORTING = os.getenv(
    "OOPSIE_DAISY_ENABLE_CRASH_REPORTING", 
    "true"
).lower() == "true"

# User Privacy Controls
USER_CAN_DISABLE_CRASH_REPORTING = True  # Allow users to opt-out
SHOW_CRASH_REPORTING_INFO = True  # Show info about what data is collected

# Data Collection Strategy
ALWAYS_COLLECT_CRASHES = True  # Never lose crash data
DATABASE_FIRST = True  # Try API first, fallback to local storage
RETRY_FAILED_REPORTS = True  # Retry local crashes on next startup

# Local Storage Settings
LOCAL_CRASH_DIR = Path.home() / ".oopsie_daisy" / "crashes"
LOCAL_CRASH_FILE = LOCAL_CRASH_DIR / "pending_crashes.json"

# Maximum number of crashes to store locally
MAX_LOCAL_CRASHES = 100

# Network timeout settings (seconds)
API_TIMEOUT = 10
API_RETRY_ATTEMPTS = 3

# Privacy Settings
COLLECT_HARDWARE_SPECS = True
COLLECT_USER_ID = True
COLLECT_SESSION_ID = True

# Debug Mode (for development)
DEBUG_MODE = os.getenv(
    "OOPSIE_DAISY_DEBUG_MODE", 
    "false"
).lower() == "true"

# Logging Settings
LOG_CRASH_REPORTS = True
LOG_TO_CONSOLE = DEBUG_MODE
LOG_TO_FILE = True
LOG_FILE_PATH = LOCAL_CRASH_DIR / "crash_reporter.log"

# Hardware Collection Settings
COLLECT_GPU_INFO = True
COLLECT_CPU_TEMP = True
COLLECT_STORAGE_INFO = True
COLLECT_MEMORY_INFO = True

# Rate Limiting
MAX_CRASHES_PER_MINUTE = 10
MAX_CRASHES_PER_HOUR = 100

# Crash Severity Levels
SEVERITY_LEVELS = {
    "info": 0,
    "warning": 1, 
    "error": 2,
    "critical": 3
}

# Default severity for unhandled exceptions
DEFAULT_CRASH_SEVERITY = "error"

# Context information to always include
DEFAULT_CONTEXT = {
    "app_component": "unknown",
    "user_action": "unknown",
    "recovery_mode": "unknown"
}

# Environment-specific overrides
if os.getenv("OOPSIE_DAISY_ENVIRONMENT") == "development":
    DEBUG_MODE = True
    LOG_TO_CONSOLE = True
    API_TIMEOUT = 5  # Shorter timeout for development
    
elif os.getenv("OOPSIE_DAISY_ENVIRONMENT") == "testing":
    ENABLE_CRASH_REPORTING = False  # Disable in testing
    LOG_CRASH_REPORTS = False
    
elif os.getenv("OOPSIE_DAISY_ENVIRONMENT") == "production":
    DEBUG_MODE = False
    LOG_TO_CONSOLE = False
    API_TIMEOUT = 15  # Longer timeout for production
