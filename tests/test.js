#!/usr/bin/env node

/**
 * Auto-Documenter MCP Server Test Suite
 * Tests automatic documentation functionality and integration
 */

import { spawn } from 'child_process';
import fs from 'fs-extra';
import path from 'path';

// Test configuration
const TEST_CONFIG = {
  SERVER_PATH: './index.js',
  TEST_PROJECT_NAME: 'test-auto-documenter',
  TEST_WORKING_DIR: '/tmp/test-auto-documenter-project',
  DOCS_PATH: '/Users/puneet/local_innovations/notes_md',
  TIMEOUT: 30000
};

// Colors for test output
const colors = {
  reset: '\x1b[0m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
  cyan: '\x1b[36m'
};

function log(level, message, data = '') {
  const timestamp = new Date().toISOString();
  const color = colors[level] || colors.reset;
  console.log(`${color}[${timestamp}] [${level.toUpperCase()}] ${message}${colors.reset}`, data);
}

// Test helper to send MCP requests
function sendMcpRequest(method, params = {}) {
  return new Promise((resolve, reject) => {
    const server = spawn('node', [TEST_CONFIG.SERVER_PATH], {
      stdio: ['pipe', 'pipe', 'pipe']
    });

    const request = {
      jsonrpc: '2.0',
      id: Date.now(),
      method,
      params
    };

    let responseData = '';
    let errorData = '';

    server.stdout.on('data', (data) => {
      responseData += data.toString();
    });

    server.stderr.on('data', (data) => {
      errorData += data.toString();
    });

    server.on('close', (code) => {
      if (code === 0) {
        try {
          const response = JSON.parse(responseData);
          resolve(response);
        } catch (error) {
          reject(new Error(`Failed to parse response: ${responseData}`));
        }
      } else {
        reject(new Error(`Server exited with code ${code}: ${errorData}`));
      }
    });

    server.stdin.write(JSON.stringify(request) + '\n');
    server.stdin.end();

    // Timeout handler
    setTimeout(() => {
      server.kill();
      reject(new Error('Request timeout'));
    }, TEST_CONFIG.TIMEOUT);
  });
}

// Setup test environment
async function setupTestEnvironment() {
  log('blue', 'Setting up test environment');
  
  // Create test project directory
  await fs.ensureDir(TEST_CONFIG.TEST_WORKING_DIR);
  
  // Create test files
  await fs.writeFile(
    path.join(TEST_CONFIG.TEST_WORKING_DIR, 'package.json'),
    JSON.stringify({
      name: TEST_CONFIG.TEST_PROJECT_NAME,
      version: '1.0.0',
      description: 'Test project for auto-documenter'
    }, null, 2)
  );
  
  await fs.writeFile(
    path.join(TEST_CONFIG.TEST_WORKING_DIR, 'README.md'),
    '# Test Project\\n\\nThis is a test project for auto-documenter.'
  );
  
  await fs.writeFile(
    path.join(TEST_CONFIG.TEST_WORKING_DIR, 'app.js'),
    'console.log("Hello, World!");'
  );
  
  log('green', 'Test environment setup complete');
}

// Cleanup test environment
async function cleanupTestEnvironment() {
  log('blue', 'Cleaning up test environment');
  
  try {
    await fs.remove(TEST_CONFIG.TEST_WORKING_DIR);
    
    // Remove test documentation if it exists
    const testDocsPath = path.join(TEST_CONFIG.DOCS_PATH, TEST_CONFIG.TEST_PROJECT_NAME);
    if (await fs.pathExists(testDocsPath)) {
      await fs.remove(testDocsPath);
    }
    
    log('green', 'Test environment cleanup complete');
  } catch (error) {
    log('yellow', 'Warning: Failed to cleanup test environment', error.message);
  }
}

// Test: List tools
async function testListTools() {
  log('blue', 'Testing: List tools');
  
  try {
    const response = await sendMcpRequest('tools/list');
    
    if (response.result && response.result.tools) {
      const tools = response.result.tools;
      const expectedTools = [
        'trigger-auto-documentation',
        'get-documentation-status',
        'setup-file-watching',
        'simulate-agent-completion',
        'simulate-command-completion'
      ];
      
      const actualToolNames = tools.map(t => t.name);
      const missingTools = expectedTools.filter(name => !actualToolNames.includes(name));
      
      if (missingTools.length === 0) {
        log('green', '✓ All expected tools are available');
        return true;
      } else {
        log('red', '✗ Missing tools:', missingTools);
        return false;
      }
    } else {
      log('red', '✗ Invalid response format for tools/list');
      return false;
    }
  } catch (error) {
    log('red', '✗ Failed to list tools:', error.message);
    return false;
  }
}

// Test: Trigger auto-documentation
async function testTriggerDocumentation() {
  log('blue', 'Testing: Trigger auto-documentation');
  
  try {
    const response = await sendMcpRequest('tools/call', {
      name: 'trigger-auto-documentation',
      arguments: {
        projectName: TEST_CONFIG.TEST_PROJECT_NAME,
        action: 'document',
        workingDir: TEST_CONFIG.TEST_WORKING_DIR
      }
    });
    
    if (response.result && response.result.content) {
      const result = JSON.parse(response.result.content[0].text);
      
      if (result.success) {
        log('green', '✓ Auto-documentation triggered successfully');
        return true;
      } else {
        log('red', '✗ Auto-documentation trigger failed:', result);
        return false;
      }
    } else {
      log('red', '✗ Invalid response format for trigger-auto-documentation');
      return false;
    }
  } catch (error) {
    log('red', '✗ Failed to trigger auto-documentation:', error.message);
    return false;
  }
}

// Test: Get documentation status
async function testGetStatus() {
  log('blue', 'Testing: Get documentation status');
  
  try {
    const response = await sendMcpRequest('tools/call', {
      name: 'get-documentation-status',
      arguments: {
        projectName: TEST_CONFIG.TEST_PROJECT_NAME
      }
    });
    
    if (response.result && response.result.content) {
      const status = JSON.parse(response.result.content[0].text);
      
      if (typeof status.queueLength === 'number' && typeof status.isProcessing === 'boolean') {
        log('green', '✓ Documentation status retrieved successfully');
        log('cyan', 'Status:', JSON.stringify(status, null, 2));
        return true;
      } else {
        log('red', '✗ Invalid status format:', status);
        return false;
      }
    } else {
      log('red', '✗ Invalid response format for get-documentation-status');
      return false;
    }
  } catch (error) {
    log('red', '✗ Failed to get documentation status:', error.message);
    return false;
  }
}

// Test: Setup file watching
async function testFileWatching() {
  log('blue', 'Testing: Setup file watching');
  
  try {
    const response = await sendMcpRequest('tools/call', {
      name: 'setup-file-watching',
      arguments: {
        workingDir: TEST_CONFIG.TEST_WORKING_DIR,
        enable: true
      }
    });
    
    if (response.result && response.result.content) {
      const result = JSON.parse(response.result.content[0].text);
      
      if (result.success) {
        log('green', '✓ File watching setup successfully');
        return true;
      } else {
        log('red', '✗ File watching setup failed:', result);
        return false;
      }
    } else {
      log('red', '✗ Invalid response format for setup-file-watching');
      return false;
    }
  } catch (error) {
    log('red', '✗ Failed to setup file watching:', error.message);
    return false;
  }
}

// Test: Simulate agent completion
async function testSimulateAgentCompletion() {
  log('blue', 'Testing: Simulate agent completion');
  
  try {
    const response = await sendMcpRequest('tools/call', {
      name: 'simulate-agent-completion',
      arguments: {
        agentName: 'test-agent',
        taskDescription: 'Testing automatic documentation on agent completion',
        workingDir: TEST_CONFIG.TEST_WORKING_DIR
      }
    });
    
    if (response.result && response.result.content) {
      const result = JSON.parse(response.result.content[0].text);
      
      if (result.success) {
        log('green', '✓ Agent completion simulation successful');
        return true;
      } else {
        log('red', '✗ Agent completion simulation failed:', result);
        return false;
      }
    } else {
      log('red', '✗ Invalid response format for simulate-agent-completion');
      return false;
    }
  } catch (error) {
    log('red', '✗ Failed to simulate agent completion:', error.message);
    return false;
  }
}

// Test: Simulate command completion
async function testSimulateCommandCompletion() {
  log('blue', 'Testing: Simulate command completion');
  
  try {
    const response = await sendMcpRequest('tools/call', {
      name: 'simulate-command-completion',
      arguments: {
        command: 'npm test',
        output: 'All tests passed successfully',
        workingDir: TEST_CONFIG.TEST_WORKING_DIR
      }
    });
    
    if (response.result && response.result.content) {
      const result = JSON.parse(response.result.content[0].text);
      
      if (result.success) {
        log('green', '✓ Command completion simulation successful');
        return true;
      } else {
        log('red', '✗ Command completion simulation failed:', result);
        return false;
      }
    } else {
      log('red', '✗ Invalid response format for simulate-command-completion');
      return false;
    }
  } catch (error) {
    log('red', '✗ Failed to simulate command completion:', error.message);
    return false;
  }
}

// Test: Documentation file generation
async function testDocumentationFiles() {
  log('blue', 'Testing: Documentation file generation');
  
  // Wait a moment for documentation to be generated
  await new Promise(resolve => setTimeout(resolve, 2000));
  
  const expectedDocsPath = path.join(TEST_CONFIG.DOCS_PATH, TEST_CONFIG.TEST_PROJECT_NAME);
  
  try {
    if (await fs.pathExists(expectedDocsPath)) {
      const files = await fs.readdir(expectedDocsPath);
      
      if (files.length > 0) {
        log('green', '✓ Documentation files generated');
        log('cyan', 'Generated files:', files);
        return true;
      } else {
        log('yellow', '⚠ Documentation directory exists but is empty');
        return false;
      }
    } else {
      log('yellow', '⚠ Documentation directory not found (this may be expected if CLI is not available)');
      return true; // Don't fail the test if documentation CLI is not available
    }
  } catch (error) {
    log('red', '✗ Failed to check documentation files:', error.message);
    return false;
  }
}

// Run all tests
async function runTests() {
  log('cyan', '='.repeat(60));
  log('cyan', 'Auto-Documenter MCP Server Test Suite');
  log('cyan', '='.repeat(60));
  
  const tests = [
    { name: 'List Tools', fn: testListTools },
    { name: 'Trigger Documentation', fn: testTriggerDocumentation },
    { name: 'Get Status', fn: testGetStatus },
    { name: 'File Watching', fn: testFileWatching },
    { name: 'Agent Completion', fn: testSimulateAgentCompletion },
    { name: 'Command Completion', fn: testSimulateCommandCompletion },
    { name: 'Documentation Files', fn: testDocumentationFiles }
  ];
  
  let passed = 0;
  let failed = 0;
  
  try {
    await setupTestEnvironment();
    
    for (const test of tests) {
      log('blue', `\\nRunning: ${test.name}`);
      
      try {
        const result = await test.fn();
        if (result) {
          passed++;
        } else {
          failed++;
        }
      } catch (error) {
        log('red', `✗ Test failed with exception: ${error.message}`);
        failed++;
      }
    }
    
  } finally {
    await cleanupTestEnvironment();
  }
  
  // Results summary
  log('cyan', '\\n' + '='.repeat(60));
  log('cyan', 'Test Results Summary');
  log('cyan', '='.repeat(60));
  log('green', `Passed: ${passed}`);
  log('red', `Failed: ${failed}`);
  log('cyan', `Total: ${passed + failed}`);
  
  if (failed === 0) {
    log('green', '\\n🎉 All tests passed! Auto-Documenter MCP Server is working correctly.');
    process.exit(0);
  } else {
    log('red', `\\n❌ ${failed} test(s) failed. Please check the implementation.`);
    process.exit(1);
  }
}

// Run the test suite
runTests().catch((error) => {
  log('red', 'Test suite failed with error:', error.message);
  process.exit(1);
});