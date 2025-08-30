# 🛠️ Development Guide

This document provides information for developers and contributors working on Oopsie Daisy.

## 🚀 Getting Started

### **Prerequisites**
- Python 3.12+
- `uv` package manager
- Git

### **Setup Development Environment**
```bash
# Clone the repository
git clone https://github.com/reshdesu/oopsie-daisy.git
cd oopsie-daisy

# Create virtual environment and install dependencies
uv sync --extra test --extra gpu

# Activate virtual environment
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate     # Windows

# Verify installation
uv run python -m oopsie_daisy --test
```

## 🏗️ Project Structure

```
oopsie-daisy/
├── src/oopsie_daisy/           # Main application source
│   ├── __init__.py             # Application entry point
│   ├── app.py                  # Main application logic
│   ├── crash_reporter.py       # Crash reporting system
│   ├── crash_config.py         # Crash reporting configuration
│   ├── version.py              # Version detection
│   └── ...                     # Other modules
├── tests/                      # Test suite
├── docs/                       # Documentation
├── .github/workflows/          # CI/CD workflows
├── pyproject.toml              # Project configuration
└── README.md                   # User documentation
```

## 🧪 Testing

### **Running Tests**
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

For detailed testing information, see [Testing.md](Testing.md).

## 🔧 Development Workflow

### **1. Feature Development**
```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes and test
uv run pytest

# Commit changes
git add .
git commit -m "Add new feature: description"

# Push and create pull request
git push origin feature/new-feature
```

### **2. Bug Fixes**
```bash
# Create bug fix branch
git checkout -b fix/bug-description

# Fix the issue and add tests
uv run pytest

# Commit fix
git add .
git commit -m "Fix bug: description"

# Push and create pull request
git push origin fix/bug-description
```

### **3. Testing Changes**
```bash
# Run tests before committing
uv run pytest

# Run specific tests related to your changes
uv run pytest tests/test_related_module.py -v

# Check code coverage
uv run pytest --cov=src/oopsie_daisy --cov-report=term-missing
```

## 📦 Building and Packaging

### **Local Build**
```bash
# Install PyInstaller
uv pip install pyinstaller

# Build for current platform
uv run python -m PyInstaller oopsie_daisy.spec

# Test built executable
./dist/OopsieDaisy  # Linux/macOS
# or
.\dist\OopsieDaisy.exe  # Windows
```

### **Cross-Platform Builds**
Cross-platform builds are handled automatically by GitHub Actions when you create a release tag:

```bash
# Create and push a new version tag
git tag v3.1.5
git push origin v3.1.5
```

This triggers the automated build process for Windows, macOS, and Linux.

## 🔍 Code Quality

### **Code Style**
- Follow PEP 8 Python style guidelines
- Use type hints where appropriate
- Include docstrings for all public functions and classes
- Keep functions focused and single-purpose

### **Testing Requirements**
- All new features must include tests
- Bug fixes must include regression tests
- Maintain >90% code coverage
- Tests should be fast and reliable

### **Documentation**
- Update relevant documentation when adding features
- Include examples in docstrings
- Keep README.md user-focused
- Technical details go in docs/ directory

## 🚀 Release Process

### **Creating a Release**
1. **Ensure Tests Pass**: All tests must pass before release
2. **Update Version**: Update version in `pyproject.toml` if needed
3. **Create Tag**: `git tag v3.1.5 && git push origin v3.1.5`
4. **Monitor Build**: Check GitHub Actions for build progress
5. **Verify Release**: Check generated release artifacts

### **Release Artifacts**
- **Windows**: `OopsieDaisy.exe`
- **macOS**: `OopsieDaisy-macOS.dmg`
- **Linux**: `OopsieDaisy-Linux-x86_64.AppImage`

For detailed release process information, see [CI-CD-Process.md](CI-CD-Process.md).

## 🐛 Debugging

### **Common Issues**
1. **Import Errors**: Ensure virtual environment is activated
2. **GUI Tests Fail**: Set `QT_QPA_PLATFORM=offscreen` for headless testing
3. **Build Failures**: Check PyInstaller dependencies and spec file
4. **Test Failures**: Run tests with `-v` flag for verbose output

### **Debug Commands**
```bash
# Run with debug output
uv run python -m oopsie_daisy --test --debug

# Run tests with debugger
uv run pytest --pdb tests/test_file.py

# Check environment
uv run python -c "import oopsie_daisy; print('Environment OK')"
```

## 🤝 Contributing

### **Before Contributing**
1. **Check Issues**: Look for existing issues or create new ones
2. **Discuss Changes**: Use GitHub Discussions for major changes
3. **Follow Style**: Match existing code style and patterns
4. **Add Tests**: Include tests for new functionality

### **Pull Request Guidelines**
1. **Clear Description**: Explain what the PR does and why
2. **Tests Included**: Ensure all tests pass
3. **Documentation**: Update relevant documentation
4. **Small Changes**: Keep PRs focused and manageable

### **Code Review Process**
1. **Automated Checks**: CI/CD tests must pass
2. **Manual Review**: At least one maintainer must approve
3. **Address Feedback**: Respond to review comments
4. **Merge**: Maintainers merge after approval

## 📚 Additional Resources

- **[Testing.md](Testing.md)**: Comprehensive testing documentation
- **[CI-CD-Process.md](CI-CD-Process.md)**: Build and release workflow
- **[Community-Testing.md](Community-Testing.md)**: Community testing guidelines
- **[Issues](https://github.com/reshdesu/oopsie-daisy/issues)**: Bug reports and feature requests
- **[Discussions](https://github.com/reshdesu/oopsie-daisy/discussions)**: Community discussions

---

**Questions?** Open an issue or start a discussion on GitHub!
