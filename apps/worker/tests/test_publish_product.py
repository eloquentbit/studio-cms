import asyncio
import os
import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

import pytest
from mistralai.workflows.testing import create_test_worker

from db.models.product import ProductOut
from worker.workflows import publish_product as publish_module


def _product() -> ProductOut:
    return ProductOut(
        id=7,
        name="Example product",
        sku="SKU-7",
        description="A test product",
        price=Decimal("12.50"),
        currency="USD",
        status="published",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        updated_at=datetime(2026, 1, 1, tzinfo=UTC),
    )


async def test_publish_activity_returns_the_published_product(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def publish_product_record(product_id: int) -> ProductOut:
        assert product_id == 7
        return _product()

    monkeypatch.setattr(publish_module, "publish_product_record", publish_product_record)
    result = await publish_module.publish_product_activity(7)
    assert result == _product().model_dump(mode="json")


async def test_publish_activity_rejects_a_missing_product(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def publish_product_record(product_id: int) -> None:
        return None

    monkeypatch.setattr(publish_module, "publish_product_record", publish_product_record)
    with pytest.raises(LookupError, match="Product 7 was not found"):
        await publish_module.publish_product_activity(7)


async def test_publish_workflow_updates_the_product(
    temporal_env: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def publish_product_record(product_id: int) -> ProductOut:
        assert product_id == 7
        return _product()

    monkeypatch.setattr(publish_module, "publish_product_record", publish_product_record)
    async with create_test_worker(
        temporal_env,
        workflows=[publish_module.PublishProduct],
        activities=[publish_module.publish_product_activity],
    ):
        handle = await temporal_env.client.start_workflow(
            "publish_product",
            {"product_id": 7},
            id="test-publish-product",
            task_queue="test-task-queue",
            execution_timeout=timedelta(seconds=10),
        )
        result = await asyncio.wait_for(handle.result(), timeout=15)

    assert result["result"]["id"] == 7
    assert result["result"]["status"] == "published"


@pytest.mark.skipif(not os.getenv("RUN_PG_CONTRACT"), reason="requires Postgres")
async def test_publish_workflow_with_postgres(temporal_env: Any) -> None:
    from db.accessors.product import create_product, set_product_status
    from db.models.product import ProductCreate

    product = await create_product(
        ProductCreate(
            name="Postgres workflow test",
            sku=f"WF-{uuid.uuid4().hex[:8]}",
            description="Created by the Postgres workflow integration test",
            price="19.99",
            currency="USD",
        )
    )
    try:
        async with create_test_worker(
            temporal_env,
            workflows=[publish_module.PublishProduct],
            activities=[publish_module.publish_product_activity],
        ):
            handle = await temporal_env.client.start_workflow(
                "publish_product",
                {"product_id": product.id},
                id=f"test-publish-product-{product.id}",
                task_queue="test-task-queue",
                execution_timeout=timedelta(seconds=10),
            )
            result = await asyncio.wait_for(handle.result(), timeout=15)
        assert result["result"]["id"] == product.id
        assert result["result"]["status"] == "published"
    finally:
        await set_product_status(product.id, "draft")
