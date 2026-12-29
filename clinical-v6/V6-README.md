# HepaNexa V6 — Personalized management engine (research preview)
This separate experimental version builds on V5 branding and PDF exports. It is not clinically validated and must be tested only with fictional identifiers and synthetic cases.

## Clinical behavior
- Separates retained conservative V4 red-flag / risk / completeness priority from care location. Missing information alone no longer creates a specialist referral. It also never confirms low risk or relaxes urgent escalation.
- Active primary-care plan includes specific clinician-review actions: nutrition quality and appropriate activity, documented metabolic risks, blood pressure, lipids, glycemia, renal and cardiovascular care and follow-up. Treatment review and fibrosis reassessment are separate.
- Drug considerations for established metabolic conditions are distinct from MASH-directed drug consideration. Unknown context remains unknown; contraindications and interactions are not automatically cleared. Urgent/acute, true pregnancy, pediatric and invalid input cases suppress elective drug options.
- Candidate discussion for noncirrhotic MASH F2–F3 with qualifying biopsy or confirmed NITs uses EASL 2026; no automatic diagnosis, prescription, selection, initiation, dose or discontinuation. Suspected/established cirrhosis, competing etiologies, unresolved safety history and conflicting tests block MASH drug candidate discussion. Existing GLP-1 use, individualized glycemic status and documented CKD are optional inputs.
- Medication region is independent of diagnostic profile; US/EU labels are differentiated. Other/unknown local approval is not inferred. No Iran-specific regulatory approval is claimed.
- Safety/etiology details remain accessible and printed; urgent findings remain prominent. Data remain in temporary in-memory session records; no real patient data or backend.

## Evidence reviewed 2026-12-29
- EASL–EASD–EASO MASLD 2024: https://pmc.ncbi.nlm.nih.gov/articles/PMC11299976/
- EASL–EASD–EASO MASH therapy guidance 2026: https://pubmed.ncbi.nlm.nih.gov/42805503/ ; https://doi.org/10.1016/j.jhep.2026.08.028
- ADA 2027, sections 4 and 9: https://diabetesjournals.org/care/article/50/Supplement_1/S64/173036/4-Comprehensive-Medical-Evaluation-and-Assessment ; https://diabetesjournals.org/care/article/50/Supplement_1/S209/173038/9-Pharmacologic-Approaches-to-Glycemic-Treatment
- AASLD NIT/primary-care pathway: https://www.aasld.org/liver-fellow-network/core-series/clinical-pearls/spare-me-jab-noninvasive-assessment-patients-masld
- Resmetirom US label: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2 ; EU: https://www.ema.europa.eu/en/medicines/human/EPAR/rezdiffra
- Wegovy US label: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ee06186f-2aa3-4990-a760-757579d8f77b ; EU: https://www.ema.europa.eu/en/medicines/human/EPAR/wegovy
References in each output are paraphrased, not direct clinical orders. Older V4 clinical safety rules/thresholds are retained; their own limitations remain. No independent clinical validation or new comprehensive guideline audit is claimed.

## Verify
pnpm 10 install with frozen lockfile; run the V4 clinical regression tests, V5 presentation/PDF tests, V6 management tests, typechecks and static build with BASE_PATH=/clinical-v6/. The V6 cases are targeted software checks, not clinical validation; audit distributions and clinician review are needed before any real-patient use.
