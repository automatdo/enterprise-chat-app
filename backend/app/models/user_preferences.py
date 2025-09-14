from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Float
from sqlalchemy.sql import func
from app.db.database import Base


class UserPreferences(Base):
    """User preferences model for storing user settings and preferences"""
    
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # User identification (for future user authentication)
    user_id = Column(String(255), unique=True, index=True, default="default")
    
    # LLM Preferences
    preferred_llm_provider = Column(String(50), default="openai")
    preferred_model = Column(String(100), default="gpt-3.5-turbo")
    default_temperature = Column(Float, default=0.7)
    default_max_tokens = Column(Integer, default=4096)
    
    # Search Preferences
    enable_web_search_by_default = Column(Boolean, default=True)
    search_results_limit = Column(Integer, default=5)
    
    # Chat Preferences
    enable_streaming = Column(Boolean, default=True)
    auto_save_conversations = Column(Boolean, default=True)
    show_token_usage = Column(Boolean, default=False)
    show_response_time = Column(Boolean, default=False)
    
    # UI Preferences
    theme = Column(String(20), default="system")  # light, dark, system
    language = Column(String(10), default="en")
    timezone = Column(String(50), default="UTC")
    
    # File Upload Preferences
    auto_process_files = Column(Boolean, default=True)
    max_file_size_preference = Column(Integer, default=50)  # MB
    
    # Notification Preferences
    enable_notifications = Column(Boolean, default=True)
    notification_sound = Column(Boolean, default=False)
    
    # System Prompts
    default_system_prompt = Column(Text, default="You are a helpful AI assistant.")
    custom_system_prompts = Column(Text, nullable=True)  # JSON string
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<UserPreferences(id={self.id}, user_id='{self.user_id}')>"