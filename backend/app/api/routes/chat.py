from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import json
import asyncio

from app.db.database import get_db_session
from app.services.llm_service import LLMService
from app.services.search_service import SearchService
from app.models.conversation import Conversation
from app.models.message import Message
from app.schemas.chat import ChatRequest, ChatResponse, ConversationCreate, ConversationResponse

router = APIRouter()

# Initialize services
llm_service = LLMService()
search_service = SearchService()


@router.post("/conversations", response_model=ConversationResponse)
async def create_conversation(
    conversation: ConversationCreate,
    db: AsyncSession = Depends(get_db_session)
):
    """Create a new conversation"""
    # Implementation will be added when models are created
    pass


@router.get("/conversations", response_model=List[ConversationResponse])
async def get_conversations(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db_session)
):
    """Get all conversations"""
    # Implementation will be added when models are created
    pass


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """Get a specific conversation"""
    # Implementation will be added when models are created
    pass


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: int,
    chat_request: ChatRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db_session)
):
    """Send a message and get LLM response"""
    
    try:
        # Add web search context if enabled and needed
        search_context = ""
        if chat_request.enable_web_search:
            search_results = await search_service.search(chat_request.message)
            if search_results:
                search_context = "\\n\\nWeb search results:\\n" + "\\n".join(search_results)
        
        # Prepare the full message with context
        full_message = chat_request.message + search_context
        
        # Get LLM response
        if chat_request.stream:
            return StreamingResponse(
                llm_service.stream_chat_completion(
                    message=full_message,
                    provider=chat_request.llm_provider,
                    model=chat_request.model,
                    temperature=chat_request.temperature,
                    max_tokens=chat_request.max_tokens
                ),
                media_type="text/plain"
            )
        else:
            response = await llm_service.get_chat_completion(
                message=full_message,
                provider=chat_request.llm_provider,
                model=chat_request.model,
                temperature=chat_request.temperature,
                max_tokens=chat_request.max_tokens
            )
            
            # Save message and response to database in background
            background_tasks.add_task(
                save_message_pair,
                db,
                conversation_id,
                chat_request.message,
                response
            )
            
            return ChatResponse(
                message=response,
                conversation_id=conversation_id,
                model_used=f"{chat_request.llm_provider}:{chat_request.model}",
                has_search_context=bool(search_context)
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


async def save_message_pair(db: AsyncSession, conversation_id: int, user_message: str, ai_response: str):
    """Save user message and AI response to database"""
    try:
        # Implementation will be added when models are created
        pass
    except Exception as e:
        print(f"Error saving messages: {e}")


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    db: AsyncSession = Depends(get_db_session)
):
    """Delete a conversation"""
    # Implementation will be added when models are created
    pass


@router.get("/models")
async def get_available_models():
    """Get list of available LLM models"""
    return {
        "openai": [
            "gpt-4",
            "gpt-4-turbo",
            "gpt-3.5-turbo"
        ],
        "perplexity": [
            "llama-3.1-sonar-small-128k-online",
            "llama-3.1-sonar-large-128k-online",
            "llama-3.1-sonar-huge-128k-online"
        ],
        "together": [
            "meta-llama/Llama-2-70b-chat-hf",
            "NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO",
            "mistralai/Mixtral-8x7B-Instruct-v0.1"
        ]
    }