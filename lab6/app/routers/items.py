import logging

from fastapi import APIRouter, HTTPException, Path, Query
from pydantic import BaseModel, Field


router = APIRouter(prefix="/items", tags=["items"])
logger = logging.getLogger(__name__)
items = {1: {"name": "Foo", "price": 50.2}}


class Item(BaseModel):
    name: str = Field(title="Название", description="Уникальное имя товара", examples=["Телефон"])
    price: float = Field(gt=0, title="Цена", description="Цена больше нуля", examples=[199.99])
    is_offer: bool | None = Field(
        None, title="Акция", description="Товар участвует в акции", examples=[True]
    )


def get_item(item_id: int):
    if item_id not in items:
        logger.warning("Item %s not found", item_id)
        raise HTTPException(404, "Item not found")
    return items[item_id]


def check_name(name: str, current_id: int | None = None):
    normalized_name = name.strip().casefold()
    for item_id, item in items.items():
        if item_id != current_id and item["name"].strip().casefold() == normalized_name:
            logger.warning("Duplicate item name")
            raise HTTPException(409, "Item name already exists")


@router.get("/{item_id}", summary="Получить товар", description="Поиск товара по ID.")
async def read_item(
    item_id: int = Path(ge=1, description="ID товара"),
    q: str | None = Query(None, max_length=50, description="Поисковая строка"),
):
    return {"item_id": item_id, "item": get_item(item_id), "q": q}


@router.post("/", response_model=Item, summary="Создать товар")
async def create_item(item: Item):
    check_name(item.name)
    item_id = max(items) + 1
    items[item_id] = item.model_dump()
    logger.info("Created item %s", item_id)
    return item


@router.put("/{item_id}", response_model=Item, summary="Обновить товар")
async def update_item(item: Item, item_id: int = Path(ge=1, description="ID товара")):
    get_item(item_id)
    check_name(item.name, item_id)
    items[item_id] = item.model_dump()
    logger.info("Updated item %s", item_id)
    return item
