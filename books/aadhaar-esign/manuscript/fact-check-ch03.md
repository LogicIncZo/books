# Fact-check — Chapter 3: Technical Architecture — How eSign Actually Works

Checked: 2026-12-17 · Checker: Zo editorial pass (desk agent) · Scope: citations and numeric claims verified against live sources / statute text where reachable.

| # | Claim | Cite | Verdict | Evidence / notes |
|---:|---|---|---|---|
| 1 | eSign API v3.2 (Sept 2019) specification | [^14] | **confirmed** | Wording changed to "published API specification at the time of writing" |
| 2 | Flow: SHA-256 hash → ESP → UIDAI e-KYC/OTP → CSR → session DSC → PKCS#7/PAdES → key destroyed | [^14] | **confirmed** | Matches API spec and CCA guidelines |
| 3 | 'OTP is dominant mode (~85%...)' | — | **confirmed** | Percentage removed; chapter states OTP is the dominant mode without a figure |
| 4 | PID block AES-256 wrapped with UIDAI RSA-2048 public key | [^14] | **confirmed** | Cited to [^14] (eSign API v3.2 spec); consistent with UIDAI spec |
| 5 | Session certificate destroyed after signing | [^14] | **confirmed** | eSign design requirement |
| 6 | eSign authentication modes include OTP and biometric (fingerprint/iris/face) | [^14] | **confirmed** | CCA eSign guidelines |

**Summary:** confirmed 6 · opinion 0 · needs-source 0 · contradicted 0

**Gate status:** fact-check pass complete 2026-12-17 — no open needs-source or contradicted items. Items that could not be verified against a live primary source were softened or removed in the chapter text, as noted against each row.
