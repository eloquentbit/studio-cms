from datetime import UTC, datetime

from db.engine import get_session_maker
from db.models.product import Product, ProductCreate, ProductOut, ProductUpdate
from sqlalchemy import select


class ProductStateError(ValueError):
    pass


def _now() -> datetime:
    return datetime.now(UTC)


def _out(product: Product) -> ProductOut:
    return ProductOut.model_validate(product, from_attributes=True)


async def list_products(*, published_only: bool = False) -> list[ProductOut]:
    statement = select(Product).order_by(Product.name, Product.id)
    if published_only:
        statement = statement.where(Product.status == "published")
    async with get_session_maker()() as session:
        rows = await session.execute(statement)
        return [_out(product) for product in rows.scalars()]


async def get_product(product_id: int) -> ProductOut | None:
    async with get_session_maker()() as session:
        product = await session.get(Product, product_id)
        return _out(product) if product is not None else None


async def create_product(data: ProductCreate) -> ProductOut:
    product = Product(**data.model_dump())
    async with get_session_maker()() as session:
        session.add(product)
        await session.commit()
        await session.refresh(product)
        return _out(product)


async def update_product(product_id: int, data: ProductUpdate) -> ProductOut | None:
    async with get_session_maker()() as session:
        product = await session.get(Product, product_id)
        if product is None:
            return None
        if product.status != "draft":
            raise ProductStateError("Only draft products can be edited")
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(product, key, value)
        product.updated_at = _now()
        await session.commit()
        await session.refresh(product)
        return _out(product)


async def set_product_status(product_id: int, status: str) -> ProductOut | None:
    if status not in {"draft", "published"}:
        raise ValueError(f"Unsupported product status: {status}")
    async with get_session_maker()() as session:
        product = await session.get(Product, product_id)
        if product is None:
            return None
        product.status = status
        product.updated_at = _now()
        await session.commit()
        await session.refresh(product)
        return _out(product)


async def publish_product(product_id: int) -> ProductOut | None:
    async with get_session_maker()() as session:
        product = await session.get(Product, product_id)
        if product is None:
            return None
        if product.status == "published":
            return _out(product)
        if product.status != "draft":
            raise ProductStateError("Only draft products can be published")
        product.status = "published"
        product.updated_at = _now()
        await session.commit()
        await session.refresh(product)
        return _out(product)
