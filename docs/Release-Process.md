# 🚀 Release Process

This document explains how releases are created, tested, and published for Oopsie Daisy.

## 📋 Overview

Our release process is fully automated through GitHub Actions, ensuring quality and consistency across all platforms.

## 🔄 Release Workflow

### **1. Trigger Release**
Releases are triggered by creating and pushing a git tag:

```bash
# Create a new version tag
git tag v3.1.5

# Push the tag to trigger the workflow
git push origin v3.1.5
```

### **2. Automated Process**
Once a tag is pushed, the following happens automatically:

1. **Tests Run**: All standard Python tests execute
2. **Quality Gate**: Release only proceeds if ALL tests pass
3. **Cross-Platform Builds**: Windows, macOS, Linux executables
4. **Package Validation**: Verify all built packages work correctly
5. **Release Creation**: GitHub release with proper file extensions

## 🏗️ Build Process

### **Quality Gates**
```yaml
create-release:
  needs: [run-tests, build-windows, build-macos, build-linux]
  # Release CANNOT be created until ALL tests pass
```

**Safety Chain:**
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

## 🖥️ Platform-Specific Builds

### **Windows Build**
- **Environment**: Windows Server 2022
- **Package Manager**: Chocolatey (for dependencies)
- **Build Tool**: PyInstaller
- **Output**: `OopsieDaisy.exe`
- **Testing**: Basic executable validation and GUI functionality

### **macOS Build**
- **Environment**: macOS 14 (latest)
- **Build Tool**: PyInstaller + manual .app bundle creation
- **Output**: `OopsieDaisy-macOS.dmg` (contains `OopsieDaisy.app`)
- **Testing**: App bundle validation and basic functionality

### **Linux Build**
- **Environment**: Ubuntu 22.04
- **Build Tool**: PyInstaller + AppImage creation
- **Output**: `OopsieDaisy-Linux-x86_64.AppImage`
- **Testing**: AppImage validation and basic functionality

## 📦 Release Artifacts

### **File Extensions**
- **Windows**: `OopsieDaisy.exe` - Standard Windows executable
- **macOS**: `OopsieDaisy-macOS.dmg` - Disk image with .app bundle
- **Linux**: `OopsieDaisy-Linux-x86_64.AppImage` - Universal Linux package

### **Package Contents**
Each platform package includes:
- Complete application with all dependencies
- Crash reporting integration
- Hardware monitoring capabilities
- File recovery algorithms
- Cross-platform compatibility

## 🔍 Release Validation

### **Automated Testing**
- **Executable Validation**: Verify built apps launch without crashing
- **Cross-Platform Testing**: Windows, macOS, Linux compatibility
- **Package Format Testing**: .exe, .dmg, .AppImage validation

### **Manual Verification**
After release creation, maintainers should:
1. **Download and test** each platform package
2. **Verify functionality** on different systems
3. **Check crash reporting** integration
4. **Validate file recovery** capabilities

## 📝 Release Notes

### **Automatic Generation**
The workflow automatically generates release notes including:
- Version number and release date
- Platform-specific download instructions
- Feature highlights and improvements
- Installation and usage notes

### **Manual Updates**
Maintainers can enhance release notes with:
- Detailed changelog
- Known issues and workarounds
- Migration notes for major versions
- Community contributions and acknowledgments

## 🚨 Troubleshooting

### **Common Issues**

#### **Build Failures**
- **Windows**: Visual C++ Redistributable missing
  - Solution: Workflow includes fallback package installation
- **macOS**: Code signing issues
  - Solution: Builds without code signing (users can allow manually)
- **Linux**: Missing system dependencies
  - Solution: Workflow installs required packages

#### **Test Failures**
- **Tests must pass** before any build can start
- **Check test logs** in GitHub Actions for specific failures
- **Fix issues** and push changes before creating release tag

#### **Release Creation Fails**
- **Verify all jobs succeeded** in the workflow
- **Check dependencies** between jobs
- **Ensure tag format** follows `v*` pattern (e.g., `v3.1.5`)

### **Debugging Commands**
```bash
# Check workflow status
gh run list --limit 10

# View specific run details
gh run view <run-id>

# Check job logs
gh run view --job <job-id> --log
```

## 📊 Release Metrics

### **Quality Metrics**
- **Test Coverage**: >90% maintained
- **Build Success Rate**: >95% target
- **Release Frequency**: Monthly or as needed
- **Platform Support**: Windows, macOS, Linux

### **Performance Metrics**
- **Build Time**: <30 minutes total
- **Test Execution**: <5 minutes
- **Package Size**: Optimized for distribution
- **Installation Time**: <2 minutes on target platforms

## 🔮 Future Improvements

### **Planned Enhancements**
- **Automated Testing**: More comprehensive platform testing
- **Performance Monitoring**: Build and test performance tracking
- **Security Scanning**: Automated vulnerability detection
- **User Feedback**: Integration with crash reporting for release validation

### **Community Involvement**
- **Beta Testing**: Community volunteers for pre-release testing
- **Platform Champions**: Dedicated testers for each platform
- **Feedback Integration**: User reports influence release priorities

## 📚 Related Documentation

- **[Testing.md](Testing.md)**: Comprehensive testing strategy
- **[Development.md](Development.md)**: Development setup and workflow
- **[CI-CD-Process.md](CI-CD-Process.md)**: Detailed workflow configuration
- **[Community-Testing.md](Community-Testing.md)**: Community testing guidelines

---

**Need Help?**
- Check GitHub Actions for workflow status
- Review test logs for specific failures
- Open an issue for release-related problems
- Use GitHub Discussions for process questions
