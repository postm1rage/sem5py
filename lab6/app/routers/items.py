import logging

from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/items", tags=["items"])


class Item(BaseModel):
    name: str = Field(..., title="Название", examples=["Телефон"])
    price: float = Field(..., gt=0, title="Цена", examples=[199.99])
    is_offer: bool | None = Field(None, title="Акционный товар")


fake_db = {1: {"name": "Foo", "price": 50.2}}


def check_unique_name(name: str, exclude_id: int | None = None):
    for item_id, item in fake_db.items():
        if item_id != exclude_id and item["name"].strip().casefold() == name.strip().casefold():
            logger.warning("Duplicate item name: %s", name)
            raise HTTPException(status_code=409, detail="Item name already exists")


@router.get("/{item_id}", summary="Получить товар", description="Поиск товара по ID.")
def read_item(
    item_id: int = Path(..., title="ID товара", ge=1),
    q: str | None = Query(None, title="Поисковый запрос", max_length=50),
):
    if item_id not in fake_db:
        logger.warning("Item not found: id=%s", item_id)
        raise HTTPException(status_code=404, detail="Item not found")
    logger.info("Read item: id=%s", item_id)
    return {"item_id": item_id, "item": fake_db[item_id], "q": q}


@router.post("/", response_model=Item, summary="Создать товар")
def create_item(item: Item):
    check_unique_name(item.name)
    item_id = max(fake_db, default=0) + 1
    fake_db[item_id] = item.model_dump()
    logger.info("Saved item: id=%s", item_id)
    return item


@router.put("/{item_id}", response_model=Item, summary="Обновить товар")
def update_item(item: Item, item_id: int = Path(..., title="ID товара", ge=1)):
    if item_id not in fake_db:
        logger.warning("Item not found: id=%s", item_id)
        raise HTTPException(status_code=404, detail="Item not found")
    check_unique_name(item.name, exclude_id=item_id)
    fake_db[item_id] = item.model_dump()
    logger.info("Saved item: id=%s", item_id)
    return item
