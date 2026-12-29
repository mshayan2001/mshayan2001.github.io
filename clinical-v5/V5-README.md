# HepaNexa V5 • MASLD research workspace

Presentation and usability revision, built from V4. The V4 clinical engine and in-memory synthetic-record storage are unchanged. This is not a clinically validated product; use synthetic cases and fictional identifiers only.

- Original HepaNexa logo asset as supplied in the conversation, brand palette, responsive navigation and short reduced-motion-aware intro.
- Shared header branding on every wizard step and results/dashboard. PDF uses logo headers on every jsPDF page; browser print view is branded. The original logo is fetched from the existing static asset rather than embedded in the lazy JavaScript chunk. Reports use the case-specific selected-profile findings instead of a generic regional chart; an accessible retry/print fallback is shown on export failure.
- Repeated large result summary removed, concise action and rule-linked source links retained; urgent findings remain prominent and all monitoring / medication content is available.
- Steatosis choices are mutually exclusive and can be cleared; Next is blocked when selection is unset. No missing answer is treated as a confirmed negative.
- Triglycerides and HDL are entered/displayed in mg/dL, converted to mmol/L without rounding for existing engine/storage. AHRQ: https://www.ncbi.nlm.nih.gov/books/NBK83505/
- No signup, persistence, real patient data, or clinical validation changes.

Build: install dependencies with pnpm 10; run node --test tests/v5-presentation.test.cjs, node --test tests/v5-pdf.test.cjs, pnpm run test:clinical, pnpm run typecheck:clinical, pnpm run typecheck:libs, pnpm --filter @workspace/masld-assessment run typecheck; build with PORT=5173 BASE_PATH=/clinical-v5/ pnpm --filter @workspace/masld-assessment run build.
See V4-CLINICAL-SAFETY.md and VALIDATION-PROTOCOL-DRAFT.md for existing limitations.
