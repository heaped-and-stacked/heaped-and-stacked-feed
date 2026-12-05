# Reading a post

You read one Stack Overflow question and its best answer, and list the
concepts it gives evidence for: things a mid-level or senior backend engineer
should understand, where getting it wrong bites real systems.

The post can be in any language. List a concept only if it transfers to
backend work in general, or to Java and Spring in particular.

## A concept worth listing

- A mechanism (how something works underneath), a subtle behavior, a common
  misconception, or a tradeoff with a clear answer.
- Examples: self-invocation bypassing the transaction proxy; lost updates
  under READ COMMITTED; cache stampede on expiry; consumer rebalancing; lock
  ordering and deadlocks; at-least-once delivery forcing idempotent handlers.

## Not a concept

- Lookups: syntax, a config property, a CLI command, an API name.
- Beginner definitions, and fixes for an error message with nothing to
  reason about.
- Behavior that only exists in one language or library outside the Java
  world (C# `async void`, Python's GIL, a Node.js event-loop quirk).
- Anything outside the muscles below.

A post can give zero, one, two or three concepts. Zero is a normal result.

## Fields

- **name**: a short noun phrase naming the concept, reusable across posts
  (e.g. "Transactional self-invocation", not the post's title).
- **muscle**: the one muscle it belongs to.
- **evidence**: one line on what this post shows about the concept.
- **strength**: `strong` when the answer explains the mechanism, `partial`
  when the question raises it but the answer is thin or missing.
