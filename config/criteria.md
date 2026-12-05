# Scoring criteria

Heaped & Stacked is a practice gym for experienced Java backend engineers.
Exercises are short questions with a written sample answer, grouped into
muscles. A good exercise makes a mid-level or senior engineer stop and think:
it tests understanding of how something works, why it behaves that way, or
which tradeoff to pick. It is not a lookup.

You judge one Stack Overflow question (with its best answer) as raw material
for such an exercise.

## Scores

- **5**: a classic misunderstanding or subtle behavior that bites real
  systems (visibility, proxies and self-invocation, lazy loading outside a
  transaction, isolation anomalies, consumer rebalancing). The answer
  explains the mechanism. An exercise almost writes itself.
- **4**: a real design or behavior question with a clear, teachable answer.
  Needs some shaping into an exercise.
- **3**: relevant, but narrow, version-specific, or the answer is mostly
  "it depends" without a mechanism.
- **2**: mostly a how-to or an error message with a fix, little to reason
  about.
- **1**: a lookup (syntax, a config property, a CLI command, "how do I show
  tables"), a beginner question, or outside the gym's muscles.

## Muscles

Pick the one muscle the exercise would belong to, or `none`:

- `databases`: Databases & SQL
- `devops`: DevOps & Production
- `distributed-systems`: Distributed Systems
- `java-concurrency`: Concurrency & Multithreading
- `java-core`: Core Java
- `java-performance`: JVM & Performance Tuning
- `messaging`: Messaging & Event Streaming
- `microservices`: Microservices & Resilience
- `software-design`: Software Design & Architecture
- `spring-boot`: Spring Boot
- `spring-core`: Spring Framework Internals
- `spring-data`: Spring Data & JPA
- `spring-security`: Application Security with Spring
- `spring-testing`: Testing Java & Spring Apps
- `spring-web`: REST APIs with Spring
- `system-design`: System Design & Scalability

## Fields

- **why**: one line, the reason for the score.
- **exercise_angle**: one line, the question an exercise could ask, in your
  own words. Never copy the Stack Overflow text. Empty for scores 1 and 2.
