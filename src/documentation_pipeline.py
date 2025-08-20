#!/usr/bin/env python3
"""
Automatic Documentation Pipeline
Processes task completion events and generates organized documentation
"""

import os
import json
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
import logging
import shutil
from config import config

logger = logging.getLogger(__name__)

class DocumentationPipeline:
    """Enhanced pipeline for automatic documentation generation"""
    
    def __init__(self):
        self.notes_base = config.docs_path
        self.auto_documenter_cli = config.cli_path
        self.templates_dir = config.templates_dir
        
        # Ensure directories exist
        self.notes_base.mkdir(parents=True, exist_ok=True)
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        
        # Documentation categories
        self.categories = {
            'implementation': 'Implementation and Development',
            'analysis': 'Analysis and Research', 
            'configuration': 'Configuration and Setup',
            'testing': 'Testing and Validation',
            'deployment': 'Deployment and Operations',
            'maintenance': 'Maintenance and Updates'
        }
        
    def process_task_completion(self, event_data: Dict[str, Any]) -> Optional[str]:
        """Process a task completion event and generate documentation"""
        try:
            # Extract event information
            trigger_type = event_data.get('trigger_type', 'unknown')
            context = event_data.get('context', {})
            project_name = event_data.get('project_name', 'general')
            timestamp = event_data.get('timestamp', datetime.now())
            
            logger.info(f"📝 Processing documentation for {project_name}: {trigger_type}")
            
            # Determine documentation type and category
            doc_type, category = self._classify_event(trigger_type, context)
            
            # Generate documentation content
            doc_content = self._generate_documentation_content(
                trigger_type, context, project_name, timestamp, doc_type
            )
            
            # Organize and store documentation
            doc_path = self._store_documentation(
                project_name, category, doc_content, timestamp, doc_type
            )
            
            # Update project index
            self._update_project_index(project_name, doc_path, doc_type, timestamp)
            
            logger.info(f"✅ Documentation generated: {doc_path}")
            return str(doc_path)
            
        except Exception as e:
            logger.error(f"Documentation processing error: {e}")
            return None
    
    def _classify_event(self, trigger_type: str, context: Dict[str, Any]) -> tuple[str, str]:
        """Classify the event to determine documentation type and category"""
        
        # Determine documentation type
        if trigger_type == 'agent_invocation':
            agent_name = context.get('agent_name', '').lower()
            if 'test' in agent_name:
                doc_type, category = 'testing-session', 'testing'
            elif 'deploy' in agent_name:
                doc_type, category = 'deployment-log', 'deployment'
            elif 'config' in agent_name:
                doc_type, category = 'configuration-update', 'configuration'
            else:
                doc_type, category = 'implementation-log', 'implementation'
                
        elif trigger_type == 'significant_command':
            command = context.get('command', '').lower()
            if any(cmd in command for cmd in ['git commit', 'git push', 'git merge']):
                doc_type, category = 'version-control', 'implementation'
            elif any(cmd in command for cmd in ['npm install', 'pip install']):
                doc_type, category = 'dependency-update', 'configuration'
            elif any(cmd in command for cmd in ['npm test', 'pytest', 'make test']):
                doc_type, category = 'test-execution', 'testing'
            elif any(cmd in command for cmd in ['docker build', 'docker run']):
                doc_type, category = 'deployment-activity', 'deployment'
            else:
                doc_type, category = 'command-execution', 'implementation'
                
        elif trigger_type == 'file_change':
            file_path = context.get('file', '').lower()
            if any(pattern in file_path for pattern in ['readme', 'doc', '.md']):
                doc_type, category = 'documentation-update', 'maintenance'
            elif any(pattern in file_path for pattern in ['test', 'spec']):
                doc_type, category = 'test-development', 'testing'
            elif any(pattern in file_path for pattern in ['config', 'settings']):
                doc_type, category = 'configuration-change', 'configuration'
            else:
                doc_type, category = 'file-modification', 'implementation'
                
        else:
            doc_type, category = 'general-activity', 'implementation'
        
        return doc_type, category
    
    def _generate_documentation_content(self, trigger_type: str, context: Dict[str, Any], 
                                      project_name: str, timestamp: datetime, 
                                      doc_type: str) -> str:
        """Generate formatted documentation content"""
        
        # Get project context
        project_dir = self._get_project_directory(project_name)
        working_dir = context.get('working_directory', project_dir)
        
        # Build documentation content
        content_parts = []
        
        # Header
        content_parts.append(f"# {doc_type.replace('-', ' ').title()}")
        content_parts.append(f"**Project**: {project_name}")
        content_parts.append(f"**Timestamp**: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        content_parts.append(f"**Trigger**: {trigger_type}")
        content_parts.append("")
        
        # Event details
        content_parts.append("## Event Details")
        
        if trigger_type == 'agent_invocation':
            agent_name = context.get('agent_name', 'Unknown')
            task_desc = context.get('task_description', 'No description')
            content_parts.extend([
                f"**Agent**: {agent_name}",
                f"**Task**: {task_desc}",
                ""
            ])
            
        elif trigger_type in ['significant_command', 'command_completion']:
            command = context.get('command', 'Unknown command')
            exit_code = context.get('exit_code', 'Unknown')
            content_parts.extend([
                f"**Command**: `{command}`",
                f"**Exit Code**: {exit_code}",
                f"**Working Directory**: `{working_dir}`",
                ""
            ])
            
        elif trigger_type == 'file_change':
            file_path = context.get('file', 'Unknown file')
            change_type = context.get('type', 'modification')
            content_parts.extend([
                f"**File**: `{file_path}`",
                f"**Change Type**: {change_type}",
                ""
            ])
        
        # Context information
        if len(context) > 3:  # More than basic fields
            content_parts.append("## Additional Context")
            for key, value in context.items():
                if key not in ['agent_name', 'task_description', 'command', 'exit_code', 'file', 'type']:
                    content_parts.append(f"**{key.replace('_', ' ').title()}**: {value}")
            content_parts.append("")
        
        # Project state capture
        project_state = self._capture_project_state(working_dir)
        if project_state:
            content_parts.append("## Project State")
            content_parts.extend(project_state)
            content_parts.append("")
        
        # Footer
        content_parts.extend([
            "---",
            f"*Auto-generated by Claude Code Auto-Documenter on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"
        ])
        
        return "\n".join(content_parts)
    
    def _capture_project_state(self, working_dir: str) -> List[str]:
        """Capture current project state information"""
        state_info = []
        
        try:
            working_path = Path(working_dir)
            
            # Git status if available
            if (working_path / ".git").exists():
                try:
                    result = subprocess.run(
                        ["git", "status", "--porcelain"],
                        cwd=working_dir,
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    if result.returncode == 0:
                        git_status = result.stdout.strip()
                        if git_status:
                            state_info.extend([
                                "**Git Status**:",
                                "```",
                                git_status,
                                "```",
                                ""
                            ])
                        else:
                            state_info.append("**Git Status**: Clean working directory")
                            state_info.append("")
                except:
                    pass
            
            # Recent files
            try:
                recent_files = []
                for file_path in working_path.rglob("*"):
                    if (file_path.is_file() and 
                        not any(skip in str(file_path) for skip in ['.git', '__pycache__', 'node_modules']) and
                        file_path.suffix in ['.py', '.js', '.ts', '.md', '.json', '.yaml', '.yml']):
                        
                        # Check if modified recently (last hour)
                        if file_path.stat().st_mtime > (datetime.now().timestamp() - 3600):
                            recent_files.append(str(file_path.relative_to(working_path)))
                
                if recent_files[:5]:  # Limit to 5 files
                    state_info.append("**Recently Modified Files**:")
                    for file_path in recent_files[:5]:
                        state_info.append(f"- `{file_path}`")
                    state_info.append("")
            except:
                pass
                
        except Exception as e:
            logger.debug(f"Project state capture error: {e}")
        
        return state_info
    
    def _store_documentation(self, project_name: str, category: str, content: str, 
                           timestamp: datetime, doc_type: str) -> Path:
        """Store documentation in organized structure"""
        
        # Create project directory
        project_dir = self.notes_base / project_name
        project_dir.mkdir(exist_ok=True)
        
        # Create category directory
        category_dir = project_dir / category
        category_dir.mkdir(exist_ok=True)
        
        # Generate filename
        date_str = timestamp.strftime("%Y-%m-%d")
        time_str = timestamp.strftime("%H%M%S")
        filename = f"{date_str}_{time_str}_{doc_type}.md"
        
        # Write documentation
        doc_path = category_dir / filename
        with open(doc_path, 'w') as f:
            f.write(content)
        
        return doc_path
    
    def _update_project_index(self, project_name: str, doc_path: Path, 
                            doc_type: str, timestamp: datetime):
        """Update project index with new documentation"""
        try:
            project_dir = self.notes_base / project_name
            index_path = project_dir / "README.md"
            
            # Create or update index
            if index_path.exists():
                with open(index_path, 'r') as f:
                    content = f.read()
            else:
                content = f"# {project_name} Documentation\n\n"
                content += "Auto-generated documentation index.\n\n"
                
                # Add category sections
                for cat_key, cat_name in self.categories.items():
                    content += f"## {cat_name}\n\n"
            
            # Add new entry
            relative_path = doc_path.relative_to(project_dir)
            date_str = timestamp.strftime("%Y-%m-%d %H:%M")
            doc_title = doc_type.replace('-', ' ').title()
            
            # Find appropriate section
            category = relative_path.parts[0]
            category_name = self.categories.get(category, category.title())
            
            section_marker = f"## {category_name}"
            if section_marker in content:
                # Insert after section header
                sections = content.split(section_marker)
                before_section = sections[0] + section_marker + "\n"
                after_section = "\n".join(sections[1:]) if len(sections) > 1 else ""
                
                new_entry = f"- [{doc_title}]({relative_path}) - {date_str}\n"
                content = before_section + new_entry + after_section
            else:
                # Add new section
                content += f"\n## {category_name}\n"
                content += f"- [{doc_title}]({relative_path}) - {date_str}\n"
            
            # Write updated index
            with open(index_path, 'w') as f:
                f.write(content)
                
        except Exception as e:
            logger.error(f"Index update error: {e}")
    
    def _get_project_directory(self, project_name: str) -> str:
        """Get the working directory for a project"""
        # Try to find project directory
        common_locations = [
            os.getcwd(),
            os.path.join(os.path.expanduser("~"), "Projects", project_name),
            os.path.join(os.path.expanduser("~"), project_name),
            os.path.join(os.path.expanduser("~"), ".claude", project_name)
        ]
        
        for location in common_locations:
            if os.path.exists(location):
                return location
                
        return os.getcwd()
    
    def generate_project_summary(self, project_name: str) -> Optional[str]:
        """Generate a comprehensive project summary"""
        try:
            project_dir = self.notes_base / project_name
            if not project_dir.exists():
                return None
                
            summary_content = []
            summary_content.append(f"# {project_name} - Project Summary")
            summary_content.append(f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            summary_content.append("")
            
            # Collect documentation by category
            for category_key, category_name in self.categories.items():
                category_dir = project_dir / category_key
                if category_dir.exists():
                    docs = list(category_dir.glob("*.md"))
                    if docs:
                        summary_content.append(f"## {category_name}")
                        summary_content.append(f"Total documents: {len(docs)}")
                        
                        # Recent documents
                        recent_docs = sorted(docs, key=lambda x: x.stat().st_mtime, reverse=True)[:3]
                        summary_content.append("Recent activity:")
                        for doc in recent_docs:
                            mod_time = datetime.fromtimestamp(doc.stat().st_mtime)
                            summary_content.append(f"- {doc.name} ({mod_time.strftime('%Y-%m-%d %H:%M')})")
                        summary_content.append("")
            
            # Write summary
            summary_path = project_dir / "PROJECT_SUMMARY.md"
            with open(summary_path, 'w') as f:
                f.write("\n".join(summary_content))
                
            return str(summary_path)
            
        except Exception as e:
            logger.error(f"Project summary generation error: {e}")
            return None