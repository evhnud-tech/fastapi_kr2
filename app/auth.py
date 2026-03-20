from fastapi import APIRouter, HTTPException, Response, Request, Cookie, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, Dict
import uuid
import time
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import os

router = APIRouter()

# Секретный ключ для подписи 
SECRET_KEY = os.getenv("SECRET_KEY", "my-secret-key-for-testing-2024")
serializer = URLSafeTimedSerializer(SECRET_KEY)

# "База данных" пользователей 
users_db: Dict[str, dict] = {
    "user123": {
        "password": "password123",
        "profile": {
            "username": "user123",
            "email": "user123@example.com",
            "full_name": "John Doe"
        }
    }
}

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    message: str

@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    response: Response
):
    """Аутентификация пользователя и установка session_token"""
    
    user = users_db.get(login_data.username)
    if not user or user["password"] != login_data.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_id = str(uuid.uuid4())
    
    current_timestamp = int(time.time())
    
    data_to_sign = f"{user_id}.{current_timestamp}"
    
    signed_token = serializer.dumps(data_to_sign)
    
    if not hasattr(router, 'sessions'):
        router.sessions = {}
    
    router.sessions[signed_token] = {
        "user_id": user_id,
        "username": login_data.username,
        "last_activity": current_timestamp,
        "created_at": current_timestamp
    }
    
    response.set_cookie(
        key="session_token",
        value=signed_token,
        httponly=True,  # Безопасность: недоступно из JavaScript
        secure=False,   # Для тестирования, в продакшене True
        max_age=300,    # 5 минут
        samesite="lax"
    )
    
    return {"message": "Login successful"}

async def verify_session(session_token: str) -> dict:
    """Проверяет валидность сессии и возвращает данные пользователя"""
    
    try:
        data = serializer.loads(session_token, max_age=300)
        
        parts = data.split('.')
        if len(parts) != 2:
            raise ValueError("Invalid token format")
        
        user_id, timestamp_str = parts
        token_timestamp = int(timestamp_str)
        current_timestamp = int(time.time())
        time_diff = current_timestamp - token_timestamp
        
        session_data = getattr(router, 'sessions', {}).get(session_token)
        if not session_data:
            raise ValueError("Session not found")
        
        if time_diff > 300:
            raise ValueError("Session expired")
        
        return {
            "valid": True,
            "user_id": user_id,
            "username": session_data["username"],
            "last_activity": token_timestamp,
            "time_diff": time_diff
        }
        
    except (BadSignature, SignatureExpired, ValueError, KeyError) as e:
        return {"valid": False, "error": str(e)}

@router.get("/user")
async def get_user_profile(
    request: Request,
    response: Response,
    session_token: Optional[str] = Cookie(None)
):
    """Получить профиль пользователя (требуется аутентификация)"""
    
    if not session_token:
        response.status_code = 401
        return {"message": "Unauthorized - No session token"}
    
    verification = await verify_session(session_token)
    
    if not verification["valid"]:
        response.status_code = 401
        return {"message": "Unauthorized - Invalid session"}
    
    time_diff = verification["time_diff"]
    
    if 180 <= time_diff < 300:  # 3-5 минут
        session_data = router.sessions[session_token]
        current_timestamp = int(time.time())
        
        new_data_to_sign = f"{verification['user_id']}.{current_timestamp}"
        new_signed_token = serializer.dumps(new_data_to_sign)
        
        del router.sessions[session_token]
        router.sessions[new_signed_token] = {
            **session_data,
            "last_activity": current_timestamp
        }
        
        response.set_cookie(
            key="session_token",
            value=new_signed_token,
            httponly=True,
            secure=False,
            max_age=300,
            samesite="lax"
        )
    
    user_data = users_db.get(verification["username"])
    if not user_data:
        response.status_code = 401
        return {"message": "Unauthorized - User not found"}
    
    return {
        "message": "Authenticated",
        "profile": user_data["profile"],
        "session_info": {
            "last_activity_seconds_ago": time_diff
        }
    }

@router.post("/logout")
async def logout(
    response: Response,
    session_token: Optional[str] = Cookie(None)
):
    """Завершение сессии"""
    
    if session_token and hasattr(router, 'sessions'):
        if session_token in router.sessions:
            del router.sessions[session_token]
    
    response.delete_cookie("session_token")
    return {"message": "Logout successful"}