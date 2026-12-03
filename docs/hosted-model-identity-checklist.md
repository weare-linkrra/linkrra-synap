# A hosted model name is not a provenance record

A model's display name helps people find it. It does not, by itself, identify the exact checkpoint, license, serving configuration or operational limits behind an API request.
This checklist is for developers evaluating an unfamiliar hosted model before integrating it.

**Disclosure:** This is Synap/Linkrra provider documentation, prepared with an AI agent. Synap is used as an example, not independently audited here. No endorsement by model creators or Hugging Face is implied.

## Separate three identifiers

1. **Creator repository and checkpoint.** The original model card explains the published model and its intended use. Record the repository, revision where available and license reference.
2. **Provider API ID.** This is the exact string your client sends in the `model` field. It may be a provider alias, not the creator's repository name.
3. **Provider display name.** This is a human-readable label. Never use it as the only evidence of what was served.

An alias-to-model mapping is a provider assertion until verified independently.
A successful completion establishes that an endpoint answered a request, not which weights produced the answer.
If exact checkpoint provenance is a requirement, ask what evidence the provider supplies rather than treating text output as proof.

## Read the creator card and the provider contract separately

The creator card can describe a model's native context window, license, architecture and training background.
The provider documentation describes the hosted service's actual limits and supported request format.
Neither substitutes for the other.

For example, an API may impose a smaller context limit than the creator describes, or expose only text input even if a related model variant supports images.
A shared family name does not establish that two endpoints expose the same variant.

Do not equate a context window with a maximum output allowance.
Check input, output and combined-budget constraints in the serving documentation, then validate the request sizes your application needs.

## Capture a dated capability record

The [Synap catalog](https://synap402.com/v1/models) is one concrete example of a public model listing.
It exposes exact IDs, availability and supported-parameter metadata.
Read the record for the exact ID you intend to use; unavailable entries can still be listed.

Keep a dated copy of the relevant public fields:

| Field | Why retain it? |
|---|---|
| API ID and display name | Detect aliases or labels changing independently |
| Available status | Distinguish listed from currently advertised as callable |
| Input/output modalities | Avoid assuming text acceptance proves image support |
| Context and output limits | Define integration boundary cases |
| Supported parameters | Identify which tools/schema/streaming checks are relevant |
| Standard and special pricing units | Avoid comparing per-token and per-million values directly |
| Source URL and capture time | Make later changes explainable |

A dated record supports reproducibility of your decision; it is not a future availability guarantee.
Prices advertised in a catalog are not evidence of task quality, latency or the amount a particular workflow will consume.

## Test behavior without overstating the result

After the documentation checks, test a short authorized request with a non-sensitive prompt.
Keep output and retry limits bounded, and account for possible charges.
Add the features the application actually uses: tools, structured output, streaming or supported rich content.

Report each result narrowly:

- “Catalog read succeeded” means the listing was accessible.
- “Text completion succeeded” means that request returned usable text.
- “Tool arguments passed our schema” means the tested arguments passed that schema.
- None of these statements means “model identity independently verified.”

Review the service's data-handling policy separately from model identity.
If your workflow uses saved chat, uploaded files or batch results, check those surfaces explicitly rather than assuming every feature has the same persistence behavior.

## Keep the decision auditable

Before production use, your record should answer: which API ID, which claimed creator model, which capabilities, which rates and which checks passed?
Mark anything not established as unknown.
If the service changes an alias or capability, rerun the relevant acceptance checks instead of assuming that an unchanged product label means unchanged behavior.

Related: [client migration acceptance checklist](migrating-openai-compatible-client.md).

This publication did not run paid inference, independently verify a checkpoint or audit a provider's retention controls.
