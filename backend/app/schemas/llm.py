from pydantic import BaseModel, Field
from typing import Optional


class LLMTestRequest(BaseModel):
    """Schema for testing LLM provider connections"""
    provider: str = Field(..., pattern="^(openai|perplexity|together)$")
    model: str = Field(..., min_length=1)


class LLMTestResponse(BaseModel):
    """Schema for LLM test responses"""
    provider: str
    model: str
    success: bool
    response: str
    message: str