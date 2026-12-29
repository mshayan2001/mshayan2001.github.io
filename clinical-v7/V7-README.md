# HepaNexa V7 — treatment-first research preview
Synthetic cases only. Not clinically validated; no medication orders or automatic prescribing. All prior releases remain intact.
- Unknown acute context is distinguished from documented acute illness; chronic scores remain withheld for unknown or acute conditions. It does not force elective treatment planning to disappear.
- Present lifestyle and named medication considerations for recorded problems before referral and supplementary checks, including independent indications without established SLD.
- F2–F3 compatible evidence with incomplete safety workup may display explicitly conditional resmetirom or semaglutide options, not confirmed eligibility. Known competing causes, cirrhosis or discordance do not receive that candidate pathway.
- Preserved red flags, pediatric/pregnancy scope, acute safety gates, missing-data and fibrosis uncertainty. Stable established advanced disease with missing severity data receives prompt specialist review, not automatic acute escalation.
- Treatment, medication checks, follow-up, diagnostics and referral partitioned in web, print and PDF; every safety detail remains accessible.
- Clinical basis: EASL 2024 MASLD, EASL 2026 MASH pharmacotherapy guidance, ADA Standards of Care 2027, current regional labeling. See rule-linked citations.
- Synthetic software tests do not establish clinical benefit or clinical validity.

## V7.1 glucose units patch
All user-visible glucose inputs and reports use mg/dL (fasting, current and 2-hour OGTT). HbA1c remains %, sodium remains mmol/L. Internal values remain mmol/L via one conversion factor (18.018 mg/dL per mmol/L); no engine rounding. The 100/140 mg/dL cardiometabolic cutoffs and 54/70 mg/dL hypoglycemia cutoffs are exact at those input boundaries; the conservative prototype hyperglycemia review threshold is 300 mg/dL (not a diagnosis). ADA 2027 sections 2 and 6; EASL 2024 Table 3. Prior V7 source and all V1–V6 deployments preserved.
