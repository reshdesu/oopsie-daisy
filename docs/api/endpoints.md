# 📡 API Endpoints

**Complete reference for the Crash Analytics API endpoints**

The Crash Analytics API provides a simple, RESTful interface for submitting crash reports and retrieving analytics data. All endpoints use HMAC authentication for security.

## 🔐 Authentication

All API requests require HMAC-SHA256 authentication using the `X-HMAC-Signature` header. See the [Authentication Guide](authentication.md) for implementation details.

**Required Headers:**
```
Content-Type: application/json
X-HMAC-Signature: sha256=<your-hmac-signature>
```

## 📤 Submit Crash Report

### **POST** `/report`

Submit a new crash report to the analytics system.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/report`

**Request Body:**
```json
{
  "app_name": "my-application",
  "app_version": "v1.2.3",
  "crash_type": "error",
  "crash_message": "Database connection failed",
  "crash_timestamp": "2025-01-27T12:00:00Z",
  "platform": "python",
  "hardware_specs": {
    "platform": {
      "system": "Linux",
      "version": "5.15.0-91-generic",
      "machine": "x86_64"
    },
    "cpu": {
      "cores": 8,
      "model": "Intel(R) Core(TM) i7-10700K CPU @ 3.80GHz"
    },
    "memory": {
      "total": 16777216000,
      "available": 8388608000
    }
  },
  "context": {
    "user_id": "anonymous-123",
    "session_id": "session-456",
    "action": "database_query"
  }
}
```

**Required Fields:**
- `app_name` (string): Your application name
- `app_version` (string): Semantic version (e.g., "v1.2.3")
- `crash_type` (string): Severity level ("info", "warning", "error", "critical")
- `crash_message` (string): Description of the crash
- `crash_timestamp` (string): ISO 8601 timestamp with timezone
- `platform` (string): Platform identifier (e.g., "python", "nodejs", "windows")

**Optional Fields:**
- `hardware_specs` (object): System hardware information
- `context` (object): Additional context data
- `stack_trace` (string): Full error stack trace
- `user_id` (string): Anonymous user identifier
- `session_id` (string): Session tracking ID

**Response (Success - 200):**
```json
{
  "success": true,
  "id": "crash-report-12345",
  "timestamp": "2025-01-27T12:00:00.123Z",
  "message": "Crash report submitted successfully"
}
```

**Response (Error - 400):**
```json
{
  "success": false,
  "error": "Invalid crash data",
  "details": [
    "app_version must follow semantic versioning (v1.2.3)",
    "crash_timestamp must be within the last 24 hours"
  ]
}
```

**Response (Error - 401):**
```json
{
  "success": false,
  "error": "Invalid signature",
  "message": "HMAC signature verification failed"
}
```

**Response (Error - 429):**
```json
{
  "success": false,
  "error": "Rate limit exceeded",
  "message": "Too many requests from this IP address",
  "retry_after": 60
}
```

## 📊 Analytics Endpoints

### **GET** `/analytics/summary`

Get a summary of crash analytics for your application.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/analytics/summary`

**Query Parameters:**
- `app_name` (required): Your application name
- `days` (optional): Number of days to analyze (default: 7)
- `platform` (optional): Filter by platform
- `severity` (optional): Filter by crash severity

**Example Request:**
```
GET /analytics/summary?app_name=my-app&days=30&severity=error
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "app_name": "my-app",
    "period": "30 days",
    "total_crashes": 1250,
    "unique_users": 450,
    "crashes_by_severity": {
      "info": 150,
      "warning": 300,
      "error": 650,
      "critical": 150
    },
    "crashes_by_platform": {
      "python": 800,
      "nodejs": 300,
      "windows": 150
    },
    "trend": {
      "daily_average": 41.7,
      "weekly_change": "+12%",
      "peak_day": "2025-01-20"
    }
  }
}
```

### **GET** `/analytics/trends`

Get trend analysis for crash patterns over time.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/analytics/trends`

**Query Parameters:**
- `app_name` (required): Your application name
- `metric` (optional): Metric to analyze ("crashes", "users", "errors") (default: "crashes")
- `interval` (optional): Time interval ("hour", "day", "week") (default: "day")
- `days` (optional): Number of days to analyze (default: 7)

**Example Request:**
```
GET /analytics/trends?app_name=my-app&metric=crashes&interval=hour&days=3
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "app_name": "my-app",
    "metric": "crashes",
    "interval": "hour",
    "period": "3 days",
    "trends": [
      {
        "timestamp": "2025-01-25T00:00:00Z",
        "value": 45,
        "change": "+5%"
      },
      {
        "timestamp": "2025-01-25T01:00:00Z",
        "value": 52,
        "change": "+15%"
      }
    ],
    "summary": {
      "total": 1250,
      "average": 17.4,
      "peak": 52,
      "peak_time": "2025-01-25T01:00:00Z"
    }
  }
}
```

### **GET** `/analytics/hardware`

Get hardware analysis for crash patterns.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/analytics/hardware`

**Query Parameters:**
- `app_name` (required): Your application name
- `days` (optional): Number of days to analyze (default: 7)
- `group_by` (optional): Group by field ("platform", "cpu", "memory") (default: "platform")

**Example Request:**
```
GET /analytics/hardware?app_name=my-app&days=30&group_by=cpu
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "app_name": "my-app",
    "period": "30 days",
    "group_by": "cpu",
    "breakdown": [
      {
        "cpu_cores": 4,
        "crashes": 450,
        "users": 180,
        "crash_rate": 2.5
      },
      {
        "cpu_cores": 8,
        "crashes": 600,
        "users": 200,
        "crash_rate": 3.0
      },
      {
        "cpu_cores": 16,
        "crashes": 200,
        "users": 70,
        "crash_rate": 2.86
      }
    ],
    "insights": [
      "8-core systems show highest crash rate",
      "4-core systems most stable",
      "Memory usage correlates with crash frequency"
    ]
  }
}
```

## 🔍 Search and Filter

### **GET** `/search`

Search crash reports with advanced filtering.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/search`

**Query Parameters:**
- `app_name` (required): Your application name
- `query` (optional): Text search in crash messages
- `severity` (optional): Filter by severity level
- `platform` (optional): Filter by platform
- `start_date` (optional): Start date (ISO 8601)
- `end_date` (optional): End date (ISO 8601)
- `limit` (optional): Maximum results (default: 100, max: 1000)
- `offset` (optional): Pagination offset (default: 0)

**Example Request:**
```
GET /search?app_name=my-app&query=database&severity=error&limit=50
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "query": "database",
    "filters": {
      "severity": "error",
      "limit": 50
    },
    "total_results": 1250,
    "results": [
      {
        "id": "crash-report-12345",
        "app_name": "my-app",
        "app_version": "v1.2.3",
        "crash_type": "error",
        "crash_message": "Database connection timeout",
        "crash_timestamp": "2025-01-27T12:00:00Z",
        "platform": "python",
        "hardware_specs": {...},
        "context": {...}
      }
    ],
    "pagination": {
      "limit": 50,
      "offset": 0,
      "total": 1250,
      "pages": 25
    }
  }
}
```

## 📥 Export Endpoints

### **GET** `/export/csv`

Export crash reports as CSV data.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/export/csv`

**Query Parameters:**
- `app_name` (required): Your application name
- `start_date` (optional): Start date (ISO 8601)
- `end_date` (optional): End date (ISO 8601)
- `severity` (optional): Filter by severity level
- `platform` (optional): Filter by platform

**Example Request:**
```
GET /export/csv?app_name=my-app&start_date=2025-01-01&end_date=2025-01-27
```

**Response (200):**
```
Content-Type: text/csv
Content-Disposition: attachment; filename="crash-reports-2025-01-01-to-2025-01-27.csv"

id,app_name,app_version,crash_type,crash_message,crash_timestamp,platform,hardware_specs,context
crash-report-12345,my-app,v1.2.3,error,Database connection timeout,2025-01-27T12:00:00Z,python,"{""platform"":{""system"":""Linux""}}","{""user_id"":""anonymous-123""}"
```

### **GET** `/export/json`

Export crash reports as JSON data.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/export/json`

**Query Parameters:** Same as CSV export

**Response (200):**
```json
{
  "success": true,
  "export_info": {
    "app_name": "my-app",
    "start_date": "2025-01-01T00:00:00Z",
    "end_date": "2025-01-27T23:59:59Z",
    "total_reports": 1250,
    "exported_at": "2025-01-27T12:00:00Z"
  },
  "data": [
    {
      "id": "crash-report-12345",
      "app_name": "my-app",
      "app_version": "v1.2.3",
      "crash_type": "error",
      "crash_message": "Database connection timeout",
      "crash_timestamp": "2025-01-27T12:00:00Z",
      "platform": "python",
      "hardware_specs": {...},
      "context": {...}
    }
  ]
}
```

## 🏥 Health and Status

### **GET** `/health`

Check API health and status.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/health`

**No authentication required**

**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": "2025-01-27T12:00:00Z",
  "version": "1.1.4",
  "uptime": "99.9%",
  "services": {
    "database": "connected",
    "worker": "running",
    "rate_limiter": "active"
  },
  "metrics": {
    "total_requests": 1250000,
    "requests_per_minute": 45,
    "average_response_time": "85ms"
  }
}
```

### **GET** `/status`

Get detailed system status and metrics.

**Endpoint:** `https://crash-analytics-api.mayuresh-kinare.workers.dev/status`

**No authentication required**

**Response (200):**
```json
{
  "success": true,
  "status": {
    "overall": "operational",
    "last_updated": "2025-01-27T12:00:00Z"
  },
  "components": {
    "api": "operational",
    "database": "operational",
    "authentication": "operational",
    "rate_limiting": "operational"
  },
  "performance": {
    "response_time_p95": "120ms",
    "response_time_p99": "250ms",
    "throughput_rps": 45,
    "error_rate": "0.1%"
  }
}
```

## 📋 Rate Limits

All endpoints are subject to rate limiting:

- **Default limit**: 100 requests per minute per IP address
- **Burst limit**: 200 requests per minute per IP address
- **App-specific limits**: 1000 requests per minute per application

**Rate limit headers:**
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 85
X-RateLimit-Reset: 1643284800
```

## 🚨 Error Codes

| Status Code | Error Type | Description |
|-------------|------------|-------------|
| 400 | Bad Request | Invalid request data or parameters |
| 401 | Unauthorized | Invalid HMAC signature |
| 403 | Forbidden | Rate limit exceeded or blocked IP |
| 404 | Not Found | Endpoint or resource not found |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server-side error |
| 503 | Service Unavailable | Service temporarily unavailable |

## 🔗 Related Documentation

- **[🔐 Authentication Guide](authentication.md)** - Learn how to generate HMAC signatures
- **[💻 Code Examples](examples.md)** - See working examples in multiple languages
- **[🐱 Oopsie Daisy Integration](oopsie-daisy-integration.md)** - Real-world integration example
- **[📊 Analytics Guide](analytics.md)** - Advanced data analysis and insights

---

**Need help with a specific endpoint?** Check the [Examples](examples.md) section for working code samples, or [open an issue](https://github.com/reshdesu/crash-analytics-api/issues) for support!
