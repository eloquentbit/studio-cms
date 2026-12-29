import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import type { FormEvent } from "react";

import type { ProductOut } from "@/api/generated";
import {
  catalogueProductsQuery,
  cmsProductsQuery,
  createProduct,
  publishProduct,
  unpublishProduct,
  updateProduct,
} from "@/api/products";
import { Nav } from "@/components/nav";

const emptyForm = {
  name: "",
  sku: "",
  description: "",
  price: "",
  currency: "USD",
};

const message = (error: unknown) =>
  error instanceof Error ? error.message : "The request failed.";

const Cms = () => {
  const { data: products = [], isLoading, error } = useQuery(cmsProductsQuery);
  const queryClient = useQueryClient();
  const [form, setForm] = useState(emptyForm);
  const [editingId, setEditingId] = useState<number | null>(null);

  const invalidate = () => {
    void queryClient.invalidateQueries({ queryKey: ["cms-products"] });
    void queryClient.invalidateQueries({ queryKey: ["catalogue-products"] });
  };

  const save = useMutation({
    mutationFn: (values: typeof emptyForm) => {
      const body = {
        name: values.name,
        sku: values.sku,
        description: values.description,
        price: values.price,
        currency: values.currency,
      };
      return editingId === null
        ? createProduct(body)
        : updateProduct(editingId, body);
    },
    onSuccess: () => {
      setForm(emptyForm);
      setEditingId(null);
      invalidate();
    },
  });

  const publish = useMutation({
    mutationFn: (productId: number) => publishProduct(productId),
    onSuccess: invalidate,
  });

  const unpublish = useMutation({
    mutationFn: (productId: number) => unpublishProduct(productId),
    onSuccess: invalidate,
  });

  const startEdit = (product: ProductOut) => {
    setEditingId(product.id);
    setForm({
      name: product.name,
      sku: product.sku,
      description: product.description ?? "",
      price: product.price,
      currency: product.currency,
    });
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    save.mutate(form);
  };

  return (
    <main className="mx-auto max-w-5xl p-8">
      <Nav />
      <h1 className="text-3xl font-semibold">Product CMS</h1>
      <p className="mt-2">Create drafts, review them, and publish when they are ready.</p>

      <form onSubmit={submit} className="mt-6 grid gap-3 rounded border p-4">
        <h2 className="text-xl font-medium">
          {editingId === null ? "New product" : `Edit product ${editingId}`}
        </h2>
        <label className="grid gap-1">
          Name
          <input
            required
            value={form.name}
            onChange={(event) => setForm({ ...form, name: event.target.value })}
            className="rounded border p-2"
          />
        </label>
        <label className="grid gap-1">
          SKU
          <input
            required
            value={form.sku}
            onChange={(event) => setForm({ ...form, sku: event.target.value })}
            className="rounded border p-2"
          />
        </label>
        <label className="grid gap-1">
          Description
          <textarea
            value={form.description}
            onChange={(event) =>
              setForm({ ...form, description: event.target.value })
            }
            className="rounded border p-2"
          />
        </label>
        <div className="grid grid-cols-2 gap-3">
          <label className="grid gap-1">
            Price
            <input
              required
              type="number"
              min="0"
              step="0.01"
              value={form.price}
              onChange={(event) => setForm({ ...form, price: event.target.value })}
              className="rounded border p-2"
            />
          </label>
          <label className="grid gap-1">
            Currency
            <input
              required
              minLength={3}
              maxLength={3}
              value={form.currency}
              onChange={(event) => setForm({ ...form, currency: event.target.value })}
              className="rounded border p-2"
            />
          </label>
        </div>
        <div className="flex gap-2">
          <button
            type="submit"
            disabled={save.isPending}
            className="rounded bg-black px-4 py-2 text-white disabled:opacity-50"
          >
            {save.isPending
              ? "Saving…"
              : editingId === null
                ? "Save draft"
                : "Save changes"}
          </button>
          {editingId !== null && (
            <button
              type="button"
              onClick={() => {
                setEditingId(null);
                setForm(emptyForm);
              }}
              className="rounded border px-4 py-2"
            >
              Cancel edit
            </button>
          )}
        </div>
        {save.error && <p className="text-red-700">{message(save.error)}</p>}
      </form>

      {isLoading && <p className="mt-6">Loading products…</p>}
      {error && <p className="mt-6 text-red-700">{message(error)}</p>}
      {!isLoading && !error && products.length === 0 && (
        <p className="mt-6">No products yet. Save your first draft above.</p>
      )}
      <ul className="mt-6 grid gap-3">
        {products.map((product) => (
          <li key={product.id} className="rounded border p-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-lg font-medium">{product.name}</h2>
                <p className="text-sm text-gray-600">
                  {product.sku} · {product.price} {product.currency} · {product.status}
                </p>
              </div>
              <div className="flex gap-2">
                {product.status === "draft" ? (
                  <>
                    <button
                      type="button"
                      onClick={() => startEdit(product)}
                      className="rounded border px-3 py-1"
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      disabled={publish.isPending}
                      onClick={() => publish.mutate(product.id)}
                      className="rounded bg-black px-3 py-1 text-white disabled:opacity-50"
                    >
                      Publish
                    </button>
                  </>
                ) : (
                  <button
                    type="button"
                    disabled={unpublish.isPending}
                    onClick={() => unpublish.mutate(product.id)}
                    className="rounded border px-3 py-1 disabled:opacity-50"
                  >
                    Unpublish
                  </button>
                )}
              </div>
            </div>
          </li>
        ))}
      </ul>
      {(publish.error || unpublish.error) && (
        <p className="mt-4 text-red-700" role="alert">
          {message(publish.error ?? unpublish.error)}
        </p>
      )}
    </main>
  );
};

export const Route = createFileRoute("/cms/")({
  component: Cms,
});
