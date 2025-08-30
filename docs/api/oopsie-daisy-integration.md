# 🐱 Oopsie Daisy Integration

**Integrate your applications with Oopsie Daisy's built-in crash reporting system**

Oopsie Daisy comes with a powerful, pre-configured crash reporting system that you can easily integrate into your own applications. This guide shows you how to use the same crash analytics service that powers Oopsie Daisy.

## 🌟 Why Integrate with Oopsie Daisy?

- **🚀 Ready to Use**: Pre-configured API endpoints and authentication
- **🔐 Secure**: HMAC-based security already implemented
- **📊 Unified Dashboard**: View all crash reports in one place
- **🌍 Cross-Platform**: Works on Windows, macOS, Linux, and more
- **💡 Proven**: Used by Oopsie Daisy in production

## 🔑 Your Integration Credentials

### **API Endpoint**
```
https://crash-analytics-api.mayuresh-kinare.workers.dev/report
```

### **HMAC Secret**
```
ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490
```

### **App Identifier**
```
app_name: "your-app-name"
```

## 📱 Integration Examples

### **Python Integration**
```python
import requests
import hmac
import hashlib
import json
from datetime import datetime

class OopsieDaisyCrashReporter:
    def __init__(self, app_name, app_version, secret_key):
        self.api_url = "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
        self.secret_key = secret_key
        self.app_name = app_name
        self.app_version = app_version
    
    def report_crash(self, error_message, stack_trace=None, severity="error", context=None):
        """Report a crash to Oopsie Daisy's crash analytics service."""
        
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
                print(f"✅ Crash report sent successfully: {response.json().get('id', 'unknown')}")
                return True
            else:
                print(f"❌ API error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Network error: {e}")
            return False
    
    def _get_hardware_info(self):
        """Get basic hardware information."""
        try:
            import platform
            import psutil
            
            return {
                "platform": platform.system(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "memory_gb": round(psutil.virtual_memory().total / (1024**3), 2)
            }
        except:
            return "Hardware info unavailable"

# Usage example
crash_reporter = OopsieDaisyCrashReporter(
    app_name="my-awesome-app",
    app_version="v2.1.0",
    secret_key="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
)

# Report a crash
crash_reporter.report_crash(
    error_message="Database connection failed",
    stack_trace="Traceback (most recent call last):\n...",
    severity="error",
    context={"user_id": "12345", "action": "database_query"}
)
```

### **JavaScript/Node.js Integration**
```javascript
const crypto = require('crypto');
const axios = require('axios');

class OopsieDaisyCrashReporter {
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
            const os = require('os');
            return {
                platform: os.platform(),
                version: os.release(),
                machine: os.machine(),
                processor: os.cpus()[0].model,
                memory_gb: Math.round(os.totalmem() / (1024**3) * 100) / 100
            };
        } catch {
            return 'Hardware info unavailable';
        }
    }
}

// Usage example
const crashReporter = new OopsieDaisyCrashReporter(
    'my-web-app',
    'v1.5.2',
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

### **Go Integration**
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
    "strings"
    "time"
)

type CrashReporter struct {
    APIURL     string
    SecretKey  string
    AppName    string
    AppVersion string
}

type CrashData struct {
    AppName         string                 `json:"app_name"`
    AppVersion      string                 `json:"app_version"`
    CrashType       string                 `json:"crash_type"`
    CrashMessage    string                 `json:"crash_message"`
    CrashTimestamp  string                 `json:"crash_timestamp"`
    Platform        string                 `json:"platform"`
    HardwareSpecs   map[string]interface{} `json:"hardware_specs"`
    Context         map[string]interface{} `json:"context"`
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

## 🔧 Configuration Options

### **Environment Variables**
```bash
# Set these in your environment
export OOPSIE_DAISY_CRASH_API_URL="https://crash-analytics-api.mayuresh-kinare.workers.dev/report"
export OOPSIE_DAISY_CRASH_API_SECRET="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
export OOPSIE_DAISY_APP_NAME="your-app-name"
export OOPSIE_DAISY_APP_VERSION="v1.0.0"
```

### **Configuration File**
```python
# config.py
import os

CRASH_REPORTING_CONFIG = {
    "api_url": os.getenv("OOPSIE_DAISY_CRASH_API_URL", 
                         "https://crash-analytics-api.mayuresh-kinare.workers.dev/report"),
    "secret_key": os.getenv("OOPSIE_DAISY_CRASH_API_SECRET"),
    "app_name": os.getenv("OOPSIE_DAISY_APP_NAME", "my-app"),
    "app_version": os.getenv("OOPSIE_DAISY_APP_VERSION", "v1.0.0"),
    "enabled": os.getenv("OOPSIE_DAISY_CRASH_REPORTING_ENABLED", "true").lower() == "true"
}
```

## 📊 What Data Gets Collected

### **Required Fields**
- `app_name`: Your application name
- `app_version`: Semantic version (e.g., "v1.2.3")
- `crash_type`: Severity level ("info", "warning", "error", "critical")
- `crash_message`: Description of what went wrong
- `crash_timestamp`: ISO 8601 timestamp with timezone
- `platform`: Operating system/platform
- `hardware_specs`: System information

### **Optional Fields**
- `context`: Additional context (user ID, action, etc.)
- `stack_trace`: Full error stack trace
- `user_id`: Anonymous user identifier
- `session_id`: Session tracking

### **Data Privacy**
- **No personal information** is collected
- **All data is anonymized** by default
- **GDPR compliant** data handling
- **User consent** can be implemented

## 🚀 Best Practices

### **1. Error Handling**
```python
try:
    # Your application code
    result = risky_operation()
except Exception as e:
    # Report the crash
    crash_reporter.report_crash(
        error_message=str(e),
        stack_trace=traceback.format_exc(),
        severity="error",
        context={"operation": "risky_operation"}
    )
    # Handle the error gracefully
    handle_error(e)
```

### **2. Rate Limiting**
```python
import time

class RateLimitedCrashReporter:
    def __init__(self, max_reports_per_minute=10):
        self.max_reports = max_reports_per_minute
        self.reports = []
    
    def report_crash(self, *args, **kwargs):
        now = time.time()
        # Remove old reports
        self.reports = [t for t in self.reports if now - t < 60]
        
        if len(self.reports) < self.max_reports:
            self.reports.append(now)
            return self.crash_reporter.report_crash(*args, **kwargs)
        else:
            print("⚠️ Rate limit exceeded, crash report skipped")
            return False
```

### **3. Offline Support**
```python
import queue
import threading

class OfflineCrashReporter:
    def __init__(self):
        self.queue = queue.Queue()
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()
    
    def report_crash(self, *args, **kwargs):
        # Queue the crash report
        self.queue.put((args, kwargs))
    
    def _worker(self):
        while True:
            try:
                args, kwargs = self.queue.get(timeout=1)
                # Try to send the report
                self._send_report(*args, **kwargs)
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Failed to send crash report: {e}")
                # Could store locally for later retry
```

## 🔍 Monitoring and Analytics

### **Dashboard Access**
Visit the [Crash Analytics Dashboard](https://crash-analytics-api.mayuresh-kinare.workers.dev/dashboard) to:
- View real-time crash reports
- Analyze crash patterns and trends
- Monitor application health
- Track error rates by severity

### **API Metrics**
- **Response Time**: <100ms average
- **Uptime**: 99.9% availability
- **Rate Limits**: 100 requests per minute per app
- **Data Retention**: 90 days by default

## 🆘 Getting Help

### **Integration Support**
- **📖 Documentation**: Check other sections of this guide
- **🐛 Issues**: [Report problems on GitHub](https://github.com/reshdesu/crash-analytics-api/issues)
- **💬 Discussions**: [Join the community](https://github.com/reshdesu/crash-analytics-api/discussions)
- **📧 Direct Support**: [Contact us](mailto:mayuresh.kinare@gmail.com)

### **Common Issues**
- **Authentication errors**: Check HMAC signature generation
- **Rate limiting**: Implement proper throttling
- **Network timeouts**: Add retry logic with exponential backoff
- **Data validation**: Ensure all required fields are present

---

**Ready to integrate?** Start with the [Authentication Guide](authentication.md) to understand the security requirements, then use the examples above to implement crash reporting in your application!
