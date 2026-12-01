# Support Guide

Thank you for using **`remote-processing`**! Here is how to access support, report bugs, ask questions, or request enhancements.

---

## Where to Get Help

| Channel | Best For | Link |
| :--- | :--- | :--- |
| **GitHub Issues** | Reproducible bug reports & broken checks | [Open an Issue](https://github.com/agent-skills/remote-processing/issues) |
| **GitHub Discussions** | Questions, architecture feedback & ideas | [Join Discussions](https://github.com/agent-skills/remote-processing/discussions) |
| **Security Disclosures** | Vulnerability reports (private) | [Security Policy](SECURITY.md) |
| **Architecture Guide** | Model waterfall details & setup | [Waterfall Architecture](references/model-waterfall-architecture.md) |

---

## Reporting Bugs

Before submitting a bug report:
1. Ensure you are using Python 3.9 or newer.
2. Run `scripts/verify_remote_processing.py --check-all` and inspect output.
3. Search existing open issues to avoid duplicates.

When reporting a bug, please include:
- Operating system and Python version (`python --version`).
- The exact command executed and the terminal output or traceback.
- Relevant GCP region and model identifier that produced the failure.

---

## Feature Requests

We welcome ideas for improving cross-harness compatibility, expanding model fallback options, or refining containerized batch jobs. Please open a Feature Request detailing:
- The developer friction or agent bottleneck being addressed.
- How the proposed feature complies with the **5 Pillars of the Open Agent Skills Standard**.
- Proposed CLI arguments or configuration additions.
