# Copy-Edit Log — Aadhaar eSign: The Definitive Reference

Date: 2026-12-17 · Editor: Zo editorial pass (desk agent)
Scope: `manuscript/ch01.md`–`ch13.md`, `back-references.md`, `app-appendices.md`

## Checks run

| Check | Result | Notes |
|---|---|---|
| Banned language (seamlessly, leverage, revolutionary, transformative, empower, robust) | PASS | "robust" → "strong" in ch10; "transformative" reworded in ch08; no hits remain |
| `[TBD]` / `TODO` / placeholders | PASS | None in chapters, appendices or front/back matter |
| Footnote integrity | PASS | 52 footnotes defined, 52 used; 0 used-but-undefined, 0 defined-but-unused |
| Duplicate footnote URLs | PASS | Duplicate India Code URL fixed: [^5] now points to the First Schedule text via [^1] |
| Heading hierarchy | PASS | Chapters follow the book template (H1 title → `### N.x` sections → ELI6); Part divider lines (H2) mark chapter-index part boundaries |
| Cross-chapter terms | PASS | "Aadhaar eSign", "eSign", "Aadhaar e-KYC", "Digital Signature Certificate (DSC)" used consistently |
| Acronyms defined on first use | PASS | Expansions added for UIDAI, OTP, HSM, CERT-In, eIDAS, UAT, OCSP/CRL, DPDP, BSA, NACH, NBFC, EPFO, QES, FIDO2/WebAuthn (see `reader-review.md`) |
| Reference URLs live | PASS | `python3 scripts/check-books.py` link check passes (geo-blocked hosts verified from India via ocitwo) |
| Indian numbering with context | PASS | Crore/lakh used with figures; USD values labelled where cited |

## Substantive edits made in this pass (see per-chapter `fact-check-chXX.md`)

- ch01: IT Act "came into force on 17 October 2000"; First Schedule correctly described as carried through the 2008 amendment (not added by it); Tembhli sentence cited; authentication volume softened to "millions … a month".
- ch02: CA count generalised (no unsourced "only three CAs"); the "1 million documents" figure removed; eIDAS/HSM/CERT-In/UAT/OCSP/CRL expanded.
- ch03: API v3.2 described as the published specification at time of writing; ~85% OTP share removed; PID block sentence cited to [^14].
- ch04: unsourced market-share, daily-volume and total-signature figures removed; Cryptas/PrimeSign acquisition added with source [^50]; NBFC expansion.
- ch05: BSA mappings corrected (65B→63; 85B and 67A→86; 47A→41(2)); DPDP penalty sentence corrected to the Schedule's security-safeguard entry.
- ch06: quotation not found verbatim converted to a paraphrase; "expected to be heard 2026–2027" removed; Money Bill referral corrected to the 2019 reference to a larger bench.
- ch07: Delhi HC paragraph rewritten to the Rules/Annexure C text; Kerala HC amendments described accurately (Rules 19 and 77, Forms 1B/4A) with the gazette source; fabricated "South Eastern Coalfields v. STC" section removed; NCLT case described accurately (signature verification, not eSign-specific); unsourced pending-cases figure removed; section numbering fixed.
- ch08: proxy arithmetic reworded and labelled an estimate; market-size and regional-share citations fixed ([^17], [^37]); table figures attributed to the UIDAI dashboard and Nov 2025 cross-checked against PIB.
- ch09: "60% of retail loans", SEBI paperless-circular, DigiLocker user count, CSC centre count and rural-mobile-share figures removed or softened; seven failure modes softened to practitioner accounts; ULI described as positioning eSign as the signing layer.
- ch10: DPDP section references corrected; CERT-In table updated to PIB series (2021–2025); ICMR breach written as reported; fingerprint failure rate attributed as "commonly cited"; Board status updated with [^51].
- ch11: unsourced UAE PKI understanding removed; Singapore paragraph reduced to what the ETA says; India–EU arrangement details kept with PIB/EC sources.
- ch12: CA/ESP counts generalised; regulation names without unverified years; DPDP Board status updated with [^51].
- ch13: DIA status framed as "as of this writing"; "450 million borrowers" figure removed; Crypta Labs corrected to Cryptas International GmbH (Austria) incl. PrimeSign; CCA PQ road-map claim removed.

## Publish gate

Copy-edit is clean. The next gate is **blind review** (`editorial_status: blind-review`), which requires an outside reviewer's written feedback and the author's written responses. The book is not yet `editorial-complete` or `published`.
