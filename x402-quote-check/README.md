# x402 quote check: get a Synap402 price without paying

Two tiny scripts, one in JavaScript and one in Python. Each one asks Synap402's x402 endpoint for the price of a chat request and never pays. A request without a `PAYMENT-SIGNATURE` header gets HTTP 402 back, with the exact quote for that request. There is no wallet, no API key and no charge. Neither script needs any dependencies.

Guide: [synap402.com/guides/x402](https://synap402.com/guides/x402)

```sh
node x402-quote-check/quote-check.mjs      # Node 18+
python3 x402-quote-check/quote_check.py    # Python 3.8+
```

## Expected output

The amounts below were measured on 2026-12-15 for `qwen3-coder-30b`. They change when the model price changes. The checks do not hard-code them.

```
node 22.x  https://synap402.com/api/billing/x402/chat/completions
x402Version 2  network eip155:8453  model qwen3-coder-30b
max_tokens   64 -> 1000 atomic USDC = $0.001000
max_tokens 4096 -> 1108 atomic USDC = $0.001108
minimum charge per paid call: $0.001
PASS: quoted without paying; nothing was charged
```

USDC has 6 decimals, so 1000 atomic units = $0.001. That is the minimum for a paid call.

## What each script checks

- **No charge.** The answer must be HTTP 402. A 2xx means something was served without payment, and the script fails.
- **Version check.** The runtime has to be Node 18+ or Python 3.8+. Both the `PAYMENT-REQUIRED` header and the body have to say `x402Version: 2`. If the protocol version changes, the script stops with "update it" instead of misreading the quote.
- **Consistent quote.** The Base USDC `accepts[].amount` has to equal `quote.amountUsd` × 10^6. The quote can't fall below `quote.minimumChargeUsd`, and it has to echo the `max_tokens` you asked for.
- **Input change.** The script asks twice, once with `max_tokens` 64 and once with 4096. The larger request must never get a lower quote. The quote covers up to `max_tokens` output tokens, which is capped at 4096. A different prompt or model gives a different quote, so ask again whenever the request changes.

When you send the same request with a signed payment, that request is served. The quote text explains what happens to unused tokens.

## Daily results

[`.github/workflows/x402-quote-check.yml`](../.github/workflows/x402-quote-check.yml) runs both scripts every day at 06:17 UTC and appends one row to [RESULTS.md](RESULTS.md). The last 7 rows are the weekly result.
