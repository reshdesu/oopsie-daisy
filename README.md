# 🐱 Oopsie Daisy - Professional File Recovery Tool

**A powerful, cross-platform file recovery application with adorable kitten theme and advanced GPU acceleration.**

[![Build Status](https://github.com/reshdesu/oopsie-daisy/actions/workflows/build-releases.yml/badge.svg)](https://github.com/reshdesu/oopsie-daisy/actions)
[![Test Coverage](https://github.com/reshdesu/oopsie-daisy/actions/workflows/test-coverage.yml/badge.svg)](https://github.com/reshdesu/oopsie-daisy/actions)
[![Release](https://img.shields.io/github/v/release/reshdesu/oopsie-daisy)](https://github.com/reshdesu/oopsie-daisy/releases)

![Oopsie Daisy Screenshot](https://user-images.githubusercontent.com/placeholder/oopsie-daisy-screenshot.png)

## ✨ What Makes This Special?

Unlike intimidating recovery tools, **Oopsie Daisy makes file recovery accessible to everyone** while providing professional-grade features under the hood.

- 🎯 **Point-and-click simplicity** - No technical knowledge required
- 🚀 **GPU acceleration** - Uses NVIDIA, AMD, Intel GPUs for faster scanning  
- 🌍 **Cross-platform** - Windows, macOS, Linux native support
- 🐱 **Stress-free design** - Cute interface makes recovery less stressful
- 🔒 **Privacy-first** - Everything runs locally, no data leaves your computer

## 🚀 Quick Start

### Download & Run
1. **[Download latest release](https://github.com/reshdesu/oopsie-daisy/releases)** for your platform
2. **Windows**: Run `OopsieDaisy.exe` (click "More info" → "Run anyway" if Windows warns)
3. **macOS**: Run `OopsieDaisy-macOS` (allow in Security settings if needed)  
4. **Linux**: Make executable with `chmod +x OopsieDaisy-Linux` then run

### Using the App
1. **Select drive** to scan for deleted files
2. **Choose scan mode** (Quick or Deep recovery)
3. **Wait for scan** while watching real-time hardware stats
4. **Preview and select** files to recover
5. **Choose destination** and recover your files! 🎉

## 📚 Complete Documentation

For detailed guides, troubleshooting, and technical information:

**Quick Links:**
- **[Installation Guide](docs/Installation.md)** - Detailed setup for all platforms
- **[Windows SmartScreen Help](docs/Windows-SmartScreen.md)** - Why Windows shows warnings & how to bypass
- **[Testing Documentation](docs/Testing.md)** - Our comprehensive testing approach
- **[Community Testing](docs/Community-Testing.md)** - Help test on different systems

## 🛠️ For Developers

```bash
git clone https://github.com/reshdesu/oopsie-daisy.git
cd oopsie-daisy
uv sync --extra test --extra gpu
uv run oopsie-daisy
```

**Developer Resources:**
- **[CI/CD Process](docs/CI-CD-Process.md)** - Build and release workflow
- **[Testing Documentation](docs/Testing.md)** - Comprehensive testing approach
- **[Community Testing](docs/Community-Testing.md)** - Help expand our testing coverage

## 🧪 Testing & Quality Assurance

### **Comprehensive Testing Strategy**

We maintain high code quality through a multi-layered testing approach:

#### **1. Standard Python Tests (Every Commit)**
- **Unit Tests**: Core functionality, edge cases, error handling
- **Integration Tests**: Crash reporting, API communication, hardware specs
- **Mocked API Tests**: Crash reporting without external dependencies
- **Hardware Collection Tests**: System information gathering
- **HMAC Authentication Tests**: Security signature validation

#### **2. Build Pipeline Tests (Release Builds)**
- **Executable Validation**: Verify built apps launch without crashing
- **Cross-Platform Testing**: Windows, macOS, Linux compatibility
- **Package Format Testing**: .exe, .dmg, .AppImage validation

#### **3. Release Quality Gates**
```yaml
create-release:
  needs: [run-tests, build-windows, build-macos, build-linux]
  # Release CANNOT be created until ALL tests pass
```

### **How Testing Protects Releases**

**Safety Chain:**
```
Commit → Tests Run → Tests Must Pass → Builds Can Start → Release Can Be Created
   ↓           ↓           ↓              ↓              ↓
  Any      Standard    Gate: Fail     Gate: Tests     Gate: All
Commit    Python      = No Build      Must Pass       Must Pass
         Tests Run
```

**What This Means:**
- ✅ **Every release is guaranteed to have passed all tests**
- ✅ **No broken code can be released**
- ✅ **Tests run on every commit** (immediate feedback)
- ✅ **Tests must pass before any release** (quality gate)

### **Running Tests Locally**

```bash
# Run all tests
uv run pytest

# Run specific test categories
uv run pytest tests/test_crash_reporting_integration.py -v
uv run pytest tests/test_gui_functionality.py -v

# Run with coverage
uv run pytest --cov=src/oopsie_daisy --cov-report=html
```

### **Test Categories**

- **`test_minimal.py`**: Basic functionality tests
- **`test_gui_functionality.py`**: User interface tests
- **`test_crash_reporting_integration.py`**: Crash reporting system tests
- **`test_gui_visual.py`**: Visual appearance tests

## 🚀 Release Process

### **Automated Release Workflow**

1. **Create Git Tag**: `git tag v3.1.5 && git push origin v3.1.5`
2. **Tests Run Automatically**: All standard Python tests execute
3. **Quality Gate**: Release only proceeds if ALL tests pass
4. **Cross-Platform Builds**: Windows (.exe), macOS (.dmg), Linux (.AppImage)
5. **Package Validation**: Verify all built packages work correctly
6. **Release Creation**: GitHub release with proper file extensions

### **Release Artifacts**

- **Windows**: `OopsieDaisy.exe` - Standard Windows executable
- **macOS**: `OopsieDaisy-macOS.dmg` - Disk image with .app bundle
- **Linux**: `OopsieDaisy-Linux-x86_64.AppImage` - Universal Linux package

### **Version Management**

- **Automatic Version Detection**: From `pyproject.toml`, git tags, or environment
- **Semantic Versioning**: All versions follow `v1.2.3` format
- **Crash Reporting Integration**: Built-in crash analytics with HMAC security

## 🔒 Privacy & Security

- ✅ **Local processing only** - No internet connections required
- ✅ **Open source** - All code visible and auditable  
- ✅ **Non-destructive** - Creates copies, never modifies originals
- ✅ **Community tested** - Transparent development and testing

## 🤝 Community

- 🐛 **[Report Issues](https://github.com/reshdesu/oopsie-daisy/issues)** - Bug reports and feature requests
- 💬 **[Discussions](https://github.com/reshdesu/oopsie-daisy/discussions)** - Questions and community support
- 🧪 **[Community Testing](docs/Community-Testing.md)** - Help test on different systems

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

**Made with 💖, powered by 🐱 virtual kittens, and lots of ✨ twinkling stars!**

*Oopsie Daisy - Because losing files doesn't have to ruin your day!* 🌈