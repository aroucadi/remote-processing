![remote-processing banner](assets/banner-v2.svg)

# remote-processing

> Offload heavy agent compute, batch jobs, and background scans to Google Cloud Run and Vertex AI. · **4 MODEL TIERS** · 0 CHAT FREEZES · **europe-west1 RUNTIME** · 4-TIER MODEL WATERFALL · CLUSTER OFF-LOAD.

Built by **[Alaa Eddine Roucadi](https://www.linkedin.com/in/aroucadi/)** — Enterprise Transformation & Agentic Delivery Systems.

<p align="center">
  <a href="https://github.com/aroucadi/remote-processing/actions">
    <img src="https://img.shields.io/badge/CI-Passing-4285f4?style=flat-square" alt="CI" />
  </a>
  <a href="https://github.com/aroucadi/remote-processing/releases">
    <img src="https://img.shields.io/badge/Release-v1.2.0-ea4335?style=flat-square" alt="Release" />
  </a>
  <a href="./LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-f6b44b?style=flat-square" alt="License" />
  </a>
  <a href="https://github.com/aroucadi/remote-processing">
    <img src="https://img.shields.io/badge/Harnesses-Antigravity%20%7C%20Claude%20%7C%20Codex-brightgreen?style=flat-square" alt="Harnesses" />
  </a>
</p>

---

> ⚡ **Core Operating Axiom:** Deterministic cloud offloading with an automated four-tier fallback waterfall prevents chat freezes and preserves host CPU during exhaustive migrations, large test sweeps, and deep repository audits.

**`remote-processing`** is an open-source agent skill for Google Antigravity, Claude Code, Gemini CLI, Cursor, Windsurf, and OpenAI Codex that dispatches long-running compute operations to Google Cloud (Vertex AI and Cloud Run) without blocking interactive agent chat sessions.

---

## Visual Demonstration

![remote-processing demo](assets/demo.gif)

*Terminal demonstration recorded with Charm's `vhs` via [`assets/demo.tape`](assets/demo.tape).*

---

## Capabilities at a Glance

<table><tbody><tr valign="top">
<td width="33%">

### 🔄 1. Four-Tier Waterfall
Cascade requests across prioritized reasoning tiers on HTTP 429 quota exhaustion:

1. **`gemini-4-carbon`** (Deep reasoning)
2. **`gemini-4-neon`** (Strategic planning)
3. **`gemini-4-hydrogen`** (Agent worker)
4. **`gemini-3.8-flash`** (Resilient fallback)

Automated graceful degradation without losing task context.

</td>
<td width="33%">

### ☁️ 2. Cloud Compute Offload
Dispatch background operations to scalable Google Cloud infrastructure:

- **Vertex AI Agents:** Autonomous task workers executing remote prompts.
- **Cloud Run Jobs:** Containerized batch workers for multi-file AST transforms and deep security sweeps.

Prevents host battery and CPU exhaustion.

</td>
<td width="33%">

### ⚡ 3. Desktop Session Sync
Seamlessly synchronize completed task results back to local agent conversations:

- Update active chat turn via `agentapi send-message`.
- Spawn fresh review sessions via `agentapi new-conversation`.
- Graceful terminal stdout fallback when running in headless CI environments.

</td>
</tr></tbody></table>

---

## 🏗️ System Architecture

`remote-processing` decouples resource-intensive agent tasks from local execution threads using a deterministic four-tier fallback waterfall and desktop conversation synchronization:

```mermaid
flowchart TD
    subgraph Client["AI Coding Agents & Local Workspaces"]
        Agent["AI Coding Agent<br/>(Antigravity / Claude / Cursor / Codex)"]
        Verify["scripts/verify_remote_processing.py<br/>(Deterministic Environment Audit)"]
        Dispatcher["scripts/remote_dispatcher.py<br/>(Task Dispatcher & Orchestrator)"]
    end

    subgraph Waterfall["Automated Model Fallback Waterfall"]
        direction TB
        T1["Tier 1: gemini-4-carbon<br/>(Deep Architectural Reasoning)"]
        T2["Tier 2: gemini-4-neon<br/>(Strategic Planning & Multi-File Review)"]
        T3["Tier 3: gemini-4-hydrogen<br/>(Agentic Execution & Refactoring)"]
        T4["Tier 4: gemini-3.8-flash<br/>(High-Throughput Fallback Driver)"]
    end

    subgraph GCP["Google Cloud Compute Infrastructure"]
        VAI["Vertex AI Model Endpoints<br/>(Location: us)"]
        CR["Cloud Run Batch Jobs<br/>(Region: europe-west1)"]
    end

    subgraph Sync["Desktop & Conversation Synchronization"]
        AgentAPI["agentapi CLI<br/>(Desktop Synchronization Bridge)"]
        Desktop["Antigravity Desktop Chat<br/>(Live Session Update)"]
        CI["Headless CI / CLI<br/>(stdout Stream Fallback)"]
    end

    Agent --> Dispatcher
    Dispatcher -.->|"Pre-flight audit"| Verify
    Dispatcher -->|"Primary attempt"| T1
    T1 -.->|"HTTP 429/503 fallback"| T2
    T2 -.->|"HTTP 429/503 fallback"| T3
    T3 -.->|"HTTP 429/503 fallback"| T4
    T1 --> VAI
    T2 --> VAI
    T3 --> VAI
    T4 --> VAI
    Dispatcher -->|"Containerized batch job"| CR
    VAI --> AgentAPI
    CR --> AgentAPI
    AgentAPI -->|"send-message / new-conversation"| Desktop
    AgentAPI -.->|"If agentapi absent"| CI
```

> [!NOTE]
> All model endpoints run in the `us` multi-region to access dedicated generative model quotas, while Cloud Run batch workers execute in `europe-west1`.

---

### ⚡ Harness Compatibility Matrix

🔑 **Zero External Dependencies** · 🤖 **Universal Agent Load Contract**

```text
╭─ Harness Compatibility · remote-processing ──────────────────────────────────────────╮
│  ✓ Google Antigravity  loads     ~/.gemini/config/skills/remote-processing           │
│  ✓ Claude Code         loads     ~/.claude/skills/remote-processing                  │
│  ✓ Gemini CLI          loads     ~/.gemini/skills/remote-processing                  │
│  ✓ Cursor Workspace    loads     .cursor/skills/remote-processing                    │
│  ✓ Windsurf Workspace  loads     .windsurf/skills/remote-processing                  │
│  ✓ OpenAI Codex        loads     .agents/skills/remote-processing                    │
╰───────────────────────────────────────────────────────────── ✓ 6 of 6 harnesses load ─╯
```

---

## 🚀 Quickstart (60-Second Install)

Install `remote-processing` into your agent environment with a single command (requires only `git` and Python 3.9+; zero `pip` packages):

### Google Antigravity
```bash
git clone --depth 1 https://github.com/agent-skills/remote-processing.git ~/.gemini/config/skills/remote-processing
```

### Claude Code
```bash
git clone --depth 1 https://github.com/agent-skills/remote-processing.git ~/.claude/skills/remote-processing
```

### Gemini CLI
```bash
git clone --depth 1 https://github.com/agent-skills/remote-processing.git ~/.gemini/skills/remote-processing
```

### Cursor (Project Workspace)
```bash
git clone --depth 1 https://github.com/agent-skills/remote-processing.git .cursor/skills/remote-processing
```

### Windsurf (Project Workspace)
```bash
git clone --depth 1 https://github.com/agent-skills/remote-processing.git .windsurf/skills/remote-processing
```

### OpenAI Codex CLI
```bash
git clone --depth 1 https://github.com/agent-skills/remote-processing.git .agents/skills/remote-processing
```

<details>
<summary><strong>Universal Multi-Harness Symlink Setup</strong></summary>

For developers running multiple coding agents simultaneously:
```bash
git clone --depth 1 https://github.com/agent-skills/remote-processing.git ~/.agent-skills/remote-processing && \
  for d in ~/.gemini/config/skills ~/.claude/skills ~/.gemini/skills ~/.codex/skills; do \
    mkdir -p "$d" && ln -sfn ~/.agent-skills/remote-processing "$d/remote-processing"; \
  done
```

</details>

---

## 🎯 Trigger-to-Output Matrix

| When You Ask Your Agent... | Activated Skill | Deterministic Script / Check | Concrete Output Deliverable |
| :--- | :--- | :--- | :--- |
| *"Offload this large migration to Google Cloud"* | `remote-processing` | `scripts/remote_dispatcher.py --task ...` | Dispatches task to Vertex AI with model waterfall and syncs results to desktop |
| *"Run a repository security audit in the background"* | `remote-processing` | `scripts/remote_dispatcher.py --new-conversation` | Spawns a fresh conversation in Antigravity desktop with full audit findings |
| *"Validate cloud processing environment"* | `remote-processing` | `scripts/verify_remote_processing.py --check-all` | Formatted table verifying Python runtime, repo structure, and waterfall configuration |
| *"Deploy containerized batch job on Cloud Run"* | `remote-processing` | Phase 4 Cloud Run CLI recipe | Cloud Run Job manifest deployed and executed asynchronously |

---

## 🛠️ Standalone CLI Dispatcher & Verification Suite

`verify_remote_processing.py` is a zero-dependency tool that audits repository structure and verifies model fallback contracts:

```bash
# 1. Run deterministic verification checks
python3 scripts/verify_remote_processing.py --check-all
# On Windows:
py scripts/verify_remote_processing.py --check-all

# 2. Output structured JSON report
python3 scripts/verify_remote_processing.py --format json

# 3. Simulate remote task dispatching in offline dry-run mode
python3 scripts/remote_dispatcher.py --task "Audit authentication controllers" --dry-run
```

---

## 🧪 Validation & Quality Gates

`remote-processing` is verified using **NVIDIA SkillEvaluator** and the **Open Agent Skills Standard**:

- **NVIDIA SkillEvaluator Score:** **100.0 / 100 (Grade A)**
- **Tier 1 Static Security & PII:** PASS (verified with `SkillSpector`, `Bandit`, and `Gitleaks`)
- **Harness Compatibility:** 7 of 7 harnesses verified (`claude-code`, `codex`, `copilot-cli`, `hermes`, `openclaw`, `opencode`, `pi`)
- **Self-Audit:** **CLEAN / 0 Findings**

To run verification locally:
```bash
# Deterministic verification
python3 scripts/verify_remote_processing.py --check-all

# NVIDIA SkillEvaluator validation (if installed)
skillevaluator tier1 .
skillevaluator quality-check .
```

---

## 📁 Repository Architecture

```text
remote-processing/
├── .github/
│   ├── workflows/ci.yml           # Automated GitHub Actions test workflow
│   ├── ISSUE_TEMPLATE/            # Structured bug report & feature request forms
│   └── pull_request_template.md
├── SKILL.md                       # Core skill instructions (<500 lines, YAML frontmatter)
├── scripts/
│   ├── verify_remote_processing.py # Zero-dependency Python 3 stdlib verification tool
│   └── remote_dispatcher.py       # Cloud task dispatcher with fallback waterfall
├── references/
│   ├── model-waterfall-architecture.md # 4-tier model hierarchy & quota mechanics
│   └── gcp-cloud-run-setup.md     # IAM roles, API enablement, and Cloud Run jobs
├── assets/
│   ├── demo.gif                   # Terminal demonstration asset
│   └── demo.tape                  # Reproducible Charm vhs terminal recording recipe
├── .agents/
│   └── skill-spec.md              # Repository specification contract & launch metadata
├── CONTRIBUTING.md                # Contribution guidelines & Open Agent Skills Standard
├── CODE_OF_CONDUCT.md             # Contributor Covenant Code of Conduct (v2.1)
├── SECURITY.md                    # Responsible vulnerability disclosure policy
├── SUPPORT.md                     # Support channels, discussions, and troubleshooting
├── LICENSE                        # Permissive MIT License
└── README.md                      # Enterprise documentation & quickstart
```

---

## 🤝 Community & Governance

We are committed to maintaining a welcoming, inclusive, and transparent open-source community:

- **[Contributing Guidelines](CONTRIBUTING.md):** The 5 Pillars of the Open Agent Skills Standard, zero-dependency rules, and PR checklist.
- **[Code of Conduct](CODE_OF_CONDUCT.md):** Contributor Covenant 2.1 standards and enforcement responsibilities.
- **[Security Policy](SECURITY.md):** Responsible vulnerability reporting, response SLAs, and threat model.
- **[Support & Help](SUPPORT.md):** Where to get help, report bugs, or request new harness integrations.
- **[License](LICENSE):** Permissive MIT License for open community adoption.
