#!/usr/bin/env python3
"""Ask Synap402 for an x402 price quote without paying anything.

POSTing a chat request with no PAYMENT-SIGNATURE header returns HTTP 402 with
the exact price for that request. No wallet, no key, no charge. Standard
library only. Exit 0 = every check passed.
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request

URL = "https://synap402.com/api/billing/x402/chat/completions"
EXPECTED_X402_VERSION = 2
NETWORK = "eip155:8453"  # Base mainnet, USDC (6 decimals)
MODEL = "qwen3-coder-30b"


def fail(msg):
    print(f"FAIL: {msg}")
    sys.exit(1)


def quote(max_tokens):
    body = {"model": MODEL, "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": "Write a haiku about invoices."}]}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST", headers={
        "content-type": "application/json", "user-agent": "synap402-quote-check/1.0 (python%s)" % ("; ci" if os.environ.get("GITHUB_ACTIONS") else "")})
    try:
        urllib.request.urlopen(req, timeout=30)
    except urllib.error.HTTPError as err:
        if err.code != 402:
            fail(f"expected HTTP 402 (no payment sent), got {err.code}")
        header, payload = err.headers.get("PAYMENT-REQUIRED"), json.loads(err.read())
    else:
        fail("expected HTTP 402, got a 2xx without paying")
    # Version check: the PAYMENT-REQUIRED header and the body must both speak x402 v2.
    if not header:
        fail("PAYMENT-REQUIRED header missing")
    head_version = json.loads(base64.b64decode(header)).get("x402Version")
    if payload.get("x402Version") != EXPECTED_X402_VERSION or head_version != EXPECTED_X402_VERSION:
        fail(f"server speaks x402 v{payload.get('x402Version')} (header v{head_version}); "
             f"this example expects v{EXPECTED_X402_VERSION}, update it")
    offer = next((a for a in payload.get("accepts", []) if a.get("network") == NETWORK), None)
    if offer is None:
        fail(f"no {NETWORK} offer in the 402")
    q = payload.get("quote") or fail("no quote object in the 402 body")
    atomic = int(offer["amount"])
    if atomic != round(q["amountUsd"] * 1_000_000):
        fail(f"accepts amount {atomic} does not match quote.amountUsd {q['amountUsd']}")
    if q["amountUsd"] < q["minimumChargeUsd"]:
        fail("quote is below the stated minimum charge")
    if q.get("maxOutputTokens") != max_tokens:
        fail(f"quote is for {q.get('maxOutputTokens')} output tokens, asked {max_tokens}")
    return atomic, q


def main():
    if sys.version_info < (3, 8):
        fail(f"Python 3.8+ required, found {sys.version.split()[0]}")
    print(f"python {sys.version.split()[0]}  {URL}")
    small, q_small = quote(64)
    large, q_large = quote(4096)
    print(f"x402Version {EXPECTED_X402_VERSION}  network {NETWORK}  model {MODEL}")
    print(f"max_tokens   64 -> {small} atomic USDC = ${q_small['amountUsd']:.6f}")
    print(f"max_tokens 4096 -> {large} atomic USDC = ${q_large['amountUsd']:.6f}")
    print(f"minimum charge per paid call: ${q_small['minimumChargeUsd']}")
    # Input change: a bigger request may never be quoted lower than a smaller one.
    if large < small:
        fail("raising max_tokens lowered the quote")
    print("PASS: quoted without paying; nothing was charged")


if __name__ == "__main__":
    main()
