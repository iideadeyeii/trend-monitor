"""
Agentic System Framework
AutoGen-based multi-agent system with MCP integration and Agent Lightning training
"""

from .config_manager import ConfigManager
from .agent_factory import AgentFactory
from .mcp_client import MCPClient
from .trainable_agent import TrainableAgent

__version__ = "2.0.0"
__all__ = ["ConfigManager", "AgentFactory", "MCPClient", "TrainableAgent"]
