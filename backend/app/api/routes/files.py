from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import os
import uuid
import aiofiles

from app.db.database import get_db_session
from app.services.file_processing_service import FileProcessingService
from app.core.config import settings
from app.schemas.files import FileUploadResponse, FileMetadataResponse

router = APIRouter()

# Initialize file processing service
file_processor = FileProcessingService()


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db_session)
):
    """Upload and process a file"""
    
    # Validate file type
    if file.content_type not in settings.allowed_file_types:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file.content_type} not allowed. Allowed types: {settings.allowed_file_types}"
        )
    
    # Validate file size
    file_size = 0
    content = await file.read()
    file_size = len(content)
    
    if file_size > settings.max_file_size:
        raise HTTPException(
            status_code=400,
            detail=f"File size ({file_size}) exceeds maximum allowed size ({settings.max_file_size})"
        )
    
    try:
        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join("uploads", unique_filename)
        
        # Ensure uploads directory exists
        os.makedirs("uploads", exist_ok=True)
        
        # Save file to disk
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        # Process file based on type
        processed_content = ""
        try:
            if file.content_type == "application/pdf":
                processed_content = await file_processor.process_pdf(file_path)
            elif file.content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                processed_content = await file_processor.process_docx(file_path)
            elif file.content_type.startswith("audio/"):
                processed_content = await file_processor.process_audio(file_path)
            elif file.content_type.startswith("video/"):
                processed_content = await file_processor.process_video(file_path)
            elif file.content_type.startswith("image/"):
                processed_content = await file_processor.process_image(file_path)
        except Exception as processing_error:
            print(f"Error processing file: {processing_error}")
            processed_content = "Error processing file content"
        
        # Save file metadata to database
        # Implementation will be added when models are created
        
        return FileUploadResponse(
            filename=file.filename,
            file_path=file_path,
            content_type=file.content_type,
            size=file_size,
            processed_content=processed_content[:500] + "..." if len(processed_content) > 500 else processed_content,
            description=description
        )
        
    except Exception as e:
        # Clean up file if processing failed
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.get("/", response_model=List[FileMetadataResponse])
async def list_files(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db_session)
):
    """List all uploaded files"""
    # Implementation will be added when models are created
    pass


@router.get("/{file_id}", response_model=FileMetadataResponse)
async def get_file_metadata(
    file_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """Get file metadata by ID"""
    # Implementation will be added when models are created
    pass


@router.delete("/{file_id}")
async def delete_file(
    file_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """Delete a file and its metadata"""
    # Implementation will be added when models are created
    pass


@router.get("/{file_id}/content")
async def get_file_content(
    file_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """Get processed content of a file"""
    # Implementation will be added when models are created
    pass