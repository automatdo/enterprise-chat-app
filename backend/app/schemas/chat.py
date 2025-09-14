from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ChatRequest(BaseModel):
    """Schema for chat message requests"""
    message: str = Field(..., min_length=1, max_length=10000)
    llm_provider: str = Field(default="openai", pattern="^(openai|perplexity|together)$")
    model: Optional[str] = None
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=4096, ge=1, le=8192)
    stream: bool = False
    enable_web_search: bool = False
    system_prompt: Optional[str] = Field(None, max_length=2000)
    attached_files: Optional[List[int]] = None


class ChatResponse(BaseModel):
    """Schema for chat message responses"""
    message: str
    conversation_id: int
    model_used: str
    has_search_context: bool = False
    response_time: Optional[float] = None
    token_usage: Optional[int] = None


class ConversationCreate(BaseModel):
    """Schema for creating a new conversation"""
    title: Optional[str] = Field(None, max_length=255)
    system_prompt: Optional[str] = Field(None, max_length=2000)
    llm_provider: str = Field(default="openai", pattern="^(openai|perplexity|together)$")
    model: Optional[str] = None
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    web_search_enabled: bool = True


class ConversationResponse(BaseModel):
    """Schema for conversation responses"""
    id: int
    title: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_archived: bool = False
    default_llm_provider: str
    default_model: str
    default_temperature: float
    web_search_enabled: bool
    system_prompt: str
    message_count: Optional[int] = 0
    
    class Config:
        from_attributes = True


class ConversationUpdate(BaseModel):
    """Schema for updating a conversation"""
    title: Optional[str] = Field(None, max_length=255)
    system_prompt: Optional[str] = Field(None, max_length=2000)
    llm_provider: Optional[str] = Field(None, pattern="^(openai|perplexity|together)$")
    model: Optional[str] = None
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    web_search_enabled: Optional[bool] = None
    is_archived: Optional[bool] = None


class MessageResponse(BaseModel):
    """Schema for message responses"""
    id: int
    conversation_id: int
    content: str
    role: str
    created_at: datetime
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    has_web_search: bool = False
    search_query: Optional[str] = None
    attached_files: Optional[str] = None
    response_time: Optional[float] = None
    token_usage: Optional[int] = None
    
    class Config:
        from_attributes = True