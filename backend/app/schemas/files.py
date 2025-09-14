from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class FileUploadResponse(BaseModel):
    """Schema for file upload responses"""
    filename: str
    file_path: str
    content_type: str
    size: int
    processed_content: Optional[str] = None
    description: Optional[str] = None


class FileMetadataResponse(BaseModel):
    """Schema for file metadata responses"""
    id: int
    original_filename: str
    stored_filename: str
    file_path: str
    content_type: str
    file_size: int
    processed_content: Optional[str] = None
    processing_status: str
    processing_error: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None
    is_deleted: bool = False
    is_public: bool = False
    
    class Config:
        from_attributes = True


class FileMetadataUpdate(BaseModel):
    """Schema for updating file metadata"""
    description: Optional[str] = Field(None, max_length=1000)
    tags: Optional[str] = Field(None, max_length=512)
    is_public: Optional[bool] = None