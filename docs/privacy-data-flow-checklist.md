# Audit the whole LLM data path, not just the provider's retention claim

A provider's zero-data-retention policy does not automatically stop your application, monitoring vendor or user's browser from storing the same prompt. Review the complete path before sending sensitive data.

**Disclosure:** Published by Linkrra, the company behind Synap, with AI assistance on December 3, 2026. This is an engineering checklist, not an independent privacy audit, legal advice or a certification. It does not establish hardware-attested execution.

## Draw the path for one real feature

Start with the user interface, then include your backend, queue, gateway, inference endpoint, tool services, telemetry, response storage and backups. Include retry queues and error-reporting systems: failure paths often retain more information than successful calls.

For each component, write down four things: what data enters, what persists, who can access it, and how deletion works. A missing answer is an unresolved dependency, not a green checkmark.

| Surface | Question to answer | Evidence to retain |
|---|---|---|
| Browser and mobile client | Are prompts saved locally or sent to analytics? | Storage inspection and analytics configuration |
| Backend logs | Can request/response bodies or authorization headers appear? | Sanitized logging configuration and a negative test |
| Traces and error reporting | Do exception breadcrumbs contain model input? | Actual sanitized error event |
| Queues and caches | Is content retained after timeout or retry? | Expiry, eviction and access configuration |
| Model API | What does the applicable endpoint policy exclude? | Dated policy and contractual scope |
| File or batch feature | Are uploaded inputs and generated results stored? | Lifecycle and deletion documentation |
| Tool integrations | Does a model-triggered action copy data elsewhere? | Destination inventory and permission boundary |
| Backups | Does deletion propagate immediately or on a retention cycle? | Documented restore and expiry behavior |

## Do not collapse different guarantees

“No training” describes one use of data. It does not, by itself, mean no storage. “Zero retention” needs a scope: which endpoint, what content, which exceptions, and which operational metadata remain? “Encrypted in transit” describes the connection, not whether the receiving system can inspect plaintext. A hardware-attestation claim requires its own verification evidence.

A generic model catalog does not prove any of these guarantees. Evaluate the endpoint and feature actually used. Saved conversations and asynchronous file workflows may have a different lifecycle from a synchronous stateless request.

## Apply that distinction to Synap

Use the current [Synap privacy policy](https://synap402.com/privacy.html), rather than inferring coverage from the word “compatible.” The public [service reference](https://synap402.com/llms.txt) distinguishes API prompt/completion retention from billing metadata and Batch input/result files. Read the policy for the exact scope and exceptions before selecting a workflow.

Do not extend a normal API statement to saved chat, uploaded files or your own application's logs. This guide does not claim that every feature has identical retention or that Linkrra has performed an independent audit of every infrastructure component.

## Verify without introducing sensitive test data

Use synthetic markers, not production secrets or customer records. Send a marker through a local staging path, deliberately trigger an error, and search the logs and monitoring stores you control. Check authorization-header redaction separately. Confirm that disabling verbose application logging also covers SDK and proxy debug modes.

A negative search in one log is not proof that no copy exists anywhere. Record which stores were examined and which were not. Repeat after changing tracing libraries, queue handling or providers.

For each retained category, assign an owner, a purpose, an access rule and an expiry. Keep identifiers for correlation where possible instead of raw content. Hashing sensitive text is not automatically anonymization: predictable inputs can still be guessed.

## Release decision

Before rollout, separate three outcomes: verified locally, supported by a provider's published commitment, and not verified. Resolve unknowns material to your data requirements. If the required feature lacks an adequate retention contract, change the workflow or obtain clarification instead of quietly treating marketing copy as proof.

## Related reading

- [Synap privacy policy](https://synap402.com/privacy.html)
- [OWASP logging guidance](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [Hosted model identity checklist](hosted-model-identity-checklist.md)
- [Retry and streaming runbook](retry-streaming-runbook.md)
