# 🎪 Usage Examples

This document provides practical examples of using the Claude Auto-Documenter in various scenarios.

## 🎬 Basic Setup Example

### 1. 🛠️ Installation and Configuration

```bash
# Clone and install
git clone https://github.com/puneet-khanna/claude-auto-documenter-v2.git
cd claude-auto-documenter-v2
./scripts/install.sh

# Configure for your environment
cp .env.example .env
# Edit .env with your preferred settings
```

### 2. Claude Code Integration

Add to your `~/.claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "auto-documenter": {
      "command": "node",
      "args": ["/Users/your-username/auto-documenter/src/index.js"],
      "env": {
        "AUTO_DOC_DOCS_PATH": "/Users/your-username/Documents/auto-docs"
      }
    }
  }
}
```

## MCP Tool Usage Examples

### Example 1: Manual Documentation Trigger

In Claude Code, use the MCP tool to manually trigger documentation:

```javascript
// Trigger documentation for current project
{
  "tool": "trigger-auto-documentation",
  "arguments": {
    "projectName": "my-web-app",
    "action": "document",
    "workingDir": "/Users/me/projects/my-web-app"
  }
}
```

**Expected Response:**
```json
{
  "success": true,
  "message": "Documentation queued for project: my-web-app",
  "context": {
    "projectName": "my-web-app",
    "type": "javascript",
    "technologies": ["Node.js", "React"],
    "hasPackageJson": true,
    "timestamp": "2024-01-15T14:30:22.000Z"
  },
  "queueLength": 1
}
```

### Example 2: Project Status Check

```javascript
// Check documentation status
{
  "tool": "get-documentation-status",
  "arguments": {
    "projectName": "my-web-app"
  }
}
```

**Expected Response:**
```json
{
  "activeProjects": [
    {
      "name": "my-web-app",
      "lastDocumented": "2024-01-15T14:30:22.000Z",
      "workingDir": "/Users/me/projects/my-web-app",
      "documentationCount": 3
    }
  ],
  "queueLength": 0,
  "isProcessing": false,
  "projectStatus": {
    "lastDocumented": "2024-01-15T14:30:22.000Z",
    "documentationCount": 3
  }
}
```

### Example 3: File Watching Setup

```javascript
// Enable file watching for automatic documentation
{
  "tool": "setup-file-watching",
  "arguments": {
    "workingDir": "/Users/me/projects/my-web-app",
    "enable": true
  }
}
```

**Expected Response:**
```json
{
  "success": true,
  "message": "File watching enabled for project: my-web-app",
  "context": {
    "projectName": "my-web-app",
    "type": "javascript",
    "technologies": ["Node.js", "React"]
  },
  "watchedPatterns": ["**/*.js", "**/*.ts", "**/*.py", "**/*.md", "**/*.json"],
  "ignoredPatterns": ["node_modules/**", ".git/**", "dist/**", "build/**"]
}
```

## CLI Usage Examples

### Example 1: Initialize New Project Documentation

```bash
# Initialize documentation for a new project
./scripts/auto-documenter-cli.sh init my-new-project

# Output: Documentation initialized for my-new-project at /Users/me/auto-docs/my-new-project
```

### Example 2: Document Current Implementation

```bash
# Document current project implementation
cd /path/to/your/project
/path/to/auto-documenter/scripts/auto-documenter-cli.sh document

# This creates a timestamped documentation file like:
# /Users/me/auto-docs/your-project/implementation/2024-01-15_143022_implementation.md
```

### Example 3: Check Project Status

```bash
# Check documentation status for a specific project
./scripts/auto-documenter-cli.sh status my-web-app

# Output:
# Project: my-web-app
# Documentation directory: /Users/me/auto-docs/my-web-app
# Files: 5
# Last updated: /Users/me/auto-docs/my-web-app/implementation/2024-01-15_143022_implementation.md
```

### Example 4: Export Documentation

```bash
# Export all documentation for a project
./scripts/auto-documenter-cli.sh export my-web-app markdown ./exported-docs

# This copies all documentation to ./exported-docs/my-web-app/
```

## Workflow Integration Examples

### Example 1: React Development Workflow

When working on a React project, the auto-documenter automatically captures:

```markdown
# my-react-app - implementation

**Date**: 2024-01-15 14:30:22  
**Project**: my-react-app  
**Type**: implementation  
**Working Directory**: /Users/me/projects/my-react-app

## Overview

Auto-generated documentation for my-react-app.

## Project Context

- **Technology**: Node.js/JavaScript
- **Files**: 47 files in root
- **Directories**: 8 directories

## Implementation Details

### Recent Changes

**Latest commits:**
abc1234 Add user authentication component
def5678 Update API integration for user data
ghi9012 Fix styling issues in login form

### Project Structure
```
./src/components/UserAuth.jsx
./src/api/userApi.js
./src/styles/login.css
./src/hooks/useAuth.js
```

### Recently Modified Files

- ./src/components/UserAuth.jsx
- ./src/api/userApi.js
- ./package.json
```

### Example 2: Python Data Science Workflow

For a Python data analysis project:

```markdown
# data-analysis-project - implementation

**Date**: 2024-01-15 15:45:33  
**Project**: data-analysis-project  
**Type**: implementation  
**Working Directory**: /Users/me/projects/data-analysis

## Project Context

- **Technology**: Python
- **Files**: 23 files in root
- **Directories**: 5 directories

## Implementation Details

### Recent Changes

**Latest commits:**
xyz7890 Add data preprocessing pipeline
abc1234 Implement feature engineering functions
def5678 Create visualization dashboard

### Project Structure
```
./src/preprocessing.py
./src/features.py
./notebooks/exploration.ipynb
./data/raw/dataset.csv
./requirements.txt
```
```

## Advanced Configuration Examples

### Custom File Patterns

```bash
# Monitor additional file types
export AUTO_DOC_WATCH_PATTERNS="**/*.js,**/*.ts,**/*.py,**/*.md,**/*.json,**/*.yaml,**/*.dockerfile,**/*.sh"

# Ignore additional directories
export AUTO_DOC_IGNORE_PATTERNS="node_modules/**,.git/**,dist/**,build/**,venv/**,__pycache__/**,*.egg-info/**"
```

### Multiple Project Setup

```bash
# Document multiple projects with different configurations

# Project 1: Frontend
AUTO_DOC_DOCS_PATH=/Users/me/docs/frontend ./scripts/auto-documenter-cli.sh document frontend-app

# Project 2: Backend  
AUTO_DOC_DOCS_PATH=/Users/me/docs/backend ./scripts/auto-documenter-cli.sh document backend-api

# Project 3: Data Pipeline
AUTO_DOC_DOCS_PATH=/Users/me/docs/data ./scripts/auto-documenter-cli.sh document data-pipeline
```

## Troubleshooting Examples

### Example 1: Permission Issues

```bash
# Fix permission issues with CLI script
chmod +x ./scripts/auto-documenter-cli.sh

# Fix documentation directory permissions
mkdir -p ~/auto-docs
chmod 755 ~/auto-docs
```

### Example 2: Node.js Module Issues

```bash
# Reinstall dependencies if modules are missing
rm -rf node_modules package-lock.json
npm install

# Check Node.js version compatibility
node --version  # Should be ≥18.0.0
```

### Example 3: Python Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Use virtual environment if needed
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Testing Examples

### Example 1: Test MCP Integration

```javascript
// In Claude Code, test the connection
{
  "tool": "get-documentation-status",
  "arguments": {}
}

// Should return status without errors
```

### Example 2: Test File Watching

```bash
# Enable file watching
# Then modify a file in your project
echo "// Test comment" >> src/test.js

# Check if documentation was auto-generated
ls -la ~/auto-docs/your-project/implementation/
```

### Example 3: Test CLI Functions

```bash
# Test each CLI command
./scripts/auto-documenter-cli.sh init test-project
./scripts/auto-documenter-cli.sh document test-project
./scripts/auto-documenter-cli.sh status test-project
./scripts/auto-documenter-cli.sh export test-project markdown ./test-export
```

## Performance Optimization Examples

### Example 1: Large Project Optimization

```bash
# For large projects, use selective patterns
export AUTO_DOC_WATCH_PATTERNS="src/**/*.js,src/**/*.ts,src/**/*.py"
export AUTO_DOC_IGNORE_PATTERNS="node_modules/**,.git/**,dist/**,build/**,tests/**,docs/**"

# Reduce concurrent tasks for limited resources
export AUTO_DOC_MAX_CONCURRENT_TASKS=2
```

### Example 2: High-Frequency Changes

```bash
# Increase debounce delay for rapidly changing files
export AUTO_DOC_WATCH_DEBOUNCE_DELAY=2000

# Reduce retry attempts for better performance
export AUTO_DOC_MAX_RETRIES=1
```

---

These examples should help you get started with the Claude Auto-Documenter and integrate it effectively into your development workflow.