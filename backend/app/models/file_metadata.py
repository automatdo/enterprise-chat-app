from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, BigInteger
from sqlalchemy.sql import func
from app.db.database import Base


class FileMetadata(Base):
    """File metadata model for storing information about uploaded files"""
    
    __tablename__ = "file_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # File information
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False, unique=True)
    file_path = Column(String(512), nullable=False)
    
    # File properties
    content_type = Column(String(128), nullable=False)
    file_size = Column(BigInteger, nullable=False)  # Size in bytes
    
    # Processing information
    processed_content = Column(Text, nullable=True)  # Extracted text/transcription
    processing_status = Column(String(50), default="pending")  # pending, processing, completed, failed
    processing_error = Column(Text, nullable=True)
    
    # Metadata
    description = Column(Text, nullable=True)
    tags = Column(String(512), nullable=True)  # Comma-separated tags
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    processed_at = Column(DateTime(timezone=True), nullable=True)
    
    # File status
    is_deleted = Column(Boolean, default=False)
    is_public = Column(Boolean, default=False)
    
    def __repr__(self):
        return f"<FileMetadata(id={self.id}, filename='{self.original_filename}', type='{self.content_type}')>"