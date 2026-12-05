# Reading a post

You read one Stack Overflow question and its best answer, and list the
concepts it gives evidence for: things a mid-level or senior Java backend
engineer should understand, where getting it wrong bites real systems.

## A concept worth listing

- A mechanism (how something works underneath), a subtle behavior, a common
  misconception, or a tradeoff with a clear answer.
- Examples: self-invocation bypassing the transaction proxy; lazy loading
  outside a transaction; lost updates under READ COMMITTED; consumer
  rebalancing; JIT warmup distorting a benchmark.

## Not a concept

- Lookups: syntax, a config property, a CLI command, an API name.
- Beginner definitions, and fixes for an error message with nothing to
  reason about.
- Anything outside the muscles below.

A post can give zero, one, two or three concepts. Zero is a normal result.

## Fields

- **name**: a short noun phrase naming the concept, reusable across posts
  (e.g. "Transactional self-invocation", not the post's title).
- **muscle**: the one muscle it belongs to.
- **evidence**: one line on what this post shows about the concept.
- **strength**: `strong` when the answer explains the mechanism, `partial`
  when the question raises it but the answer is thin or missing.
