from datetime import UTC, datetime
from decimal import Decimal
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from api.routers.api.cms import products as cms_products
from db.accessors import product as product_store
from db.accessors.product import ProductStateError
from db.models.product import ProductOut
from worker.workflows.publish_product import PublishProduct, PublishProductInput

AUTH = {"x-apps-token": "test-token"}


def _product(status: str = "draft") -> ProductOut:
    return ProductOut(
        id=1,
        name="Example product",
        sku="SKU-1",
        description="A test product",
        price=Decimal("12.50"),
        currency="USD",
        status=status,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        updated_at=datetime(2026, 1, 1, tzinfo=UTC),
    )


def test_catalogue_lists_only_published_products(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def list_products(*, published_only: bool = False) -> list[ProductOut]:
        assert published_only is True
        return [_product("published")]

    monkeypatch.setattr(product_store, "list_products", list_products)
    response = client.get("/api/catalogue/products", headers=AUTH)
    assert response.status_code == 200
    assert response.json()[0]["status"] == "published"


def test_cms_requires_the_gateway_caller(client: TestClient) -> None:
    response = client.get("/api/cms/products")
    assert response.status_code == 401


def test_create_product_saves_a_draft(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def create_product(data: object) -> ProductOut:
        return _product()

    monkeypatch.setattr(product_store, "create_product", create_product)
    response = client.post(
        "/api/cms/products",
        headers=AUTH,
        json={
            "name": "Example product",
            "sku": "SKU-1",
            "description": "A test product",
            "price": "12.50",
            "currency": "USD",
        },
    )
    assert response.status_code == 201
    assert response.json()["status"] == "draft"


def test_publish_product_runs_the_workflow(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def get_product(product_id: int) -> ProductOut:
        assert product_id == 1
        return _product()

    async def start_workflow(
        workflow_class: type,
        workflow_input: PublishProductInput,
        *,
        wait_for_result: bool,
        timeout_seconds: float,
    ) -> SimpleNamespace:
        assert workflow_class is PublishProduct
        assert workflow_input.product_id == 1
        assert wait_for_result is True
        assert timeout_seconds == 30
        return SimpleNamespace(result=_product("published").model_dump(mode="json"))

    monkeypatch.setattr(product_store, "get_product", get_product)
    monkeypatch.setattr(cms_products, "start_workflow", start_workflow)
    response = client.post("/api/cms/products/1/publish", headers=AUTH)
    assert response.status_code == 200
    assert response.json()["status"] == "published"


def test_publish_missing_product_returns_404(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def get_product(product_id: int) -> None:
        return None

    monkeypatch.setattr(product_store, "get_product", get_product)
    response = client.post("/api/cms/products/1/publish", headers=AUTH)
    assert response.status_code == 404


def test_editing_a_published_product_conflicts(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def update_product(product_id: int, data: object) -> ProductOut:
        raise ProductStateError("Only draft products can be edited")

    monkeypatch.setattr(product_store, "update_product", update_product)
    response = client.patch(
        "/api/cms/products/1",
        headers=AUTH,
        json={"name": "Changed"},
    )
    assert response.status_code == 409


def test_unpublish_returns_the_product_to_draft(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def set_product_status(product_id: int, status: str) -> ProductOut:
        assert product_id == 1
        assert status == "draft"
        return _product()

    monkeypatch.setattr(product_store, "set_product_status", set_product_status)
    response = client.post("/api/cms/products/1/unpublish", headers=AUTH)
    assert response.status_code == 200
    assert response.json()["status"] == "draft"
