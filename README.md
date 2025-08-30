# 🐱 Oopsie Daisy

**A powerful Python application with integrated crash reporting and hardware monitoring**

Oopsie Daisy is a feature-rich Python application that demonstrates best practices for crash reporting, hardware monitoring, and cross-platform deployment. Built with modern Python technologies and integrated with the [Crash Analytics API](https://github.com/reshdesu/crash-analytics-api) for comprehensive error tracking.

## ✨ Features

- **🔍 Hardware Monitoring**: Real-time CPU, memory, and disk usage tracking
- **🚨 Crash Reporting**: Automatic crash detection and reporting to analytics service
- **🌍 Cross-Platform**: Works on Windows, macOS, and Linux
- **📊 Analytics Dashboard**: View crash reports and system insights
- **🔐 Secure**: HMAC-authenticated API communication
- **📱 Modern UI**: Qt-based graphical interface
- **⚡ Performance**: Optimized for real-time monitoring

## 🚀 Quick Start

### **Installation**

```bash
# Clone the repository
git clone https://github.com/your-username/oopsie-daisy.git
cd oopsie-daisy

# Install dependencies
uv sync

# Run the application
uv run python -m oopsie_daisy
```

### **Command Line Options**

```bash
# Basic run
python -m oopsie_daisy

# Test crash reporting
python -m oopsie_daisy --crash-test

# Run with specific configuration
python -m oopsie_daisy --config custom_config.py
```

## 📚 Documentation

### **User Documentation**
- **[Installation Guide](docs/Installation.md)** - Setup and installation instructions
- **[Testing Guide](docs/Testing.md)** - How to test the application
- **[Community Testing](docs/Community-Testing.md)** - Community testing guidelines

### **Developer Documentation**
- **[Development Guide](docs/Development.md)** - Development setup and workflow
- **[Release Process](docs/Release-Process.md)** - How releases are created and published
- **[CI/CD Process](docs/CI-CD-Process.md)** - Continuous integration and deployment

### **API Documentation**
Oopsie Daisy integrates with the [Crash Analytics API](https://github.com/reshdesu/crash-analytics-api) for crash reporting. Comprehensive API documentation is available:

- **[🚀 API Overview](docs/api/index.md)** - Complete API documentation and quick start
- **[🐱 Oopsie Daisy Integration](docs/api/oopsie-daisy-integration.md)** - How to integrate with our crash reporting system
- **[🔐 Authentication Guide](docs/api/authentication.md)** - HMAC security implementation
- **[📡 API Endpoints](docs/api/endpoints.md)** - Complete API reference
- **[💻 Code Examples](docs/api/examples.md)** - Working examples in multiple languages
- **[📚 SDKs & Libraries](docs/api/sdks.md)** - Client libraries and tools
- **[🔧 Best Practices](docs/api/best-practices.md)** - Integration guidelines and best practices

## 🏗️ Architecture

```
oopsie_daisy/
├── src/oopsie_daisy/
│   ├── app.py                 # Main application logic
│   ├── crash_reporter.py      # Crash reporting system
│   ├── crash_config.py        # Configuration management
│   ├── hardware_monitor_qt.py # Qt-based hardware monitor
│   ├── recovery_wizard.py     # Recovery and troubleshooting
│   └── version.py            # Version detection
├── tests/                     # Test suite
├── docs/                      # Documentation
└── .github/workflows/         # CI/CD automation
```

## 🔧 Development

### **Prerequisites**
- Python 3.8+
- uv (Python package manager)
- Qt development libraries (for GUI)

### **Setup Development Environment**
```bash
# Clone and setup
git clone https://github.com/your-username/oopsie-daisy.git
cd oopsie-daisy

# Install dependencies
uv sync

# Install development dependencies
uv pip install pytest pytest-qt pytest-mock

# Run tests
uv run pytest

# Run with development mode
uv run python -m oopsie_daisy --dev
```

### **Building**
```bash
# Build for current platform
uv run python build.py

# Build for distribution
uv run python -m PyInstaller oopsie_daisy.spec
```

## 🚀 Deployment

### **Release Process**
Releases are automatically built and published via GitHub Actions:

1. **Tag Creation**: Create a git tag (e.g., `v1.2.3`)
2. **Automated Build**: GitHub Actions builds for all platforms
3. **Artifact Creation**: Generates platform-specific packages
4. **Release Publishing**: Automatically published to GitHub Releases

### **Supported Platforms**
- **Windows**: `.exe` executable
- **macOS**: `.dmg` with `.app` bundle
- **Linux**: `.AppImage` (universal format)

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### **Development Workflow**
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

### **Testing**
```bash
# Run all tests
uv run pytest

# Run specific test categories
uv run pytest -m "not gui"  # Skip GUI tests
uv run pytest -m "crash"    # Crash reporting tests only
uv run pytest -m "hardware" # Hardware monitoring tests only
```

## 📊 Crash Analytics

Oopsie Daisy includes a comprehensive crash reporting system that:

- **Automatically detects** application crashes and errors
- **Collects hardware information** for debugging
- **Sends secure reports** to the Crash Analytics API
- **Provides fallback storage** when offline
- **Integrates seamlessly** with the application lifecycle

### **Crash Report Data**
- Application name and version
- Error messages and stack traces
- Hardware specifications
- System context and metadata
- Timestamp and severity information

### **Privacy Features**
- **No personal data** collected
- **Anonymous reporting** by default
- **GDPR compliant** data handling
- **User consent** support

## 🔗 Related Projects

- **[Crash Analytics API](https://github.com/reshdesu/crash-analytics-api)** - Universal crash reporting service
- **[Hardware Monitor](https://github.com/your-username/hardware-monitor)** - System monitoring library
- **[Recovery Wizard](https://github.com/your-username/recovery-wizard)** - Application recovery tools

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **📖 Documentation**: Check the [docs/](docs/) directory
- **🐛 Issues**: [Report problems on GitHub](https://github.com/your-username/oopsie-daisy/issues)
- **💬 Discussions**: [Join the community](https://github.com/your-username/oopsie-daisy/discussions)
- **📧 Direct Support**: [Contact the team](mailto:your-email@example.com)

---

**Built with ❤️ and ☕ by the Oopsie Daisy team**

*Making applications more reliable, one crash report at a time.*