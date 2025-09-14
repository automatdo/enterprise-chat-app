from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class Conversation(Base):
    """Conversation model for storing chat sessions"""
    
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, default="New Conversation")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_archived = Column(Boolean, default=False)
    
    # Conversation settings
    default_llm_provider = Column(String(50), default="openai")
    default_model = Column(String(100), default="gpt-3.5-turbo")
    default_temperature = Column(Float, default=0.7)
    web_search_enabled = Column(Boolean, default=True)
    
    # System prompt for the conversation
    system_prompt = Column(Text, default="You are a helpful AI assistant.")
    
    # Relationship to messages
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, title='{self.title}')>"