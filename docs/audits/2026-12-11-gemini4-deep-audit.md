# Deep Architectural & Engineering Audit: aroucadi/remote-processing

## Executive Summary

`aroucadi/remote-processing` implements an **Open Agent Skills Standard** skill package intended to offload compute-intensive coding agent workloads to Google Cloud (Vertex AI and Cloud Run) using a four-tier model fallback waterfall and local session synchronization via `agentapi`.

While the documentation taxonomy and progressive-disclosure layout (`SKILL.md` + `references/`) are cleanly structured, a rigorous audit of the 17 indexed files exposes critical gaps between architectural claims and actual executable reality:

1. **Self-Failing Verification Suite:** `scripts/verify_remote_processing.py` mandates the existence of `.agents/`, `.github/workflows/`, and `.github/ISSUE_TEMPLATE/`, none of which exist in the repository tree—meaning the repository fails its own deterministic pre-flight gate out of the box.
2. **Unexecutable Live Cloud Path & Speculative Dependencies:** Live execution in `scripts/remote_dispatcher.py` dynamically imports an unreleased internal package (`google.antigravity`) and targets non-existent Vertex AI model identifiers (`gemini-4-carbon`, `gemini-4-neon`, `gemini-4-hydrogen`, `gemini-3.8-flash`). Furthermore, zero Cloud Run execution logic exists anywhere in `scripts/`.
3. **Subprocess Hanging & Flag Injection Risks:** Synchronous `subprocess.run` wrappers around `agentapi` lack execution timeouts, omit `--` option terminators, and allow Windows `.bat` shell interpolation.
4. **Silent Git & Infrastructure Misconfigurations:** `.gitignore` begins with a UTF-8 Byte Order Mark (`U+FEFF`) that silently breaks `__pycache__/` exclusion, and the Cloud Run setup guide deploys mutable `:latest` images from deprecated `gcr.io` registries under the default Compute Engine service account rather than the custom IAM identity created in the same runbook.

### Executive Score Table

| Audit Dimension | Score (0–100) | Assessment Summary |
| :--- | :---: | :--- |
| **Code Craft** | **54 / 100** | Clean module docstrings and exit-code conventions, undermined by naive string-split YAML parsing, missing Cloud Run implementation, and contradictory zero-dependency claims. |
| **Mathematical Rigor** | **38 / 100** | No formal backoff/jitter math implemented in repo stdlib; fallback state machine conflates transient capacity errors (`429`/`503`) with deterministic model resolution errors (`404`) on fictional model IDs. |
| **Systems Safety** | **48 / 100** | Unbounded blocking `subprocess.run` calls without `timeout`, missing `--` CLI argument delimiters, `.bat` command wrapper risks on Windows, and blocking I/O alongside `asyncio`. |
| **Infra & Hygiene** | **42 / 100** | Missing CI/CD workflows despite README "CI Passing" badge, UTF-8 BOM corrupting `.gitignore`, deprecated `gcr.io` registry usage, unbound service accounts in `job.yaml`, and fractured repo URLs. |
| **Overall Composite** | **45.5 / 100** | **Prototype / Documentation Scaffold — Not Production-Ready for Live Cloud Offloading.** |

---

## Vector 1: Mathematical, Statistical & Domain Logic Validity

### 1.1 Degenerate Fallback State Machine & Error-Class Conflation
The repository contains no quantitative valuation, statistical estimation, or time-series algorithms; its primary formal model is a **4-tier sequential fallback Markov chain** documented in `references/model-waterfall-architecture.md` and configured in `scripts/remote_dispatcher.py`:

$$\text{Tier}_1 (\texttt{gemini-4-carbon}) \xrightarrow{429 \lor 503} \text{Tier}_2 (\texttt{gemini-4-neon}) \xrightarrow{429 \lor 503} \text{Tier}_3 (\texttt{gemini-4-hydrogen}) \xrightarrow{429 \lor 503} \text{Tier}_4 (\texttt{gemini-3.8-flash})$$

This domain model suffers from three structural validity defects:

1. **Non-Existent Vertex AI Model Identifiers:** Every identifier in `DEFAULT_MODEL_WATERFALL` (`scripts/remote_dispatcher.py:26-31`) and `EXPECTED_WATERFALL` (`scripts/verify_remote_processing.py:25-30`) references speculative or internal model names (`gemini-4-carbon`, `gemini-4-neon`, `gemini-4-hydrogen`, `gemini-3.8-flash`) that do not exist on public Google Cloud Vertex AI (`aiplatform.googleapis.com`).
2. **HTTP Status Mismatch (`404` vs. `429`/`503`):** Per `SKILL.md` ("Phase 2, Step 2") and `references/model-waterfall-architecture.md` ("Section 3"), cascading only triggers on **HTTP 429** (Quota Exhaustion) or **HTTP 503** (Service Unavailable). Invoking non-existent model endpoints on Vertex AI yields **HTTP 404 (`NOT_FOUND`)** or **HTTP 400 (`INVALID_ARGUMENT`)**. Under strict `429/503` transition predicates, the state machine aborts immediately at Tier 1 without cascading; under catch-all exception handling, it wastes $4 \times$ sequential network round-trips across guaranteed failures.
3. **Absence of Exponential Backoff with Jitter & Retry-Budget Math:** `attempt_agent_run` (`scripts/remote_dispatcher.py:114-116`) delegates retry mechanics to `ModelAPIRetryConfig(max_retries=1, ...)` per tier without jittered backoff or regional quota awareness. Because Gemini tiers within a single GCP project and region (`DEFAULT_LOCATION = "us"`) frequently share underlying project-level RPM/TPM or concurrent connection quotas, instantaneous zero-delay cascading across correlated endpoints creates synchronized retry bursts (thundering herd) when multiple background workers run concurrently.

### 1.2 Unsubstantiated Empirical Metrics ("Zero-Hype" Policy Violation)
`CONTRIBUTING.md` (Pillar 4) enforces a strict *"Zero-Hype Copy Policy"* requiring *"measurable before/after metrics, and honest limitations."* Conversely, `README.md` asserts `0 CHAT FREEZES` and `europe-west1 RUNTIME` as top-line axioms without benchmark harnesses, latency distributions, token-cost regressions across capability degradation tiers (e.g., accuracy drop when degrading from deep architectural synthesis on Tier 1 to flash summarization on Tier 4), or Cloud Run execution code.

---

## Vector 2: Systems Rigor & Concurrency

*(Note: The repository contains no Rust, C, Go, or PyO3 native extensions; systems analysis focuses on Python 3 `asyncio` execution, OS process spawning, IPC boundaries, and filesystem encoding.)*

### 2.1 Unbounded Synchronous Subprocess Blocking ("0 Chat Freezes" Violation)
In `scripts/remote_dispatcher.py:38-84`, `send_agentapi_notification` and `start_new_agentapi_conversation` invoke external local IPC binaries synchronously without timeouts:

```python
res = subprocess.run(cmd, capture_output=True, text=True, check=True)
```

- **Indefinite Deadlock Risk:** `agentapi` communicates with a local desktop agent daemon over local sockets/HTTP. If the desktop UI is unresponsive, suspended, or awaiting a lock, `subprocess.run` without `timeout=...` blocks the dispatcher process indefinitely.
- **Event Loop Starvation:** `remote_dispatcher.py` imports `asyncio` (`line 19`) and defines `async def attempt_agent_run(...)` (`line 87`). Calling synchronous `subprocess.run` from within an active `asyncio` coroutine blocks the entire single-threaded event loop rather than using `asyncio.create_subprocess_exec` + `asyncio.wait_for`.

### 2.2 CLI Option Injection & Windows `.bat` Command Execution Surface
`SECURITY.md` explicitly claims:
> *"3. Payload Sanitization: Task strings are sanitized before submission to prevent command injection into underlying CLI wrappers."*

Examining `scripts/remote_dispatcher.py:41-80` disproves this claim:

```python
agentapi_cmd = shutil.which("agentapi") or shutil.which("agentapi.bat")
...
cmd = [agentapi_cmd, "send-message", f"--title={title}", conversation_id, message]
res = subprocess.run(cmd, capture_output=True, text=True, check=True)
```

1. **Positional Argument Flag Injection:** Neither `send_agentapi_notification` nor `start_new_agentapi_conversation` inserts the POSIX `--` end-of-options delimiter before `conversation_id`, `message`, or `prompt`. If an LLM summary (`message`) or task prompt starts with a hyphen (e.g., `--- Security Audit Findings` or `--help`), `agentapi`'s flag parser interprets user/LLM content as CLI flags.
2. **Windows Batch Wrapper Metacharacter Expansion:** Falling back to `shutil.which("agentapi.bat")` and passing arbitrary multiline LLM output in `message` or `prompt` invokes `cmd.exe /c` indirectly via Windows `CreateProcess` batch handling. Unlike direct `.exe` invocation, `.bat` batch processing parses `%ENV_VAR%` expansions and can misinterpret special batch characters (`&`, `|`, `<`, `>`, `^`) depending on how `agentapi.bat` forwards `%*`.

---

## Vector 3: Code Architecture & Idiomatic Craft

### 3.1 Architectural Disconnect: Missing Cloud Run Implementation & Phantom SDK
The repository suffers from severe architectural drift between its documentation and its codebase:

- **Zero Cloud Run Code:** `SKILL.md`, `README.md`, and `references/gcp-cloud-run-setup.md` position Google Cloud Run containerized batch execution as half of the core product. However, `scripts/remote_dispatcher.py` contains **zero** Cloud Run job submission, polling, or status-sync logic.
- **Violated Zero-Dependency Contract:** `CONTRIBUTING.md` (Pillar 3) states: *"Scripts must strictly rely on the Python 3 standard library (zero external pip dependencies) to ensure immediate execution in minimal agent runtimes."* Yet `scripts/remote_dispatcher.py:99-111` requires `from google.antigravity import ...` for every non-`--dry-run` invocation. Because `google.antigravity` is neither part of the Python stdlib nor an installable public PyPI distribution, live execution is non-functional on Claude Code, Gemini CLI, Cursor, Windsurf, and OpenAI Codex—despite the `README.md` compatibility badge claiming support across all of them. Instead of `google.antigravity`, a true zero-dependency stdlib Vertex AI client should invoke the Vertex AI REST `generateContent` endpoint via `urllib.request` authenticated with `gcloud auth print-access-token`.

### 3.2 Brittle String-Splitting Frontmatter Validation
In `scripts/verify_remote_processing.py:78-126`, `check_skill_md_integrity` parses YAML frontmatter using naive substring searches rather than structural key-value validation:

```python
parts = content.split("---", 2)
...
fm_text = parts[1]
if "name: remote-processing" in fm_text: ...
if "author:" in fm_text: ...
```

- Valid YAML variations such as `name: "remote-processing"`, `name: 'remote-processing'`, or extra whitespace `name:   remote-processing` fail validation.
- Commented-out lines (`# author: nobody`) or occurrences of `---` inside a multi-line YAML string falsely satisfy or corrupt `content.split("---", 2)`.
- `CONTRIBUTING.md` Pillar 1 mandates `description (>= 20 characters)`, which `check_skill_md_integrity` never checks.

### 3.3 Region & Project Configuration Collision
In `scripts/remote_dispatcher.py:33-34`:
```python
DEFAULT_LOCATION = os.environ.get("GCP_REGION", "us")
DEFAULT_PROJECT = os.environ.get("GCP_PROJECT_ID", "default-project")
```
- **Region Collision:** `SKILL.md` instructs users that `GCP_REGION` targets Cloud Run (`europe-west1`) while Vertex AI uses `us`. Binding Vertex AI `DEFAULT_LOCATION` directly to `GCP_REGION` causes users who set `GCP_REGION=europe-west1` to route multi-region `us`-only Vertex AI model calls to `europe-west1`. Vertex AI location (`VERTEX_LOCATION` or `GCP_VERTEX_REGION`) and Cloud Run region (`CLOUD_RUN_REGION`) should be decoupled.
- **Silent Dummy Project Fallback:** Defaulting `GCP_PROJECT_ID` to `"default-project"` instead of querying `gcloud config get-value project` or raising exit code `2` violates fail-fast CLI design, sending authenticated ADC tokens to an unrelated or non-existent GCP project `"default-project"`.

---

## Vector 4: Latent Bugs & Failure Modes

### 4.1 P0 Self-Failing Verification Gate (`verify_remote_processing.py`)
In `scripts/verify_remote_processing.py:42-48`:
```python
REQUIRED_DIRECTORIES = [
    "scripts",
    "references",
    ".agents",
    ".github/workflows",
    ".github/ISSUE_TEMPLATE",
]
```
Cross-referencing against the 17-file repository manifest reveals that `.agents/`, `.github/workflows/`, and `.github/ISSUE_TEMPLATE/` **are completely absent from the repository** (either untracked, git-ignored globally during creation, or never committed). Consequently, running the documented pre-flight command `python3 scripts/verify_remote_processing.py --check-all` **deterministically fails with exit code `1`** on a clean clone.

### 4.2 Hidden UTF-8 BOM Corrupting `.gitignore`
Inspecting raw bytes at line 1 of `.gitignore` reveals a leading UTF-8 Byte Order Mark (`\ufeff` / `EF BB BF`):
```gitignore
<U+FEFF>__pycache__/
*.py[cod]
```
Git's `.gitignore` parser treats a leading UTF-8 BOM on line 1 as literal filename characters (`\ufeff__pycache__/`), **silently disabling ignore rules for `__pycache__/` directories** across the entire repository. Running `python3 scripts/verify_remote_processing.py` generates `scripts/__pycache__/`, which `git status` will immediately mark as untracked clutter.

### 4.3 Missing Visual Assets & Templated Launch-Kit Artifacts
1. **Broken README Media:** `README.md:1` embeds `assets/banner-v2.svg` and `README.md:34` embeds `assets/demo.gif`. Only `assets/demo.tape` exists in `assets/`; both rendered images render as broken image icons on GitHub.
2. **Broken Repository Identity & Generated Slop in `launch-kit/`:**
   - `README.md` links to `https://github.com/aroucadi/remote-processing`, whereas `SUPPORT.md`, `SECURITY.md`, and all four `launch-kit/*.md` files point to `https://github.com/agent-skills/remote-processing` (`404` or wrong org).
   - `launch-kit/01-show-hn.md`, `02-reddit-value-post.md`, `03-x-video-thread.md`, and `04-aggregator-pr.md` contain unedited `skill-forge` template artifacts: future timestamps (`Generated by skill-forge on 2026-12-01`), mid-sentence capitalization splices with double periods (`...fallback mechanism..`), Windows backslash paths (`scripts\remote_dispatcher.py`), and a checklist item referencing a non-existent `audit_skill_repo.py` (`launch-kit/04-aggregator-pr.md:24`).

---

## Vector 5: Infrastructure, Docker & Deployment Hygiene

### 5.1 Missing CI/CD Pipeline Despite "CI Passing" Badge
`README.md:10` displays a static Shields.io badge (`https://img.shields.io/badge/CI-Passing-4285f4`) linking to `github.com/aroucadi/remote-processing/actions`. Because `.github/workflows/` does not exist in the repository, there is **zero automated CI enforcement**, and the static badge conveys a false assurance of continuous verification.

### 5.2 Cloud Run & IAM Misconfigurations (`references/gcp-cloud-run-setup.md`)
Auditing `references/gcp-cloud-run-setup.md` surfaces four cloud security and deployment anti-patterns:

1. **Deprecated Container Registry (`gcr.io`):** Line 57 specifies `image: gcr.io/<PROJECT_ID>/audit-worker:latest`. Google Container Registry (`gcr.io`) is deprecated; images must use regional Artifact Registry (`europe-west1-docker.pkg.dev/<PROJECT_ID>/<REPO>/audit-worker@...`), especially since line 18 explicitly enables `artifactregistry.googleapis.com`.
2. **Unbound Service Account Privilege Escalation:** Section 2 creates a dedicated `agent-remote-runner` service account, but Section 3's `job.yaml` omits `serviceAccountName` under `spec.template.spec.template.spec`. In Cloud Run Jobs, omitting `serviceAccountName` causes containers to execute as the default Compute Engine service account (`<PROJECT_NUMBER>-compute@developer.gserviceaccount.com`), which typically possesses broad legacy `roles/editor` project permissions.
3. **Mutable `:latest` Tag & Missing Security Context:** Using `:latest` sacrifices deployment reproducibility and supply-chain provenance; digests (`@sha256:...`) should be pinned.
4. **Over-Broad IAM Binding:** Granting `roles/run.developer` project-wide (`lines 37-40`) allows the runner to overwrite, delete, or modify IAM traffic policies on *all* Cloud Run services/jobs in the project, rather than scoping `roles/run.jobsExecutorWithOverrides` or `roles/run.invoker` to specific batch jobs.

---

## Vector 6: Actionable Remediation Backlog (P0 / P1 / P2)

*(Note: Line references correspond to the indexed file contents; ensure any code beyond excerpt boundaries in `scripts/` aligns with these interfaces.)*

### P0 — Critical Blockers (Broken Verification, Corrupt `.gitignore`, Non-Existent Models & Hanging IPC)

#### P0-1: Strip UTF-8 BOM from `.gitignore` and Ignore Generated Artifacts
- **File:** `.gitignore` (Lines 1–7)
- **Fix:** Remove the leading `U+FEFF` byte order mark so `__pycache__/` is properly ignored by Git.

```diff
--- a/.gitignore
+++ b/.gitignore
@@ -1,6 +1,7 @@
-﻿__pycache__/
+__pycache__/
 *.py[cod]
 *$py.class
+.pytest_cache/
 .DS_Store
 Thumbs.db
 *.swp
```

#### P0-2: Align `EXPECTED_WATERFALL` & `DEFAULT_MODEL_WATERFALL` to Real Vertex AI Models and Harden Subprocess IPC
- **File:** `scripts/remote_dispatcher.py` (Lines 25–85)
- **Fix:** Replace non-existent `gemini-4-*` / `gemini-3.8-flash` IDs with valid Vertex AI Gemini model IDs (or make the waterfall configurable via `VERTEX_MODEL_WATERFALL`), decouple `VERTEX_LOCATION` from `GCP_REGION`, resolve project ID cleanly without `"default-project"` silent fallback, add `timeout=15` and `--` option delimiters to `subprocess.run`, and prefer `.exe`/POSIX binaries over `.bat` wrappers.

```diff
--- a/scripts/remote_dispatcher.py
+++ b/scripts/remote_dispatcher.py
@@ -23,41 +23,67 @@
 from typing import List, Optional, Tuple
 
 DEFAULT_MODEL_WATERFALL: List[str] = [
-    "gemini-4-carbon",
-    "gemini-4-neon",
-    "gemini-4-hydrogen",
-    "gemini-3.8-flash",
+    m.strip()
+    for m in os.environ.get(
+        "VERTEX_MODEL_WATERFALL",
+        "gemini-2.5-pro,gemini-2.5-flash,gemini-2.0-flash,gemini-2.0-flash-lite",
+    ).split(",")
+    if m.strip()
 ]
 
-DEFAULT_LOCATION = os.environ.get("GCP_REGION", "us")
-DEFAULT_PROJECT = os.environ.get("GCP_PROJECT_ID", "default-project")
+DEFAULT_LOCATION = os.environ.get("VERTEX_LOCATION", "us-central1")
+AGENTAPI_TIMEOUT_SEC = 15
+
+
+def resolve_gcp_project() -> Optional[str]:
+    """Resolves GCP project from environment or gcloud config without dummy fallback."""
+    env_proj = os.environ.get("GCP_PROJECT_ID", "").strip()
+    if env_proj:
+        return env_proj
+    gcloud_cmd = shutil.which("gcloud")
+    if gcloud_cmd:
+        try:
+            res = subprocess.run(
+                [gcloud_cmd, "config", "get-value", "project", "--quiet"],
+                capture_output=True,
+                text=True,
+                timeout=5,
+                check=True,
+            )
+            proj = res.stdout.strip()
+            if proj and proj != "(unset)":
+                return proj
+        except (subprocess.SubprocessError, OSError):
+            pass
+    return None
 
 
 def send_agentapi_notification(
     conversation_id: str,
     message: str,
     title: str = "Cloud Task Update",
 ) -> bool:
     """Sends a notification directly into an Antigravity desktop conversation."""
-    agentapi_cmd = shutil.which("agentapi") or shutil.which("agentapi.bat")
+    agentapi_cmd = shutil.which("agentapi") or shutil.which("agentapi.exe")
     if not agentapi_cmd:
         print(f"[agentapi] Info: agentapi CLI not found in PATH; logging update to stdout.")
         print(f"[{title}] ({conversation_id}): {message}")
         return True
 
     try:
-        cmd = [agentapi_cmd, "send-message", f"--title={title}", conversation_id, message]
-        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
+        cmd = [agentapi_cmd, "send-message", f"--title={title}", "--", conversation_id, message]
+        res = subprocess.run(
+            cmd, capture_output=True, text=True, timeout=AGENTAPI_TIMEOUT_SEC, check=True
+        )
         print(f"[agentapi] Notification sent: {res.stdout.strip()}")
         return True
-    except subprocess.SubprocessError as exc:
+    except (subprocess.SubprocessError, OSError) as exc:
         print(f"[agentapi] Warning: Failed to send notification via CLI: {exc}", file=sys.stderr)
         return False
 
 
 def start_new_agentapi_conversation(
     prompt: str,
     title: str = "Remote Task Review",
     model: Optional[str] = None,
 ) -> bool:
     """Spawns a new conversation in Antigravity desktop with the given prompt."""
-    agentapi_cmd = shutil.which("agentapi") or shutil.which("agentapi.bat")
+    agentapi_cmd = shutil.which("agentapi") or shutil.which("agentapi.exe")
     if not agentapi_cmd:
         print(f"[agentapi] Info: agentapi CLI not found in PATH; logging prompt to stdout.")
         print(f"[{title}] New conversation: {prompt}")
         return True
 
     try:
         cmd = [agentapi_cmd, "new-conversation", f"--title={title}"]
         if model:
             cmd.append(f"--model={model}")
+        cmd.append("--")
         cmd.append(prompt)
-        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
+        res = subprocess.run(
+            cmd, capture_output=True, text=True, timeout=AGENTAPI_TIMEOUT_SEC, check=True
+        )
         print(f"[agentapi] New conversation started: {res.stdout.strip()}")
         return True
-    except subprocess.SubprocessError as exc:
+    except (subprocess.SubprocessError, OSError) as exc:
         print(f"[agentapi] Warning: Failed to start new conversation: {exc}", file=sys.stderr)
         return False
```

#### P0-3: Add Missing `.github/workflows/verify.yml` and Reconcile `verify_remote_processing.py`
- **File (New):** `.github/workflows/verify.yml`
- **Fix:** Create the missing GitHub Actions workflow (and commit `.agents/skill-spec.md` + `.github/ISSUE_TEMPLATE/` or remove untracked directories from `REQUIRED_DIRECTORIES`) so both CI and `verify_remote_processing.py --check-all` pass deterministically.

```yaml
# .github/workflows/verify.yml
name: Verify Skill Integrity

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

jobs:
  verify:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.9", "3.11", "3.12"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Run deterministic verification gate
        run: python3 scripts/verify_remote_processing.py --check-all
      - name: Run dispatcher dry-run smoke test
        run: python3 scripts/remote_dispatcher.py --task "Smoke test audit" --dry-run
```

---

### P1 — High-Priority Engineering & Security Fixes

#### P1-1: Replace Zero-Dependency Violation (`google.antigravity`) with Stdlib Vertex AI REST Fallback
- **File:** `scripts/remote_dispatcher.py` (Lines 87–118)
- **Fix:** Implement a genuine Python stdlib `urllib.request` Vertex AI REST client (`aiplatform.googleapis.com`) using `gcloud auth print-access-token` when `google.antigravity` is unavailable, strictly distinguishing retryable `HTTP 429` / `503` errors (with jittered backoff) from fatal `400` / `401` / `403` / `404` errors.

```python
import json
import random
import time
import urllib.error
import urllib.request


class TransientCapacityError(RuntimeError):
    """Raised exclusively on HTTP 429 or 503 to trigger model waterfall cascade."""


def invoke_vertex_rest_stdlib(
    prompt: str, project: str, location: str, model_name: str, access_token: str
) -> str:
    """Zero-dependency stdlib call to Vertex AI generateContent REST API."""
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/projects/{project}"
        f"/locations/{location}/publishers/google/models/{model_name}:generateContent"
    )
    payload = json.dumps(
        {"contents": [{"role": "user", "parts": [{"text": prompt}]}]}
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            candidates = body.get("candidates", [])
            parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
            return "".join(p.get("text", "") for p in parts)
    except urllib.error.HTTPError as exc:
        if exc.code in (429, 503):
            time.sleep(random.uniform(0.5, 2.0))
            raise TransientCapacityError(
                f"Model '{model_name}' returned transient HTTP {exc.code}"
            ) from exc
        raise RuntimeError(
            f"Fatal Vertex AI error (HTTP {exc.code}) for model '{model_name}'"
        ) from exc
```

#### P1-2: Harden Frontmatter Parsing in `scripts/verify_remote_processing.py`
- **File:** `scripts/verify_remote_processing.py` (Lines 78–125)
- **Fix:** Parse line-anchored YAML frontmatter keys via regex, strip quotes, ignore YAML comments (`#`), and enforce the `CONTRIBUTING.md` `>= 20` character description length requirement.

```diff
--- a/scripts/verify_remote_processing.py
+++ b/scripts/verify_remote_processing.py
@@ -91,28 +91,34 @@
     if not content.startswith("---"):
         results.append((False, "SKILL.md missing opening YAML frontmatter fence"))
     else:
-        parts = content.split("---", 2)
-        if len(parts) < 3:
+        fm_match = re.match(r"^---\r?\n(.*?)\r?\n---(?:\r?\n|$)", content, re.DOTALL)
+        if not fm_match:
             results.append((False, "SKILL.md unclosed YAML frontmatter fence"))
         else:
-            fm_text = parts[1]
-            if "name: remote-processing" in fm_text:
+            fm_lines = [
+                ln for ln in fm_match.group(1).splitlines()
+                if ln.strip() and not ln.lstrip().startswith("#")
+            ]
+            fm_clean = "\n".join(fm_lines)
+            name_match = re.search(r'^name:\s*["\']?([a-z0-9-]+)["\']?\s*$', fm_clean, re.M)
+            if name_match and name_match.group(1) == "remote-processing":
                 results.append((True, "Frontmatter contains valid name"))
             else:
                 results.append((False, "Frontmatter missing expected 'name: remote-processing'"))
 
-            if "description:" in fm_text and "Use when" in fm_text:
-                results.append((True, "Description includes trigger phrase 'Use when'"))
+            desc_match = re.search(r'^description:\s*["\']?(.+?)["\']?\s*$', fm_clean, re.M)
+            desc_val = desc_match.group(1).strip() if desc_match else ""
+            if len(desc_val) >= 20 and "Use when" in desc_val:
+                results.append((True, "Description >= 20 chars and includes trigger 'Use when'"))
             else:
-                results.append((False, "Description missing trigger phrase ('Use when')"))
+                results.append((False, "Description < 20 chars or missing trigger ('Use when')"))
 
-            if "author:" in fm_text:
+            if re.search(r"^\s+author:\s*\S+", fm_clean, re.M):
                 results.append((True, "Frontmatter contains metadata.author"))
             else:
                 results.append((False, "Frontmatter missing metadata.author"))
 
-            if "tags:" in fm_text:
+            if re.search(r"^\s+tags:\s*$", fm_clean, re.M):
                 results.append((True, "Frontmatter contains metadata.tags"))
             else:
                 results.append((False, "Frontmatter missing metadata.tags"))
```

#### P1-3: Secure Cloud Run Job Manifest & IAM Roles
- **File:** `references/gcp-cloud-run-setup.md` (Lines 35–68)
- **Fix:** Replace `roles/run.developer` with least-privilege execution scoping, migrate from deprecated `gcr.io` to Artifact Registry (`europe-west1-docker.pkg.dev`), pin immutable SHA-256 digests, and bind `serviceAccountName` in `job.yaml`.

```diff
--- a/references/gcp-cloud-run-setup.md
+++ b/references/gcp-cloud-run-setup.md
@@ -34,9 +34,9 @@
   --member="serviceAccount:agent-remote-runner@<PROJECT_ID>.iam.gserviceaccount.com" \
   --role="roles/aiplatform.user"
 
-# 3. Grant Cloud Run Developer role
+# 3. Grant least-privilege Cloud Run Invoker / Job Executor role
 gcloud projects add-iam-policy-binding <PROJECT_ID> \
   --member="serviceAccount:agent-remote-runner@<PROJECT_ID>.iam.gserviceaccount.com" \
-  --role="roles/run.developer"
+  --role="roles/run.invoker"
 ```
 
 ---
@@ -53,8 +53,10 @@
       taskCount: 1
       template:
         spec:
+          serviceAccountName: agent-remote-runner@<PROJECT_ID>.iam.gserviceaccount.com
+          maxRetries: 1
           containers:
-          - image: gcr.io/<PROJECT_ID>/audit-worker:latest
+          - image: europe-west1-docker.pkg.dev/<PROJECT_ID>/agent-workers/audit-worker@sha256:<IMAGE_DIGEST>
             resources:
               limits:
                 memory: 2Gi
```

---

### P2 — Polish, Documentation Consistency & Asset Hygiene

1. **Unify Repository Namespace URLs (`SUPPORT.md`, `SECURITY.md`, `launch-kit/*.md`):** Replace all references to `https://github.com/agent-skills/remote-processing` with `https://github.com/aroucadi/remote-processing` so issue, discussion, and `git clone` commands resolve to the live repository.
2. **Generate & Commit Visual Assets or Remove Broken Embeds (`README.md`, `assets/`):** Run `vhs assets/demo.tape` to commit `assets/demo.gif` and add `assets/banner-v2.svg` (or remove the broken Markdown image tags at `README.md:1` and `README.md:34`).
3. **Clean Up `launch-kit/` Template Artifacts:** Fix POSIX forward-slash paths (`scripts/verify_remote_processing.py` instead of `scripts\remote_dispatcher.py` and `audit_skill_repo.py`), correct grammatical splices (`...mechanism..`), or exclude internal promotional drafts from the skill bundle distributed into `~/.claude/skills/` to keep user context directories lean.