#!/usr/bin/env python3
"""
End-to-End Auto-Documenter Triggering Test
Comprehensive test of automatic documentation triggering functionality
"""

import os
import time
import json
import tempfile
import shutil
import subprocess
from pathlib import Path
from datetime import datetime
import logging
from config import config

# Setup test logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger(__name__)

class AutoDocumenterEndToEndTest:
    """Comprehensive end-to-end testing of auto-documenter automatic triggering"""
    
    def __init__(self):
        self.test_project = "test-auto-documenter"
        self.test_dir = Path("/tmp") / self.test_project
        self.notes_dir = config.docs_path / self.test_project
        self.trigger_file = config.trigger_file
        self.auto_documenter_dir = Path.cwd()
        
        # Test results
        self.test_results = {}
        self.total_tests = 0
        self.passed_tests = 0
        
    def setup_test_environment(self):
        """Setup test environment"""
        logger.info("🧪 Setting up test environment...")
        
        # Create test directory
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
        self.test_dir.mkdir(parents=True)
        
        # Clean up previous test documentation
        if self.notes_dir.exists():
            shutil.rmtree(self.notes_dir)
            
        # Clear trigger file
        if self.trigger_file.exists():
            self.trigger_file.unlink()
            
        # Create trigger file directory
        self.trigger_file.parent.mkdir(exist_ok=True)
        
        os.chdir(self.test_dir)
        logger.info(f"✅ Test environment setup complete: {self.test_dir}")
        
    def cleanup_test_environment(self):
        """Cleanup test environment"""
        logger.info("🧹 Cleaning up test environment...")
        
        try:
            if self.test_dir.exists():
                shutil.rmtree(self.test_dir)
                
            # Keep test documentation for review
            # if self.notes_dir.exists():
            #     shutil.rmtree(self.notes_dir)
                
        except Exception as e:
            logger.warning(f"Cleanup warning: {e}")
            
    def run_test(self, test_name: str, test_func) -> bool:
        """Run a single test and track results"""
        self.total_tests += 1
        logger.info(f"🎯 Running test: {test_name}")
        
        try:
            result = test_func()
            self.test_results[test_name] = {
                'status': 'PASS' if result else 'FAIL',
                'result': result,
                'timestamp': datetime.now()
            }
            
            if result:
                self.passed_tests += 1
                logger.info(f"✅ Test PASSED: {test_name}")
            else:
                logger.error(f"❌ Test FAILED: {test_name}")
                
            return result
            
        except Exception as e:
            self.test_results[test_name] = {
                'status': 'ERROR',
                'error': str(e),
                'timestamp': datetime.now()
            }
            logger.error(f"💥 Test ERROR: {test_name} - {e}")
            return False
    
    def test_command_trigger_generation(self) -> bool:
        """Test command execution trigger generation"""
        
        # Import command monitor
        import sys
        # Import hooks from current directory structure
        sys.path.append(str(Path.cwd()))
        from command_monitor import CommandExecutionHook
        
        # Create hook instance
        hook = CommandExecutionHook()
        hook.start_monitoring()
        
        # Simulate command execution
        cmd_info = hook.pre_command_hook("git commit -m 'test commit'", str(self.test_dir))
        hook.post_command_hook(cmd_info, 0, "Committed successfully")
        
        # Wait for trigger file generation
        time.sleep(2)
        
        # Check if trigger was generated
        if self.trigger_file.exists():
            with open(self.trigger_file, 'r') as f:
                triggers = json.load(f)
                
            if triggers and len(triggers) > 0:
                trigger = triggers[-1]  # Get latest trigger
                return (trigger['trigger_type'] == 'command_execution' and 
                       'git commit' in trigger['command'])
                       
        return False
    
    def test_mcp_server_initialization(self) -> bool:
        """Test MCP server can initialize properly"""
        
        try:
            # Test import
            import sys
            sys.path.append(str(self.auto_documenter_dir))
            from auto_documenter_monitor import AutoDocumenterMonitorServer
            
            # Test server creation
            server = AutoDocumenterMonitorServer()
            
            # Test that session monitor is created
            return hasattr(server, 'session_monitor') and server.session_monitor is not None
            
        except Exception as e:
            logger.error(f"MCP server initialization error: {e}")
            return False
    
    def test_task_completion_detection(self) -> bool:
        """Test task completion detection system"""
        
        try:
            import sys
            sys.path.append(str(self.auto_documenter_dir))
            from task_completion_detector import TaskCompletionDetector
            
            # Create detector with test callback
            detected_events = []
            
            def test_callback(event_data):
                detected_events.append(event_data)
            
            detector = TaskCompletionDetector(callback=test_callback)
            
            # Register a test agent invocation
            detector.register_agent_invocation("test-agent", "test task description")
            
            # Wait for processing
            time.sleep(1)
            
            # Check if event was detected
            return len(detected_events) > 0 and detected_events[0]['trigger_type'] == 'agent_invocation'
            
        except Exception as e:
            logger.error(f"Task completion detection error: {e}")
            return False
    
    def test_documentation_pipeline(self) -> bool:
        """Test documentation pipeline processing"""
        
        try:
            import sys
            sys.path.append(str(self.auto_documenter_dir))
            from documentation_pipeline import DocumentationPipeline
            
            # Create pipeline
            pipeline = DocumentationPipeline()
            
            # Test event data
            event_data = {
                'trigger_type': 'agent_invocation',
                'project_name': self.test_project,
                'timestamp': datetime.now(),
                'working_directory': str(self.test_dir),
                'context': {
                    'agent_name': 'test-agent',
                    'task_description': 'End-to-end test execution'
                }
            }
            
            # Process event
            doc_path = pipeline.process_task_completion(event_data)
            
            # Check if documentation was created
            if doc_path and Path(doc_path).exists():
                # Verify content
                with open(doc_path, 'r') as f:
                    content = f.read()
                
                return ('test-agent' in content and 
                       'End-to-end test execution' in content and
                       self.test_project in content)
                       
            return False
            
        except Exception as e:
            logger.error(f"Documentation pipeline error: {e}")
            return False
    
    def test_file_system_monitoring(self) -> bool:
        """Test file system change detection"""
        
        try:
            import sys
            sys.path.append(str(self.auto_documenter_dir))
            from task_completion_detector import TaskCompletionDetector
            
            # Create detector with test callback
            detected_events = []
            
            def test_callback(event_data):
                detected_events.append(event_data)
            
            detector = TaskCompletionDetector(callback=test_callback)
            detector.start_monitoring()
            
            # Create a test file
            test_file = self.test_dir / "README.md" 
            test_file.write_text("# Test Project\n\nThis is a test.")
            
            # Wait for file system detection
            time.sleep(3)
            
            detector.stop_monitoring()
            
            # Check if file change was detected
            for event in detected_events:
                if (event.get('trigger_type') == 'file_change' and 
                    'README.md' in str(event.get('context', {}).get('file', ''))):
                    return True
                    
            return False
            
        except Exception as e:
            logger.error(f"File system monitoring error: {e}")
            return False
    
    def test_integration_with_trigger_file(self) -> bool:
        """Test integration with command trigger file"""
        
        try:
            # Create a test trigger
            trigger_data = {
                'trigger_type': 'command_execution',
                'timestamp': datetime.now().isoformat(),
                'command': 'npm install express',
                'working_dir': str(self.test_dir),
                'exit_code': 0,
                'duration': 2.5,
                'project_name': self.test_project
            }
            
            # Write trigger file
            with open(self.trigger_file, 'w') as f:
                json.dump([trigger_data], f, indent=2)
            
            # Import and test session monitor
            import sys
            sys.path.append(str(self.auto_documenter_dir))
            from auto_documenter_monitor import SessionMonitor
            
            monitor = SessionMonitor()
            
            # Start monitoring (this should pick up the trigger file)
            monitor.start_monitoring()
            
            # Wait for processing
            time.sleep(3)
            
            monitor.stop_monitoring()
            
            # Check if documentation was generated
            expected_doc_dir = self.notes_dir / "implementation"
            if expected_doc_dir.exists():
                doc_files = list(expected_doc_dir.glob("*.md"))
                return len(doc_files) > 0
                
            return False
            
        except Exception as e:
            logger.error(f"Integration test error: {e}")
            return False
    
    def test_project_organization(self) -> bool:
        """Test project documentation organization"""
        
        try:
            import sys
            sys.path.append(str(self.auto_documenter_dir))
            from documentation_pipeline import DocumentationPipeline
            
            pipeline = DocumentationPipeline()
            
            # Generate different types of documentation
            test_events = [
                {
                    'trigger_type': 'agent_invocation',
                    'project_name': self.test_project,
                    'timestamp': datetime.now(),
                    'working_directory': str(self.test_dir),
                    'context': {'agent_name': 'test-agent', 'task_description': 'Implementation task'}
                },
                {
                    'trigger_type': 'significant_command',
                    'project_name': self.test_project,
                    'timestamp': datetime.now(),
                    'working_directory': str(self.test_dir),
                    'context': {'command': 'npm test', 'exit_code': 0}
                },
                {
                    'trigger_type': 'file_change',
                    'project_name': self.test_project,
                    'timestamp': datetime.now(),
                    'working_directory': str(self.test_dir),
                    'context': {'file': 'config.json', 'type': 'modification'}
                }
            ]
            
            # Process all events
            for event in test_events:
                pipeline.process_task_completion(event)
            
            # Check organization
            project_dir = self.notes_dir
            if not project_dir.exists():
                return False
                
            # Check for proper category organization
            expected_categories = ['implementation', 'testing', 'configuration']
            found_categories = [d.name for d in project_dir.iterdir() if d.is_dir()]
            
            # Check for project index
            readme_exists = (project_dir / "README.md").exists()
            
            return (len(set(expected_categories) & set(found_categories)) >= 2 and readme_exists)
            
        except Exception as e:
            logger.error(f"Project organization test error: {e}")
            return False
    
    def run_all_tests(self):
        """Run comprehensive test suite"""
        
        logger.info("🚀 Starting Auto-Documenter End-to-End Tests")
        logger.info("=" * 60)
        
        self.setup_test_environment()
        
        try:
            # Run all tests
            tests = [
                ("MCP Server Initialization", self.test_mcp_server_initialization),
                ("Task Completion Detection", self.test_task_completion_detection),
                ("Documentation Pipeline", self.test_documentation_pipeline),
                ("Command Trigger Generation", self.test_command_trigger_generation),
                ("File System Monitoring", self.test_file_system_monitoring),
                ("Integration with Trigger File", self.test_integration_with_trigger_file),
                ("Project Organization", self.test_project_organization),
            ]
            
            for test_name, test_func in tests:
                self.run_test(test_name, test_func)
                time.sleep(1)  # Brief pause between tests
                
        finally:
            self.cleanup_test_environment()
        
        # Print results
        self.print_test_results()
        
        return self.passed_tests == self.total_tests
    
    def print_test_results(self):
        """Print comprehensive test results"""
        
        logger.info("=" * 60)
        logger.info("📋 AUTO-DOCUMENTER END-TO-END TEST RESULTS")
        logger.info("=" * 60)
        
        for test_name, result in self.test_results.items():
            status = result['status']
            timestamp = result['timestamp'].strftime('%H:%M:%S')
            
            if status == 'PASS':
                logger.info(f"✅ {test_name} - PASSED ({timestamp})")
            elif status == 'FAIL':
                logger.info(f"❌ {test_name} - FAILED ({timestamp})")
            else:
                logger.info(f"💥 {test_name} - ERROR ({timestamp}): {result.get('error', 'Unknown')}")
        
        logger.info("=" * 60)
        logger.info(f"📊 SUMMARY: {self.passed_tests}/{self.total_tests} tests passed")
        
        success_rate = (self.passed_tests / self.total_tests) * 100 if self.total_tests > 0 else 0
        logger.info(f"🎯 Success Rate: {success_rate:.1f}%")
        
        if self.passed_tests == self.total_tests:
            logger.info("🎉 ALL TESTS PASSED! Auto-documenter is fully functional!")
            logger.info("✅ Automatic triggering system verified and operational")
        else:
            logger.info("⚠️ Some tests failed - review issues before deployment")
        
        logger.info("=" * 60)
        
        # Show documentation location
        if self.notes_dir.exists():
            logger.info(f"📝 Test documentation generated at: {self.notes_dir}")
            logger.info("🔍 Review generated documentation to verify quality")

def main():
    """Main test execution"""
    test_suite = AutoDocumenterEndToEndTest()
    success = test_suite.run_all_tests()
    
    exit(0 if success else 1)

if __name__ == "__main__":
    main()