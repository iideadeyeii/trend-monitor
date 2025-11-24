"""
Configuration Manager for Agentic System
Handles loading and managing configuration from YAML and environment variables
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from dotenv import load_dotenv


class ConfigManager:
    """Manages system configuration from YAML files and environment variables"""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize ConfigManager

        Args:
            config_path: Path to config.yaml file. If None, uses default location.
        """
        # Determine project root (parent of framework directory)
        self.project_root = Path(__file__).parent.parent

        # Load environment variables
        env_path = self.project_root / ".env"
        load_dotenv(dotenv_path=env_path)

        # Set config path
        if config_path is None:
            config_path = self.project_root / "config" / "config.yaml"
        else:
            config_path = Path(config_path)

        self.config_path = config_path
        self.config = self._load_config()
        self._substitute_env_vars()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def _substitute_env_vars(self):
        """Recursively substitute environment variables in config"""
        def substitute(obj):
            if isinstance(obj, dict):
                return {k: substitute(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [substitute(item) for item in obj]
            elif isinstance(obj, str) and obj.startswith("${") and obj.endswith("}"):
                env_var = obj[2:-1]
                return os.getenv(env_var, obj)
            return obj

        self.config = substitute(self.config)

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation

        Args:
            key_path: Configuration key in dot notation (e.g., "mcp.server_url")
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        value = self.config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def get_agent_config(self, agent_type: str) -> Dict[str, Any]:
        """Get configuration for specific agent type"""
        return self.get(f"agents.{agent_type}", {})

    def get_mcp_config(self) -> Dict[str, Any]:
        """Get MCP server configuration"""
        return self.get("mcp", {})

    def get_autogen_config(self) -> Dict[str, Any]:
        """Get AutoGen configuration"""
        return self.get("autogen", {})

    def get_skills_config(self) -> Dict[str, Any]:
        """Get skills configuration"""
        return self.get("skills", {})

    def get_knowledge_config(self) -> Dict[str, Any]:
        """Get knowledge base configuration"""
        return self.get("knowledge", {})

    def is_mcp_enabled(self) -> bool:
        """Check if MCP integration is enabled"""
        return self.get("mcp.enabled", False)

    def get_log_config(self) -> Dict[str, Any]:
        """Get logging configuration"""
        return {
            "level": self.get("system.log_level", "INFO"),
            "dir": self.resolve_path(self.get("system.log_dir", "../logs"))
        }

    def resolve_path(self, path: str) -> Path:
        """Resolve path relative to project root"""
        path = Path(path)
        if not path.is_absolute():
            path = self.project_root / path
        return path.resolve()

    def __repr__(self):
        return f"ConfigManager(config_path={self.config_path})"
