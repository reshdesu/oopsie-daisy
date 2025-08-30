# 🚀 Crash Analytics API Documentation

**Universal crash reporting service powering Oopsie Daisy and your applications**

Welcome to the comprehensive documentation for the [Crash Analytics API](https://github.com/reshdesu/crash-analytics-api) - a production-ready, secure crash reporting service that Oopsie Daisy uses to collect and analyze crash data.

## 🌟 What is the Crash Analytics API?

The **Crash Analytics API** is a universal crash reporting service built on Cloudflare Workers and Supabase that provides:

- **🔐 Secure HMAC authentication** for API requests
- **📊 Real-time crash analytics** and monitoring
- **🌍 Global edge deployment** for low-latency access
- **💾 Automatic database management** with Supabase
- **📱 Multi-language client libraries** (Python, JavaScript, Go)
- **🛡️ Privacy-focused** data collection

## 🐱 Oopsie Daisy Integration

**Oopsie Daisy** is a real-world example of how to integrate with the Crash Analytics API. Our application automatically:

- Collects hardware specifications and system information
- Generates secure HMAC signatures for API requests
- Sends crash reports in real-time
- Falls back to local storage when offline
- Provides comprehensive crash analytics

## 🚀 Quick Start

### **1. Get Your Credentials**
```bash
# API Endpoint
https://crash-analytics-api.mayuresh-kinare.workers.dev/report

# HMAC Secret (for Oopsie Daisy integration)
ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490
```

### **2. Choose Your Integration Path**

- **[🐱 Oopsie Daisy Integration](oopsie-daisy-integration.md)** - Use our pre-configured service
- **[🔐 Authentication Guide](authentication.md)** - Learn HMAC security
- **[📡 API Endpoints](endpoints.md)** - Complete API reference
- **[💻 Code Examples](examples.md)** - Ready-to-use snippets
- **[📚 SDKs & Libraries](sdks.md)** - Client libraries and tools

### **3. Test Your Integration**
```python
import requests
import hmac
import hashlib
import json

# Your crash data
crash_data = {
    "app_name": "my-app",
    "app_version": "v1.0.0",
    "crash_type": "error",
    "crash_message": "Test crash report",
    "crash_timestamp": "2025-01-27T12:00:00Z",
    "platform": "python"
}

# Generate HMAC signature
data_string = json.dumps(crash_data, sort_keys=True)
signature = hmac.new(
    "ed61a02c6c60488e5c54b3f9a6aacc11b4fa3f60fed38f0134310cc333237490".encode(),
    data_string.encode(),
    hashlib.sha256
).hexdigest()

# Send request
response = requests.post(
    "https://crash-analytics-api.mayuresh-kinare.workers.dev/report",
    data=data_string,
    headers={
        "Content-Type": "application/json",
        "X-HMAC-Signature": f"sha256={signature}"
    }
)

print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
```

## 🔑 Key Features

### **Security & Privacy**
- **HMAC-SHA256 authentication** prevents unauthorized access
- **Anonymous data collection** - no personal information stored
- **Rate limiting** protects against abuse
- **Data validation** ensures data quality

### **Reliability**
- **Global edge deployment** via Cloudflare Workers
- **Automatic failover** to local storage
- **Real-time processing** and analytics
- **99.9% uptime** guarantee

### **Analytics & Monitoring**
- **Live dashboard** for crash insights
- **SQL queries** for custom analysis
- **Export capabilities** (CSV, JSON)
- **Real-time alerts** and notifications

## 📊 What Gets Collected

### **Required Data**
- Application name and version
- Crash type and message
- Platform and timestamp
- Hardware specifications

### **Optional Data**
- Stack traces and context
- User session information
- Custom metadata
- Performance metrics

### **Privacy Features**
- **No personal data** collected
- **IP addresses hashed** for anonymity
- **GDPR compliant** data handling
- **User consent** support

## 🛠️ Supported Platforms

- **🖥️ Desktop**: Windows, macOS, Linux
- **📱 Mobile**: iOS, Android
- **🌐 Web**: JavaScript, Node.js
- **🐍 Backend**: Python, Go, Java, C#
- **☁️ Cloud**: AWS Lambda, Azure Functions, Google Cloud

## 📚 Documentation Sections

### **Getting Started**
- **[🐱 Oopsie Daisy Integration](oopsie-daisy-integration.md)** - Real-world integration example
- **[🔐 Authentication Guide](authentication.md)** - HMAC security implementation
- **[📡 API Endpoints](endpoints.md)** - Complete API reference

### **Development**
- **[💻 Code Examples](examples.md)** - Language-specific examples
- **[📚 SDKs & Libraries](sdks.md)** - Client libraries and tools
- **[🔧 Best Practices](best-practices.md)** - Integration guidelines

### **Operations**
- **[📊 Analytics & Queries](analytics.md)** - Data analysis and insights
- **[🚨 Error Handling](errors.md)** - Troubleshooting and debugging
- **[📈 Monitoring](monitoring.md)** - Health checks and alerts

## 🌟 Why Choose This API?

### **For Developers**
- **Zero setup** - Just add your HMAC secret
- **Multiple languages** - Works with your tech stack
- **Comprehensive docs** - Everything you need to know
- **Active support** - Community and direct help

### **For Applications**
- **Production ready** - Used by Oopsie Daisy in production
- **Scalable** - Handles millions of crash reports
- **Reliable** - Built on proven cloud infrastructure
- **Secure** - Enterprise-grade security features

## 🆘 Getting Help

- **📖 Documentation**: Comprehensive guides and examples
- **🐛 Issues**: [Report problems on GitHub](https://github.com/reshdesu/crash-analytics-api/issues)
- **💬 Discussions**: [Join the community](https://github.com/reshdesu/crash-analytics-api/discussions)
- **📧 Direct Support**: [Contact the team](mailto:mayuresh.kinare@gmail.com)

---

**Ready to get started?** Check out the [Oopsie Daisy Integration Guide](oopsie-daisy-integration.md) to see how we've implemented crash reporting, or jump straight to the [Authentication Guide](authentication.md) to learn how to secure your API calls!
