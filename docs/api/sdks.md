# 📚 SDKs & Libraries

**Ready-to-use client libraries and SDKs for the Crash Analytics API**

This section provides information about official and community-maintained SDKs, client libraries, and tools that make it easy to integrate with the Crash Analytics API in your preferred programming language.

## 🐍 Python SDKs

### **Official Python Client**

The official Python client provides a simple, production-ready interface for crash reporting.

**Installation:**
```bash
pip install crash-analytics-api
```

**Quick Start:**
```python
from crash_analytics_api import CrashReporter

# Initialize the client
reporter = CrashReporter(
    app_name="my-app",
    app_version="v1.0.0",
    secret_key="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
)

# Report a crash
reporter.report_crash(
    error_message="Something went wrong",
    severity="error",
    context={"user_id": "12345"}
)
```

**Features:**
- Automatic hardware detection
- Rate limiting and retry logic
- Offline support with local storage
- Async/await support
- Comprehensive error handling

### **Django Integration**

```python
# settings.py
INSTALLED_APPS = [
    # ... other apps
    'crash_analytics_api.django',
]

CRASH_ANALYTICS = {
    'APP_NAME': 'my-django-app',
    'APP_VERSION': 'v1.0.0',
    'SECRET_KEY': 'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490',
    'ENABLED': True,
}

# views.py
from crash_analytics_api.django import report_crash

def my_view(request):
    try:
        # Your view logic here
        result = risky_operation()
        return JsonResponse({'result': result})
    except Exception as e:
        # Automatically report the crash
        report_crash(
            error_message=str(e),
            request=request,
            severity="error"
        )
        return JsonResponse({'error': 'Something went wrong'}, status=500)
```

### **Flask Integration**

```python
from flask import Flask
from crash_analytics_api.flask import CrashAnalytics

app = Flask(__name__)
crash_analytics = CrashAnalytics(
    app_name="my-flask-app",
    app_version="v1.0.0",
    secret_key="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"
)

@app.errorhandler(Exception)
def handle_exception(e):
    crash_analytics.report_crash(
        error_message=str(e),
        severity="error",
        context={"endpoint": request.endpoint}
    )
    return "Internal Server Error", 500
```

## 🌐 JavaScript/Node.js SDKs

### **Official Node.js Client**

**Installation:**
```bash
npm install crash-analytics-api
# or
yarn add crash-analytics-api
```

**Quick Start:**
```javascript
const { CrashReporter } = require('crash-analytics-api');

const reporter = new CrashReporter({
    appName: 'my-nodejs-app',
    appVersion: 'v1.0.0',
    secretKey: 'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
});

// Report a crash
reporter.reportCrash(
    'Database connection failed',
    'Error: Connection timeout',
    'error',
    { userId: '12345' }
);
```

**ES6/TypeScript Support:**
```typescript
import { CrashReporter, CrashData } from 'crash-analytics-api';

interface CustomContext {
    userId: string;
    action: string;
}

const reporter = new CrashReporter<CustomContext>({
    appName: 'my-app',
    appVersion: 'v1.0.0',
    secretKey: 'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
});
```

### **Express.js Middleware**

```javascript
const express = require('express');
const { crashAnalyticsMiddleware } = require('crash-analytics-api/express');

const app = express();

// Initialize crash analytics
const crashAnalytics = new CrashReporter({
    appName: 'my-express-app',
    appVersion: 'v1.0.0',
    secretKey: 'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
});

// Use the middleware
app.use(crashAnalyticsMiddleware(crashAnalytics));

// Your routes here
app.get('/api/users', (req, res) => {
    // If an error occurs, it will be automatically reported
    throw new Error('User not found');
});
```

### **React/Next.js Integration**

```javascript
// hooks/useCrashReporter.js
import { useEffect, useCallback } from 'react';
import { BrowserCrashReporter } from 'crash-analytics-api/browser';

const useCrashReporter = (appName, appVersion) => {
    const reporter = useCallback(() => {
        return new BrowserCrashReporter({
            appName,
            appVersion,
            secretKey: 'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
        });
    }, [appName, appVersion]);

    useEffect(() => {
        const crashReporter = reporter();
        
        // Set up global error handlers
        window.addEventListener('error', (event) => {
            crashReporter.reportCrash(
                event.message,
                event.error?.stack,
                'error',
                { component: 'global' }
            );
        });

        window.addEventListener('unhandledrejection', (event) => {
            crashReporter.reportCrash(
                `Unhandled promise rejection: ${event.reason}`,
                event.reason?.stack,
                'error',
                { type: 'promise_rejection' }
            );
        });
    }, [reporter]);

    return reporter();
};

// Usage in component
function MyApp() {
    const crashReporter = useCrashReporter('my-react-app', 'v1.0.0');

    const handleRiskyOperation = async () => {
        try {
            const result = await riskyApiCall();
            return result;
        } catch (error) {
            crashReporter.reportCrash(
                error.message,
                error.stack,
                'error',
                { action: 'risky_operation' }
            );
            throw error;
        }
    };

    return <div>My App</div>;
}
```

## 🐹 Go SDKs

### **Official Go Client**

**Installation:**
```bash
go get github.com/reshdesu/crash-analytics-api/go
```

**Quick Start:**
```go
package main

import (
    "log"
    "github.com/reshdesu/crash-analytics-api/go"
)

func main() {
    reporter := crashanalytics.NewReporter(
        "my-go-app",
        "v1.0.0",
        "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490",
    )

    err := reporter.ReportCrash(
        "Database connection failed",
        "connection timeout",
        "error",
        map[string]interface{}{
            "user_id": "12345",
        },
    )

    if err != nil {
        log.Printf("Failed to report crash: %v", err)
    }
}
```

### **Gin Middleware**

```go
package main

import (
    "github.com/gin-gonic/gin"
    "github.com/reshdesu/crash-analytics-api/go/gin"
)

func main() {
    r := gin.Default()

    // Initialize crash analytics
    crashAnalytics := crashanalytics.NewReporter(
        "my-gin-app",
        "v1.0.0",
        "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490",
    )

    // Use crash analytics middleware
    r.Use(crashanalytics.Middleware(crashAnalytics))

    r.GET("/api/users", func(c *gin.Context) {
        // If an error occurs, it will be automatically reported
        panic("User not found")
    })

    r.Run(":8080")
}
```

## ☕ Java SDKs

### **Official Java Client**

**Maven:**
```xml
<dependency>
    <groupId>com.crashanalytics</groupId>
    <artifactId>crash-analytics-api</artifactId>
    <version>1.0.0</version>
</dependency>
```

**Gradle:**
```gradle
implementation 'com.crashanalytics:crash-analytics-api:1.0.0'
```

**Quick Start:**
```java
import com.crashanalytics.CrashReporter;
import com.crashanalytics.CrashData;

public class MyApp {
    public static void main(String[] args) {
        CrashReporter reporter = new CrashReporter.Builder()
            .appName("my-java-app")
            .appVersion("v1.0.0")
            .secretKey("ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490")
            .build();

        try {
            // Your application logic
            riskyOperation();
        } catch (Exception e) {
            reporter.reportCrash(
                e.getMessage(),
                e.getStackTrace().toString(),
                "error",
                Map.of("user_id", "12345")
            );
        }
    }
}
```

### **Spring Boot Integration**

```java
@Configuration
public class CrashAnalyticsConfig {
    
    @Bean
    public CrashReporter crashReporter() {
        return new CrashReporter.Builder()
            .appName("my-spring-app")
            .appVersion("v1.0.0")
            .secretKey("ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490")
            .build();
    }
}

@ControllerAdvice
public class GlobalExceptionHandler {
    
    @Autowired
    private CrashReporter crashReporter;
    
    @ExceptionHandler(Exception.class)
    public ResponseEntity<String> handleException(Exception e, HttpServletRequest request) {
        crashReporter.reportCrash(
            e.getMessage(),
            e.getStackTrace().toString(),
            "error",
            Map.of(
                "endpoint", request.getRequestURI(),
                "method", request.getMethod(),
                "user_agent", request.getHeader("User-Agent")
            )
        );
        
        return ResponseEntity.status(500).body("Internal Server Error");
    }
}
```

## 🦀 Rust SDKs

### **Official Rust Client**

**Cargo.toml:**
```toml
[dependencies]
crash-analytics-api = "1.0.0"
```

**Quick Start:**
```rust
use crash_analytics_api::{CrashReporter, CrashData};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let reporter = CrashReporter::new(
        "my-rust-app".to_string(),
        "v1.0.0".to_string(),
        "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490".to_string(),
    );

    let crash_data = CrashData {
        error_message: "Something went wrong".to_string(),
        severity: "error".to_string(),
        context: serde_json::json!({
            "user_id": "12345"
        }),
        ..Default::default()
    };

    reporter.report_crash(crash_data).await?;
    Ok(())
}
```

## 🐘 PHP SDKs

### **Official PHP Client**

**Composer:**
```bash
composer require crash-analytics/crash-analytics-api
```

**Quick Start:**
```php
<?php

use CrashAnalytics\CrashReporter;

$reporter = new CrashReporter(
    'my-php-app',
    'v1.0.0',
    'ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490'
);

try {
    // Your application logic
    riskyOperation();
} catch (Exception $e) {
    $reporter->reportCrash(
        $e->getMessage(),
        $e->getTraceAsString(),
        'error',
        ['user_id' => '12345']
    );
}
```

### **Laravel Integration**

```php
// config/crash-analytics.php
return [
    'app_name' => env('CRASH_ANALYTICS_APP_NAME', 'my-laravel-app'),
    'app_version' => env('CRASH_ANALYTICS_APP_VERSION', 'v1.0.0'),
    'secret_key' => env('CRASH_ANALYTICS_SECRET_KEY'),
    'enabled' => env('CRASH_ANALYTICS_ENABLED', true),
];

// app/Exceptions/Handler.php
use CrashAnalytics\Facades\CrashAnalytics;

public function report(Throwable $e)
{
    if (config('crash-analytics.enabled')) {
        CrashAnalytics::reportCrash(
            $e->getMessage(),
            $e->getTraceAsString(),
            'error',
            [
                'user_id' => auth()->id(),
                'url' => request()->url(),
                'method' => request()->method(),
            ]
        );
    }

    parent::report($e);
}
```

## 🔧 Development Tools

### **CLI Tool**

**Installation:**
```bash
# Python
pip install crash-analytics-cli

# Node.js
npm install -g crash-analytics-cli

# Go
go install github.com/reshdesu/crash-analytics-api/cli@latest
```

**Usage:**
```bash
# Test your API connection
crash-analytics test --secret-key YOUR_SECRET

# Send a test crash report
crash-analytics report \
  --app-name "test-app" \
  --app-version "v1.0.0" \
  --secret-key YOUR_SECRET \
  --message "Test crash" \
  --severity "info"

# View analytics
crash-analytics analytics --app-name "my-app" --days 7
```

### **VS Code Extension**

The official VS Code extension provides:
- Syntax highlighting for crash report data
- IntelliSense for API endpoints
- Built-in testing tools
- Crash report templates

**Installation:**
1. Open VS Code
2. Go to Extensions (Ctrl+Shift+X)
3. Search for "Crash Analytics API"
4. Click Install

## 📦 Package Managers

### **Python (PyPI)**
```bash
pip install crash-analytics-api
pip install crash-analytics-api[django]  # Django support
pip install crash-analytics-api[flask]   # Flask support
```

### **Node.js (npm)**
```bash
npm install crash-analytics-api
npm install crash-analytics-api/express  # Express middleware
npm install crash-analytics-api/browser  # Browser client
```

### **Go (Go Modules)**
```bash
go get github.com/reshdesu/crash-analytics-api/go
go get github.com/reshdesu/crash-analytics-api/go/gin
```

### **Java (Maven Central)**
```xml
<dependency>
    <groupId>com.crashanalytics</groupId>
    <artifactId>crash-analytics-api</artifactId>
    <version>1.0.0</version>
</dependency>
```

## 🔗 Community Libraries

### **Third-Party Integrations**

- **FastAPI**: `fastapi-crash-analytics`
- **Ruby on Rails**: `crash_analytics_rails`
- **Elixir/Phoenix**: `crash_analytics_phoenix`
- **Kotlin**: `crash-analytics-kotlin`
- **Swift**: `CrashAnalyticsSwift`

### **Contributing**

Want to create a client library for your favorite language? Check out our [Contributing Guide](https://github.com/reshdesu/crash-analytics-api/blob/master/CONTRIBUTING.md) and [API Specification](endpoints.md).

## 🔗 Related Documentation

- **[🔐 Authentication Guide](authentication.md)** - Learn HMAC signature generation
- **[💻 Code Examples](examples.md)** - Working examples in multiple languages
- **[🐱 Oopsie Daisy Integration](oopsie-daisy-integration.md)** - Real-world integration example
- **[📡 API Endpoints](endpoints.md)** - Complete API reference

---

**Need help with a specific SDK?** Check the [Examples](examples.md) section for working code samples, or [open an issue](https://github.com/reshdesu/crash-analytics-api/issues) for support!
