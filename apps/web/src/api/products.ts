import { queryOptions } from "@tanstack/react-query";

import {
  createCmsProduct,
  listCatalogueProducts,
  listCmsProducts,
  publishCmsProduct,
  unpublishCmsProduct,
  updateCmsProduct,
} from "./generated";
import type { ProductCreate, ProductUpdate } from "./generated";
import { unwrap } from "./unwrap";

export const catalogueProductsQuery = queryOptions({
  queryKey: ["catalogue-products"],
  queryFn: () => unwrap(listCatalogueProducts({ throwOnError: true })),
});

export const cmsProductsQuery = queryOptions({
  queryKey: ["cms-products"],
  queryFn: () => unwrap(listCmsProducts({ throwOnError: true })),
});

export const createProduct = (body: ProductCreate) =>
  unwrap(createCmsProduct({ body, throwOnError: true }));

export const updateProduct = (productId: number, body: ProductUpdate) =>
  unwrap(
    updateCmsProduct({
      path: { product_id: productId },
      body,
      throwOnError: true,
    }),
  );

export const publishProduct = (productId: number) =>
  unwrap(
    publishCmsProduct({
      path: { product_id: productId },
      throwOnError: true,
    }),
  );

export const unpublishProduct = (productId: number) =>
  unwrap(
    unpublishCmsProduct({
      path: { product_id: productId },
      throwOnError: true,
    }),
  );
