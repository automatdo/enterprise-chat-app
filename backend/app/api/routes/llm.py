from fastapi import APIRouter, HTTPException
from typing import Dict, List
from app.services.llm_service import LLMService
from app.schemas.llm import LLMTestRequest, LLMTestResponse

router = APIRouter()

# Initialize LLM service
llm_service = LLMService()


@router.get("/providers")
async def get_providers() -> Dict[str, List[str]]:
    """Get available LLM providers and their models"""
    return {
        "openai": {
            "models": [
                "gpt-4",
                "gpt-4-turbo",
                "gpt-4o",
                "gpt-3.5-turbo"
            ],
            "features": ["chat", "completion", "streaming", "web_search_compatible"]
        },
        "perplexity": {
            "models": [
                "llama-3.1-sonar-small-128k-online",
                "llama-3.1-sonar-large-128k-online",
                "llama-3.1-sonar-huge-128k-online"
            ],
            "features": ["chat", "completion", "streaming", "web_search_native"]
        },
        "together": {
            "models": [
                "meta-llama/Llama-2-70b-chat-hf",
                "NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO",
                "mistralai/Mixtral-8x7B-Instruct-v0.1",
                "codellama/CodeLlama-34b-Instruct-hf"
            ],
            "features": ["chat", "completion", "streaming"]
        }
    }


@router.post("/test", response_model=LLMTestResponse)
async def test_provider(request: LLMTestRequest):
    """Test connection to an LLM provider"""
    try:
        test_message = "Hello, this is a test message. Please respond with 'Test successful!'"
        
        response = await llm_service.get_chat_completion(
            message=test_message,
            provider=request.provider,
            model=request.model,
            temperature=0.3,
            max_tokens=50
        )
        
        return LLMTestResponse(
            provider=request.provider,
            model=request.model,
            success=True,
            response=response,
            message="Connection successful"
        )
        
    except Exception as e:
        return LLMTestResponse(
            provider=request.provider,
            model=request.model,
            success=False,
            response="",
            message=f"Connection failed: {str(e)}"
        )


@router.get("/status")
async def get_provider_status():
    """Get the status of all LLM providers"""
    providers = ["openai", "perplexity", "together"]
    status = {}
    
    for provider in providers:
        try:
            # Test with a simple model for each provider
            test_models = {
                "openai": "gpt-3.5-turbo",
                "perplexity": "llama-3.1-sonar-small-128k-online",
                "together": "meta-llama/Llama-2-70b-chat-hf"
            }
            
            response = await llm_service.get_chat_completion(
                message="Test",
                provider=provider,
                model=test_models[provider],
                temperature=0.3,
                max_tokens=10
            )
            
            status[provider] = {
                "available": True,
                "message": "Provider is accessible"
            }
            
        except Exception as e:
            status[provider] = {
                "available": False,
                "message": f"Provider error: {str(e)}"
            }
    
    return {"providers": status}


@router.get("/models/{provider}")
async def get_provider_models(provider: str):
    """Get available models for a specific provider"""
    provider_models = {
        "openai": [
            {"id": "gpt-4", "name": "GPT-4", "description": "Most capable model"},
            {"id": "gpt-4-turbo", "name": "GPT-4 Turbo", "description": "Faster GPT-4 variant"},
            {"id": "gpt-4o", "name": "GPT-4o", "description": "Optimized GPT-4"},
            {"id": "gpt-3.5-turbo", "name": "GPT-3.5 Turbo", "description": "Fast and capable"}
        ],
        "perplexity": [
            {"id": "llama-3.1-sonar-small-128k-online", "name": "Llama 3.1 Sonar Small", "description": "Small model with web access"},
            {"id": "llama-3.1-sonar-large-128k-online", "name": "Llama 3.1 Sonar Large", "description": "Large model with web access"},
            {"id": "llama-3.1-sonar-huge-128k-online", "name": "Llama 3.1 Sonar Huge", "description": "Largest model with web access"}
        ],
        "together": [
            {"id": "meta-llama/Llama-2-70b-chat-hf", "name": "Llama 2 70B Chat", "description": "Large chat model"},
            {"id": "NousResearch/Nous-Hermes-2-Mixtral-8x7B-DPO", "name": "Nous Hermes 2 Mixtral", "description": "Fine-tuned Mixtral model"},
            {"id": "mistralai/Mixtral-8x7B-Instruct-v0.1", "name": "Mixtral 8x7B Instruct", "description": "Mixture of experts model"},
            {"id": "codellama/CodeLlama-34b-Instruct-hf", "name": "Code Llama 34B", "description": "Code-specialized model"}
        ]
    }
    
    if provider not in provider_models:
        raise HTTPException(status_code=404, detail=f"Provider {provider} not found")
    
    return {"provider": provider, "models": provider_models[provider]}