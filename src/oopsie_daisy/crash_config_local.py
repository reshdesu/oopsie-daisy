"""
Local Crash Reporter Configuration

Copy this file to crash_config_local.py and update with your actual values.
This file should NOT be committed to version control.

Example usage:
1. Copy this file to crash_config_local.py
2. Update the values below with your actual Crash Analytics API details
3. The main crash_config.py will automatically import these values if available
"""

# Your actual Crash Analytics API deployment details
LOCAL_CRASH_API_URL = "https://your-username.your-subdomain.workers.dev/report"
LOCAL_CRASH_API_SECRET = "your-actual-hmac-secret-key"

# Optional: Override other settings for local development
LOCAL_DEBUG_MODE = True
LOCAL_LOG_TO_CONSOLE = True
LOCAL_API_TIMEOUT = 5  # Shorter timeout for local development

# To get these values:
# 1. Deploy your Crash Analytics API: https://github.com/reshdesu/crash-analytics-api
# 2. Get the worker URL from your Cloudflare dashboard
# 3. Get the HMAC secret from your wrangler.toml file
# 4. Update the values above


