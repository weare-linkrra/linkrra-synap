# Migrating an OpenAI-compatible client: a workload acceptance checklist

Changing a base URL is the beginning of a migration, not its acceptance test.
This guide separates request compatibility, model identity and runtime evidence so you can move one workload at a time.

**Disclosure:** Published by Linkrra, the company behind Synap. This is provider documentation, not an independent review. Prepared with an AI agent. The public catalog was read on December 3, 2026; no authenticated inference or paid benchmark was run for this guide.

## Start with a small migration contract

Write down the behavior the application must preserve before changing its configuration:

| Dependency | Evidence to collect | Do not infer from |
|---|---|---|
| Destination and credentials | Correct endpoint and provider-issued server-side key | A key working at the previous provider |
| Model identity | Exact catalog ID and the corresponding creator model card | Similar display names |
| Availability | Current catalog status, then an actual accepted request | A model merely appearing in a list |
| Tools | Valid arguments against the application's schema | A successful plain-text completion |
| Streaming | Chunk parsing, cancellation and final usage handling | Non-streaming success |
| Structured output | Schema validation on representative responses | A parameter being listed as supported |
| Accounting | Returned usage reconciled with provider billing | A local character count |
| Reliability | Bounded failure handling and rollback criteria | A single successful request |

For Synap, the documented API base is `https://synap402.com/v1`.
Use a Synap-issued key; credentials from another provider do not transfer.
Keep credentials in the backend environment or a secret manager, never browser bundles, URLs or committed source.

## Read the catalog before sending a paid request

The [public models endpoint](https://synap402.com/v1/models) can be read without an API key.
Inspect the complete record for the exact model ID, including `available`, supported parameters and context/output limits.
A catalog response is advertised capability, not proof of a completed inference request.

On December 3, 2026, the catalog returned `qwen3-coder-30b` with `available: true` and `max_tokens` among its supported parameters.
Treat this as a dated observation, not an availability guarantee.
Maintain an explicit mapping from the old provider's IDs to the new provider's IDs instead of stripping namespaces from every name.

## First request: constrain scope, not just token count

Begin with a short, non-sensitive text prompt, a small output cap and a client timeout.
Use the [standard-library Python walkthrough](https://synap402.com/guides/openai-sdk) or the integration package already used by your application.
Running an authenticated example can incur charges; reading this guide and the catalog does not execute inference.
The examples linked here are not newly runtime-validated by this publication.

An output cap is not a total request budget: input tokens and any separately billed features still count.
Also distinguish a socket timeout from a total workflow deadline.
A timeout means the client stopped waiting; it does not prove that the server performed no work or that retrying cannot duplicate work.

## Decide what each failure means

- Authentication failure: stop and inspect key/account configuration. Do not repeat the same request indefinitely.
- Invalid model or unsupported parameter: correct the request against the destination's documentation.
- Rate limit: respect documented limits and retry guidance; use bounded backoff only when appropriate.
- Network timeout or transient server error: record the ambiguous outcome and any request identifier. Check before replaying side-effecting tool work.
- HTTP success with unusable output: count a task failure, not a successful migration. Validate the response fields and application acceptance criteria.

Do not log authorization headers, raw secrets or customer prompts just to debug retry behavior.
Record request identifiers, status, timing and usage where available, with an appropriate retention policy.

## Expand only after the smallest workload passes

Test the real features one at a time: streaming, tool calls, structured output, or rich content if required and supported.
Use sanitized representative inputs and explicit pass/fail checks.
Record failed attempts and correction effort as well as successful calls.

Keep the old endpoint configuration available while evaluating the new one.
Increase traffic only after your quality, latency and cost checks pass; rollback must be possible without changing application code again.
Compatibility of an HTTP shape does not establish compatibility of every SDK feature or provider-specific routing control.

## Sources and related documentation

- [Synap API documentation](https://synap402.com/docs)
- [Live model catalog](https://synap402.com/v1/models)
- [Migration walkthrough](https://synap402.com/guides/switch-from-openrouter)
- [Python urllib.request documentation](https://docs.python.org/3/library/urllib.request.html)

This guide does not claim independent model-provenance verification, measured savings, or successful production migration. Those require separate evidence from the workload being moved.
