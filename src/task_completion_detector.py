#!/usr/bin/env python3
"""
Task Completion Detection System
Enhanced monitoring for Claude Code session activity
"""

import os
import time
import json
import logging
import threading
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from config import config
import watchdog.observers
import watchdog.events
import psutil

logger = logging.getLogger(__name__)

class TaskCompletionDetector:
    """Enhanced detection system for task completions and meaningful activities"""
    
    def __init__(self, callback: Callable = None):
        self.callback = callback
        self.monitoring = False
        self.observers = []
        
        # Configuration
        self.claude_dir = config.claude_dir
        self.notes_dir = config.docs_path
        self.working_dir = Path.cwd()
        
        # Detection state
        self.last_activity_time = time.time()
        self.recent_commands = []
        self.recent_file_changes = []
        self.agent_invocations = []
        
        # Patterns for detecting meaningful activity
        self.significant_commands = [
            'git commit', 'git push', 'git pull', 'git merge',
            'npm install', 'npm run', 'npm build', 'npm test',
            'pip install', 'pip uninstall', 
            'docker build', 'docker run', 'docker compose',
            'make', 'mvn', 'cargo build', 'cargo run',
            'python', 'node', 'npm start'
        ]
        
        self.completion_indicators = [
            'task completed', 'agent finished', 'process completed',
            'build successful', 'tests passed', 'deployment complete',
            '✅', 'SUCCESS', 'COMPLETED', 'DONE'
        ]
        
    def start_monitoring(self):
        """Start comprehensive monitoring"""
        if self.monitoring:
            return
            
        self.monitoring = True
        logger.info("🔍 Starting enhanced task completion detection")
        
        # Start file system monitoring
        self._start_file_monitoring()
        
        # Start process monitoring
        self._start_process_monitoring()
        
        # Start log monitoring
        self._start_log_monitoring()
        
    def stop_monitoring(self):
        """Stop all monitoring"""
        self.monitoring = False
        
        # Stop file system observers
        for observer in self.observers:
            observer.stop()
            observer.join()
        self.observers.clear()
        
        logger.info("🛑 Task completion detection stopped")
        
    def _start_file_monitoring(self):
        """Monitor file system changes for project activity"""
        try:
            from watchdog.observers import Observer
            from watchdog.events import FileSystemEventHandler
            
            class ProjectFileHandler(FileSystemEventHandler):
                def __init__(self, detector):
                    self.detector = detector
                    
                def on_modified(self, event):
                    if not event.is_directory:
                        self.detector._handle_file_change(event.src_path)
                        
                def on_created(self, event):
                    if not event.is_directory:
                        self.detector._handle_file_change(event.src_path)
            
            # Monitor current working directory
            observer = Observer()
            observer.schedule(
                ProjectFileHandler(self), 
                str(self.working_dir), 
                recursive=True
            )
            observer.start()
            self.observers.append(observer)
            
            # Monitor .claude directory for configuration changes
            claude_observer = Observer()
            claude_observer.schedule(
                ProjectFileHandler(self),
                str(self.claude_dir),
                recursive=True
            )
            claude_observer.start()
            self.observers.append(claude_observer)
            
            logger.info("📁 File system monitoring started")
            
        except ImportError:
            logger.warning("watchdog not available, file monitoring disabled")
        except Exception as e:
            logger.error(f"File monitoring setup failed: {e}")
    
    def _start_process_monitoring(self):
        """Monitor running processes for completion"""
        def monitor_processes():
            while self.monitoring:
                try:
                    self._check_process_activity()
                    time.sleep(3)
                except Exception as e:
                    logger.debug(f"Process monitoring error: {e}")
                    time.sleep(5)
        
        thread = threading.Thread(target=monitor_processes, daemon=True)
        thread.start()
        logger.info("⚙️ Process monitoring started")
    
    def _start_log_monitoring(self):
        """Monitor Claude Code logs for completion indicators"""
        def monitor_logs():
            last_position = {}
            
            while self.monitoring:
                try:
                    log_files = [
                        str(config.claude_log_file),
                        str(config.log_file),
                        "/tmp/claude_session.log"
                    ]
                    
                    for log_file in log_files:
                        if os.path.exists(log_file):
                            self._check_log_file(log_file, last_position)
                    
                    time.sleep(2)
                except Exception as e:
                    logger.debug(f"Log monitoring error: {e}")
                    time.sleep(5)
        
        thread = threading.Thread(target=monitor_logs, daemon=True)
        thread.start()
        logger.info("📝 Log monitoring started")
    
    def _handle_file_change(self, file_path: str):
        """Handle detected file changes"""
        try:
            path = Path(file_path)
            
            # Filter out temporary and system files
            if any(pattern in path.name for pattern in ['.tmp', '.swp', '.DS_Store', '__pycache__']):
                return
                
            # Track significant file changes
            if path.suffix in ['.py', '.js', '.ts', '.json', '.yaml', '.yml', '.md', '.txt']:
                self.recent_file_changes.append({
                    'path': file_path,
                    'timestamp': datetime.now(),
                    'type': 'modification'
                })
                
                # Detect project completion patterns
                if self._is_completion_file_change(path):
                    self._trigger_completion_detection('file_change', {
                        'file': file_path,
                        'type': 'significant_modification'
                    })
                    
        except Exception as e:
            logger.debug(f"File change handling error: {e}")
    
    def _check_process_activity(self):
        """Check for significant process completions"""
        try:
            # Monitor for completion of significant processes
            current_processes = set(p.name() for p in psutil.process_iter(['name']))
            
            # Detect when long-running processes complete
            completion_processes = ['git', 'npm', 'pip', 'docker', 'python', 'node']
            
            for proc_name in completion_processes:
                if proc_name not in current_processes:
                    # Process may have completed
                    self._check_recent_command_completion(proc_name)
                    
        except Exception as e:
            logger.debug(f"Process activity check error: {e}")
    
    def _check_log_file(self, log_file: str, last_positions: Dict[str, int]):
        """Check log file for completion indicators"""
        try:
            current_size = os.path.getsize(log_file)
            last_pos = last_positions.get(log_file, 0)
            
            if current_size > last_pos:
                with open(log_file, 'r') as f:
                    f.seek(last_pos)
                    new_content = f.read()
                    
                # Check for completion indicators
                for line in new_content.split('\n'):
                    if any(indicator in line.lower() for indicator in self.completion_indicators):
                        self._trigger_completion_detection('log_indicator', {
                            'log_file': log_file,
                            'line': line.strip(),
                            'indicator': 'completion_pattern'
                        })
                
                last_positions[log_file] = current_size
                
        except Exception as e:
            logger.debug(f"Log file check error: {e}")
    
    def _is_completion_file_change(self, path: Path) -> bool:
        """Determine if file change indicates task completion"""
        try:
            # Check for completion indicators in file names
            completion_files = [
                'README.md', 'CHANGELOG.md', 'COMPLETION.md',
                'requirements.txt', 'package.json', 'Cargo.toml'
            ]
            
            if path.name in completion_files:
                return True
                
            # Check for documentation files
            if 'doc' in path.name.lower() or 'readme' in path.name.lower():
                return True
                
            # Check for test files completion
            if 'test' in path.name.lower() and path.suffix in ['.py', '.js', '.ts']:
                return True
                
            return False
            
        except Exception as e:
            logger.debug(f"Completion file check error: {e}")
            return False
    
    def _check_recent_command_completion(self, process_name: str):
        """Check if recent command of this type completed"""
        try:
            # Look at recent commands to see if this process was expected to complete
            recent_time = datetime.now() - timedelta(minutes=5)
            
            for cmd_info in self.recent_commands:
                if (cmd_info.get('timestamp', datetime.min) > recent_time and 
                    process_name in cmd_info.get('command', '')):
                    
                    self._trigger_completion_detection('command_completion', {
                        'process': process_name,
                        'command': cmd_info.get('command', ''),
                        'type': 'process_completion'
                    })
                    break
                    
        except Exception as e:
            logger.debug(f"Command completion check error: {e}")
    
    def _trigger_completion_detection(self, trigger_type: str, context: Dict[str, Any]):
        """Trigger completion detection callback"""
        try:
            detection_event = {
                'trigger_type': trigger_type,
                'timestamp': datetime.now(),
                'context': context,
                'working_directory': str(self.working_dir),
                'project_name': self.working_dir.name
            }
            
            logger.info(f"🎯 Task completion detected: {trigger_type}")
            
            if self.callback:
                self.callback(detection_event)
                
        except Exception as e:
            logger.error(f"Completion detection trigger error: {e}")
    
    def register_command_execution(self, command: str, exit_code: int = 0):
        """Register a command execution for tracking"""
        self.recent_commands.append({
            'command': command,
            'exit_code': exit_code,
            'timestamp': datetime.now()
        })
        
        # Keep only recent commands
        cutoff_time = datetime.now() - timedelta(minutes=10)
        self.recent_commands = [
            cmd for cmd in self.recent_commands 
            if cmd.get('timestamp', datetime.min) > cutoff_time
        ]
        
        # Check if this is a significant command completion
        if any(sig_cmd in command for sig_cmd in self.significant_commands):
            self._trigger_completion_detection('significant_command', {
                'command': command,
                'exit_code': exit_code,
                'type': 'command_execution'
            })
    
    def register_agent_invocation(self, agent_name: str, task_description: str):
        """Register an agent invocation for tracking"""
        self.agent_invocations.append({
            'agent_name': agent_name,
            'task_description': task_description,
            'timestamp': datetime.now()
        })
        
        # Trigger completion detection for agent invocations
        self._trigger_completion_detection('agent_invocation', {
            'agent_name': agent_name,
            'task_description': task_description,
            'type': 'agent_task'
        })
    
    def get_activity_summary(self) -> Dict[str, Any]:
        """Get summary of recent activity"""
        return {
            'recent_commands': len(self.recent_commands),
            'recent_file_changes': len(self.recent_file_changes),
            'agent_invocations': len(self.agent_invocations),
            'last_activity': self.last_activity_time,
            'monitoring_active': self.monitoring
        }