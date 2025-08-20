"""
Configuration management for Auto-Documenter
Provides centralized configuration with environment variable support
"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """Centralized configuration for Auto-Documenter"""
    
    def __init__(self):
        # Documentation storage path
        self.docs_path = Path(os.getenv(
            "AUTO_DOC_DOCS_PATH", 
            os.path.join(os.path.expanduser("~"), "auto-docs")
        ))
        
        # Claude directories
        self.claude_dir = Path(os.getenv(
            "CLAUDE_AGENTS_PATH",
            os.path.join(os.path.expanduser("~"), ".claude")
        )).parent
        
        self.agents_dir = Path(os.getenv(
            "CLAUDE_AGENTS_PATH",
            os.path.join(os.path.expanduser("~"), ".claude", "agents")
        ))
        
        # CLI script path
        self.cli_path = Path(os.getenv(
            "AUTO_DOC_CLI_PATH",
            os.path.join(os.getcwd(), "scripts", "auto-documenter-cli.sh")
        ))
        
        # Logging configuration
        self.log_dir = Path(os.getenv(
            "AUTO_DOC_LOG_DIR",
            os.path.join(self.claude_dir, "logs")
        ))
        
        # Temporary files
        self.tmp_dir = Path(os.getenv(
            "AUTO_DOC_TMP_DIR",
            os.path.join(self.claude_dir, "tmp")
        ))
        
        # Templates directory
        self.templates_dir = Path(os.getenv(
            "AUTO_DOC_TEMPLATE_DIR",
            os.path.join(self.claude_dir, "templates")
        ))
        
        # Performance settings
        self.max_retries = int(os.getenv("AUTO_DOC_MAX_RETRIES", "3"))
        self.retry_delay = int(os.getenv("AUTO_DOC_RETRY_DELAY", "1000"))
        self.max_concurrent_tasks = int(os.getenv("AUTO_DOC_MAX_CONCURRENT_TASKS", "5"))
        self.watch_debounce_delay = int(os.getenv("AUTO_DOC_WATCH_DEBOUNCE_DELAY", "500"))
        
        # Feature flags
        self.debug = os.getenv("AUTO_DOC_DEBUG", "false").lower() == "true"
        self.git_integration = os.getenv("AUTO_DOC_GIT_INTEGRATION", "true").lower() == "true"
        self.include_content = os.getenv("AUTO_DOC_INCLUDE_CONTENT", "false").lower() == "true"
        self.max_content_size = int(os.getenv("AUTO_DOC_MAX_CONTENT_SIZE", "10240"))
        
        # File patterns
        watch_patterns = os.getenv(
            "AUTO_DOC_WATCH_PATTERNS", 
            "**/*.js,**/*.ts,**/*.py,**/*.md,**/*.json"
        )
        self.watch_patterns = [p.strip() for p in watch_patterns.split(",")]
        
        ignore_patterns = os.getenv(
            "AUTO_DOC_IGNORE_PATTERNS",
            "node_modules/**,.git/**,dist/**,build/**"
        )
        self.ignore_patterns = [p.strip() for p in ignore_patterns.split(",")]
        
        # Ensure directories exist
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure all required directories exist"""
        directories = [
            self.docs_path,
            self.log_dir,
            self.tmp_dir,
            self.templates_dir
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @property
    def trigger_file(self) -> Path:
        """Path to the documentation trigger file"""
        return self.tmp_dir / "doc_triggers.json"
    
    @property
    def log_file(self) -> Path:
        """Path to the main log file"""
        return self.log_dir / "auto_documenter_monitor.log"
    
    @property
    def claude_log_file(self) -> Path:
        """Path to the Claude log file"""
        return self.log_dir / "claude.log"
    
    def get_log_files(self) -> list[Path]:
        """Get list of all log files to monitor"""
        return [
            self.claude_log_file,
            self.log_file,
        ]
    
    def get_project_path(self, project_name: str) -> Optional[Path]:
        """Try to find the project directory"""
        common_locations = [
            Path.cwd(),
            Path.home() / "Projects" / project_name,
            Path.home() / project_name,
            self.claude_dir / project_name
        ]
        
        for location in common_locations:
            if location.exists():
                return location
        
        return None


# Global configuration instance
config = Config()