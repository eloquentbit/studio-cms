from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status
from mistralai_capabilities.workflows.client import start_workflow
from sqlalchemy.exc import IntegrityError

from db.accessors import product as product_store
from db.accessors.product import ProductStateError
from db.models.product import ProductCreate, ProductOut, ProductUpdate
from worker.workflows.publish_product import PublishProduct, PublishProductInput

router = APIRouter(tags=["cms"])

ProductId = Annotated[int, Path(ge=1)]


@router.get("", operation_id="list_cms_products")
async def list_cms_products() -> list[ProductOut]:
    return await product_store.list_products()


@router.post("", operation_id="create_cms_product", status_code=status.HTTP_201_CREATED)
async def create_cms_product(data: ProductCreate) -> ProductOut:
    try:
        return await product_store.create_product(data)
    except IntegrityError as error:
        raise HTTPException(status_code=409, detail="A product with this SKU already exists") from error


@router.get("/{product_id}", operation_id="get_cms_product")
async def get_cms_product(product_id: ProductId) -> ProductOut:
    product = await product_store.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.patch("/{product_id}", operation_id="update_cms_product")
async def update_cms_product(product_id: ProductId, data: ProductUpdate) -> ProductOut:
    try:
        product = await product_store.update_product(product_id, data)
    except ProductStateError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    except IntegrityError as error:
        raise HTTPException(status_code=409, detail="A product with this SKU already exists") from error
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/{product_id}/publish", operation_id="publish_cms_product")
async def publish_cms_product(product_id: ProductId) -> ProductOut:
    product = await product_store.get_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.status == "published":
        return product
    run = await start_workflow(
        PublishProduct,
        PublishProductInput(product_id=product_id),
        wait_for_result=True,
        timeout_seconds=30,
    )
    if run.result is None:
        raise HTTPException(status_code=502, detail="The publishing workflow did not return a product")
    return ProductOut.model_validate(run.result)


@router.post("/{product_id}/unpublish", operation_id="unpublish_cms_product")
async def unpublish_cms_product(product_id: ProductId) -> ProductOut:
    product = await product_store.set_product_status(product_id, "draft")
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
