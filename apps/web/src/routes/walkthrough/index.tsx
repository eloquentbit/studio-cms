import { createFileRoute } from "@tanstack/react-router";

import { Nav } from "@/components/nav";

const Walkthrough = () => (
  <main className="mx-auto max-w-3xl p-8">
    <Nav />
    <h1 className="text-3xl font-semibold">Publish a product</h1>
    <p className="mt-2">A short walkthrough for staff.</p>
    <ol className="mt-6 list-decimal space-y-3 pl-5">
      <li>Open the CMS and choose New product.</li>
      <li>Enter the name, SKU, description, price, and currency, then save the draft.</li>
      <li>Review the draft and edit it if anything is missing or incorrect.</li>
      <li>Choose Publish and wait for the confirmation.</li>
      <li>Open the Catalogue to verify that the product is now visible.</li>
    </ol>
    <p className="mt-6">
      Drafts are visible only in the CMS. Use Unpublish to return a product to draft.
    </p>
  </main>
);

export const Route = createFileRoute("/walkthrough/")({
  component: Walkthrough,
});
