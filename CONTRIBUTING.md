# 🤝 Contributing to Claude Auto-Documenter

We welcome contributions to the Claude Auto-Documenter project! This document provides guidelines for contributing to ensure a smooth and effective collaboration process.

## 📋 Table of Contents

- [🤝 Code of Conduct](#code-of-conduct)
- [🚀 Getting Started](#getting-started)
- [🔄 Development Workflow](#development-workflow)
- [🎯 Contribution Types](#contribution-types)
- [📝 Coding Standards](#coding-standards)
- [🧪 Testing Guidelines](#testing-guidelines)
- [📖 Documentation Requirements](#documentation-requirements)
- [🔄 Pull Request Process](#pull-request-process)
- [🐛 Issue Reporting](#issue-reporting)
- [👥 Community Guidelines](#community-guidelines)

## 🤝 Code of Conduct

This project adheres to a code of conduct that promotes a welcoming and inclusive environment. By participating, you are expected to uphold this code.

### 🌟 Our Standards

- **🤗 Be respectful**: Treat all contributors with respect and professionalism
- **🌍 Be inclusive**: Welcome contributions from developers of all backgrounds and skill levels
- **🔨 Be constructive**: Provide helpful feedback and suggestions
- **🤝 Be collaborative**: Work together to improve the project for everyone

## 🚀 Getting Started

### 📋 Prerequisites

Before contributing, ensure you have:

- **🟢 Node.js** ≥18.0.0
- **🐍 Python** ≥3.8
- **🔧 Git** for version control
- **🎯 Claude Code** with MCP support (for testing)

### 🛠️ Development Setup

1. **🍴 Fork the repository**
   ```bash
   # Fork the repo on GitHub, then clone your fork
   git clone https://github.com/your-username/claude-auto-documenter-v2.git
   cd claude-auto-documenter-v2
   ```

2. **📦 Install dependencies**
   ```bash
   npm run setup
   ```

3. **✅ Verify installation**
   ```bash
   npm test
   npm run test:e2e
   ```

4. **⚙️ Set up development environment**
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Edit configuration as needed
   nano .env
   ```

## 🔄 Development Workflow

### Branch Strategy

We use a simplified Git flow:

- `main`: Production-ready code
- `develop`: Integration branch for features
- `feature/description`: New features
- `bugfix/description`: Bug fixes
- `hotfix/description`: Critical production fixes

### Workflow Steps

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Write code following our coding standards
   - Add tests for new functionality
   - Update documentation as needed

3. **Test your changes**
   ```bash
   npm test
   npm run test:e2e
   npm run lint
   ```

4. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add new feature description"
   ```

5. **Push and create pull request**
   ```bash
   git push origin feature/your-feature-name
   # Create PR on GitHub
   ```

## 🎯 Contribution Types

### 🐛 Bug Fixes

- Fix existing functionality that doesn't work as expected
- Include test cases that reproduce the bug
- Update documentation if the bug was in documented behavior

### ✨ New Features

- Add new functionality to the system
- Follow the existing architecture patterns
- Include comprehensive tests and documentation
- Consider backward compatibility

### 📚 Documentation

- Improve existing documentation
- Add missing documentation
- Fix typos and formatting issues
- Create examples and tutorials

### 🧪 Tests

- Add missing test coverage
- Improve existing tests
- Add integration and end-to-end tests
- Performance and load testing

### ⚡ Performance

- Optimize existing code for better performance
- Reduce memory usage or CPU consumption
- Improve scalability
- Include benchmarks to demonstrate improvements

## 📝 Coding Standards

### 🟢 JavaScript/Node.js

- **ES2022+**: Use modern JavaScript features
- **Modules**: Use ES6 modules (`import`/`export`)
- **Async/Await**: Prefer async/await over Promises and callbacks
- **Error Handling**: Comprehensive error handling with proper logging

```javascript
// Good: Modern async/await with error handling
export async function processDocumentation(context) {
  try {
    const result = await generateDocumentation(context);
    log('info', 'Documentation generated successfully', { project: context.projectName });
    return result;
  } catch (error) {
    log('error', 'Failed to generate documentation', error);
    throw new McpError(ErrorCode.InternalError, `Documentation failed: ${error.message}`);
  }
}
```

### Python

- **PEP 8**: Follow Python style guide
- **Type Hints**: Use type annotations for better code clarity
- **Docstrings**: Document all functions and classes
- **Error Handling**: Use appropriate exception types

```python
# Good: Type hints and proper error handling
async def detect_task_completion(event_data: Dict[str, Any]) -> TaskCompletionEvent:
    """
    Detect and parse task completion events from Claude Code.
    
    Args:
        event_data: Raw event data from the monitoring system
        
    Returns:
        Parsed task completion event
        
    Raises:
        ValidationError: If event data is invalid
        ProcessingError: If event processing fails
    """
    try:
        return TaskCompletionEvent.from_dict(event_data)
    except ValueError as e:
        raise ValidationError(f"Invalid event data: {e}")
```

### Documentation

- **Markdown**: Use GitHub Flavored Markdown
- **JSDoc**: Document all JavaScript functions and classes
- **Mermaid**: Use Mermaid diagrams for architecture documentation
- **Examples**: Include practical examples in documentation

## 🧪 Testing Guidelines

### Test Structure

- **Unit Tests**: Test individual functions and classes
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows
- **Performance Tests**: Verify performance characteristics

### Test Requirements

- **Coverage**: Maintain >90% code coverage
- **Isolation**: Tests should be independent and repeatable
- **Descriptive**: Use clear, descriptive test names
- **Fast**: Unit tests should run quickly (<1s each)

### Example Test

```javascript
// tests/unit/context-extractor.test.js
import { test } from 'node:test';
import assert from 'node:assert';
import { extractProjectContext } from '../src/context-extractor.js';

test('extractProjectContext should detect Node.js project', async () => {
  const mockProjectDir = '/path/to/node-project';
  const context = await extractProjectContext(mockProjectDir);
  
  assert.strictEqual(context.type, 'javascript');
  assert(context.technologies.includes('Node.js'));
  assert.strictEqual(context.projectName, 'node-project');
});
```

## 📖 Documentation Requirements

### Code Documentation

- **Functions**: Document purpose, parameters, return values, and exceptions
- **Classes**: Document purpose, public methods, and usage examples
- **Complex Logic**: Add inline comments for complex algorithms

### User Documentation

- **README**: Keep the main README up-to-date
- **API Documentation**: Document all MCP tools and their parameters
- **Examples**: Provide working examples for all features
- **Troubleshooting**: Include common issues and solutions

### Architecture Documentation

- **Design Decisions**: Document why specific approaches were chosen
- **Diagrams**: Use Mermaid for system architecture diagrams
- **Dependencies**: Document external dependencies and their purposes

## 🔄 Pull Request Process

### Before Submitting

1. **Ensure all tests pass**
   ```bash
   npm test && npm run test:e2e
   ```

2. **Lint your code**
   ```bash
   npm run lint
   ```

3. **Update documentation**
   - Update README if you added new features
   - Add or update JSDoc comments
   - Update architecture docs if needed

4. **Write a clear commit message**
   ```
   feat: add automatic retry mechanism for failed documentation tasks
   
   - Implement exponential backoff for retries
   - Add configuration for max retry attempts
   - Include retry status in queue management
   - Add tests for retry scenarios
   
   Fixes #123
   ```

### PR Template

When creating a pull request, include:

```markdown
## Description
Brief description of changes and motivation

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code refactoring

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] End-to-end tests pass
- [ ] Manual testing completed

## Documentation
- [ ] Code is commented appropriately
- [ ] Documentation has been updated
- [ ] Examples are included if applicable

## Checklist
- [ ] Code follows project coding standards
- [ ] Self-review completed
- [ ] Changes are backward compatible
- [ ] No breaking changes (or clearly documented)
```

### Review Process

1. **Automated Checks**: CI/CD pipeline runs tests and linting
2. **Code Review**: Maintainers review code for quality and standards
3. **Testing**: Verify functionality works as expected
4. **Documentation Review**: Ensure documentation is complete and accurate
5. **Approval**: At least one maintainer approval required
6. **Merge**: Squash and merge to maintain clean history

## 🐛 Issue Reporting

### Bug Reports

Use the bug report template:

```markdown
## Bug Description
Clear description of the bug

## Environment
- OS: [e.g., macOS 14.0]
- Node.js version: [e.g., 18.16.0]
- Python version: [e.g., 3.11.0]
- Claude Code version: [e.g., 1.2.3]

## Steps to Reproduce
1. Step one
2. Step two
3. Step three

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Additional Context
Screenshots, logs, or other relevant information
```

### Feature Requests

Use the feature request template:

```markdown
## Feature Description
Clear description of the proposed feature

## Use Case
Describe the problem this feature would solve

## Proposed Solution
Detailed description of the proposed implementation

## Alternatives Considered
Other approaches you've considered

## Additional Context
Any other relevant information
```

## 👥 Community Guidelines

### Communication Channels

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and community chat
- **Pull Requests**: Code review and technical discussions

### Getting Help

- **Documentation**: Check the README and docs/ directory first
- **Search Issues**: Look for existing issues before creating new ones
- **Ask Questions**: Use GitHub Discussions for questions
- **Be Patient**: Maintainers are volunteers; responses may take time

### Helping Others

- **Answer Questions**: Help other contributors in discussions
- **Review PRs**: Provide constructive feedback on pull requests
- **Share Knowledge**: Write tutorials or blog posts about the project
- **Report Issues**: Help identify bugs and improvement opportunities

## 🎉 Recognition

Contributors are recognized in several ways:

- **Contributors File**: All contributors are listed in CONTRIBUTORS.md
- **Release Notes**: Significant contributions are mentioned in release notes
- **GitHub Profile**: Contributions appear on your GitHub profile
- **Community**: Recognition in project discussions and documentation

## 📞 Getting Help

If you need help with contributing:

1. **Check Documentation**: Start with README and docs/
2. **Search Issues**: Look for similar questions or problems
3. **Ask in Discussions**: Use GitHub Discussions for questions
4. **Contact Maintainers**: Mention maintainers in issues if needed

## 📜 License

By contributing to this project, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to Claude Auto-Documenter! Your efforts help make automated documentation accessible to developers worldwide. 🚀