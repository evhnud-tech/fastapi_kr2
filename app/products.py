from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter()

class Product(BaseModel):
    product_id: int
    name: str
    category: str
    price: float

# Тестовые данные
sample_products = [
    Product(product_id=123, name="Smartphone", category="Electronics", price=599.99),
    Product(product_id=456, name="Phone Case", category="Accessories", price=19.99),
    Product(product_id=789, name="Iphone", category="Electronics", price=1299.99),
    Product(product_id=101, name="Headphones", category="Accessories", price=99.99),
    Product(product_id=202, name="Smartwatch", category="Electronics", price=299.99),
]

# Маршрут для получения продукта по ID
@router.get("/product/{product_id}", response_model=Product)
async def get_product(product_id: int):
    """Получить информацию о продукте по ID"""
    for product in sample_products:
        if product.product_id == product_id:
            return product
    raise HTTPException(status_code=404, detail="Product not found")

# Маршрут для поиска продуктов
@router.get("/products/search", response_model=List[Product])
async def search_products(
    keyword: str = Query(..., min_length=1, description="Ключевое слово для поиска"),
    category: Optional[str] = Query(None, description="Категория для фильтрации"),
    limit: int = Query(10, ge=1, le=50, description="Максимальное количество результатов")
):
    """Поиск продуктов по ключевому слову и категории"""
    results = []
    
    for product in sample_products:
        # Фильтрация по категории
        if category and product.category.lower() != category.lower():
            continue
        
        # Поиск по ключевому слову в названии
        if keyword.lower() in product.name.lower():
            results.append(product)
    
    # Ограничиваем количество результатов
    return results[:limit]