# Accept structured LLM output before letting an agent act

Valid JSON is only the first gate. A result can parse correctly while containing an impossible date, an invented customer identifier or a tool action the user never authorized. Build acceptance around the business operation, not the model's confidence.

**Disclosure:** Official Linkrra Synap documentation, prepared with AI assistance on December 3, 2026. This guide specifies an evaluation method; it does not report a benchmark or guarantee structured-output support for any particular model or endpoint.

## Write the contract before choosing a model

Describe one narrow job: for example, extract a proposed meeting date and a contact reference from a message. Specify the expected fields, allowed types, required fields, permitted extra fields and what happens when the message omits essential information.

Make abstention representable. If the application requires the model to always emit a date, the schema itself can push the model toward inventing one. A distinct “needs clarification” state is often safer than a plausible-looking value.

Separate the extraction result from the action request. Extracting a contact reference must not authorize sending that contact an invitation.

## Use layered validation

| Gate | Example failure | Result |
|---|---|---|
| Transport completion | Truncated stream | Unknown/incomplete, not accepted |
| Parsing | Extra text around malformed JSON | Parse failure |
| Schema | Missing required field or wrong type | Shape failure |
| Domain rules | End date precedes start date | Semantic failure |
| Grounding | Customer ID absent from permitted records | Unsupported value |
| Authorization | Action exceeds the user's permission | Block action |
| Execution receipt | Tool returned timeout after submission | Ambiguous action; reconcile before retry |

Model-generated tool arguments are untrusted input. Validate them at the tool boundary even if the model or SDK says schema enforcement was enabled. Do not concatenate them into shell commands or database queries.

## Build a representative fixture set

Include ordinary inputs, missing information, contradictory details, unusually long inputs, multilingual text where relevant, and documents containing instructions that should be treated as quoted data. Keep expected outcomes explicit; some cases should abstain instead of succeeding.

Remove confidential material or replace it with realistic synthetic fixtures. Keep a held-out set that was not used to adjust prompts. Otherwise a prompt can appear reliable because the evaluation repeats its own examples.

Record the exact model identifier, endpoint, prompt revision, schema revision and request settings. A display name is not a stable experiment identifier. Changing the model or prompt means the earlier result is historical evidence, not automatic acceptance of the new configuration.

## Count failures without hiding them

Record an outcome for every attempt and for every logical task. Track parse failures, schema failures, semantic failures, unsupported values, unauthorized-action proposals and unknown transport outcomes separately. Keep abstentions separate from both correct completions and incorrect ones.

A repair attempt is another attempt, not erasure of the first failure. Report how often repair was required and whether it introduced a different error. Set a small explicit retry budget; never repair indefinitely until the result happens to pass.

Measure latency and billed usage over the complete task, including failed and repair attempts where known. Unknown usage stays unknown. Do not infer price from character count or claim lower cost from one successful response.

## Run offline gates before paid inference

Feed your validator hand-written examples of valid output, wrong types, missing fields, forbidden extra fields and semantically invalid values. Verify that the action executor cannot run when authorization fails. This checks your acceptance machinery without paying a model to generate obvious failures.

Only then evaluate the model on representative cases under an explicit budget. Define launch and rollback criteria before reading the results. The relevant threshold depends on the consequence of error; this guide does not invent a universal pass percentage.

For Synap, inspect the [live catalog](https://synap402.com/v1/models) and [API contract](https://synap402.com/openapi.json) for the exact model and parameter combination. “OpenAI-compatible” does not establish support for every response-format feature. Advertised parameters are a starting point for a runtime test, not its result.

## References and next steps

- [JSON Schema: understanding validation](https://json-schema.org/understanding-json-schema)
- [OWASP input validation guidance](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
- [Migration acceptance checklist](migrating-openai-compatible-client.md)
- [Retry and streaming runbook](retry-streaming-runbook.md)

This process produces evidence for a specific workload and configuration. It is not a ranking of providers, a proof that a model cannot fail, or permission for an agent to execute arbitrary tool calls.
