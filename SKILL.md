---
name: remote-processing
description: Use when offloading compute-heavy agent tasks to Google Cloud Vertex AI and Cloud Run.
metadata:
  author: Open Agent Skills Team
  tags:
    - cloud
    - vertex-ai
    - google-cloud
    - offloading
    - background-tasks
---

# Remote Cloud Processing Skill

Offload compute-heavy, batch, or long-running tasks to Google Cloud (Vertex AI and Cloud Run) with an automated model fallback waterfall and asynchronous desktop synchronization via `agentapi`.

---

## Purpose

This skill allows AI coding agents to dispatch demanding operations—such as batch code migrations, exhaustive test sweeps, multi-repository security audits, and large file transformations—to scalable Google Cloud compute. It prevents local process blocking, saves host resources, and guarantees uninterrupted execution through a four-tier model fallback waterfall.

---

## Prerequisites

- **Python Runtime:** Python 3.9+ with standard library support.
- **Google Cloud SDK:** `gcloud` CLI installed and authenticated (`gcloud auth application-default login`).
- **Google Cloud Project:** Active GCP project with Vertex AI API (`aiplatform.googleapis.com`) and Cloud Run API (`run.googleapis.com`) enabled.
- **Desktop Agent API:** `agentapi` CLI accessible on system PATH for local conversation updates (optional; graceful fallback when absent).
- **Environment Variables:**
  - `GCP_PROJECT_ID`: Active Google Cloud project identifier.
  - `GCP_REGION`: Target compute region (default: `europe-west1` for Cloud Run, `us` for Vertex AI model endpoints).

---

## Available Scripts

| Script | Description | Usage Example |
| :--- | :--- | :--- |
| `scripts/verify_remote_processing.py` | Deterministic verification tool auditing project config, model waterfall precedence, and argument schemas | `run_script("scripts/verify_remote_processing.py", ["--check-all"])` |
| `scripts/remote_dispatcher.py` | Standalone task dispatcher managing remote execution, model fallback tiers, and desktop conversation updates | `run_script("scripts/remote_dispatcher.py", ["--task", "Audit auth modules", "--dry-run"])` |

---

## Instructions

Execute the following sequential workflow to configure, dispatch, and monitor remote cloud workloads.

### Phase 1: Pre-Flight Environment Verification

1. **Verify Local Environment and Configurations:**
   Execute the deterministic verification script to validate GCP settings and model fallback configuration:
   ```bash
   python3 scripts/verify_remote_processing.py --check-all
   ```
2. **Confirm Cloud Authentication:**
   Verify active GCP credentials and project binding:
   ```bash
   gcloud config get-value project
   ```

### Phase 2: Task Framing and Model Tier Selection

1. **Size the Compute and Reasoning Requirements:**
   Evaluate workload intensity to select the initial model tier:
   - **Tier 1 (`gemini-4-carbon`):** Deep architectural synthesis, multi-module refactoring, formal verification.
   - **Tier 2 (`gemini-4-neon`):** Strategic planning, extensive code generation, multi-file reviews.
   - **Tier 3 (`gemini-4-hydrogen`):** Fast agentic worker, test execution, repetitive transformations.
   - **Tier 4 (`gemini-3.8-flash`):** High-speed batch processing, log parsing, baseline summaries.
2. **Review Fallback Rules:**
   On HTTP 429 (quota exhaustion) or HTTP 503 (service capacity limit), the dispatcher automatically cascades down the waterfall.

### Phase 3: Dispatching Remote Vertex AI Tasks

1. **Dispatch Background Task to Existing Conversation:**
   Offload execution while keeping the current conversation updated upon completion:
   ```bash
   python3 scripts/remote_dispatcher.py \
     --task "Run static security audit across all API controllers" \
     --conversation-id "<current_conversation_id>" \
     --title "Security Audit Results"
   ```
2. **Dispatch Independent Workload to Fresh Conversation:**
   Spawn an isolated conversation thread for standalone analysis:
   ```bash
   python3 scripts/remote_dispatcher.py \
     --task "Generate complete OpenAPI specification from codebase" \
     --new-conversation \
     --title "OpenAPI Spec Review"
   ```

### Phase 4: Cloud Run Jobs for Containerized Workloads

1. **Deploy Containerized Batch Worker:**
   When tasks require custom system runtimes or binary dependencies, trigger a Cloud Run Job:
   ```bash
   gcloud run jobs create batch-worker \
     --image gcr.io/<project-id>/worker:latest \
     --region europe-west1
   ```
2. **Execute and Monitor Cloud Run Job:**
   Trigger execution asynchronously:
   ```bash
   gcloud run jobs execute batch-worker --region europe-west1 --wait
   ```

### Phase 5: Result Notification and Integration

1. **Receive Completion Payload:**
   Verify `agentapi` notification received in the local session.
2. **Inspect Execution Artifacts:**
   Review generated diffs, audit reports, or test summaries produced by the remote worker.

---

## Examples

### Example 1: Dry-Run Verification of Task Dispatch
Validate task arguments and model waterfall cascade without initiating cloud network calls:
```bash
python3 scripts/remote_dispatcher.py \
  --task "Analyze test coverage across payment gateway" \
  --dry-run
```

### Example 2: Offloading Migration Task with Custom Project ID
Dispatch a long-running migration task targeting a dedicated staging project:
```bash
python3 scripts/remote_dispatcher.py \
  --task "Migrate database schema from v1 to v2" \
  --project "staging-compute-409" \
  --location "us" \
  --title "Schema Migration Report"
```

---

## Limitations

- **Cloud Authentication Required:** Live execution requires active Google Cloud credentials with Vertex AI API access.
- **API Quotas and Rate Limits:** Execution throughput is bounded by project quota allocations in the target region.
- **Offline Mode Scope:** Offline verification (`--dry-run` and `verify_remote_processing.py`) performs static schema and configuration checks without remote API calls.

---

## Troubleshooting

| Error / Symptom | Possible Cause | Recommended Fix |
| :--- | :--- | :--- |
| `HTTP 429 / Resource Exhausted` | Per-minute token or request quota exceeded for active model | Dispatcher automatically waterfalls to subsequent tier; alternatively request quota increase in GCP Console. |
| `HTTP 403 / Permission Denied` | Vertex AI API disabled or service account lacks IAM roles | Run `gcloud services enable aiplatform.googleapis.com` and grant `roles/aiplatform.user`. |
| `agentapi: command not found` | Desktop synchronization CLI not present in system PATH | Install `agentapi` or supply `--no-sync` to log output directly to stdout. |
| `Missing GCP Project ID` | Environment variable `GCP_PROJECT_ID` unset and no `--project` flag | Export `GCP_PROJECT_ID="<your-project-id>"` or pass `--project` on the command line. |
| `Connection Timeout in Region` | Network latency or regional endpoint maintenance | Specify an alternative location via `--location` (e.g. `us` or `europe-west1`). |

---

## Strict Anti-Pattern Guardrails

1. **No Hardcoded Credentials:** Never store service account keys, API tokens, or personal email addresses in files or command invocations.
2. **No Unbounded Retries:** Never retry failed requests infinitely; enforce maximum 1 retry per model tier before waterfalling.
3. **No Silent Model Degradation:** Always report model waterfall transitions in execution logs.
4. **No Blocking Long Calls:** Never run unmonitored multi-hour jobs synchronously in interactive chat turns.
