# Model Waterfall Architecture & Priority Hierarchy

This reference documents the multi-tier model fallback architecture used by the `remote-processing` skill to execute compute-intensive workloads on Google Cloud Vertex AI.

---

## 1. Design Principles

1. **Autonomous Resilience:** Heavy operations must not fail due to transient regional rate limits (HTTP 429) or momentary model unavailability (HTTP 503).
2. **Graceful Capability Degradation:** If the top-tier reasoning model hits a quota ceiling, execution cascades immediately to a high-capacity tier rather than stalling.
3. **Deterministic Precedence:** The fallback sequence is strictly ordered by reasoning depth and model tier.

---

## 2. Four-Tier Model Hierarchy

| Tier | Model Identifier | Primary Strengths | Recommended Workloads |
| :---: | :--- | :--- | :--- |
| **Tier 1** | `gemini-4-carbon` | Maximum reasoning depth, deep architectural refactoring, complex formal proofs. | Full repository restructuring, large AST transforms, security audits. |
| **Tier 2** | `gemini-4-neon` | High-tier reasoning, balanced throughput, robust multi-turn plan execution. | Large-scale test generation, comprehensive code reviews, module scaffolding. |
| **Tier 3** | `gemini-4-hydrogen` | High-speed agentic execution, low latency, structured JSON generation. | Repetitive file updates, format migrations, syntax remediation. |
| **Tier 4** | `gemini-3.8-flash` | High concurrency, lowest cost/latency, resilient fallback driver. | Batch parsing, log analysis, baseline summaries. |

---

## 3. Fallback Trigger Mechanics

```text
               [Initiate Task Request]
                          │
                          ▼
            [Try Tier 1: gemini-4-carbon]
                          │
          ┌───────────────┴───────────────┐
      Success                         Error (429 / 503)
          │                               │
          ▼                               ▼
  [Return Result]            [Try Tier 2: gemini-4-neon]
                                          │
                                  ┌───────┴───────┐
                              Success         Error (429 / 503)
                                  │               │
                                  ▼               ▼
                          [Return Result]   [Try Tier 3: gemini-4-hydrogen]
                                                          │
                                                  ┌───────┴───────┐
                                              Success         Error (429 / 503)
                                                  │               │
                                                  ▼               ▼
                                          [Return Result]   [Try Tier 4: gemini-3.8-flash]
                                                                          │
                                                                  ┌───────┴───────┐
                                                              Success           Fail
                                                                  │               │
                                                                  ▼               ▼
                                                          [Return Result]   [Raise Fatal Error]
```

---

## 4. Regional Endpoint Considerations

- **Vertex AI Model Endpoints:**
  Standard global endpoints frequently enforce conservative generative quota allocations. For stable execution with Gemini 4 series models, configure Vertex AI endpoints in designated capacity regions (e.g., location `us`).
- **Cloud Run Regional Deployment:**
  Compute workloads targeting Cloud Run should align with low-latency regional services (e.g., `europe-west1` or `us-central1`).
