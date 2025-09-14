import asyncio
import json
from typing import AsyncGenerator, Optional
import openai
import httpx
from app.core.config import settings


class LLMService:
    """Service for interacting with multiple LLM providers"""
    
    def __init__(self):
        self.openai_client = None
        self.setup_clients()
    
    def setup_clients(self):
        """Initialize API clients"""
        if settings.openai_api_key:
            self.openai_client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
    
    async def get_chat_completion(
        self,
        message: str,
        provider: str = "openai",
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system_prompt: str = "You are a helpful AI assistant."
    ) -> str:
        """Get completion from specified LLM provider"""
        
        # Set default models if not specified
        if not model:
            model_defaults = {
                "openai": "gpt-3.5-turbo",
                "perplexity": "llama-3.1-sonar-small-128k-online",
                "together": "meta-llama/Llama-2-70b-chat-hf"
            }
            model = model_defaults.get(provider, "gpt-3.5-turbo")
        
        try:
            if provider == "openai":
                return await self._get_openai_completion(
                    message, model, temperature, max_tokens, system_prompt
                )
            elif provider == "perplexity":
                return await self._get_perplexity_completion(
                    message, model, temperature, max_tokens, system_prompt
                )
            elif provider == "together":
                return await self._get_together_completion(
                    message, model, temperature, max_tokens, system_prompt
                )
            else:
                raise ValueError(f"Unsupported provider: {provider}")
                
        except Exception as e:
            raise Exception(f"Error getting completion from {provider}: {str(e)}")
    
    async def stream_chat_completion(
        self,
        message: str,
        provider: str = "openai",
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system_prompt: str = "You are a helpful AI assistant."
    ) -> AsyncGenerator[str, None]:
        """Stream completion from specified LLM provider"""
        
        # Set default models if not specified
        if not model:
            model_defaults = {
                "openai": "gpt-3.5-turbo",
                "perplexity": "llama-3.1-sonar-small-128k-online",
                "together": "meta-llama/Llama-2-70b-chat-hf"
            }
            model = model_defaults.get(provider, "gpt-3.5-turbo")
        
        try:
            if provider == "openai":
                async for chunk in self._stream_openai_completion(
                    message, model, temperature, max_tokens, system_prompt
                ):
                    yield chunk
            elif provider == "perplexity":
                async for chunk in self._stream_perplexity_completion(
                    message, model, temperature, max_tokens, system_prompt
                ):
                    yield chunk
            elif provider == "together":
                async for chunk in self._stream_together_completion(
                    message, model, temperature, max_tokens, system_prompt
                ):
                    yield chunk
            else:
                yield f"Error: Unsupported provider: {provider}"
                
        except Exception as e:
            yield f"Error streaming from {provider}: {str(e)}"
    
    async def _get_openai_completion(
        self, message: str, model: str, temperature: float, max_tokens: int, system_prompt: str
    ) -> str:
        """Get completion from OpenAI"""
        if not self.openai_client:
            raise Exception("OpenAI client not initialized. Check API key.")
        
        response = await self.openai_client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        return response.choices[0].message.content
    
    async def _stream_openai_completion(
        self, message: str, model: str, temperature: float, max_tokens: int, system_prompt: str
    ) -> AsyncGenerator[str, None]:
        """Stream completion from OpenAI"""
        if not self.openai_client:
            yield "Error: OpenAI client not initialized. Check API key."
            return
        
        stream = await self.openai_client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    async def _get_perplexity_completion(
        self, message: str, model: str, temperature: float, max_tokens: int, system_prompt: str
    ) -> str:
        """Get completion from Perplexity AI"""
        if not settings.perplexity_api_key:
            raise Exception("Perplexity API key not found")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.perplexity.ai/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.perplexity_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
            )
            
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
    
    async def _stream_perplexity_completion(
        self, message: str, model: str, temperature: float, max_tokens: int, system_prompt: str
    ) -> AsyncGenerator[str, None]:
        """Stream completion from Perplexity AI"""
        if not settings.perplexity_api_key:
            yield "Error: Perplexity API key not found"
            return
        
        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                "https://api.perplexity.ai/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.perplexity_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "stream": True
                }
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data)
                            if "choices" in chunk and chunk["choices"]:
                                delta = chunk["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield delta["content"]
                        except json.JSONDecodeError:
                            continue
    
    async def _get_together_completion(
        self, message: str, model: str, temperature: float, max_tokens: int, system_prompt: str
    ) -> str:
        """Get completion from Together AI"""
        if not settings.together_api_key:
            raise Exception("Together AI API key not found")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.together.xyz/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.together_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }
            )
            
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
    
    async def _stream_together_completion(
        self, message: str, model: str, temperature: float, max_tokens: int, system_prompt: str
    ) -> AsyncGenerator[str, None]:
        """Stream completion from Together AI"""
        if not settings.together_api_key:
            yield "Error: Together AI API key not found"
            return
        
        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                "https://api.together.xyz/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.together_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "stream": True
                }
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data = line[6:]
                        if data == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data)
                            if "choices" in chunk and chunk["choices"]:
                                delta = chunk["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield delta["content"]
                        except json.JSONDecodeError:
                            continue