# Authentication Guide

**HMAC-SHA256 authentication for the Crash Analytics API**

All requests to the Crash Analytics API must be authenticated using HMAC-SHA256 signatures. This ensures that only authorized applications can submit crash reports and prevents data tampering.

## How HMAC Works

HMAC (Hash-based Message Authentication Code) combines your secret key with the request data to create a unique signature:

1. **Prepare your data** - JSON payload with sorted keys
2. **Generate signature** - HMAC-SHA256 with your secret key
3. **Send request** - Include signature in `X-HMAC-Signature` header

## Implementation Steps

### 1. Prepare Your Data

Your crash data must have keys sorted alphabetically for consistent signatures:

```python
import json

crash_data = {
    "app_name": "my-app",
    "app_version": "v1.2.3",
    "crash_type": "error",
    "crash_message": "Something went wrong",
    "crash_timestamp": "2025-01-27T12:00:00Z",
    "platform": "python"
}

# Sort keys alphabetically
sorted_data = dict(sorted(crash_data.items()))
data_string = json.dumps(sorted_data, separators=(',', ':'))
```

### 2. Generate HMAC Signature

Use your secret key to create the signature:

```python
import hmac
import hashlib

# Your secret key (keep this secure!)
secret_key = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"

# Generate HMAC signature
signature = hmac.new(
    secret_key.encode('utf-8'),
    data_string.encode('utf-8'),
    hashlib.sha256
).hexdigest()

# Add the required prefix
hmac_header = f"sha256={signature}"
```

### 3. Send Your Request

Include the signature in the `X-HMAC-Signature` header:

```python
import requests

headers = {
    "Content-Type": "application/json",
    "X-HMAC-Signature": hmac_header
}

response = requests.post(
    "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
    data=data_string,  # Send the exact string used for signature
    headers=headers
)
```

## Critical Requirements

### Key Sorting
Keys must be sorted alphabetically for consistent signatures:

```python
# Correct - keys sorted alphabetically
{"app_name": "my-app", "app_version": "v1.0.0", "crash_type": "error"}

# Incorrect - keys not sorted
{"crash_type": "error", "app_name": "my-app", "app_version": "v1.0.0"}
```

### Send Raw Data
Send the exact JSON string used for signature generation:

```python
# Correct - send the exact string
requests.post(url, data=data_string, headers=headers)

# Incorrect - re-serializes the data
requests.post(url, json=crash_data, headers=headers)
```

### Signature Format
Always include the `sha256=` prefix:

```python
# Correct
"sha256=a1b2c3d4e5f6..."

# Incorrect
"a1b2c3d4e5f6..."
```

## Language Examples

### Python
```python
import requests
import hmac
import hashlib
import json

def send_crash_report(crash_data, secret_key):
    # Sort keys and serialize
    sorted_data = dict(sorted(crash_data.items()))
    data_string = json.dumps(sorted_data, separators=(',', ':'))
    
    # Generate signature
    signature = hmac.new(
        secret_key.encode('utf-8'),
        data_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    # Send request
    headers = {
        "Content-Type": "application/json",
        "X-HMAC-Signature": f"sha256={signature}"
    }
    
    response = requests.post(
        "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
        data=data_string,
        headers=headers
    )
    
    return response.json()
```

### JavaScript/Node.js
```javascript
const crypto = require('crypto');
const axios = require('axios');

function sendCrashReport(crashData, secretKey) {
    // Sort keys and serialize
    const sortedData = Object.keys(crashData)
        .sort()
        .reduce((obj, key) => {
            obj[key] = crashData[key];
            return obj;
        }, {});
    
    const dataString = JSON.stringify(sortedData);
    
    // Generate signature
    const signature = crypto
        .createHmac('sha256', secretKey)
        .update(dataString)
        .digest('hex');
    
    // Send request
    const headers = {
        'Content-Type': 'application/json',
        'X-HMAC-Signature': `sha256=${signature}`
    };
    
    return axios.post(
        'https://crash-analytics-api.mayuresh-kinare.workers.dev/report',
        dataString,
        { headers }
    );
}
```

### cURL
```bash
#!/bin/bash

# Your secret key
SECRET_KEY="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"

# Crash data (keys must be sorted alphabetically)
CRASH_DATA='{"app_name":"my-app","app_version":"v1.0.0","crash_type":"error","crash_message":"Test crash","crash_timestamp":"2025-01-27T12:00:00Z","platform":"bash"}'

# Generate HMAC signature
SIGNATURE=$(echo -n "$CRASH_DATA" | openssl dgst -sha256 -hmac "$SECRET_KEY" | cut -d' ' -f2)

# Send request
curl -X POST \
  "https://crash-analytics-api.mayuresh-kinare.workers.dev/report" \
  -H "Content-Type: application/json" \
  -H "X-HMAC-Signature: sha256=$SIGNATURE" \
  -d "$CRASH_DATA"
```

### Go
```go
package main

import (
    "crypto/hmac"
    "crypto/sha256"
    "encoding/hex"
    "encoding/json"
    "fmt"
    "net/http"
    "sort"
)

func sendCrashReport(crashData map[string]interface{}, secretKey string) error {
    // Sort keys
    keys := make([]string, 0, len(crashData))
    for k := range crashData {
        keys = append(keys, k)
    }
    sort.Strings(keys)
    
    // Create sorted data
    sortedData := make(map[string]interface{})
    for _, k := range keys {
        sortedData[k] = crashData[k]
    }
    
    // Serialize
    dataBytes, err := json.Marshal(sortedData)
    if err != nil {
        return err
    }
    
    // Generate signature
    h := hmac.New(sha256.New, []byte(secretKey))
    h.Write(dataBytes)
    signature := hex.EncodeToString(h.Sum(nil))
    
    // Send request
    req, err := http.NewRequest("POST", 
        "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
        bytes.NewReader(dataBytes))
    if err != nil {
        return err
    }
    
    req.Header.Set("Content-Type", "application/json")
    req.Header.Set("X-HMAC-Signature", "sha256="+signature)
    
    client := &http.Client{}
    resp, err := client.Do(req)
    if err != nil {
        return err
    }
    defer resp.Body.Close()
    
    return nil
}
```

## Troubleshooting Common Errors

### "Invalid signature" Error

This usually means the signature doesn't match the data being sent:

**Common causes:**
- Keys not sorted alphabetically
- Using `json=` instead of `data=` in requests
- Different JSON serialization (spaces, formatting)
- Missing `sha256=` prefix

**Debug steps:**
1. Verify key sorting
2. Check the exact string being signed
3. Ensure you're sending the same string
4. Verify signature format

### "Missing required fields" Error

Check that all required fields are present and properly formatted:

```python
required_fields = [
    "app_name",
    "app_version",  # Must start with 'v'
    "crash_type",
    "crash_message",
    "crash_timestamp",  # Must be recent (within 24 hours)
    "platform"
]
```

## Security Best Practices

### Keep Your Secret Secure
- Never commit secrets to version control
- Use environment variables or secure secret management
- Rotate secrets regularly
- Limit access to your secret key

### Validate Input Data
- Sanitize crash data before sending
- Remove sensitive information (passwords, tokens)
- Validate data types and formats
- Set reasonable limits on data size

### Monitor Usage
- Track API usage patterns
- Set up alerts for unusual activity
- Monitor for signature failures
- Log authentication attempts

## Testing Your Implementation

Use our test endpoint to verify your HMAC implementation:

```python
# Test with minimal data
test_data = {
    "app_name": "test-app",
    "app_version": "v1.0.0",
    "crash_type": "info",
    "crash_message": "Test crash report",
    "crash_timestamp": "2025-01-27T12:00:00Z",
    "platform": "python"
}

# Generate and send test request
response = send_crash_report(test_data, your_secret_key)
print(f"Test result: {response}")
```

## Related Documentation

- [API Overview](index.md) - Complete API documentation
- [Code Examples](examples.md) - Working examples in multiple languages
- [Best Practices](best-practices.md) - Security and integration guidelines
- [Oopsie Daisy Integration](oopsie-daisy-integration.md) - Real-world example

---

**Need help with authentication?** Check the [Examples](examples.md) section for working code samples, or [open an issue](https://github.com/reshdesu/crash-analytics-api/issues) for support!
