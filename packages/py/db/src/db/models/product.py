from datetime import UTC, datetime
from decimal import Decimal
from typing import Literal

from pydantic import field_validator
from sqlmodel import Field, SQLModel

ProductStatus = Literal["draft", "published"]


def _now() -> datetime:
    return datetime.now(UTC)


class ProductData(SQLModel):
    name: str = Field(min_length=1, max_length=200)
    sku: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=5000)
    price: Decimal = Field(max_digits=10, decimal_places=2, ge=0)
    currency: str = Field(min_length=3, max_length=3)

    @field_validator("name", "sku")
    @classmethod
    def clean_required_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned

    @field_validator("currency")
    @classmethod
    def clean_currency(cls, value: str) -> str:
        return value.strip().upper()


class ProductCreate(ProductData):
    pass


class ProductUpdate(SQLModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    sku: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=5000)
    price: Decimal | None = Field(default=None, max_digits=10, decimal_places=2, ge=0)
    currency: str | None = Field(default=None, min_length=3, max_length=3)

    @field_validator("name", "sku")
    @classmethod
    def clean_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("must not be blank")
        return cleaned

    @field_validator("currency")
    @classmethod
    def clean_optional_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip().upper()


class ProductOut(ProductData):
    id: int
    status: ProductStatus
    created_at: datetime
    updated_at: datetime


class Product(ProductData, table=True):
    __tablename__ = "product"

    id: int | None = Field(default=None, primary_key=True)
    sku: str = Field(min_length=1, max_length=100, unique=True, index=True)
    status: str = Field(default="draft", max_length=20)
    created_at: datetime = Field(default_factory=_now)
    updated_at: datetime = Field(default_factory=_now)
