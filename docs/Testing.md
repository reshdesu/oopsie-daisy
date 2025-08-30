# 🧪 Testing & Quality Assurance

This document provides comprehensive information about our testing strategy, quality gates, and how to run tests locally.

## 📋 Overview

We maintain high code quality through a multi-layered testing approach that ensures every release is stable and reliable.

## 🏗️ Testing Architecture

### **1. Standard Python Tests (Every Commit)**
- **Unit Tests**: Core functionality, edge cases, error handling
- **Integration Tests**: Crash reporting, API communication, hardware specs
- **Mocked API Tests**: Crash reporting without external dependencies
- **Hardware Collection Tests**: System information gathering
- **HMAC Authentication Tests**: Security signature validation

### **2. Build Pipeline Tests (Release Builds)**
- **Executable Validation**: Verify built apps launch without crashing
- **Cross-Platform Testing**: Windows, macOS, Linux compatibility
- **Package Format Testing**: .exe, .dmg, .AppImage validation

### **3. Release Quality Gates**
```yaml
create-release:
  needs: [run-tests, build-windows, build-macos, build-linux]
  # Release CANNOT be created until ALL tests pass
```

## 🔒 How Testing Protects Releases

### **Safety Chain**
```
Commit → Tests Run → Tests Must Pass → Builds Can Start → Release Can Be Created
   ↓           ↓           ↓              ↓              ↓
  Any      Standard    Gate: Fail     Gate: Tests     Gate: All
Commit    Python      = No Build      Must Pass       Must Pass
         Tests Run
```

### **What This Means**
- ✅ **Every release is guaranteed to have passed all tests**
- ✅ **No broken code can be released**
- ✅ **Tests run on every commit** (immediate feedback)
- ✅ **Tests must pass before any release** (quality gate)

## 🚀 Running Tests Locally

### **Prerequisites**
```bash
# Install dependencies
uv sync --extra test --extra gpu

# Install pytest and testing tools
uv pip install pytest pytest-qt pytest-mock
```

### **Basic Test Commands**
```bash
# Run all tests
uv run pytest

# Run with verbose output
uv run pytest -v

# Run with coverage
uv run pytest --cov=src/oopsie_daisy --cov-report=html
```

### **Specific Test Categories**
```bash
# Crash reporting tests
uv run pytest tests/test_crash_reporting_integration.py -v

# GUI functionality tests
uv run pytest tests/test_gui_functionality.py -v

# Basic functionality tests
uv run pytest tests/test_minimal.py -v

# Visual appearance tests
uv run pytest tests/test_gui_visual.py -v
```

### **Test with Specific Markers**
```bash
# Run only integration tests
uv run pytest -m integration

# Run only slow tests
uv run pytest -m slow

# Skip slow tests
uv run pytest -m "not slow"
```

## 📁 Test File Structure

```
tests/
├── test_minimal.py                    # Basic functionality tests
├── test_gui_functionality.py          # User interface tests
├── test_crash_reporting_integration.py # Crash reporting system tests
├── test_gui_visual.py                 # Visual appearance tests
└── conftest.py                        # Test configuration and fixtures
```

## 🧪 Test Categories Explained

### **test_minimal.py**
- Core application functionality
- Basic error handling
- Essential features validation

### **test_gui_functionality.py**
- User interface components
- Event handling
- User interaction flows

### **test_crash_reporting_integration.py**
- Crash reporter initialization
- API communication (mocked)
- HMAC signature generation
- Local storage fallback
- Error handling scenarios
- Command line interface testing

### **test_gui_visual.py**
- Visual appearance validation
- Theme consistency
- UI element positioning

## 🔧 Test Configuration

### **pytest.ini Settings**
```ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = 
    -v
    --tb=short
    --strict-markers
    --disable-warnings
    --cov=src/oopsie_daisy
    --cov-report=term-missing
    --cov-report=html:htmlcov
markers =
    slow: marks tests as slow (deselect with '-m "not slow"')
    integration: marks tests as integration tests
    ui: marks tests as UI tests requiring display
```

### **Coverage Reports**
After running tests with coverage, you can view detailed reports:
```bash
# Generate HTML coverage report
uv run pytest --cov=src/oopsie_daisy --cov-report=html

# View coverage report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

## 🐛 Debugging Failed Tests

### **Common Issues**
1. **Import Errors**: Ensure virtual environment is activated
2. **Missing Dependencies**: Run `uv sync --extra test`
3. **GUI Test Failures**: Some tests require display access
4. **Network Timeouts**: API tests use mocked responses

### **Debug Commands**
```bash
# Run single test with maximum verbosity
uv run pytest tests/test_crash_reporting_integration.py::TestCrashReportingIntegration::test_crash_reporter_initialization -vvv

# Run test with print statements visible
uv run pytest tests/test_crash_reporting_integration.py::TestCrashReportingIntegration::test_crash_report_api_failure_fallback -v -s

# Run test and drop into debugger on failure
uv run pytest tests/test_crash_reporting_integration.py::TestCrashReportingIntegration::test_crash_reporter_initialization --pdb
```

## 📊 Test Metrics

### **Coverage Goals**
- **Overall Coverage**: >90%
- **Critical Paths**: 100%
- **Error Handling**: >95%

### **Performance Targets**
- **Test Suite Runtime**: <30 seconds
- **Individual Test**: <5 seconds
- **Build Pipeline Tests**: <10 minutes

## 🤝 Contributing to Tests

### **Adding New Tests**
1. **Follow Naming Convention**: `test_*.py` for files, `Test*` for classes, `test_*` for methods
2. **Use Descriptive Names**: Test names should explain what they're testing
3. **Include Documentation**: Add docstrings explaining test purpose
4. **Mock External Dependencies**: Don't make real API calls in tests
5. **Test Edge Cases**: Include both success and failure scenarios

### **Test Example**
```python
def test_crash_reporter_initialization(self):
    """Test that crash reporter initializes correctly."""
    reporter = CrashReporter()
    assert reporter is not None
    assert hasattr(reporter, 'report_crash')
    assert hasattr(reporter, '_send_pending_crashes')
```

## 🔍 Continuous Integration

### **GitHub Actions**
- **Test Coverage**: Runs on every commit
- **Build Pipeline**: Runs on tag creation
- **Quality Gates**: Prevents releases until tests pass

### **Test Results**
- View test results in GitHub Actions tab
- Coverage reports generated automatically
- Failed tests block release creation

---

**Need Help?**
- Check the [CI/CD Process](CI-CD-Process.md) for workflow details
- Review [Community Testing](Community-Testing.md) for testing guidelines
- Open an issue for test-related problems