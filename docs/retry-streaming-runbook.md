# When an LLM stream breaks: a retry and recovery runbook

A broken connection does not tell you whether an inference request ran, finished, or was billed. Treat transport failure as an unknown outcome until you have evidence, not as permission to repeat everything.

**Disclosure:** Official Linkrra Synap integration documentation, prepared with AI assistance on December 3, 2026. This is a client-design runbook, not a claim that Synap provides request deduplication, replay, cancellation guarantees or exactly-once execution. No paid inference was run for this article.

## Give every logical task its own record

Keep a local task identifier and a distinct attempt identifier. Associate provider request identifiers when returned. The task is the user's desired result; an attempt is one HTTP request. Mixing them hides repeated work and makes a successful retry appear cheaper than it was.

Record start time, deadline, status, received-byte count, completion state and usage when available. Avoid storing raw prompts, credentials or response bodies merely to debug transport. Choose a short, explicit retention period for operational metadata.

A useful state vocabulary is: not sent, in flight, partial response, complete response, accepted result, failed result and outcome unknown. A complete response still needs application validation. Partial text is not an accepted result.

## Choose recovery by the evidence you have

| Observation | What it establishes | Appropriate next action |
|---|---|---|
| Local validation failed before sending | No request was sent by this attempt | Correct the input without a network retry |
| Authentication rejection | This credential/request was rejected | Stop and repair configuration |
| Invalid model or parameter | Request is incompatible | Consult the current contract; do not repeat unchanged |
| Rate limit response | Service refused or limited this attempt | Follow documented retry guidance, within a total deadline |
| Timeout after sending | Client stopped waiting | Mark outcome unknown and inspect available request evidence |
| Stream ended without the required terminal event | Application has an incomplete result | Do not commit partial output as final |
| Complete output violates the application schema | Transport worked; task failed | Classify the failure before a bounded repair attempt |

Do not assume a custom Idempotency-Key header works because a different API supports it. Only rely on provider-documented scope, expiry and conflict behavior. A local task ID helps your application deduplicate its own actions; it does not deduplicate a provider's inference charge.

## Streaming is a parser, not a sequence of finished messages

For Server-Sent Events, a network chunk is not necessarily a complete event or a complete UTF-8 character. Buffer and decode incrementally, parse event boundaries, and then interpret the provider's payload. Test split lines, multiple events in one chunk and disconnects between chunks.

Track the endpoint's documented completion signal and finish reason separately from socket closure. Do not invent a final usage value if the stream disconnects before usage arrives. Mark usage unknown and reconcile against the account's authoritative records where possible.

Cancel the client connection when the caller gives up, but do not promise this immediately cancels GPU execution or reverses billing. That is a provider-specific contract, not a property of closing a socket.

## Bound retries at the workflow level

Use one total elapsed-time budget and one maximum attempt count. If the SDK, proxy and application each retry independently, their combined attempts can multiply. Decide which layer owns retry policy and make the other layers' behavior explicit.

Use capped backoff with jitter where retries are appropriate; honor applicable Retry-After guidance. Do not retry deterministic validation errors. For a lost response, consider whether an ambiguous previous attempt makes another request acceptable for the workload.

Separate inference from side effects. Validate and authorize a proposed tool call before executing it. Persist a business-operation identifier for actions such as sending a message or placing an order, and enforce deduplication at that action's boundary. Never replay a partially completed agent workflow blindly.

## A small offline acceptance exercise

Before paid testing, feed your stream parser saved synthetic fixtures: a clean completion, an event split across buffers, a disconnect before completion, and a completed but invalid result. Confirm that only the clean, validated case becomes accepted. Inject a fake timeout after a simulated tool action and verify that recovery does not repeat the action.

Then test your chosen endpoint with sanitized requests under an explicit spending limit. Keep runtime evidence separate from this design checklist. For Synap, consult the [API contract](https://synap402.com/openapi.json) and [live catalog](https://synap402.com/v1/models); a catalog entry alone does not demonstrate streaming reliability.

## References

- [HTTP semantics: automatic retries](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)
- [HTTP Retry-After](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3)
- [Server-Sent Events format](https://html.spec.whatwg.org/multipage/server-sent-events.html)
- [Migration acceptance checklist](migrating-openai-compatible-client.md)
