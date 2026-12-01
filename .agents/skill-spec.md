# Skill Repository Specification (`.agents/skill-spec.md`)

> Specification contract for `remote-processing`. Reads by `skill-forge` and `audit_skill_repo.py --generate-launch-kit` to guide documentation, verification, and launch campaigns.

---

## 1. Repository Identity & Bottleneck

- **Repository Name:** `remote-processing`
- **GitHub URL:** `https://github.com/agent-skills/remote-processing`
- **License:** `[x] MIT` | `[ ] Apache-2.0`
- **Primary Bottleneck:** Local agent chat sessions locking up or burning laptop CPU/battery when running long, compute-heavy audits or migrations, while hitting sudden 429 quota exhaustion on frontier models without a fallback mechanism.
- **Before vs. After Proof:**
  - *Before:* Agent blocks UI turn for 45 minutes on local batch jobs, fails abruptly when Gemini 4 Carbon hits rate limit, loses all progress.
  - *After:* Instant asynchronous cloud offload to Vertex AI and Cloud Run, automatic 4-tier model waterfall (`carbon -> neon -> hydrogen -> flash`), and real-time desktop conversation sync upon completion.
- **Known Limitations:** Live cloud execution requires Google Cloud credentials and project quota; offline testing validates configuration and argument schemas deterministically.

---

## 2. Target Harnesses & Installation Contract

*Rule: Every checked harness MUST work via a single copy-paste install command ($\le 60$ seconds).*

- [x] **Google Antigravity** (`~/.gemini/config/skills/remote-processing/`)
- [x] **Claude Code** (`~/.claude/skills/remote-processing/`)
- [x] **Gemini CLI** (`~/.gemini/skills/remote-processing/`)
- [x] **Cursor** (`.cursor/skills/remote-processing/`)
- [x] **Windsurf** (`.windsurf/skills/remote-processing/`)
- [x] **OpenAI Codex CLI** (`.agents/skills/remote-processing/`)

---

## 3. Curated Skill Inventory

| Skill Name (`kebab-case`) | Trigger Keywords / User Intents | Deterministic Script (`scripts/`) | Expected Output & Exit Codes | Line Budget (`< 500`) |
| :--- | :--- | :--- | :--- | :---: |
| `remote-processing` | `run in background`, `offload to cloud`, `use cloud run`, `vertex ai dispatch`, `model waterfall` | `scripts/verify_remote_processing.py` | `table/json` (`0` clean, `1` failed, `2` error) | `< 200` |

---

## 4. Packaging & Visual Proof Checklist

- [x] **Top-Fold `README.md`:** Plain value prop (Line 1) -> 15--30s GIF/MP4 (Line 2) -> 1-line install (Line 3) -> Trigger-to-Output matrix (Line 4)
- [x] **Reproducible Terminal Demo:** `assets/demo.tape` (`vhs`) and `assets/demo.gif`
- [x] **Zero-Dependency Verification:** All scripts run on Python 3 stdlib with zero pip dependencies
- [x] **Hygiene Files:** `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `SUPPORT.md`, `CODE_OF_CONDUCT.md`
- [x] **GitHub Topics Configured:** `agent-skills`, `google-cloud`, `vertex-ai`, `cloud-run`, `ai-agents`, `background-tasks`, `gemini`
- [x] **Clean Audit Gate:** `python3 scripts/verify_remote_processing.py --check-all` exits `0`

---

## 5. Launch Campaign Plan (5--7 Day Window)

- **Target Launch Date (Day 1 — Show HN):** `2026-12-06`
- **Primary Subreddits (Days 2--4):** `r/GoogleCloud, r/ClaudeAI, r/LocalLLaMA, r/MachineLearning`
- **X / Twitter Demo Clip Duration:** `20` seconds
- **Target Aggregator PRs (Days 5--7):**
  - [x] `VoltAgent/awesome-agent-skills`
  - [x] `heilcheng/awesome-agent-skills`
  - [x] `ComposioHQ/awesome-claude-skills`
  - [x] `travisvn/awesome-claude-skills`
- **48-Hour Patch Commitment (`v0.1.1`):** `2026-12-10`
