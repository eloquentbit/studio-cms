from fastapi import APIRouter

from db.accessors import product as product_store
from db.models.product import ProductOut

router = APIRouter(tags=["catalogue"])


@router.get("", operation_id="list_catalogue_products")
async def list_catalogue_products() -> list[ProductOut]:
    return await product_store.list_products(published_only=True)
