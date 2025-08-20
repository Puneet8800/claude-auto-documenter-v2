#!/usr/bin/env python3
"""
Auto-Documenter MCP Server
Monitors Claude Code session activity and automatically triggers documentation generation
"""

import asyncio
import json
import logging
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence
from dataclasses import dataclass
import threading
import queue
import psutil
import signal
from config import config
from task_completion_detector import TaskCompletionDetector
from documentation_pipeline import DocumentationPipeline

# MCP Protocol imports
from mcp.server import Server
from mcp.server.models import InitializationOptions
import mcp.server.stdio
import mcp.types as types

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-5s | %(name)-20s | %(message)s',
    handlers=[
        logging.FileHandler(str(config.log_file)),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

@dataclass
class TaskCompletionEvent:
    """Represents a completed task that should be documented"""
    agent_name: str
    task_description: str
    working_directory: str
    completion_time: datetime
    context: Dict[str, Any]

@dataclass
class CommandExecutionEvent:
    """Represents a completed command execution"""
    command: str
    exit_code: int
    output: str
    working_directory: str
    execution_time: datetime
    duration_ms: int

class SessionMonitor:
    """Monitors Claude Code session activity for documentation triggers"""
    
    def __init__(self):
        self.event_queue = queue.Queue()
        self.monitoring = False
        self.notes_md_path = config.docs_path
        self.auto_documenter_cli = config.cli_path
        
        # Enhanced task completion detection
        self.task_detector = TaskCompletionDetector(callback=self._handle_completion_event)
        
        # Enhanced documentation pipeline
        self.doc_pipeline = DocumentationPipeline()
        
        # Command monitoring integration
        self.trigger_file = config.trigger_file
        self.last_trigger_check = time.time()
        
    def start_monitoring(self):
        """Start monitoring session activity"""
        if not self.monitoring:
            self.monitoring = True
            self.task_detector.start_monitoring()
            self._start_trigger_monitoring()
            logger.info("🔍 Enhanced session monitoring started")
    
    def stop_monitoring(self):
        """Stop monitoring session activity"""
        self.monitoring = False
        self.task_detector.stop_monitoring()
        logger.info("🛑 Session monitoring stopped")
    
    def _handle_completion_event(self, event_data: Dict[str, Any]):
        """Handle completion events from the enhanced detector"""
        try:
            trigger_type = event_data.get('trigger_type', 'unknown')
            context = event_data.get('context', {})
            project_name = event_data.get('project_name', 'general')
            
            logger.info(f"📝 Triggering documentation for {trigger_type}: {project_name}")
            
            # Create appropriate event for documentation
            if trigger_type in ['agent_invocation', 'significant_command']:
                event = TaskCompletionEvent(
                    agent_name=context.get('agent_name', 'auto-detected'),
                    task_description=context.get('task_description', f'{trigger_type} completion'),
                    working_directory=event_data.get('working_directory', os.getcwd()),
                    completion_time=event_data.get('timestamp', datetime.now()),
                    context=context
                )
                self._trigger_documentation(event)
            
            elif trigger_type in ['command_completion', 'file_change']:
                cmd_event = CommandExecutionEvent(
                    command=context.get('command', 'file_change'),
                    exit_code=context.get('exit_code', 0),
                    output=context.get('output', ''),
                    working_directory=event_data.get('working_directory', os.getcwd()),
                    execution_time=event_data.get('timestamp', datetime.now()),
                    duration_ms=0
                )
                self._trigger_documentation(cmd_event)
                
        except Exception as e:
            logger.error(f"Completion event handling error: {e}")
    
    def register_agent_completion(self, agent_name: str, task_description: str):
        """Register an agent task completion for tracking"""
        self.task_detector.register_agent_invocation(agent_name, task_description)
    
    def register_command_execution(self, command: str, exit_code: int = 0):
        """Register a command execution for tracking"""
        self.task_detector.register_command_execution(command, exit_code)
    
    def _start_trigger_monitoring(self):
        """Start monitoring for command execution triggers"""
        def monitor_triggers():
            while self.monitoring:
                try:
                    self._check_command_triggers()
                    time.sleep(1)  # Check every second
                except Exception as e:
                    logger.debug(f"Trigger monitoring error: {e}")
                    time.sleep(5)
        
        thread = threading.Thread(target=monitor_triggers, daemon=True)
        thread.start()
        logger.info("📡 Command trigger monitoring started")
    
    def _check_command_triggers(self):
        """Check for new command execution triggers"""
        try:
            if not self.trigger_file.exists():
                return
                
            # Get file modification time
            file_mtime = self.trigger_file.stat().st_mtime
            
            if file_mtime <= self.last_trigger_check:
                return  # No new triggers
            
            # Read and process new triggers
            with open(self.trigger_file, 'r') as f:
                triggers = json.load(f)
            
            # Process only new triggers (after last check)
            for trigger in triggers:
                trigger_time = datetime.fromisoformat(trigger['timestamp']).timestamp()
                if trigger_time > self.last_trigger_check:
                    self._process_command_trigger(trigger)
            
            self.last_trigger_check = file_mtime
            
        except Exception as e:
            logger.debug(f"Command trigger check error: {e}")
    
    def _process_command_trigger(self, trigger_data: Dict[str, Any]):
        """Process a command execution trigger"""
        try:
            logger.info(f"🎯 Processing command trigger: {trigger_data['command']}")
            
            # Create command execution event
            cmd_event = CommandExecutionEvent(
                command=trigger_data['command'],
                exit_code=trigger_data['exit_code'],
                output="",
                working_directory=trigger_data['working_dir'],
                execution_time=datetime.fromisoformat(trigger_data['timestamp']),
                duration_ms=int(trigger_data.get('duration', 0) * 1000)
            )
            
            # Trigger documentation
            self._trigger_documentation(cmd_event)
            
        except Exception as e:
            logger.error(f"Command trigger processing error: {e}")
    
    def _trigger_documentation(self, event):
        """Trigger automatic documentation generation using enhanced pipeline"""
        try:
            if isinstance(event, TaskCompletionEvent):
                self._document_task_completion_enhanced(event)
            elif isinstance(event, CommandExecutionEvent):
                self._document_command_execution_enhanced(event)
                
        except Exception as e:
            logger.error(f"Documentation trigger error: {e}")
    
    def _document_task_completion_enhanced(self, event: TaskCompletionEvent):
        """Generate enhanced documentation for task completion"""
        try:
            # Prepare event data for the documentation pipeline
            event_data = {
                'trigger_type': 'agent_invocation',
                'project_name': Path(event.working_directory).name or "general",
                'timestamp': event.completion_time,
                'working_directory': event.working_directory,
                'context': {
                    'agent_name': event.agent_name,
                    'task_description': event.task_description,
                    **event.context
                }
            }
            
            # Process through enhanced pipeline
            doc_path = self.doc_pipeline.process_task_completion(event_data)
            
            if doc_path:
                logger.info(f"✅ Enhanced auto-documentation created: {doc_path}")
            else:
                logger.warning(f"⚠️ Enhanced documentation failed for {event.agent_name}")
                
        except Exception as e:
            logger.error(f"Enhanced task documentation error: {e}")
    
    def _document_command_execution_enhanced(self, event: CommandExecutionEvent):
        """Generate enhanced documentation for command execution"""
        try:
            # Prepare event data for the documentation pipeline
            event_data = {
                'trigger_type': 'significant_command',
                'project_name': Path(event.working_directory).name or "general",
                'timestamp': event.execution_time,
                'working_directory': event.working_directory,
                'context': {
                    'command': event.command,
                    'exit_code': event.exit_code,
                    'duration': event.duration_ms / 1000.0,
                    'output': event.output[:500] if event.output else "",
                    'success': event.exit_code == 0
                }
            }
            
            # Process through enhanced pipeline
            doc_path = self.doc_pipeline.process_task_completion(event_data)
            
            if doc_path:
                logger.info(f"✅ Enhanced command documentation created: {doc_path}")
            else:
                logger.debug(f"Enhanced documentation skipped for: {event.command}")
                
        except Exception as e:
            logger.error(f"Enhanced command documentation error: {e}")
    
    def _document_task_completion(self, event: TaskCompletionEvent):
        """Legacy documentation method - fallback"""
        try:
            logger.info(f"📝 Fallback documentation for {event.agent_name}")
            self._document_task_completion_enhanced(event)
        except Exception as e:
            logger.error(f"Fallback task documentation error: {e}")
    
    def _document_command_execution(self, event: CommandExecutionEvent):
        """Legacy documentation method - fallback"""
        try:
            logger.info(f"📝 Fallback documentation for command: {event.command}")
            self._document_command_execution_enhanced(event)
        except Exception as e:
            logger.error(f"Fallback command documentation error: {e}")

class AutoDocumenterMonitorServer:
    """Main MCP Server for auto-documenter monitoring"""
    
    def __init__(self):
        self.server = Server("auto-documenter-monitor")
        self.session_monitor = SessionMonitor()
        self.setup_tools()
        
    def setup_tools(self):
        """Setup MCP tools for the server"""
        
        @self.server.call_tool()
        async def start_auto_monitoring() -> Sequence[types.TextContent]:
            """Start automatic documentation monitoring"""
            try:
                self.session_monitor.start_monitoring()
                return [types.TextContent(
                    type="text",
                    text="✅ Auto-documenter monitoring started successfully"
                )]
            except Exception as e:
                return [types.TextContent(
                    type="text",
                    text=f"❌ Failed to start monitoring: {e}"
                )]
        
        @self.server.call_tool()
        async def stop_auto_monitoring() -> Sequence[types.TextContent]:
            """Stop automatic documentation monitoring"""
            try:
                self.session_monitor.stop_monitoring()
                return [types.TextContent(
                    type="text",
                    text="🛑 Auto-documenter monitoring stopped"
                )]
            except Exception as e:
                return [types.TextContent(
                    type="text",
                    text=f"❌ Failed to stop monitoring: {e}"
                )]
        
        @self.server.call_tool()
        async def get_monitoring_status() -> Sequence[types.TextContent]:
            """Get current monitoring status"""
            try:
                status = "🟢 ACTIVE" if self.session_monitor.monitoring else "🔴 INACTIVE"
                queue_size = self.session_monitor.event_queue.qsize()
                
                status_text = f"""
Auto-Documenter Monitoring Status: {status}
Event Queue Size: {queue_size}
Notes Directory: {self.session_monitor.notes_md_path}
CLI Tool: {self.session_monitor.auto_documenter_cli}
Last Check: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
                return [types.TextContent(
                    type="text",
                    text=status_text.strip()
                )]
            except Exception as e:
                return [types.TextContent(
                    type="text",
                    text=f"❌ Status check failed: {e}"
                )]
        
        @self.server.call_tool()
        async def trigger_manual_documentation(
            project_name: str = "general",
            documentation_type: str = "manual"
        ) -> Sequence[types.TextContent]:
            """Manually trigger documentation generation"""
            try:
                event = TaskCompletionEvent(
                    agent_name="manual-trigger",
                    task_description=f"Manual documentation trigger - {documentation_type}",
                    working_directory=os.getcwd(),
                    completion_time=datetime.now(),
                    context={"trigger": "manual", "type": documentation_type}
                )
                
                self.session_monitor._trigger_documentation(event)
                
                return [types.TextContent(
                    type="text",
                    text=f"✅ Manual documentation triggered for project: {project_name}"
                )]
            except Exception as e:
                return [types.TextContent(
                    type="text",
                    text=f"❌ Manual trigger failed: {e}"
                )]
    
    async def run(self):
        """Run the MCP server"""
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="auto-documenter-monitor",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=None,
                        experimental_capabilities={}
                    )
                )
            )

async def main():
    """Main entry point for auto-documenter monitor server"""
    # Setup comprehensive logging
    config.log_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info("🚀 Starting Auto-Documenter Monitor Server")
    logger.info("📊 Monitoring Claude Code session activity for automatic documentation")
    
    try:
        # Create and run server
        server = AutoDocumenterMonitorServer()
        logger.info("✅ Auto-Documenter Monitor Server initialized successfully")
        await server.run()
        
    except Exception as e:
        logger.error(f"❌ Failed to start auto-documenter monitor server: {e}")
        raise

if __name__ == "__main__":
    # Handle graceful shutdown
    def signal_handler(signum, frame):
        logger.info("🛑 Received shutdown signal")
        exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    print("🚀 Starting Auto-Documenter Monitor Server")
    print("📊 Monitoring for automatic documentation triggers")
    print("🏆 Enhanced Claude Code experience with automatic documentation")
    asyncio.run(main())