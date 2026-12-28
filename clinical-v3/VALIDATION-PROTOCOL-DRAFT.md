# Draft protocol: development and validation of MASLD CDSS
Not an approved protocol. Obtain local ethics approval, consent/waiver and data governance before accessing real patient records.

## Design and intended population
Multistage evaluation of a locked V3-derived algorithm for adult nonpregnant patients with suspected or established MASLD in clinician-supervised settings. Exclude pediatric and pregnancy pathways; deliberately include competing etiologies, indeterminate data, advanced disease and acute presentations in safety challenge set. Use synthetic cases only on the public GitHub Pages demo. Real data must be processed in an approved secure research environment with deidentification and restricted access.

## Reference standard
Two independent hepatology reviewers blinded to software output adjudicate diagnosis, appropriate next assessment and referral priority using prespecified guideline versions; a clinical pharmacist independently evaluates drug safety and applicability. Resolve disagreement by third reviewer. Record test timing, reference biopsy or validated noninvasive evidence where available, and uncertainty. Avoid using the same score alone as reference for its own clinical accuracy; do not order biopsy solely for this study.

## Stages
1. Freeze specification, rule IDs, hazard analysis, gold-standard calculation cases from independent references; report missing and discrepant outputs.
2. Retrospective consecutive/multicenter cohort with separate development and external validation sets, no tuning on held-out set. Deliberate enrichment of rare red flags in separate challenge set; do not mix enrichment with prevalence estimates.
3. Prospective silent mode before influencing care; compare with routine clinician assessment. Only consider interventional evaluation after independent safety, ethics and regulatory clearance.
4. Usability: task completion, critical use errors, timing, SUS, clinician interviews and report readability; include mobile/desktop and accessibility.
5. Primary endpoint proposed: sensitivity of appropriate high-priority referral versus adjudicated reference; report specificity, PPV/NPV, 95% confidence intervals, false-negative harms, indeterminate fraction, subgroup performance, and weighted kappa for ordinal urgency. Report drug recommendation concordance and critical unsafe suggestions separately. Calculate sample size from target precision and expected prevalence before enrollment, including clustering and attrition. Prespecify handling of missing data and sensitivity analyses; no imputation that implies absence of red flags. Report actual exclusions and denominators.
6. Independent safety board/clinical leads define acceptance thresholds prospectively; zero unresolved critical hazards in verification is a gate, not evidence of zero real-world risk. Establish monitoring, versioning, change-control and revalidation.

Framework: IMDRF SaMD clinical evaluation N41 (2017), https://www.imdrf.org/documents/software-medical-device-samd-clinical-evaluation ; ISO 14971 / IEC 62304 / IEC 62366-1 as applicable, not claimed certification.
