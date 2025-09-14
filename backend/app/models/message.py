from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class Message(Base):
    """Message model for storing individual chat messages"""
    
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    
    # Message content
    content = Column(Text, nullable=False)
    role = Column(String(20), nullable=False)  # 'user', 'assistant', 'system'
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # LLM information (for assistant messages)
    llm_provider = Column(String(50), nullable=True)  # 'openai', 'perplexity', 'together'
    llm_model = Column(String(100), nullable=True)
    temperature = Column(Float, nullable=True)
    max_tokens = Column(Integer, nullable=True)
    
    # Search context
    has_web_search = Column(Boolean, default=False)
    search_query = Column(Text, nullable=True)
    
    # File attachments
    attached_files = Column(Text, nullable=True)  # JSON string of file IDs
    
    # Performance metrics
    response_time = Column(Float, nullable=True)  # Time in seconds
    token_usage = Column(Integer, nullable=True)
    
    # Relationship back to conversation
    conversation = relationship("Conversation", back_populates="messages")
    
    def __repr__(self):
        return f"<Message(id={self.id}, role='{self.role}', conversation_id={self.conversation_id})>"