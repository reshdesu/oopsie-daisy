# 🔐 Authentication

The Crash Analytics API uses **HMAC-SHA256** signature verification to ensure secure and authenticated communication.

## 🔑 How It Works

### **1. HMAC Signature Generation**
Every API request must include an `X-HMAC-Signature` header containing a cryptographic signature of the request data.

### **2. Security Benefits**
- **Data Integrity**: Ensures the request hasn't been tampered with
- **Authentication**: Verifies the request comes from an authorized source
- **Replay Protection**: Prevents unauthorized reuse of requests

## 📝 Implementation Steps

### **Step 1: Prepare Your Data**
```python
import json

# Your crash report data
crash_data = {
    "app_name": "my-app",
    "app_version": "v1.0.0",
    "crash_type": "error",
    "crash_message": "Something went wrong",
    "crash_timestamp": "2025-08-30T21:30:00Z",
    "platform": "python",
    "hardware_specs": "Test environment"
}

# Convert to JSON string with sorted keys (IMPORTANT!)
data_string = json.dumps(crash_data, sort_keys=True)
```

### **Step 2: Generate HMAC Signature**
```python
import hmac
import hashlib

# Your secret key (keep this secure!)
secret_key = "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"

# Generate HMAC-SHA256 signature
signature = hmac.new(
    secret_key.encode('utf-8'),
    data_string.encode('utf-8'),
    hashlib.sha256
).hexdigest()

# Format for header (include 'sha256=' prefix)
hmac_header = f"sha256={signature}"
```

### **Step 3: Send Request with Signature**
```python
import requests

headers = {
    "Content-Type": "application/json",
    "X-HMAC-Signature": hmac_header
}

response = requests.post(
    "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
    data=data_string,  # Send raw JSON string, not parsed data
    headers=headers
)
```

## ⚠️ Critical Requirements

### **1. Sort JSON Keys**
The JSON must be serialized with **sorted keys** to ensure consistent signatures:

```python
# ✅ CORRECT - Sorted keys
data_string = json.dumps(crash_data, sort_keys=True)

# ❌ WRONG - Unsorted keys may produce different signatures
data_string = json.dumps(crash_data)
```

### **2. Send Raw Data**
Send the **exact JSON string** used for signature generation:

```python
# ✅ CORRECT - Send raw data string
response = requests.post(url, data=data_string, headers=headers)

# ❌ WRONG - Don't use json= parameter
response = requests.post(url, json=crash_data, headers=headers)
```

### **3. Include sha256= Prefix**
The signature header must include the `sha256=` prefix:

```python
# ✅ CORRECT
headers["X-HMAC-Signature"] = f"sha256={signature}"

# ❌ WRONG
headers["X-HMAC-Signature"] = signature
```

## 🌍 Language Examples

### **Python**
```python
import requests
import hmac
import hashlib
import json

def send_crash_report(crash_data, secret_key, api_url):
    # Sort keys and serialize
    data_string = json.dumps(crash_data, sort_keys=True)
    
    # Generate signature
    signature = hmac.new(
        secret_key.encode('utf-8'),
        data_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    
    # Prepare headers
    headers = {
        "Content-Type": "application/json",
        "X-HMAC-Signature": f"sha256={signature}"
    }
    
    # Send request
    response = requests.post(api_url, data=data_string, headers=headers)
    return response
```

### **JavaScript/Node.js**
```javascript
const crypto = require('crypto');
const axios = require('axios');

function sendCrashReport(crashData, secretKey, apiUrl) {
    // Sort keys and serialize
    const dataString = JSON.stringify(crashData, Object.keys(crashData).sort());
    
    // Generate signature
    const signature = crypto
        .createHmac('sha256', secretKey)
        .update(dataString)
        .digest('hex');
    
    // Prepare headers
    const headers = {
        'Content-Type': 'application/json',
        'X-HMAC-Signature': `sha256=${signature}`
    };
    
    // Send request
    return axios.post(apiUrl, dataString, { headers });
}
```

### **cURL**
```bash
#!/bin/bash

# Your data
CRASH_DATA='{"app_name":"my-app","app_version":"v1.0.0","crash_type":"error","crash_message":"Test","crash_timestamp":"2025-08-30T21:30:00Z","platform":"bash","hardware_specs":"test"}'

# Your secret
SECRET="ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490"

# Generate signature
SIGNATURE=$(echo -n "$CRASH_DATA" | openssl dgst -sha256 -hmac "$SECRET" | cut -d' ' -f2)

# Send request
curl -X POST \
  "https://crash-analytics-api.mayuresh-kinare.workers.dev/report" \
  -H "Content-Type: application/json" \
  -H "X-HMAC-Signature: sha256=$SIGNATURE" \
  -d "$CRASH_DATA"
```

### **Go**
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
    "strings"
)

func sendCrashReport(crashData map[string]interface{}, secretKey, apiURL string) error {
    // Sort keys and serialize
    keys := make([]string, 0, len(crashData))
    for k := range crashData {
        keys = append(keys, k)
    }
    sort.Strings(keys)
    
    sortedData := make(map[string]interface{})
    for _, k := range keys {
        sortedData[k] = crashData[k]
    }
    
    dataBytes, err := json.Marshal(sortedData)
    if err != nil {
        return err
    }
    
    // Generate signature
    h := hmac.New(sha256.New, []byte(secretKey))
    h.Write(dataBytes)
    signature := hex.EncodeToString(h.Sum(nil))
    
    // Prepare request
    req, err := http.NewRequest("POST", apiURL, strings.NewReader(string(dataBytes)))
    if err != nil {
        return err
    }
    
    req.Header.Set("Content-Type", "application/json")
    req.Header.Set("X-HMAC-Signature", "sha256="+signature)
    
    // Send request
    client := &http.Client{}
    resp, err := client.Do(req)
    if err != nil {
        return err
    }
    defer resp.Body.Close()
    
    return nil
}
```

## 🔍 Troubleshooting

### **Common Authentication Errors**

#### **"Invalid signature" Error**
- ✅ Check that JSON keys are sorted
- ✅ Verify you're sending raw data, not parsed JSON
- ✅ Ensure the `sha256=` prefix is included
- ✅ Confirm the secret key is correct

#### **"Missing signature" Error**
- ✅ Include `X-HMAC-Signature` header
- ✅ Check header name spelling (case-sensitive)

#### **"Signature format invalid" Error**
- ✅ Ensure signature is 64 characters (32 bytes hex)
- ✅ Include `sha256=` prefix in header value

### **Debug Steps**
1. **Log the data string** used for signature generation
2. **Verify the signature** matches what you're sending
3. **Check request headers** in your HTTP client
4. **Compare with working examples** above

## 🛡️ Security Best Practices

### **1. Keep Your Secret Secure**
- Never commit secrets to version control
- Use environment variables or secure storage
- Rotate secrets periodically
- Limit access to secret keys

### **2. Validate Input Data**
- Sanitize all input before sending
- Don't include sensitive user information
- Validate data types and formats
- Set reasonable size limits

### **3. Monitor Usage**
- Track API call patterns
- Set up alerts for unusual activity
- Monitor rate limiting responses
- Log authentication failures

---

**Need help with authentication?** Check the [Examples](examples.md) section for more code samples, or [open an issue](https://github.com/reshdesu/crash-analytics-api/issues) for support!
