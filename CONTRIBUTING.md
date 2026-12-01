# Contributing to remote-processing

We welcome community contributions to **`remote-processing`**! This repository follows substance, deterministic verification, and the **Open Agent Skills Standard**.

---

## The 5 Pillars of the Open Agent Skills Standard

All skills and contributions must satisfy these 5 core requirements:

1. **Valid YAML Frontmatter (`SKILL.md`):**
   - Must include `name` (lowercase kebab-case) and `description` (>= 20 characters, specific triggers and scope).
   - Must include `metadata.author` and `metadata.tags`.

2. **Strict Line Limit (< 500 lines):**
   - Keep `SKILL.md` concise (target: 120–250 lines) for fast discovery and low token overhead.
   - Move detailed architecture guides, checklists, and runbooks into `references/*.md` for progressive disclosure.

3. **Deterministic Verification Scripts (`scripts/`):**
   - Every skill must include at least one automated helper or validation script.
   - Scripts **must strictly rely on the Python 3 standard library** (zero external pip dependencies) to ensure immediate execution in minimal agent runtimes.
   - Deterministic exit codes:
     - `0`: Clean / PASS
     - `1`: Validation findings / errors detected
     - `2`: CLI usage / path error

4. **Zero-Hype Copy Policy:**
   - No marketing buzzwords (`revolutionary`, `game-changer`, `10x`, `supercharge`, `mind-blowing`, `magic`, etc.).
   - No star-begging phrases ("please star", "help us reach 1,000 stars", etc.).
   - Document concrete failure modes, measurable before/after metrics, and honest limitations.

5. **60-Second Install Contract:**
   - Document single-command copy-paste installation for major harnesses: Google Antigravity, Claude Code, Gemini CLI, Cursor, Windsurf, and Codex.

---

## Development Workflow

### 1. Prerequisites
- Python 3.9+ (no `pip install` required)
- Git 2.20+

### 2. Local Verification Gate
Before submitting any pull request or commit, run the repository verification suite:

```bash
# On POSIX (Linux / macOS):
python3 scripts/verify_remote_processing.py --check-all

# On Windows:
py scripts/verify_remote_processing.py --check-all
```

Ensure the verification tool exits with code `0`.

### 3. Repository Structure Conventions
```text
remote-processing/
├── SKILL.md              # Core instructions (<500 lines, YAML frontmatter)
├── scripts/              # Zero-dependency Python 3 stdlib tools
│   ├── verify_remote_processing.py
│   └── remote_dispatcher.py
├── references/           # In-depth architectural guides loaded on demand
│   ├── model-waterfall-architecture.md
│   └── gcp-cloud-run-setup.md
├── .agents/              # Repo-level context contract
│   └── skill-spec.md
├── CONTRIBUTING.md       # Contribution guidelines
└── README.md             # Top-fold value prop, visual proof, 1-line install
```

### 4. Git Commit Guidelines
Follow the Conventional Commits specification:
- `feat:` New remote offloading capability or CLI parameter
- `fix:` Bug fix in dispatcher, fallback cascade, or validation script
- `docs:` Documentation improvements or reference guides
- `chore:` Maintenance, repository hygiene, or packaging updates
- `refactor:` Code restructuring without behavioral change

### 5. Pull Request Checklist
- [ ] `SKILL.md` has valid frontmatter and is strictly under 500 lines.
- [ ] Scripts in `scripts/` use strictly Python 3 standard library (zero pip packages).
- [ ] `scripts/verify_remote_processing.py --check-all` passes with exit code `0`.
- [ ] Zero marketing buzzwords or hype copy added.
- [ ] Documentation updated to reflect changes.
