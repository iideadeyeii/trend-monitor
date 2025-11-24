"""
Agent Factory for creating and managing AutoGen agents
"""

import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
import importlib.util
import json


class AgentFactory:
    """Factory for creating and managing agents"""

    def __init__(self, config_manager, mcp_client=None):
        """
        Initialize Agent Factory

        Args:
            config_manager: ConfigManager instance
            mcp_client: Optional MCPClient instance
        """
        self.config = config_manager
        self.mcp_client = mcp_client
        self.logger = logging.getLogger(__name__)
        self.agents = {}
        self.skills = {}
        self.agent_configs = {}  # Store loaded agent configs from JSON

        # Load skills if auto_load is enabled
        if self.config.get("skills.auto_load", False):
            self._load_skills()

        # Load agent configs from JSON files
        self._load_agent_configs()

    def _load_skills(self):
        """Load skills from skills directory"""
        skills_dir = self.config.resolve_path(
            self.config.get("skills.directory", "../skills")
        )

        if not skills_dir.exists():
            self.logger.warning(f"Skills directory not found: {skills_dir}")
            return

        enabled_skills = self.config.get("skills.enabled", [])

        # Load Python files from skills directory
        for skill_file in skills_dir.glob("*.py"):
            if skill_file.name.startswith("_"):
                continue

            skill_name = skill_file.stem
            if enabled_skills and skill_name not in enabled_skills:
                continue

            try:
                # Dynamically import skill module
                spec = importlib.util.spec_from_file_location(skill_name, skill_file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)

                # Look for skill function or class
                if hasattr(module, "register_skill"):
                    skill = module.register_skill()
                    self.skills[skill_name] = skill
                    self.logger.info(f"Loaded skill: {skill_name}")
                else:
                    self.logger.warning(
                        f"Skill {skill_name} missing register_skill() function"
                    )

            except Exception as e:
                self.logger.error(f"Failed to load skill {skill_name}: {e}")

    def _load_agent_configs(self):
        """Load agent configurations from JSON files in agents/ directory"""
        agents_dir = self.config.resolve_path(
            self.config.get("agents.directory", "../agents")
        )

        if not agents_dir.exists():
            self.logger.warning(f"Agents directory not found: {agents_dir}")
            return

        # Load all JSON files from agent subdirectories
        for json_file in agents_dir.rglob("*.json"):
            try:
                with open(json_file, 'r') as f:
                    agent_config = json.load(f)

                agent_name = agent_config.get("name")
                if agent_name:
                    self.agent_configs[agent_name] = agent_config
                    self.logger.info(f"Loaded agent config: {agent_name}")

            except Exception as e:
                self.logger.error(f"Failed to load agent config {json_file}: {e}")

        self.logger.info(f"Loaded {len(self.agent_configs)} agent configurations")

    def create_agent(self, agent_type: str, **kwargs) -> Any:
        """
        Create an agent of the specified type

        Args:
            agent_type: Type of agent (code, research, creative, automation, custom)
            **kwargs: Additional agent configuration

        Returns:
            Created agent instance
        """
        agent_config = self.config.get_agent_config(agent_type)

        if not agent_config.get("enabled", False):
            raise ValueError(f"Agent type '{agent_type}' is not enabled")

        # Import agent module
        try:
            from autogen import AssistantAgent, UserProxyAgent, ConversableAgent
        except ImportError:
            self.logger.error("AutoGen not installed. Install with: pip install pyautogen")
            raise

        # Get AutoGen config
        llm_config = self.config.get("autogen.default_llm_config", {})
        config_list = self.config.get("autogen.config_list", [])

        # Build agent configuration
        agent_llm_config = {
            **llm_config,
            "config_list": config_list,
            **kwargs.get("llm_config", {})
        }

        # Agent-specific configuration
        agent_name = kwargs.get("name", f"{agent_type}_agent")
        system_message = kwargs.get("system_message", self._get_system_message(agent_type))

        # Create agent
        agent = AssistantAgent(
            name=agent_name,
            system_message=system_message,
            llm_config=agent_llm_config,
        )

        # Register skills
        agent_skills = agent_config.get("skills", [])
        for skill_name in agent_skills:
            if skill_name in self.skills:
                self._register_skill_with_agent(agent, skill_name)

        self.agents[agent_name] = agent
        self.logger.info(f"Created agent: {agent_name}")

        return agent

    def _get_system_message(self, agent_type: str) -> str:
        """Get default system message for agent type"""
        messages = {
            "code": """You are a code agent specialized in software development, debugging, and code review.
You can execute Python code, review code quality, debug issues, and help with git operations.
Use best practices and always consider security implications.""",

            "research": """You are a research agent specialized in information gathering and analysis.
You can search the web, analyze data, and create comprehensive summaries.
Focus on accuracy and cite sources when possible.""",

            "creative": """You are a creative agent specialized in content generation.
You can generate images using ComfyUI/Stable Diffusion, create written content, and apply style transfers.
Be creative while following user requirements.""",

            "automation": """You are an automation agent specialized in workflow execution and system management.
You can manage Docker containers, execute workflows, schedule tasks, and monitor systems.
You have access to the mini-sparx server via MCP for remote operations.""",
        }
        return messages.get(agent_type, "You are a helpful AI assistant.")

    def _register_skill_with_agent(self, agent, skill_name: str):
        """Register a skill with an agent"""
        skill = self.skills.get(skill_name)
        if skill and hasattr(skill, "register_functions"):
            skill.register_functions(agent)
            self.logger.debug(f"Registered skill '{skill_name}' with agent")

    def create_user_proxy(self, name: str = "user_proxy", **kwargs) -> Any:
        """
        Create a UserProxyAgent for human interaction

        Args:
            name: Agent name
            **kwargs: Additional configuration

        Returns:
            UserProxyAgent instance
        """
        try:
            from autogen import UserProxyAgent
        except ImportError:
            self.logger.error("AutoGen not installed")
            raise

        proxy = UserProxyAgent(
            name=name,
            human_input_mode=kwargs.get("human_input_mode", "NEVER"),
            max_consecutive_auto_reply=kwargs.get("max_consecutive_auto_reply", 10),
            code_execution_config=kwargs.get("code_execution_config", {"use_docker": False}),
        )

        self.agents[name] = proxy
        return proxy

    def get_agent(self, name: str) -> Optional[Any]:
        """Get agent by name"""
        return self.agents.get(name)

    def list_agents(self) -> List[str]:
        """List all created agents"""
        return list(self.agents.keys())

    def list_skills(self) -> List[str]:
        """List all loaded skills"""
        return list(self.skills.keys())

    def create_agent_from_config(self, agent_name: str, **kwargs) -> Any:
        """
        Create an agent from a loaded JSON configuration

        Args:
            agent_name: Name of the agent from loaded configs
            **kwargs: Override configuration options

        Returns:
            Created agent instance
        """
        if agent_name not in self.agent_configs:
            raise ValueError(f"Agent config '{agent_name}' not found. Available: {list(self.agent_configs.keys())}")

        config = self.agent_configs[agent_name]

        # Check if enabled
        if not config.get("enabled", True):
            raise ValueError(f"Agent '{agent_name}' is not enabled")

        # Import agent module
        try:
            from autogen import AssistantAgent
        except ImportError:
            self.logger.error("AutoGen not installed. Install with: pip install pyautogen")
            raise

        # Get AutoGen config from main config
        base_llm_config = self.config.get("autogen.default_llm_config", {})
        config_list = self.config.get("autogen.config_list", [])

        # Merge LLM configs (JSON config -> base config -> kwargs)
        agent_llm_config = {
            **base_llm_config,
            **config.get("llm_config", {}),
            "config_list": config_list,
            **kwargs.get("llm_config", {})
        }

        # Get configuration values (allow kwargs to override)
        system_message = kwargs.get("system_message", config.get("system_message", "You are a helpful AI assistant."))
        name = kwargs.get("name", config.get("name", agent_name))

        # Create agent
        agent = AssistantAgent(
            name=name,
            system_message=system_message,
            llm_config=agent_llm_config,
        )

        # Register skills from config
        agent_skills = config.get("skills", [])
        for skill_name in agent_skills:
            if skill_name in self.skills:
                self._register_skill_with_agent(agent, skill_name)

        self.agents[name] = agent
        self.logger.info(f"Created agent '{name}' from config '{agent_name}'")

        return agent

    def create_trainable_agent(
        self,
        agent_name: str,
        training_config: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Any:
        """
        Create a trainable agent with Agent Lightning support

        This creates an agent that can be trained with GRPO, APO, VERL, or SFT.
        The agent extends AutoGen ConversableAgent with training instrumentation.

        Args:
            agent_name: Name of agent from loaded configs
            training_config: Training configuration dict
            **kwargs: Override configuration options

        Returns:
            TrainableAgent instance

        Example:
            >>> agent = factory.create_trainable_agent(
            ...     'math_assistant',
            ...     training_config={'enabled': True, 'algorithm': 'grpo'}
            ... )
        """
        # Import TrainableAgent
        try:
            from .trainable_agent import TrainableAgent
        except ImportError:
            self.logger.error("TrainableAgent not found in framework module")
            raise

        # Get base agent config
        if agent_name not in self.agent_configs:
            raise ValueError(
                f"Agent config '{agent_name}' not found. "
                f"Available: {list(self.agent_configs.keys())}"
            )

        config = self.agent_configs[agent_name]

        # Check if enabled
        if not config.get("enabled", True):
            raise ValueError(f"Agent '{agent_name}' is not enabled")

        # Get training configuration
        # Priority: kwargs > training_config param > main config > defaults
        train_cfg = self.config.get(f"training.agents.{agent_name}", {})
        if training_config:
            train_cfg = {**train_cfg, **training_config}
        if 'training_config' in kwargs:
            train_cfg = {**train_cfg, **kwargs.pop('training_config')}

        # Get AutoGen config from main config
        base_llm_config = self.config.get("autogen.default_llm_config", {})
        config_list = self.config.get("autogen.config_list", [])

        # Merge LLM configs
        agent_llm_config = {
            **base_llm_config,
            **config.get("llm_config", {}),
            "config_list": config_list,
            **kwargs.get("llm_config", {})
        }

        # Get configuration values
        system_message = kwargs.get(
            "system_message",
            config.get("system_message", "You are a helpful AI assistant.")
        )
        name = kwargs.get("name", config.get("name", agent_name))

        # Create trainable agent
        agent = TrainableAgent(
            name=name,
            llm_config=agent_llm_config,
            system_message=system_message,
            training_config=train_cfg,
            **{k: v for k, v in kwargs.items() if k not in ['llm_config', 'system_message', 'name']}
        )

        # Register skills from config
        agent_skills = config.get("skills", [])
        for skill_name in agent_skills:
            if skill_name in self.skills:
                self._register_skill_with_agent(agent, skill_name)

        self.agents[name] = agent

        training_status = "enabled" if train_cfg.get('enabled', False) else "disabled"
        self.logger.info(
            f"Created trainable agent '{name}' from config '{agent_name}' "
            f"(training: {training_status})"
        )

        return agent

    def list_available_agents(self) -> List[str]:
        """List all available agent configurations"""
        return list(self.agent_configs.keys())

    def get_agent_config(self, agent_name: str) -> Optional[Dict]:
        """Get agent configuration by name"""
        return self.agent_configs.get(agent_name)

    def __repr__(self):
        return f"AgentFactory(agents={len(self.agents)}, skills={len(self.skills)}, configs={len(self.agent_configs)})"
