# Studio CMS

A local product catalogue and CMS built with Mistral Apps, FastAPI, Postgres, TanStack Start, and a durable publishing workflow.

## Run locally

1. Install Docker and the Mistral CLI, then run `mistral login`.
2. Run `bun run install-all`.
3. Run `mistral apps dev` and open the gateway URL it prints.

The development stack starts the web app, API, workflow worker, and a local Postgres database in Docker. Keep `MISTRAL_API_KEY` available in the app root `.env` for workflow calls.

## Staff walkthrough

1. Open **CMS** and choose **New product**.
2. Enter the name, SKU, description, price, and currency, then choose **Save draft**.
3. Review the draft and choose **Edit** to make changes.
4. Choose **Publish** and wait for the confirmation.
5. Open **Catalogue** to verify that the product is visible.

Drafts are visible only in the CMS. Choose **Unpublish** to return a published product to draft.

## Checks

- `bun run check`
- `bunx nx run worker:semgrep`
