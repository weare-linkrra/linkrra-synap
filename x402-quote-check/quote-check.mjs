#!/usr/bin/env node
// Ask Synap402 for an x402 price quote without paying anything.
//
// POSTing a chat request with no PAYMENT-SIGNATURE header returns HTTP 402 with
// the exact price for that request. No wallet, no key, no charge. No
// dependencies (Node 18+ fetch). Exit 0 = every check passed.

const URL = 'https://synap402.com/api/billing/x402/chat/completions';
const EXPECTED_X402_VERSION = 2;
const NETWORK = 'eip155:8453'; // Base mainnet, USDC (6 decimals)
const MODEL = 'qwen3-coder-30b';

function fail(msg) {
  console.log(`FAIL: ${msg}`);
  process.exit(1);
}

async function quote(maxTokens) {
  const res = await fetch(URL, {
    method: 'POST',
    headers: { 'content-type': 'application/json', 'user-agent': `synap402-quote-check/1.0 (node${process.env.GITHUB_ACTIONS ? '; ci' : ''})` },
    body: JSON.stringify({
      model: MODEL,
      max_tokens: maxTokens,
      messages: [{ role: 'user', content: 'Write a haiku about invoices.' }],
    }),
  });
  if (res.status !== 402) fail(`expected HTTP 402 (no payment sent), got ${res.status}`);
  const header = res.headers.get('payment-required');
  const payload = await res.json();
  // Version check: the PAYMENT-REQUIRED header and the body must both speak x402 v2.
  if (!header) fail('PAYMENT-REQUIRED header missing');
  const headVersion = JSON.parse(Buffer.from(header, 'base64').toString('utf8')).x402Version;
  if (payload.x402Version !== EXPECTED_X402_VERSION || headVersion !== EXPECTED_X402_VERSION) {
    fail(`server speaks x402 v${payload.x402Version} (header v${headVersion}); ` +
      `this example expects v${EXPECTED_X402_VERSION}, update it`);
  }
  const offer = (payload.accepts || []).find((a) => a.network === NETWORK);
  if (!offer) fail(`no ${NETWORK} offer in the 402`);
  const q = payload.quote;
  if (!q) fail('no quote object in the 402 body');
  const atomic = Number(offer.amount);
  if (atomic !== Math.round(q.amountUsd * 1e6)) {
    fail(`accepts amount ${atomic} does not match quote.amountUsd ${q.amountUsd}`);
  }
  if (q.amountUsd < q.minimumChargeUsd) fail('quote is below the stated minimum charge');
  if (q.maxOutputTokens !== maxTokens) fail(`quote is for ${q.maxOutputTokens} output tokens, asked ${maxTokens}`);
  return [atomic, q];
}

const major = Number(process.versions.node.split('.')[0]);
if (major < 18) fail(`Node 18+ required (built-in fetch), found ${process.versions.node}`);
console.log(`node ${process.versions.node}  ${URL}`);
const [small, qSmall] = await quote(64);
const [large, qLarge] = await quote(4096);
console.log(`x402Version ${EXPECTED_X402_VERSION}  network ${NETWORK}  model ${MODEL}`);
console.log(`max_tokens   64 -> ${small} atomic USDC = $${qSmall.amountUsd.toFixed(6)}`);
console.log(`max_tokens 4096 -> ${large} atomic USDC = $${qLarge.amountUsd.toFixed(6)}`);
console.log(`minimum charge per paid call: $${qSmall.minimumChargeUsd}`);
// Input change: a bigger request may never be quoted lower than a smaller one.
if (large < small) fail('raising max_tokens lowered the quote');
console.log('PASS: quoted without paying; nothing was charged');
