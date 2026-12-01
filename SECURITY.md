# Security Policy

`remote-processing` prioritizes the security, confidentiality, and reliability of autonomous AI agent workflows and cloud infrastructure interactions.

---

## Supported Versions

Security updates are actively maintained for the following versions:

| Version | Supported | Notes |
| :--- | :--- | :--- |
| `1.0.x` (main) | :white_check_mark: | Active release branch |
| `< 1.0` | :x: | Unsupported prototype snapshots |

---

## Reporting a Vulnerability

If you discover a security vulnerability, credential leakage risk, or sandbox boundary escape within `remote-processing`:

**Please DO NOT open a public GitHub issue.** Public issues expose security risks before mitigations can be deployed.

Instead, please report security concerns via:
1. **GitHub Private Vulnerability Reporting:** Navigate to the **Security** tab of the repository and select **Report a vulnerability**.
2. **Security Contact:** Email security reports directly to `security@agent-skills.org`.

### What to Include in Your Report

To facilitate swift remediation, please provide:
- Description of the vulnerability or risk surface.
- Step-by-step reproduction instructions or test case.
- Potential impact (e.g. credential exposure, unauthorized API calls, unexpected billing impact).
- Affected environment, Python version, OS, and agent harness.
- Proposed fix or mitigation, if available.

### Response Timelines & SLA

- **Initial Acknowledgment:** Within 48 hours of report submission.
- **Triage & Severity Assessment:** Within 5 business days.
- **Patch & Advisory Release:** Coordinated with reporter prior to public announcement.

---

## Security Architecture & Threat Model

`remote-processing` operates under rigorous defense-in-depth principles:
1. **Zero External Dependencies:** `verify_remote_processing.py` and core utilities rely exclusively on the Python standard library, eliminating third-party supply chain risks.
2. **No Hardcoded Credentials:** The dispatcher rejects baked-in API keys or user paths; authentication relies on standard Google Cloud ADC or explicit environment variables.
3. **Payload Sanitization:** Task strings are sanitized before submission to prevent command injection into underlying CLI wrappers.
4. **Offline Determinism:** Verification tooling executes completely offline without issuing unmonitored external network requests.
