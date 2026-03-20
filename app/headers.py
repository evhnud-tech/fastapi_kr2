from fastapi import APIRouter, Header, Request, Response
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime
import re

router = APIRouter()

# Модель для заголовков
class CommonHeaders(BaseModel):
    user_agent: str = Header(..., alias="User-Agent")
    accept_language: str = Header(..., alias="Accept-Language")
    
    @field_validator('accept_language')
    def validate_accept_language(cls, v):
        """Валидация формата Accept-Language"""
        # Простая валидация
        if not v or not isinstance(v, str):
            raise ValueError('Accept-Language header is required')
        
        pattern = r'^[a-zA-Z\-*]+(?:;[a-zA-Z\-*]+)?(?:,[a-zA-Z\-*]+(?:;[a-zA-Z\-*]+)?)*$'
        if not re.match(pattern, v):
            # Нестрогая валидация
            if not re.match(r'^[\w\-*,;=.]+$', v):
                raise ValueError('Invalid Accept-Language format')
        
        return v
    
    class Config:
        populate_by_name = True

@router.get("/headers")
async def get_headers(headers: CommonHeaders):
    """Возвращает заголовки User-Agent и Accept-Language"""
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }

@router.get("/info")
async def get_info(
    headers: CommonHeaders,
    response: Response
):
    """Возвращает обработанные заголовки с дополнительным сообщением"""
    
    current_time = datetime.utcnow().isoformat()
    response.headers["X-Server-Time"] = current_time
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }