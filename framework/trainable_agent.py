"""
Trainable Agent Wrapper

Extends AutoGen ConversableAgent with Agent Lightning training capabilities.
Adds instrumentation hooks for GRPO, APO, VERL, and SFT training.
"""

import logging
from typing import Dict, Any, Optional, List, Callable
from autogen import ConversableAgent

try:
    import agentlightning as agl
    AGL_AVAILABLE = True
except ImportError:
    AGL_AVAILABLE = False
    logging.warning("Agent Lightning not installed - training features disabled")


class TrainableAgent(ConversableAgent):
    """
    Wrapper around AutoGen ConversableAgent that adds Agent Lightning
    training capabilities with minimal overhead.

    Features:
    - Automatic instrumentation (agl.emit_xxx hooks)
    - Training session management
    - Reward tracking
    - Backward compatible (works like regular agent when training disabled)
    """

    def __init__(
        self,
        name: str,
        llm_config: Optional[Dict[str, Any]] = None,
        system_message: Optional[str] = None,
        training_config: Optional[Dict[str, Any]] = None,
        **kwargs
    ):
        """
        Initialize TrainableAgent

        Args:
            name: Agent name
            llm_config: LLM configuration
            system_message: System prompt
            training_config: Training-specific configuration
            **kwargs: Additional arguments for ConversableAgent
        """
        # Initialize parent AutoGen agent
        super().__init__(
            name=name,
            llm_config=llm_config,
            system_message=system_message,
            **kwargs
        )

        self.training_config = training_config or {}
        self.training_enabled = self.training_config.get('enabled', False)
        self.lightning_session = None
        self.logger = logging.getLogger(__name__)

        # Training state
        self.current_span_id = None
        self.reward_history = []

        # Initialize training session if enabled
        if self.training_enabled and AGL_AVAILABLE:
            self._initialize_training()
        elif self.training_enabled and not AGL_AVAILABLE:
            self.logger.warning(
                f"Training enabled for {name} but Agent Lightning not available"
            )
            self.training_enabled = False

    def _initialize_training(self):
        """Initialize Agent Lightning training session"""
        store_path = self.training_config.get('store_path', './training/data')

        try:
            # Initialize Lightning session
            self.lightning_session = agl.Session(
                agent_name=self.name,
                store_path=store_path
            )
            self.logger.info(f"Training session initialized for {self.name}")
        except Exception as e:
            self.logger.error(f"Failed to initialize training session: {e}")
            self.training_enabled = False

    def generate_reply(
        self,
        messages: Optional[List[Dict]] = None,
        sender: Optional["ConversableAgent"] = None,
        **kwargs
    ) -> str:
        """
        Override generate_reply to add training instrumentation

        Args:
            messages: Conversation messages
            sender: Sender agent
            **kwargs: Additional arguments

        Returns:
            Generated reply
        """
        # Emit prompt event if training enabled
        if self.training_enabled and self.lightning_session:
            self._emit_prompt(messages, sender)

        # Call parent generate_reply
        reply = super().generate_reply(messages, sender, **kwargs)

        # Emit response event if training enabled
        if self.training_enabled and self.lightning_session:
            self._emit_response(reply, sender)

        return reply

    def _emit_prompt(self, messages: Optional[List[Dict]], sender):
        """Emit prompt event to Agent Lightning"""
        try:
            # Start a new span for this interaction
            self.current_span_id = agl.start_span(
                session=self.lightning_session,
                span_type='agent_interaction'
            )

            # Emit the prompt
            agl.emit_prompt(
                session=self.lightning_session,
                span_id=self.current_span_id,
                messages=messages or [],
                metadata={
                    'sender': sender.name if sender else 'user',
                    'agent': self.name
                }
            )
        except Exception as e:
            self.logger.error(f"Failed to emit prompt: {e}")

    def _emit_response(self, reply: str, sender):
        """Emit response event to Agent Lightning"""
        try:
            agl.emit_response(
                session=self.lightning_session,
                span_id=self.current_span_id,
                response=reply,
                metadata={
                    'sender': sender.name if sender else 'user',
                    'agent': self.name
                }
            )

            # End the span
            if self.current_span_id:
                agl.end_span(
                    session=self.lightning_session,
                    span_id=self.current_span_id
                )
                self.current_span_id = None

        except Exception as e:
            self.logger.error(f"Failed to emit response: {e}")

    def execute_function(self, func_call: Dict[str, Any]) -> Any:
        """
        Override execute_function to track tool calls

        Args:
            func_call: Function call details

        Returns:
            Function execution result
        """
        # Emit tool call event if training enabled
        if self.training_enabled and self.lightning_session:
            self._emit_tool_call(func_call)

        # Execute the function
        result = super().execute_function(func_call)

        # Emit tool result if training enabled
        if self.training_enabled and self.lightning_session:
            self._emit_tool_result(func_call, result)

        return result

    def _emit_tool_call(self, func_call: Dict[str, Any]):
        """Emit tool call event"""
        try:
            agl.emit_tool_call(
                session=self.lightning_session,
                span_id=self.current_span_id,
                tool_name=func_call.get('name', 'unknown'),
                arguments=func_call.get('arguments', {})
            )
        except Exception as e:
            self.logger.error(f"Failed to emit tool call: {e}")

    def _emit_tool_result(self, func_call: Dict[str, Any], result: Any):
        """Emit tool result event"""
        try:
            agl.emit_tool_result(
                session=self.lightning_session,
                span_id=self.current_span_id,
                tool_name=func_call.get('name', 'unknown'),
                result=str(result)
            )
        except Exception as e:
            self.logger.error(f"Failed to emit tool result: {e}")

    def record_reward(
        self,
        reward: float,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Record a reward for this agent's recent actions

        Args:
            reward: Reward value
            metadata: Additional context
        """
        if not self.training_enabled or not self.lightning_session:
            self.logger.debug("Training disabled, reward not recorded")
            return

        try:
            agl.emit_reward(
                session=self.lightning_session,
                span_id=self.current_span_id,
                reward=reward,
                metadata=metadata or {}
            )

            # Store in history
            self.reward_history.append({
                'reward': reward,
                'metadata': metadata,
                'span_id': self.current_span_id
            })

            self.logger.debug(f"Reward recorded: {reward}")

        except Exception as e:
            self.logger.error(f"Failed to record reward: {e}")

    def get_training_data(self) -> Dict[str, Any]:
        """
        Get collected training data

        Returns:
            Training data including spans, rewards, etc.
        """
        if not self.training_enabled or not self.lightning_session:
            return {}

        try:
            data = agl.get_session_data(self.lightning_session)
            return data
        except Exception as e:
            self.logger.error(f"Failed to get training data: {e}")
            return {}

    def save_training_session(self, path: str):
        """Save training session to disk"""
        if not self.training_enabled or not self.lightning_session:
            self.logger.warning("No training session to save")
            return

        try:
            agl.save_session(self.lightning_session, path)
            self.logger.info(f"Training session saved: {path}")
        except Exception as e:
            self.logger.error(f"Failed to save training session: {e}")

    def load_training_session(self, path: str):
        """Load training session from disk"""
        if not self.training_enabled:
            self.logger.warning("Training not enabled")
            return

        try:
            self.lightning_session = agl.load_session(path)
            self.logger.info(f"Training session loaded: {path}")
        except Exception as e:
            self.logger.error(f"Failed to load training session: {e}")

    def enable_training(self):
        """Enable training mode"""
        if not AGL_AVAILABLE:
            self.logger.error("Agent Lightning not available")
            return

        if not self.training_enabled:
            self.training_enabled = True
            self._initialize_training()
            self.logger.info(f"Training enabled for {self.name}")

    def disable_training(self):
        """Disable training mode"""
        self.training_enabled = False
        self.logger.info(f"Training disabled for {self.name}")

    def get_reward_statistics(self) -> Dict[str, float]:
        """Get statistics about recorded rewards"""
        if not self.reward_history:
            return {'count': 0, 'mean': 0.0, 'min': 0.0, 'max': 0.0}

        rewards = [r['reward'] for r in self.reward_history]
        return {
            'count': len(rewards),
            'mean': sum(rewards) / len(rewards),
            'min': min(rewards),
            'max': max(rewards),
            'sum': sum(rewards)
        }

    def __repr__(self):
        training_status = "enabled" if self.training_enabled else "disabled"
        return f"TrainableAgent(name={self.name}, training={training_status})"
