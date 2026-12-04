---
name: linkrra-pool
description: Discover Linkrra Pool telemetry and Synap402 models, inspect live prices, and connect a remote MCP client. Use for pool or inference integration; not for executing trades, rentals or deploying miners.
---

# Linkrra Pool and Synap402

Pool is the compute/mining layer. Synap402 is the model API. Use https://pool.linkrra.com for pool telemetry and https://synap402.com for the public inference product and account entry.

## Read before calling

- [API guide](https://pool.linkrra.com/api.md) and [OpenAPI](https://pool.linkrra.com/openapi.json) describe exact paths and response shapes.
- [Live model catalogue](https://pool.linkrra.com/v1/models) supplies current model IDs, capabilities and prices. Do not hardcode a model or repeat an old price as current.
- [Authentication](https://pool.linkrra.com/auth.md) explains account-backed API keys. Keep credentials in your client's private configuration; never print or commit them.

## MCP connection

Connect a remote Streamable HTTP client to `https://pool.linkrra.com/mcp`. Initialize and read `tools/list`; follow the returned input schemas.

`synap_list_models`, `synap_get_model` and `synap_estimate_cost` are read-only and do not require a key. Use them before deciding whether to invoke inference. An estimate is not a bill.

`synap_chat_completion` requires the user's API key in `Authorization: Bearer ...` and can incur charges. Invoke it only when the user's request authorizes inference. Missing credentials or insufficient credit are errors, not successful output; do not retry them blindly or switch to a paid action without authorization.

## Pool telemetry and hardware

`GET https://pool.linkrra.com/api/stats` provides current public pool data. [Hardware guides](https://pool.linkrra.com/guides.md) cover supported systems. A new external model server waits for review before it can receive AI traffic. Registration alone does not prove accepted mining work, paid inference or payment.

No skill step authorizes renting GPUs, running installers, creating swaps or moving money. For those actions retain the user's explicit scope and inspect the live confirmation flow.

## Failures

Honor a returned `Retry-After`; use bounded backoff on transient errors. Do not invent live values when a request fails. Inspect HTTP status and structured error output. Do not retry a chargeable request after an ambiguous timeout unless its documented idempotency mechanism protects it.
