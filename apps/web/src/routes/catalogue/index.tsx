import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";

import { catalogueProductsQuery } from "@/api/products";
import { Nav } from "@/components/nav";

const Catalogue = () => {
  const { data: products = [], isLoading, error } = useQuery(catalogueProductsQuery);

  return (
    <main className="mx-auto max-w-5xl p-8">
      <Nav />
      <h1 className="text-3xl font-semibold">Product catalogue</h1>
      <p className="mt-2">Only products that staff have published appear here.</p>
      {isLoading && <p className="mt-6">Loading products…</p>}
      {error && (
        <p className="mt-6 text-red-700" role="alert">
          {error instanceof Error ? error.message : "The request failed."}
        </p>
      )}
      {!isLoading && !error && products.length === 0 && (
        <p className="mt-6">No published products yet.</p>
      )}
      <ul className="mt-6 grid gap-4">
        {products.map((product) => (
          <li key={product.id} className="rounded border p-4">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="text-xl font-medium">{product.name}</h2>
              <p className="font-medium">
                {product.price} {product.currency}
              </p>
            </div>
            <p className="mt-1 text-sm text-gray-600">SKU: {product.sku}</p>
            {product.description && <p className="mt-3">{product.description}</p>}
          </li>
        ))}
      </ul>
    </main>
  );
};

export const Route = createFileRoute("/catalogue/")({
  component: Catalogue,
});
