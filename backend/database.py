"""
Database management module for Actual Chatbot.
Handles PostgreSQL connections and provides context managers for database operations.
"""

import os
from contextlib import contextmanager
from typing import Optional, Dict, List, Any
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()


class DatabaseConfig:
    """Database configuration from environment variables."""

    HOST = os.getenv('DB_HOST', 'localhost')
    NAME = os.getenv('DB_NAME', 'actual_chatbot')
    USER = os.getenv('DB_USER', 'postgres')
    PASSWORD = os.getenv('DB_PASS', '')
    PORT = os.getenv('DB_PORT', '5432')


@contextmanager
def get_db_connection():
    """
    Context manager for database connections.
    Automatically handles connection closing and error rollback.

    Usage:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM users")
                results = cur.fetchall()
    """
    conn = None
    try:
        conn = psycopg2.connect(
            host=DatabaseConfig.HOST,
            database=DatabaseConfig.NAME,
            user=DatabaseConfig.USER,
            password=DatabaseConfig.PASSWORD,
            port=DatabaseConfig.PORT
        )
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        raise e
    finally:
        if conn:
            conn.close()


def initialize_database():
    """
    Initialize database tables if they don't exist.
    This is a Python alternative to running init_db.sql.
    """
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            # Create users table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    display_name VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create conversations table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create messages table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id SERIAL PRIMARY KEY,
                    conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
                    sender VARCHAR(10) NOT NULL CHECK (sender IN ('user', 'bot')),
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Create indexes
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_conversations_user_id
                ON conversations(user_id)
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_conversation_id
                ON messages(conversation_id)
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_created_at
                ON messages(created_at)
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_users_email
                ON users(email)
            """)

    print("✅ Database tables initialized successfully")


# User operations
def create_user(email: str, password_hash: str, display_name: str) -> Dict[str, Any]:
    """Create a new user and return the user data."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                INSERT INTO users (email, password_hash, display_name)
                VALUES (%s, %s, %s)
                RETURNING id, email, display_name, created_at
                """,
                (email, password_hash, display_name)
            )
            user = cur.fetchone()
            return dict(user)


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Get user by email address."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )
            user = cur.fetchone()
            return dict(user) if user else None


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user by ID."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT id, email, display_name, created_at FROM users WHERE id = %s",
                (user_id,)
            )
            user = cur.fetchone()
            return dict(user) if user else None


# Conversation operations
def create_conversation(user_id: int) -> int:
    """Create a new conversation and return its ID."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO conversations (user_id) VALUES (%s) RETURNING id",
                (user_id,)
            )
            conversation_id = cur.fetchone()[0]
            return conversation_id


def get_user_conversations(user_id: int) -> List[Dict[str, Any]]:
    """Get all conversations for a user with their last message."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT
                    c.id,
                    c.created_at,
                    m.content as last_message
                FROM conversations c
                LEFT JOIN LATERAL (
                    SELECT content
                    FROM messages
                    WHERE conversation_id = c.id
                    ORDER BY created_at DESC
                    LIMIT 1
                ) m ON true
                WHERE c.user_id = %s
                ORDER BY c.created_at DESC
                """,
                (user_id,)
            )
            conversations = cur.fetchall()
            return [dict(conv) for conv in conversations]


def verify_conversation_ownership(conversation_id: int, user_id: int) -> bool:
    """Verify that a conversation belongs to a specific user."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM conversations WHERE id = %s AND user_id = %s",
                (conversation_id, user_id)
            )
            return cur.fetchone() is not None


# Message operations
def create_message(conversation_id: int, sender: str, content: str) -> int:
    """Create a new message and return its ID."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO messages (conversation_id, sender, content)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (conversation_id, sender, content)
            )
            message_id = cur.fetchone()[0]
            return message_id


def get_conversation_messages(conversation_id: int) -> List[Dict[str, Any]]:
    """Get all messages in a conversation, ordered by creation time."""
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, conversation_id, sender, content, created_at
                FROM messages
                WHERE conversation_id = %s
                ORDER BY created_at ASC
                """,
                (conversation_id,)
            )
            messages = cur.fetchall()
            return [dict(msg) for msg in messages]


if __name__ == '__main__':
    """Run this script directly to initialize the database."""
    try:
        initialize_database()
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
