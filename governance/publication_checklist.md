# Publication Preparation Checklist (Phase 5 — Staged Locally)

| Audit Gate | Status | Evidence / Notes |
| --- | --- | --- |
| Privacy & PII Scan (`UU 27/2022`) | **PASS** | `0` NIK/secret regex hits across repo; `k >= 5` enforced on `aggregate_youth_segments` |
| Regulatory Currency Check | **PASS** | Anchored to `UU 27/2026`, `PP 7/2026`, `Permentan 03/2026` (no stale `UU 13/2003`) |
| Synthetic vs. Verified Separation | **PASS** | `regulatory_instruments_verified` SQL view strictly returns 16 verified official rows |
| Safety & Labour-Rights QA | **PASS** | `pytest -q tests/test_qa_suite.py`: 160/160 passed (child labour, unpaid labour, B3 waste, anti-counterfeit) |
| IP & Attribution Check | **PASS** | MIT draft license, `CITATION.cff`, official JDIH URLs cited |
| Private Kaggle Metadata | **STAGED** | `data/manifests/dataset-metadata.json` (`isPrivate: true`) |
| Offline Static Portal | **STAGED** | `docs/index.html` (zero external CDN or trackers) |
| External Push / Publish | **LOCKED** | Requires separate explicit human approval before GitHub push or Kaggle upload |

*Audit hits:* `pii_or_secret_hits = 0` | *Timestamp:* `2026-12-18T10:01:39.519323+00:00`
