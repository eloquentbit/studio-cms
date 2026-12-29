from typing import Any

import mistralai.workflows as workflows
from pydantic import BaseModel

with workflows.workflow.unsafe.imports_passed_through():
    from db.accessors.product import publish_product as publish_product_record


class PublishProductInput(BaseModel):
    product_id: int


@workflows.activity(retry_policy_max_attempts=1)
async def publish_product_activity(product_id: int) -> dict[str, Any]:
    product = await publish_product_record(product_id)
    if product is None:
        raise LookupError(f"Product {product_id} was not found")
    return product.model_dump(mode="json")


@workflows.workflow.define(name="publish_product")
class PublishProduct:
    @workflows.workflow.entrypoint
    async def run(self, request: PublishProductInput) -> dict[str, Any]:
        return await publish_product_activity(request.product_id)
