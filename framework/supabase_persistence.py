"""
Supabase Persistence Layer for Agentic System
Stores conversations, actions, and memory to mini-sparx Supabase
"""
import os
from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID, uuid4
from supabase import create_client, Client

# Supabase configuration (mini-sparx)
SUPABASE_URL = "http://192.168.1.12:8000"
SUPABASE_KEY = os.getenv(
    "SUPABASE_SERVICE_ROLE_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJyb2xlIjoic2VydmljZV9yb2xlIiwiaXNzIjoic3VwYWJhc2UiLCJpYXQiOjE3NjI5Njg2NjIsImV4cCI6MjA3ODMyODY2Mn0.ncoh2989DPYo3sTobRtp1Pvd-HFr8ErDbxaDnFtVth8"
)


class AgentPersistence:
    """Handles persistent storage for agents"""

    def __init__(self):
        self.client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        self.current_session_id: UUID = uuid4()

    def new_session(self) -> UUID:
        """Start a new conversation session"""
        self.current_session_id = uuid4()
        return self.current_session_id

    def log_conversation(
        self,
        agent_name: str,
        role: str,
        content: str,
        session_id: Optional[UUID] = None,
        model: Optional[str] = None,
        tokens_input: Optional[int] = None,
        tokens_output: Optional[int] = None,
        cost_usd: Optional[float] = None,
        parent_id: Optional[UUID] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Log a conversation message"""
        data = {
            "agent_name": agent_name,
            "session_id": str(session_id or self.current_session_id),
            "role": role,
            "content": content,
            "model": model,
            "tokens_input": tokens_input,
            "tokens_output": tokens_output,
            "cost_usd": cost_usd,
            "parent_id": str(parent_id) if parent_id else None,
            "metadata": metadata or {}
        }

        result = self.client.table("agent_conversations").insert(data).execute()
        return result.data[0] if result.data else None

    def log_action(
        self,
        agent_name: str,
        action_type: str,
        action_data: Dict[str, Any],
        action_name: Optional[str] = None,
        session_id: Optional[UUID] = None,
        result: Optional[Dict[str, Any]] = None,
        success: Optional[bool] = None,
        error_message: Optional[str] = None,
        duration_ms: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Log an agent action/decision"""
        data = {
            "agent_name": agent_name,
            "session_id": str(session_id or self.current_session_id),
            "action_type": action_type,
            "action_name": action_name,
            "action_data": action_data,
            "result": result,
            "success": success,
            "error_message": error_message,
            "duration_ms": duration_ms,
            "metadata": metadata or {}
        }

        result = self.client.table("agent_actions").insert(data).execute()
        return result.data[0] if result.data else None

    def store_memory(
        self,
        agent_name: str,
        memory_type: str,
        key: str,
        value: Any,
        confidence: float = 1.0,
        source: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Store persistent memory for an agent"""
        data = {
            "agent_name": agent_name,
            "memory_type": memory_type,
            "key": key,
            "value": value if isinstance(value, dict) else {"value": value},
            "confidence": confidence,
            "source": source,
            "metadata": metadata or {},
            "last_accessed_at": datetime.now().isoformat(),
            "access_count": 1
        }

        # Upsert (insert or update if exists)
        result = self.client.table("agent_memory").upsert(data).execute()
        return result.data[0] if result.data else None

    def recall_memory(
        self,
        agent_name: str,
        memory_type: Optional[str] = None,
        key: Optional[str] = None,
        min_confidence: float = 0.0
    ) -> List[Dict[str, Any]]:
        """Recall memories for an agent"""
        query = self.client.table("agent_memory").select("*").eq("agent_name", agent_name)

        if memory_type:
            query = query.eq("memory_type", memory_type)
        if key:
            query = query.eq("key", key)
        if min_confidence > 0:
            query = query.gte("confidence", min_confidence)

        result = query.order("last_accessed_at", desc=True).execute()

        # Update access count and timestamp
        for memory in result.data:
            self.client.table("agent_memory").update({
                "last_accessed_at": datetime.now().isoformat(),
                "access_count": memory["access_count"] + 1
            }).eq("id", memory["id"]).execute()

        return result.data

    def get_conversation_history(
        self,
        agent_name: Optional[str] = None,
        session_id: Optional[UUID] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get conversation history"""
        query = self.client.table("agent_conversations").select("*")

        if agent_name:
            query = query.eq("agent_name", agent_name)
        if session_id:
            query = query.eq("session_id", str(session_id))

        result = query.order("created_at", desc=True).limit(limit).execute()
        return result.data

    def get_agent_stats(self, agent_name: str) -> Dict[str, Any]:
        """Get statistics for an agent"""
        # Count conversations
        conv_result = self.client.table("agent_conversations") \
            .select("id", count="exact") \
            .eq("agent_name", agent_name) \
            .execute()

        # Count actions
        action_result = self.client.table("agent_actions") \
            .select("id", count="exact") \
            .eq("agent_name", agent_name) \
            .execute()

        # Get success rate
        success_result = self.client.table("agent_actions") \
            .select("success") \
            .eq("agent_name", agent_name) \
            .execute()

        total_actions = len(success_result.data)
        successful_actions = sum(1 for a in success_result.data if a.get("success"))
        success_rate = successful_actions / total_actions if total_actions > 0 else 0

        return {
            "agent_name": agent_name,
            "total_conversations": conv_result.count,
            "total_actions": action_result.count,
            "success_rate": success_rate,
            "successful_actions": successful_actions
        }


# Singleton instance
_persistence_instance = None

def get_persistence() -> AgentPersistence:
    """Get or create AgentPersistence instance"""
    global _persistence_instance
    if _persistence_instance is None:
        _persistence_instance = AgentPersistence()
    return _persistence_instance
