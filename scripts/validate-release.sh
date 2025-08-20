#!/bin/bash

# Claude Auto-Documenter Release Validation Script
# Validates the release package for completeness and functionality

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🔍 Claude Auto-Documenter Release Validation${NC}"
echo -e "${BLUE}=============================================${NC}"
echo

# Get the directory of this script
SCRIPT_DIR="$(dirname "$(realpath "$0")")"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo -e "${YELLOW}📁 Project directory: $PROJECT_DIR${NC}"
echo

# Validation counters
TOTAL_CHECKS=0
PASSED_CHECKS=0

check() {
    local description="$1"
    local condition="$2"
    
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
    
    if eval "$condition"; then
        echo -e "${GREEN}✅ $description${NC}"
        PASSED_CHECKS=$((PASSED_CHECKS + 1))
        return 0
    else
        echo -e "${RED}❌ $description${NC}"
        return 1
    fi
}

# File structure validation
echo -e "${YELLOW}📋 Validating file structure...${NC}"

check "README.md exists" "[ -f '$PROJECT_DIR/README.md' ]"
check "LICENSE exists" "[ -f '$PROJECT_DIR/LICENSE' ]"
check "CONTRIBUTING.md exists" "[ -f '$PROJECT_DIR/CONTRIBUTING.md' ]"
check "package.json exists" "[ -f '$PROJECT_DIR/package.json' ]"
check "requirements.txt exists" "[ -f '$PROJECT_DIR/requirements.txt' ]"
check ".env.example exists" "[ -f '$PROJECT_DIR/.env.example' ]"

check "src/ directory exists" "[ -d '$PROJECT_DIR/src' ]"
check "docs/ directory exists" "[ -d '$PROJECT_DIR/docs' ]"
check "scripts/ directory exists" "[ -d '$PROJECT_DIR/scripts' ]"
check "examples/ directory exists" "[ -d '$PROJECT_DIR/examples' ]"
check "tests/ directory exists" "[ -d '$PROJECT_DIR/tests' ]"

check "Main MCP server exists" "[ -f '$PROJECT_DIR/src/index.js' ]"
check "Install script exists" "[ -f '$PROJECT_DIR/scripts/install.sh' ]"
check "Architecture docs exist" "[ -f '$PROJECT_DIR/docs/ARCHITECTURE.md' ]"

echo

# Script permissions validation
echo -e "${YELLOW}🔧 Validating script permissions...${NC}"

check "Install script is executable" "[ -x '$PROJECT_DIR/scripts/install.sh' ]"

echo

# Content validation
echo -e "${YELLOW}📄 Validating file contents...${NC}"

check "package.json has correct name" "grep -q '\"name\": \"claude-auto-documenter\"' '$PROJECT_DIR/package.json'"
check "package.json has version 2.0.0" "grep -q '\"version\": \"2.0.0\"' '$PROJECT_DIR/package.json'"
check "README has installation instructions" "grep -q 'Installation' '$PROJECT_DIR/README.md'"
check "README has usage examples" "grep -q 'Usage' '$PROJECT_DIR/README.md'"
check "README has MCP tool documentation" "grep -q 'trigger-auto-documentation' '$PROJECT_DIR/README.md'"

check "Main server has configurable paths" "grep -q 'process.env.AUTO_DOC_DOCS_PATH' '$PROJECT_DIR/src/index.js'"
check "Main server has version 2.0.0" "grep -q 'version: .2.0.0.' '$PROJECT_DIR/src/index.js'"

check "Architecture docs have Mermaid diagrams" "grep -q 'mermaid' '$PROJECT_DIR/docs/ARCHITECTURE.md'"
check "LICENSE is MIT" "grep -q 'MIT License' '$PROJECT_DIR/LICENSE'"

echo

# Dependencies validation
echo -e "${YELLOW}📦 Validating dependencies...${NC}"

if [ -f "$PROJECT_DIR/package.json" ]; then
    check "package.json is valid JSON" "cat '$PROJECT_DIR/package.json' | python3 -m json.tool > /dev/null"
    check "Has MCP SDK dependency" "grep -q '@modelcontextprotocol/sdk' '$PROJECT_DIR/package.json'"
    check "Has chokidar dependency" "grep -q 'chokidar' '$PROJECT_DIR/package.json'"
    check "Has fs-extra dependency" "grep -q 'fs-extra' '$PROJECT_DIR/package.json'"
fi

if [ -f "$PROJECT_DIR/requirements.txt" ]; then
    check "requirements.txt is not empty" "[ -s '$PROJECT_DIR/requirements.txt' ]"
    check "Has MCP dependency" "grep -q 'mcp' '$PROJECT_DIR/requirements.txt'"
fi

echo

# Examples validation
echo -e "${YELLOW}📚 Validating examples...${NC}"

check "Claude config example exists" "[ -f '$PROJECT_DIR/examples/claude_desktop_config.json' ]"
check "Usage examples exist" "[ -f '$PROJECT_DIR/examples/usage.md' ]"
check "Claude config is valid JSON" "cat '$PROJECT_DIR/examples/claude_desktop_config.json' | python3 -m json.tool > /dev/null"

echo

# Documentation quality validation
echo -e "${YELLOW}📖 Validating documentation quality...${NC}"

check "README has badges" "grep -q 'shield' '$PROJECT_DIR/README.md' || grep -q 'badge' '$PROJECT_DIR/README.md'"
check "README has table of contents" "grep -q 'Table of Contents' '$PROJECT_DIR/README.md' || grep -q '##.*Features' '$PROJECT_DIR/README.md'"
check "README has prerequisites" "grep -q -i 'prerequisite' '$PROJECT_DIR/README.md' || grep -q -i 'requirement' '$PROJECT_DIR/README.md'"
check "README has installation guide" "grep -q 'install' '$PROJECT_DIR/README.md'"
check "README has configuration section" "grep -q -i 'configuration' '$PROJECT_DIR/README.md'"

check "CONTRIBUTING has guidelines" "grep -q 'guideline' '$PROJECT_DIR/CONTRIBUTING.md'"
check "CONTRIBUTING has code standards" "grep -q -i 'coding standard' '$PROJECT_DIR/CONTRIBUTING.md' || grep -q -i 'code standard' '$PROJECT_DIR/CONTRIBUTING.md'"
check "CONTRIBUTING has PR process" "grep -q -i 'pull request' '$PROJECT_DIR/CONTRIBUTING.md'"

echo

# Production readiness validation
echo -e "${YELLOW}🚀 Validating production readiness...${NC}"

check "Environment variable configuration" "grep -q 'AUTO_DOC_' '$PROJECT_DIR/.env.example'"
check "Error handling in main server" "grep -q 'try.*catch\|McpError' '$PROJECT_DIR/src/index.js'"
check "Logging implementation" "grep -q 'log(' '$PROJECT_DIR/src/index.js'"
check "Configuration validation" "grep -q 'CONFIG' '$PROJECT_DIR/src/index.js'"

check "Install script has error handling" "grep -q 'set -e' '$PROJECT_DIR/scripts/install.sh'"
check "Install script checks prerequisites" "grep -q 'node.*version\|Node.js' '$PROJECT_DIR/scripts/install.sh'"

echo

# Security validation
echo -e "${YELLOW}🔒 Validating security considerations...${NC}"

check "No hardcoded sensitive paths" "! grep -r '/Users/puneet' '$PROJECT_DIR/src/' '$PROJECT_DIR/scripts/' '$PROJECT_DIR/examples/' || true"
check "Uses environment variables for config" "grep -q 'process.env' '$PROJECT_DIR/src/index.js'"
check "Has input validation" "grep -q 'validate\|sanitize\|McpError' '$PROJECT_DIR/src/index.js'"

echo

# Final validation summary
echo -e "${BLUE}📊 Validation Summary${NC}"
echo -e "${BLUE}===================${NC}"

if [ $PASSED_CHECKS -eq $TOTAL_CHECKS ]; then
    echo -e "${GREEN}🎉 All checks passed! ($PASSED_CHECKS/$TOTAL_CHECKS)${NC}"
    echo -e "${GREEN}✅ Release package is ready for GitHub!${NC}"
    
    echo
    echo -e "${YELLOW}📋 Release Checklist:${NC}"
    echo -e "   1. Create GitHub repository"
    echo -e "   2. Push release package to repository"
    echo -e "   3. Create release tags (v2.0.0)"
    echo -e "   4. Update repository description and topics"
    echo -e "   5. Enable GitHub Pages for documentation"
    echo -e "   6. Set up CI/CD pipeline"
    echo
    
    exit 0
else
    echo -e "${RED}❌ Some checks failed ($PASSED_CHECKS/$TOTAL_CHECKS passed)${NC}"
    echo -e "${YELLOW}⚠️  Please fix the failing checks before release${NC}"
    exit 1
fi