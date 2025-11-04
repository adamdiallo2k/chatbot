"""Chat-related Pydantic models."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request model for asking a question."""

    question: str = Field(..., min_length=1, description="User question")
    conversation_id: Optional[int] = Field(None, description="Existing conversation ID (optional)")


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""

    answer: str = Field(..., description="Bot response")
    conversation_id: int = Field(..., description="Conversation ID")
    message_id: int = Field(..., description="Message ID")


class MessageResponse(BaseModel):
    """Individual message in conversation history."""

    id: int
    conversation_id: int
    sender: str = Field(..., pattern="^(user|bot)$")
    content: str
    created_at: datetime


class ConversationHistoryResponse(BaseModel):
    """Response model for conversation history."""

    conversation_id: int
    messages: List[MessageResponse]


class ConversationListItem(BaseModel):
    """Single conversation in list view."""

    id: int
    created_at: datetime
    last_message: Optional[str] = None


class ConversationsResponse(BaseModel):
    """Response model for listing conversations."""

    conversations: List[ConversationListItem]
