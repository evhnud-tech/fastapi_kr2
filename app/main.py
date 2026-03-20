from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.models import UserCreate
from app.products import router as products_router
from app.auth import router as auth_router
from app.headers import router as headers_router

app = FastAPI(
    title="FastAPI Контрольная работа",
    description="API для контрольной работы №2 по технологиям разработки серверных приложений",
    version="1.0.0"
)

# Добавляем CORS middleware для тестирования
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products_router, tags=["Products"])
app.include_router(auth_router, tags=["Authentication"])
app.include_router(headers_router, tags=["Headers"])

@app.post("/create_user", response_model=UserCreate, status_code=201)
async def create_user(user: UserCreate):
    """
    Создает нового пользователя
    
    - **name**: Имя пользователя (обязательно)
    - **email**: Email пользователя (должен быть валидным)
    - **age**: Возраст (опционально, положительное число)
    - **is_subscribed**: Подписка на рассылку (опционально, по умолчанию false)
    """
    return user

@app.get("/")
async def root():
    return {
        "message": "FastAPI Контрольная работа",
        "endpoints": {
            "POST /create_user": "Создание пользователя",
            "GET /product/{product_id}": "Получение продукта",
            "GET /products/search": "Поиск продуктов",
            "POST /login": "Вход в систему",
            "GET /user": "Профиль пользователя (защищенный)",
            "POST /logout": "Выход из системы",
            "GET /headers": "Получение заголовков",
            "GET /info": "Информация с заголовками"
        }
    }

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"message": exc.detail}
    )

# Запуск приложения 
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )