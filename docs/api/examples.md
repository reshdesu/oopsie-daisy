# 💻 Code Examples

**Ready-to-use code examples for the Crash Analytics API**

This section provides working code examples in multiple programming languages to help you integrate crash reporting into your applications quickly and easily.

## 🐍 Python Examples

### **Basic Crash Reporter**

```python
import requests
import hmac
import hashlib
import json
from datetime import datetime
import platform
import psutil

class CrashReporter:
    def __init__(self, app_name, app_version, secret_key):
        self.api_url = "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
        self.secret_key = secret_key
        self.app_name = app_name
        self.app_version = app_version
    
    def report_crash(self, error_message, stack_trace=None, severity="error", context=None):
        """Report a crash to the Crash Analytics API."""
        
        # Prepare crash data
        crash_data = {
            "app_name": self.app_name,
            "app_version": self.app_version,
            "crash_type": severity,
            "crash_message": error_message,
            "crash_timestamp": datetime.utcnow().isoformat() + "Z",
            "platform": "python",
            "hardware_specs": self._get_hardware_info(),
            "context": context or {}
        }
        
        if stack_trace:
            crash_data["stack_trace"] = stack_trace
        
        # Generate HMAC signature
        data_string = json.dumps(crash_data, sort_keys=True)
        signature = hmac.new(
            self.secret_key.encode('utf-8'),
            data_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        # Send request
        headers = {
            "Content-Type": "application/json",
            "X-HMAC-Signature": f"sha256={signature}"
        }
        
        try:
            response = requests.post(
                self.api_url,
                data=data_string,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Crash report sent successfully: {result.get('id', 'unknown')}")
                return True
            else:
                print(f"❌ API error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Network error: {e}")
            return False
    
    def _get_hardware_info(self):
        """Collect hardware information."""
        try:
            return {
                "platform": {
                    "system": platform.system(),
                    "version": platform.version(),
                    "machine": platform.machine(),
                    "processor": platform.processor()
                },
                "cpu": {
                    "cores": psutil.cpu_count(),
                    "usage": psutil.cpu_percent(interval=1)
                },
                "memory": {
                    "total": psutil.virtual_memory().total,
                    "available": psutil.virtual_memory().available,
                    "percent": psutil.virtual_memory().percent
                },
                "disk": {
                    "total": psutil.disk_usage('/').total,
                    "free": psutil.disk_usage('/').free
                }
            }
        except Exception:
            return "Hardware info unavailable"

# Usage example
if __name__ == "__main__":
    # Initialize crash reporter
    crash_reporter = CrashReporter(
        app_name="my-python-app",
        app_version="v1.0.0",
        secret_key="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
    )
    
    # Report a crash
    crash_reporter.report_crash(
        error_message="Database connection failed",
        stack_trace="Traceback (most recent call last):\n  File 'app.py', line 45\n    db.connect()\nDatabaseError: Connection timeout",
        severity="error",
        context={"user_id": "12345", "action": "database_query"}
    )
```

### **Advanced Crash Reporter with Rate Limiting**

```python
import time
import threading
from collections import deque
from datetime import datetime, timedelta

class RateLimitedCrashReporter:
    def __init__(self, app_name, app_version, secret_key, max_reports_per_minute=10):
        self.crash_reporter = CrashReporter(app_name, app_version, secret_key)
        self.max_reports = max_reports_per_minute
        self.reports = deque()
        self.lock = threading.Lock()
    
    def report_crash(self, error_message, stack_trace=None, severity="error", context=None):
        """Report a crash with rate limiting."""
        now = datetime.now()
        
        with self.lock:
            # Remove old reports (older than 1 minute)
            cutoff = now - timedelta(minutes=1)
            while self.reports and self.reports[0] < cutoff:
                self.reports.popleft()
            
            # Check rate limit
            if len(self.reports) >= self.max_reports:
                print(f"⚠️ Rate limit exceeded ({self.max_reports} reports per minute)")
                return False
            
            # Add current report timestamp
            self.reports.append(now)
        
        # Send the crash report
        return self.crash_reporter.report_crash(
            error_message, stack_trace, severity, context
        )

# Usage example
rate_limited_reporter = RateLimitedCrashReporter(
    app_name="my-app",
    app_version="v1.0.0",
    secret_key="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490",
    max_reports_per_minute=5
)

# Report multiple crashes (rate limited)
for i in range(10):
    rate_limited_reporter.report_crash(
        error_message=f"Test crash {i}",
        severity="info"
    )
    time.sleep(0.1)  # Small delay between reports
```

### **Context Manager for Automatic Crash Reporting**

```python
import traceback
from contextlib import contextmanager

@contextmanager
def crash_reporting_context(crash_reporter, operation_name, user_id=None):
    """Context manager for automatic crash reporting."""
    context = {
        "operation": operation_name,
        "user_id": user_id,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    try:
        yield context
    except Exception as e:
        # Automatically report the crash
        crash_reporter.report_crash(
            error_message=str(e),
            stack_trace=traceback.format_exc(),
            severity="error",
            context=context
        )
        raise  # Re-raise the exception

# Usage example
crash_reporter = CrashReporter(
    app_name="my-app",
    app_version="v1.0.0",
    secret_key="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
)

# Use context manager for automatic crash reporting
with crash_reporting_context(crash_reporter, "database_operation", "user123"):
    # Your risky operation here
    result = some_risky_function()
    print(f"Operation successful: {result}")
```

## 🌐 JavaScript/Node.js Examples

### **Basic Crash Reporter**

```javascript
const crypto = require('crypto');
const axios = require('axios');
const os = require('os');

class CrashReporter {
    constructor(appName, appVersion, secretKey) {
        this.apiUrl = 'https://crash-analytics-api.mayuresh-kinare.workers.dev/report';
        this.secretKey = secretKey;
        this.appName = appName;
        this.appVersion = appVersion;
    }
    
    async reportCrash(errorMessage, stackTrace = null, severity = 'error', context = {}) {
        try {
            // Prepare crash data
            const crashData = {
                app_name: this.appName,
                app_version: this.appVersion,
                crash_type: severity,
                crash_message: errorMessage,
                crash_timestamp: new Date().toISOString(),
                platform: 'nodejs',
                hardware_specs: this.getHardwareInfo(),
                context: context
            };
            
            if (stackTrace) {
                crashData.stack_trace = stackTrace;
            }
            
            // Generate HMAC signature
            const dataString = JSON.stringify(crashData, Object.keys(crashData).sort());
            const signature = crypto
                .createHmac('sha256', this.secretKey)
                .update(dataString)
                .digest('hex');
            
            // Send request
            const response = await axios.post(this.apiUrl, dataString, {
                headers: {
                    'Content-Type': 'application/json',
                    'X-HMAC-Signature': `sha256=${signature}`
                },
                timeout: 10000
            });
            
            console.log(`✅ Crash report sent successfully: ${response.data.id || 'unknown'}`);
            return true;
            
        } catch (error) {
            console.error(`❌ Failed to send crash report: ${error.message}`);
            return false;
        }
    }
    
    getHardwareInfo() {
        try {
            return {
                platform: {
                    system: os.platform(),
                    version: os.release(),
                    machine: os.machine(),
                    arch: os.arch()
                },
                cpu: {
                    cores: os.cpus().length,
                    model: os.cpus()[0].model,
                    speed: os.cpus()[0].speed
                },
                memory: {
                    total: os.totalmem(),
                    free: os.freemem(),
                    usage: ((os.totalmem() - os.freemem()) / os.totalmem() * 100).toFixed(2)
                }
            };
        } catch (error) {
            return 'Hardware info unavailable';
        }
    }
}

// Usage example
const crashReporter = new CrashReporter(
    'my-nodejs-app',
    'v1.0.0',
    'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
);

// Report a crash
crashReporter.reportCrash(
    'API rate limit exceeded',
    'Error: Too many requests\n    at processRequest (/app/api.js:45:12)',
    'warning',
    { userId: '67890', endpoint: '/api/users' }
);
```

### **Express.js Middleware**

```javascript
const express = require('express');
const app = express();

// Crash reporting middleware
function crashReportingMiddleware(crashReporter) {
    return (error, req, res, next) => {
        // Report the crash
        crashReporter.reportCrash(
            error.message,
            error.stack,
            'error',
            {
                user_id: req.user?.id || 'anonymous',
                session_id: req.sessionID,
                endpoint: req.path,
                method: req.method,
                user_agent: req.get('User-Agent'),
                ip_address: req.ip
            }
        );
        
        // Continue with error handling
        next(error);
    };
}

// Initialize crash reporter
const crashReporter = new CrashReporter(
    'my-express-app',
    'v1.0.0',
    'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
);

// Use crash reporting middleware
app.use(crashReportingMiddleware(crashReporter));

// Error handling middleware
app.use((error, req, res, next) => {
    console.error('Application error:', error);
    res.status(500).json({ error: 'Internal server error' });
});

app.listen(3000, () => {
    console.log('Server running on port 3000');
});
```

### **Browser/Client-Side Crash Reporter**

```javascript
class BrowserCrashReporter {
    constructor(appName, appVersion, secretKey) {
        this.apiUrl = 'https://crash-analytics-api.mayuresh-kinare.workers.dev/report';
        this.secretKey = secretKey;
        this.appName = appName;
        this.appVersion = appVersion;
        
        // Set up global error handlers
        this.setupErrorHandling();
    }
    
    async reportCrash(errorMessage, stackTrace = null, severity = 'error', context = {}) {
        try {
            const crashData = {
                app_name: this.appName,
                app_version: this.appVersion,
                crash_type: severity,
                crash_message: errorMessage,
                crash_timestamp: new Date().toISOString(),
                platform: 'browser',
                hardware_specs: this.getBrowserInfo(),
                context: context
            };
            
            if (stackTrace) {
                crashData.stack_trace = stackTrace;
            }
            
            // Generate HMAC signature (using SubtleCrypto)
            const signature = await this.generateSignature(crashData);
            
            // Send request
            const response = await fetch(this.apiUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-HMAC-Signature': `sha256=${signature}`
                },
                body: JSON.stringify(crashData)
            });
            
            if (response.ok) {
                const result = await response.json();
                console.log(`✅ Crash report sent: ${result.id || 'unknown'}`);
                return true;
            } else {
                console.error(`❌ API error: ${response.status}`);
                return false;
            }
            
        } catch (error) {
            console.error(`❌ Failed to send crash report: ${error.message}`);
            return false;
        }
    }
    
    async generateSignature(data) {
        const dataString = JSON.stringify(data, Object.keys(data).sort());
        const encoder = new TextEncoder();
        const keyData = encoder.encode(this.secretKey);
        const messageData = encoder.encode(dataString);
        
        const cryptoKey = await crypto.subtle.importKey(
            'raw',
            keyData,
            { name: 'HMAC', hash: 'SHA-256' },
            false,
            ['sign']
        );
        
        const signature = await crypto.subtle.sign('HMAC', cryptoKey, messageData);
        return Array.from(new Uint8Array(signature))
            .map(b => b.toString(16).padStart(2, '0'))
            .join('');
    }
    
    getBrowserInfo() {
        return {
            user_agent: navigator.userAgent,
            platform: navigator.platform,
            language: navigator.language,
            cookie_enabled: navigator.cookieEnabled,
            screen: {
                width: screen.width,
                height: screen.height,
                color_depth: screen.colorDepth
            },
            memory: navigator.deviceMemory ? {
                total: navigator.deviceMemory
            } : 'Not available'
        };
    }
    
    setupErrorHandling() {
        // Global error handler
        window.addEventListener('error', (event) => {
            this.reportCrash(
                event.message,
                event.error?.stack,
                'error',
                {
                    filename: event.filename,
                    lineno: event.lineno,
                    colno: event.colno
                }
            );
        });
        
        // Unhandled promise rejection handler
        window.addEventListener('unhandledrejection', (event) => {
            this.reportCrash(
                `Unhandled promise rejection: ${event.reason}`,
                event.reason?.stack,
                'error',
                { type: 'promise_rejection' }
            );
        });
    }
}

// Usage example
const crashReporter = new BrowserCrashReporter(
    'my-web-app',
    'v1.0.0',
    'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
);

// Test crash reporting
crashReporter.reportCrash(
    'Test browser crash',
    'Error: Test error\n    at testFunction (app.js:10:5)',
    'info',
    { test_mode: true }
);
```

## 🐹 Go Examples

### **Basic Crash Reporter**

```go
package main

import (
    "bytes"
    "crypto/hmac"
    "crypto/sha256"
    "encoding/hex"
    "encoding/json"
    "fmt"
    "net/http"
    "runtime"
    "sort"
    "time"
)

type CrashReporter struct {
    APIURL     string
    SecretKey  string
    AppName    string
    AppVersion string
}

type CrashData struct {
    AppName        string                 `json:"app_name"`
    AppVersion     string                 `json:"app_version"`
    CrashType      string                 `json:"crash_type"`
    CrashMessage   string                 `json:"crash_message"`
    CrashTimestamp string                 `json:"crash_timestamp"`
    Platform       string                 `json:"platform"`
    HardwareSpecs  map[string]interface{} `json:"hardware_specs"`
    Context        map[string]interface{} `json:"context"`
    StackTrace     string                 `json:"stack_trace,omitempty"`
}

func NewCrashReporter(appName, appVersion, secretKey string) *CrashReporter {
    return &CrashReporter{
        APIURL:     "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
        SecretKey:  secretKey,
        AppName:    appName,
        AppVersion: appVersion,
    }
}

func (cr *CrashReporter) ReportCrash(errorMessage, stackTrace, severity string, context map[string]interface{}) error {
    // Prepare crash data
    crashData := CrashData{
        AppName:        cr.AppName,
        AppVersion:     cr.AppVersion,
        CrashType:      severity,
        CrashMessage:   errorMessage,
        CrashTimestamp: time.Now().UTC().Format(time.RFC3339) + "Z",
        Platform:       runtime.GOOS,
        HardwareSpecs:  cr.getHardwareInfo(),
        Context:        context,
    }
    
    if stackTrace != "" {
        crashData.StackTrace = stackTrace
    }
    
    // Sort keys and serialize
    keys := make([]string, 0, len(crashData))
    for k := range crashData {
        keys = append(keys, k)
    }
    sort.Strings(keys)
    
    sortedData := make(map[string]interface{})
    for _, k := range keys {
        switch k {
        case "app_name":
            sortedData[k] = crashData.AppName
        case "app_version":
            sortedData[k] = crashData.AppVersion
        case "crash_type":
            sortedData[k] = crashData.CrashType
        case "crash_message":
            sortedData[k] = crashData.CrashMessage
        case "crash_timestamp":
            sortedData[k] = crashData.CrashTimestamp
        case "platform":
            sortedData[k] = crashData.Platform
        case "hardware_specs":
            sortedData[k] = crashData.HardwareSpecs
        case "context":
            sortedData[k] = crashData.Context
        case "stack_trace":
            if crashData.StackTrace != "" {
                sortedData[k] = crashData.StackTrace
            }
        }
    }
    
    dataBytes, err := json.Marshal(sortedData)
    if err != nil {
        return fmt.Errorf("failed to marshal crash data: %v", err)
    }
    
    // Generate signature
    h := hmac.New(sha256.New, []byte(cr.SecretKey))
    h.Write(dataBytes)
    signature := hex.EncodeToString(h.Sum(nil))
    
    // Prepare request
    req, err := http.NewRequest("POST", cr.APIURL, bytes.NewReader(dataBytes))
    if err != nil {
        return fmt.Errorf("failed to create request: %v", err)
    }
    
    req.Header.Set("Content-Type", "application/json")
    req.Header.Set("X-HMAC-Signature", "sha256="+signature)
    
    // Send request
    client := &http.Client{Timeout: 10 * time.Second}
    resp, err := client.Do(req)
    if err != nil {
        return fmt.Errorf("failed to send request: %v", err)
    }
    defer resp.Body.Close()
    
    if resp.StatusCode == 200 {
        fmt.Println("✅ Crash report sent successfully")
        return nil
    } else {
        return fmt.Errorf("API error: %d", resp.StatusCode)
    }
}

func (cr *CrashReporter) getHardwareInfo() map[string]interface{} {
    return map[string]interface{}{
        "platform": runtime.GOOS,
        "arch":     runtime.GOARCH,
        "cpus":     runtime.NumCPU(),
        "go_version": runtime.Version(),
    }
}

// Usage example
func main() {
    crashReporter := NewCrashReporter(
        "my-go-service",
        "v1.2.3",
        "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490",
    )
    
    err := crashReporter.ReportCrash(
        "Database connection timeout",
        "timeout after 30 seconds",
        "error",
        map[string]interface{}{
            "user_id": "12345",
            "action":  "database_query",
        },
    )
    
    if err != nil {
        fmt.Printf("❌ Failed to report crash: %v\n", err)
    }
}
```

## 🔧 Testing Examples

### **Python Test Script**

```python
#!/usr/bin/env python3
"""Test script for Crash Analytics API integration."""

import time
import random
from crash_reporter import CrashReporter

def test_crash_reporting():
    """Test various crash reporting scenarios."""
    
    # Initialize crash reporter
    crash_reporter = CrashReporter(
        app_name="test-app",
        app_version="v1.0.0",
        secret_key="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
    )
    
    # Test different severity levels
    severities = ["info", "warning", "error", "critical"]
    
    for i, severity in enumerate(severities):
        print(f"\n🧪 Testing {severity} level crash report...")
        
        success = crash_reporter.report_crash(
            error_message=f"Test {severity} crash #{i+1}",
            stack_trace=f"Traceback (most recent call last):\n  File 'test.py', line {i+1}\n    test_function()\nTestError: {severity} occurred",
            severity=severity,
            context={
                "test_mode": True,
                "iteration": i+1,
                "timestamp": time.time()
            }
        )
        
        if success:
            print(f"✅ {severity} crash report sent successfully")
        else:
            print(f"❌ Failed to send {severity} crash report")
        
        # Small delay between requests
        time.sleep(1)
    
    print("\n🎉 Crash reporting test completed!")

if __name__ == "__main__":
    test_crash_reporting()
```

### **JavaScript Test Script**

```javascript
#!/usr/bin/env node
/** Test script for Crash Analytics API integration */

const { CrashReporter } = require('./crash_reporter');

async function testCrashReporting() {
    console.log('🧪 Testing Crash Analytics API integration...\n');
    
    // Initialize crash reporter
    const crashReporter = new CrashReporter(
        'test-app',
        'v1.0.0',
        'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
    );
    
    // Test different severity levels
    const severities = ['info', 'warning', 'error', 'critical'];
    
    for (let i = 0; i < severities.length; i++) {
        const severity = severities[i];
        console.log(`🧪 Testing ${severity} level crash report...`);
        
        try {
            const success = await crashReporter.reportCrash(
                `Test ${severity} crash #${i + 1}`,
                `Error: Test ${severity} error\n    at testFunction (test.js:${i + 1}:5)`,
                severity,
                {
                    test_mode: true,
                    iteration: i + 1,
                    timestamp: Date.now()
                }
            );
            
            if (success) {
                console.log(`✅ ${severity} crash report sent successfully`);
            } else {
                console.log(`❌ Failed to send ${severity} crash report`);
            }
        } catch (error) {
            console.error(`❌ Error testing ${severity} crash report:`, error.message);
        }
        
        // Small delay between requests
        await new Promise(resolve => setTimeout(resolve, 1000));
    }
    
    console.log('\n🎉 Crash reporting test completed!');
}

// Run the test
testCrashReporting().catch(console.error);
```

## 🔗 Related Documentation

- **[🔐 Authentication Guide](authentication.md)** - Learn HMAC signature generation
- **[📡 API Endpoints](endpoints.md)** - Complete API reference
- **[🐱 Oopsie Daisy Integration](oopsie-daisy-integration.md)** - Real-world example
- **[📊 Analytics Guide](analytics.md)** - Data analysis examples

---

**Need help with a specific language or example?** Check the [Authentication Guide](authentication.md) for security details, or [open an issue](https://github.com/reshdesu/crash-analytics-api/issues) for support!
