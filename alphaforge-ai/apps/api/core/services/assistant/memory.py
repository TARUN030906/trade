import sqlite3
import json
import logging
import time
from typing import List, Dict, Any, Optional
from core.services.assistant.models import Conversation, AssistantMessage

logger = logging.getLogger(__name__)

DB_PATH = "news_intelligence.db" # Unified local SQLite instance

class ConversationMemory:
    """
    Conversation Memory Manager for AlphaForge AI Research Assistant.
    Persists multi-turn conversations logs to SQLite and partitions slots by workspace.
    """

    def __init__(self):
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assistant_conversations (
                conversation_id TEXT PRIMARY KEY,
                workspace_id TEXT,
                title TEXT,
                json_messages TEXT,
                updated_at REAL
            )
        """)
        conn.commit()
        conn.close()

    def get_conversation(self, conversation_id: str, workspace_id: str) -> Optional[Conversation]:
        """
        Loads a conversation by ID, validating it belongs to the active workspace.
        """
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT title, json_messages, updated_at FROM assistant_conversations WHERE conversation_id = ? AND workspace_id = ?",
            (conversation_id, workspace_id)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        # Parse stored messages
        raw_msgs = json.loads(row[1])
        messages = [
            AssistantMessage(
                role=m["role"],
                content=m["content"],
                timestamp=m["timestamp"],
                context_id=m.get("context_id")
            )
            for m in raw_msgs
        ]

        return Conversation(
            id=conversation_id,
            title=row[0],
            messages=messages,
            updated_at=row[2]
        )

    def list_conversations(self, workspace_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """
        Lists all conversations for a workspace sorted by last update timestamp.
        """
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT conversation_id, title, updated_at FROM assistant_conversations WHERE workspace_id = ? ORDER BY updated_at DESC LIMIT ?",
            (workspace_id, limit)
        )
        rows = cursor.fetchall()
        conn.close()

        return [
            {
                "conversation_id": r[0],
                "title": r[1],
                "updated_at": r[2]
            }
            for r in rows
        ]

    def save_conversation(self, conversation_id: str, workspace_id: str, title: str, messages: List[AssistantMessage]):
        """
        Saves or updates a conversation session turn thread.
        """
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        serialized_msgs = json.dumps([m.dict() for m in messages])
        now = time.time()
        
        cursor.execute("""
            INSERT OR REPLACE INTO assistant_conversations 
            (conversation_id, workspace_id, title, json_messages, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (conversation_id, workspace_id, title, serialized_msgs, now))
        
        conn.commit()
        conn.close()

    def delete_conversation(self, conversation_id: str, workspace_id: str):
        """
        Deletes a conversation from memory and validates workspace bounds.
        """
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM assistant_conversations WHERE conversation_id = ? AND workspace_id = ?",
            (conversation_id, workspace_id)
        )
        conn.commit()
        conn.close()

# Global memory instance
conversation_memory = ConversationMemory()
