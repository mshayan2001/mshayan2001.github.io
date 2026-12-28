from pathlib import Path
import sys
root=Path(sys.argv[1])
src=root/'artifacts/masld-assessment/src'
def edit(path, old, new):
    p=root/path
    s=p.read_text()
    assert old in s, (str(path),old[:100])
    p.write_text(s.replace(old,new,1))
def write(path,s):
    p=root/path
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s)
A='artifacts/masld-assessment/src/'
write(A+'lib/clinical-safety.ts', '''import type { ClinicalAssessmentInput } from "./masldAlgorithm";
import type { AssessmentResults, TreatmentPlan } from "@workspace/api-client-react";

export const REVIEW_FIELDS = {
  bleeding: "Current hematemesis, melena or suspected gastrointestinal bleeding",
  confusion: "New confusion, drowsiness or altered consciousness",
  jaundice: "New or worsening jaundice",
  ascites: "New/worsening ascites or abdominal distension",
  kidneyConcern: "Acute kidney injury, oliguria or suspected renal deterioration",
  pregnancy: "Pregnancy or possible pregnancy (if applicable)",
  hbv: "Known or suspected hepatitis B",
  hcv: "Known or suspected hepatitis C",
  otherEtiology: "Other competing liver disease or unresolved differential",
  historicalAlcohol: "Past heavy alcohol exposure or binge drinking",
  persistentEnzymes: "Aminotransferases elevated for more than six months",
  frailty: "Frailty, malnutrition or sarcopenia",
} as const;
export type ReviewKey = keyof typeof REVIEW_FIELDS;
export type Review = Partial<Record<ReviewKey, boolean | null>>;
export const REFS = {
  EASL: "https://pmc.ncbi.nlm.nih.gov/articles/PMC11299976/",
  AASLD: "https://pmc.ncbi.nlm.nih.gov/articles/PMC10735173/",
  ETIOLOGY: "https://www.aasld.org/new-masld-nomenclature",
  DECOMP: "https://www.aasld.org/practice-guidelines/diagnosis-evaluation-and-management-ascites-spontaneous-bacterial-peritonitis",
  FAST: "https://pmc.ncbi.nlm.nih.gov/articles/PMC7066580/",
  MELD: "https://pmc.ncbi.nlm.nih.gov/articles/PMC8608337/",
  AH: "https://www.aasld.org/liver-fellow-network/core-series/why-series/why-do-we-use-steroids-maddreys-discriminant-function",
  RES: "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2",
  SEMA: "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ee06186f-2aa3-4990-a760-757579d8f77b",
};
type Input = Omit<ClinicalAssessmentInput, "results">;
export const validPositive = (x: unknown, max=Infinity): x is number => typeof x === "number" && Number.isFinite(x) && x > 0 && x <= max;
// These wide technical bounds catch entry/unit mistakes; NOT physiological reference intervals.
export function invalidFields(i: Input): string[] {
  const out: string[] = [];
  if (!validPositive(i.age,120) || !Number.isInteger(i.age)) out.push("age");
  if (!validPositive(i.bmi,150) || i.bmi < 5) out.push("BMI");
  if (i.sex !== "male" && i.sex !== "female") out.push("sex");
  if (typeof i.hasHepaticSteatosis !== "boolean") out.push("steatosis status");
  if (!Number.isFinite(i.alcoholGramsPerDay) || i.alcoholGramsPerDay < 0 || i.alcoholGramsPerDay > 1000) out.push("alcohol g/day");
  const bounds: Record<string,number> = {ast:30000,alt:30000,plateletCount:3000,ggt:10000,alp:10000,bilirubin:3000,inr:30,ptSeconds:300,controlPtSeconds:100,sodiumMmolL:200,albumin:100,creatinine:5000,ferritin:100000,fastingGlucose:100,hba1c:30,triglycerides:150,hdlCholesterol:20};
  for (const [k,v] of Object.entries(i.labValues)) {
    if (v == null || (["ast","alt","plateletCount"].includes(k) && v === 0)) continue; // existing UI missing sentinel
    if (!validPositive(v,bounds[k] ?? Infinity)) out.push(k);
  }
  for (const [k,v,max] of [["waist",i.waistCircumferenceCm,300],["SBP",i.systolicBP,300],["DBP",i.diastolicBP,200],["OGTT",i.ogtt2h,100]] as const) {
    if(v != null && !validPositive(v,max)) out.push(k);
  }
  if (validPositive(i.systolicBP) && validPositive(i.diastolicBP) && i.systolicBP <= i.diastolicBP) out.push("BP order");
  const im=i.imagingResults;
  if(im.transientElastographyKpa != null && !validPositive(im.transientElastographyKpa,75)) out.push("VCTE");
  if(im.capDbM != null && (!validPositive(im.capDbM,400)||im.capDbM<100)) out.push("CAP");
  if(im.hasHistologyData && im.histologyFibrosisStage != null && (!Number.isInteger(im.histologyFibrosisStage)||im.histologyFibrosisStage<0||im.histologyFibrosisStage>4)) out.push("histology stage");
  return out;
}
export function safetyPlan(i: Input, r: AssessmentResults, metabolicCount:number, competing:boolean): TreatmentPlan {
  const q=i.safetyReview ?? {}, l=i.labValues;
  const emergency:string[]=[], urgent:string[]=[], review:string[]=[];
  const add=(arr:string[], id:string, why:string, ref:string)=>arr.push("["+id+"] "+why+" | "+ref);
  if(q.bleeding===true) add(emergency,"RF01","Possible active gastrointestinal bleeding: emergency assessment.",REFS.DECOMP);
  if(q.confusion===true) add(emergency,"RF02","New altered consciousness: emergency assessment.",REFS.DECOMP);
  if(q.jaundice===true || q.ascites===true || q.kidneyConcern===true) add(urgent,"RF03","New jaundice, ascites or renal deterioration reported: prompt same-day assessment; emergency care if acutely unwell.",REFS.DECOMP);
  if(i.confirmedAlcoholHepatitis===true) add(urgent,"RF04","Established alcohol-associated hepatitis requires dedicated specialist assessment.",REFS.AH);
  if(i.confirmedAdvancedLiverDisease===true || r.hasCirchosis) add(urgent,"RF05","Established advanced liver disease or F4: prioritize specialist review even without MELD.",REFS.EASL);
  // Conservative prototype escalation triggers, not diagnostic criteria or a validated triage threshold.
  if((validPositive(l.inr)&&l.inr>=1.5)||(validPositive(l.bilirubin)&&l.bilirubin>=85.5)||(validPositive(l.albumin)&&l.albumin<25)||(validPositive(l.creatinine)&&l.creatinine>=177)||(validPositive(l.sodiumMmolL)&&l.sodiumMmolL<125)||(validPositive(l.plateletCount)&&l.plateletCount<50))
    add(urgent,"RF06","Marked laboratory abnormality: prompt clinician review of units, trend, anticoagulation, renal and hepatic function. Prototype safety threshold, not a diagnosis.",REFS.DECOMP);
  if((validPositive(l.ast)&&l.ast>=500)||(validPositive(l.alt)&&l.alt>=500))
    add(urgent,"RF07","Marked aminotransferase elevation: assess acute injury; do not rely on chronic fibrosis scores. Prototype safety threshold.",REFS.AASLD);
  if(i.acuteIllness===true) add(urgent,"RF08","Acute illness or acute liver injury not excluded: assess before chronic pathway.",REFS.AASLD);
  if(r.maddreysDF!=null&&r.maddreysDF>=32 || r.meldScore!=null&&r.meldScore>=15) add(urgent,"RF09","Severity score warrants specialist interpretation; not a treatment or transplant decision.",REFS.MELD);
  const invalid=invalidFields(i);
  if(invalid.length) add(review,"DQ01","Invalid or implausible input: "+invalid.join(", ")+". Recheck units and repeat assessment.",REFS.EASL);
  const missing=(Object.keys(REVIEW_FIELDS) as ReviewKey[]).filter(k=>q[k]!==true&&q[k]!==false);
  if(missing.length) add(review,"DQ02","Safety/etiology history incomplete: "+missing.join(", ")+". Unknown is not negative.",REFS.ETIOLOGY);
  if(i.acuteIllness!==false || [l.ast,l.alt,l.plateletCount,l.bilirubin,l.inr,l.albumin,l.creatinine].some(v=>!validPositive(v))) add(review,"DQ03","Core lab/acute illness context incomplete; routine follow-up cannot be assigned.",REFS.AASLD);
  if(i.age<18 || q.pregnancy!==false) add(review,"SCOPE01","Adult nonpregnant pathway only; pregnancy/unknown pregnancy or pediatric status requires separate evaluation.",REFS.EASL);
  if(competing || q.hbv===true || q.hcv===true || q.otherEtiology===true || q.historicalAlcohol===true || r.sldClassification==="Unclassified" || r.sldClassification==="OtherSLD" || r.sldClassification==="CryptogenicSLD" || ["ALD","MetALD"].includes(r.sldClassification)) add(review,"DX01","Etiologic overlap or incomplete differential: clarify viral, alcohol, metabolic and medication-related causes; no causal drug attribution.",REFS.ETIOLOGY);
  if(q.persistentEnzymes===true) add(review,"FIB01","Persistent enzyme elevation: specialist evaluation even with low FIB-4.",REFS.AASLD);
  if(r.fib4Risk!=="low" || r.hasSignificantFibrosis || r.elastographyRisk==="high" || r.elastographyRisk==="indeterminate" || (r.fastScore!=null&&r.fastScore>=0.67) || (validPositive(l.plateletCount)&&l.plateletCount<=200) || (i.imagingResults.transientElastographyKpa!=null&&r.elastographyRisk==null))
    add(review,"FIB02","Fibrosis test unavailable, elevated or discordant: second-step testing and/or specialist review. Low FIB-4 cannot overrule other findings.",REFS.AASLD);
  if(q.frailty===true || i.bmi<18.5) add(review,"NUT01","Frailty/underweight: individual nutrition assessment; avoid automated weight-loss targets.",REFS.EASL);
  const urgencyLevel=emergency.length||urgent.length?"urgent":review.length?"moderate":"routine";
  const reasons=[...emergency,...urgent,...review];
  const action=emergency.length?"Emergency assessment now if this were a real case; do not delay for scores.":urgent.length?"Prompt clinical assessment; use same-day or specialist pathway according to symptoms and local protocol.":review.length?"Clinician-directed assessment / secondary testing before routine follow-up.":"No escalation trigger found in this limited synthetic screen; clinician confirmation still required.";
  const lifestyle=urgencyLevel!=="routine"||q.frailty!==false||i.bmi<18.5?["Use individualized clinician-directed nutrition and activity advice; do not initiate calorie restriction from this tool. "+REFS.EASL]:["Discuss individualized nutrition, physical activity and cardiometabolic risk. Do not prescribe weight loss or change medication automatically. "+REFS.EASL];
  return {urgencyLevel,summary:"V3 research preview — provisional classification "+r.sldClassification+"; "+metabolicCount+"/5 documented metabolic domains. "+action+" "+reasons.join(" "),lifestyleRecommendations:lifestyle,pharmacologicalOptions:[],monitoringPlan:[action,...reasons,...(urgencyLevel==="routine"?["Clinician to set reassessment interval based on metabolic risk, history and local guidance. "+REFS.AASLD]:[])],specialistReferral:urgencyLevel==="routine"?null:action,bariatricSurgeryConsidered:false};
}
''')
write(A+'lib/pharmacotherapy.ts','''import type { ClinicalAssessmentInput } from "./masldAlgorithm";
import type { AssessmentResults, TreatmentPlan } from "@workspace/api-client-react";
import { REFS, invalidFields, REVIEW_FIELDS, type ReviewKey, validPositive } from "./clinical-safety";
export function pharmacyDiscussion(i:Omit<ClinicalAssessmentInput,"results">,r:AssessmentResults,plan:TreatmentPlan,competing:boolean):string[]{
  const out=["[RX00] Education only: no prescription, dose or medication changes. Local approval, complete medication list, allergy, pregnancy, renal/hepatic function and interactions require independent pharmacist/prescriber review."];
  if(plan.urgencyLevel==="urgent"||i.age<18||i.safetyReview?.pregnancy!==false||i.acuteIllness!==false||competing||invalidFields(i).length||i.confirmedAdvancedLiverDisease||r.hasCirchosis||i.safetyReview?.hbv===true||i.safetyReview?.hcv===true||i.safetyReview?.otherEtiology===true||i.safetyReview?.historicalAlcohol===true||!i.safetyReview||(Object.keys(REVIEW_FIELDS) as ReviewKey[]).some(k=>typeof i.safetyReview?.[k]!=="boolean")||i.safetyReview.frailty===true||[i.labValues.ast,i.labValues.alt,i.labValues.plateletCount,i.labValues.bilirubin,i.labValues.inr,i.labValues.albumin,i.labValues.creatinine].some(v=>!validPositive(v))) return [...out,"[RX01] Drug-specific discussion withheld due to safety/scope concerns or incomplete history. "+REFS.EASL];
  if(r.hasMASH && (r.fibrosisStage==="F2"||r.fibrosisStage==="F3")){
    out.push("[RX02] Resmetirom: US accelerated-approval indication includes noncirrhotic adult MASH F2–F3. Not an eligibility determination. Review hepatic impairment, liver injury, gallbladder history, CYP2C8 inhibitors, OATP inhibitors and statin interactions; confirm current local label. "+REFS.RES);
    out.push("[RX03] Injectable semaglutide (Wegovy): US accelerated-approval indication includes adult noncirrhotic MASH F2–F3, independent of obesity. Review personal/family MTC, MEN2, hypersensitivity, pregnancy, pancreatitis/gallbladder history, GI tolerability, renal status, retinopathy and overlapping GLP-1 therapy; confirm local label. "+REFS.SEMA);
  }
  if(r.sldClassification==="MASLD"||r.sldClassification==="MASH"){
    if(i.cardiometabolicFactors.hasT2Diabetes) out.push("[RX04] Review diabetes-specific indications for GLP-1/GIP or SGLT2 agents; not an automatic MASH indication. SGLT2 review includes renal function, volume status and ketoacidosis risk. "+REFS.EASL);
    if(i.cardiometabolicFactors.hasT2Diabetes&&r.hasMASH) out.push("[RX05] Pioglitazone evidence and local guidance differ. Review heart failure, edema, fracture and other risks with specialist; no automatic liver-directed use. "+REFS.AASLD);
    if(r.hasMASH&&!i.cardiometabolicFactors.hasT2Diabetes) out.push("[RX06] Vitamin E evidence is population-specific; EASL 2024 does not recommend it as a MASH-targeted treatment. Review bleeding risk and evidence with specialist; no automatic use. "+REFS.EASL);
  }
  if(i.cardiometabolicFactors.hasDyslipidemia) out.push("[RX07] Statins for cardiovascular indications, not as MASH histology therapy. Review ASCVD risk, interactions and hepatic status. "+REFS.EASL);
  return out;
}
''')
p=root/(A+'lib/masldAlgorithm.ts')
s=p.read_text()
s=s.replace('  acuteIllness?: boolean | null;', '  safetyReview?: Review;\n  systolicBP?: number | null;\n  diastolicBP?: number | null;\n  ogtt2h?: number | null;\n  lipidTreatment?: boolean;\n  acuteIllness?: boolean | null;')
# Python source is emitted with normal escapes; repair literal backslash-n if necessary.
s=s.replace('\\\\n  systolicBP','\\n  systolicBP').replace('\\\\n  diastolicBP','\\n  diastolicBP').replace('\\\\n  ogtt2h','\\n  ogtt2h').replace('\\\\n  lipidTreatment','\\n  lipidTreatment').replace('\\\\n  acuteIllness','\\n  acuteIllness')
s='import { safetyPlan, invalidFields, validPositive, type Review } from "./clinical-safety";\nimport { pharmacyDiscussion } from "./pharmacotherapy";\n'+s
s=s.replace('2.0.0-research-preview','3.0.0-research-preview')
s=s.replace('.filter(([key]) => sc[key] === true)','.filter(([key]) => sc[key] === true && key !== "hasPcos" && key !== "hasObstructiveSleepApnoea")')
start=s.index('  const cmFactors: boolean[]')
end=s.index('  const cmFactorCount',start)
s=s[:start]+'''  const waistCutoff = ethnicity === "caucasian" ? (isMale ? 94 : 80) : null;
  const cmFactors: boolean[] = [
    cmf.hasObesity || bmi >= overweightBMI || (waistCutoff != null && validPositive(waistCircumferenceCm,300) && waistCircumferenceCm >= waistCutoff),
    cmf.hasT2Diabetes || cmf.hasPrediabetes || (validPositive(labValues.fastingGlucose,100)&&labValues.fastingGlucose>=5.6) || (validPositive(labValues.hba1c,30)&&labValues.hba1c>=5.7) || (validPositive(input.ogtt2h,100)&&input.ogtt2h>=7.8),
    cmf.hasHypertension || (validPositive(input.systolicBP,300)&&input.systolicBP>=130) || (validPositive(input.diastolicBP,200)&&input.diastolicBP>=85),
    input.lipidTreatment===true || (validPositive(labValues.triglycerides,150)&&labValues.triglycerides>=1.7),
    input.lipidTreatment===true || (validPositive(labValues.hdlCholesterol,20)&&labValues.hdlCholesterol<=(isMale?1.0:1.3)),
  ];
'''+s[end:]
s=s.replace('sldClassification = AssessmentResultsSldClassification.CryptogenicSLD;','sldClassification = AssessmentResultsSldClassification.Unclassified;')
s=s.replace('  // ─── 3. MASH DIAGNOSIS','  if (invalidFields(input).length || isPediatric || input.safetyReview?.pregnancy===true) sldClassification = AssessmentResultsSldClassification.Unclassified;\n\n  // ─── 3. MASH DIAGNOSIS')
# Replace old competing cause/management decisions by centralized engine. Preserve independent calculators and historical regression.
start=s.index('  // ─── 11. URGENCY LEVEL')
s=s[:start]+'''  const competing = hasSecondaryCauses || hasHepatotoxicDrugs;
  const result: AssessmentResults = {
    sldClassification, fib4Score, fib4Risk, fibrosisStage, elastographyRisk,
    fastScore, maddreysDF, meldScore, isLeanMasld, isPediatric, hasMASH,
    hasSignificantFibrosis, hasCirchosis,
    treatmentPlan: {urgencyLevel:"moderate", summary:"", lifestyleRecommendations:[], pharmacologicalOptions:[], monitoringPlan:[]},
  };
  if (invalidFields(input).length) {
    result.fib4Score=null; result.fib4Risk=AssessmentResultsFib4Risk.unavailable;
    result.fastScore=null; result.elastographyRisk=null; result.maddreysDF=null; result.meldScore=null;
  }
  result.treatmentPlan=safetyPlan(input,result,cmFactorCount,competing);
  result.treatmentPlan.pharmacologicalOptions=pharmacyDiscussion(input,result,result.treatmentPlan,competing);
  return result;
}
'''
# For an invalid ancillary field, preserve numeric FIB-4 only if all required inputs are valid? Conservative suppression is intentional.
p.write_text(s)
edit('lib/api-client-react/src/generated/api.schemas.ts',"  CryptogenicSLD: 'CryptogenicSLD',","  CryptogenicSLD: 'CryptogenicSLD',\n  Unclassified: 'Unclassified',")
# Form context and numeric BP/OGTT, explicit unknown.
W=A+'pages/assessment-wizard.tsx'
edit(W,'import { useState, useMemo } from "react";','import { useState, useMemo } from "react";\nimport { REVIEW_FIELDS, type ReviewKey, invalidFields } from "@/lib/clinical-safety";')
edit(W,'  acuteIllness: null,','  safetyReview: {},\n  systolicBP: null,\n  diastolicBP: null,\n  ogtt2h: null,\n  lipidTreatment: false,\n  acuteIllness: null,')
edit(W,'                <div className="space-y-2"><Label>Acute illness or acute liver injury?</Label>', '''                <div className="space-y-3 rounded-lg border border-amber-400 bg-amber-50 p-4 text-slate-950">
                  <h3 className="font-semibold">Clinical safety & differential — synthetic cases only</h3>
                  <p className="text-sm">Unknown is not negative. Active bleeding or new altered consciousness would require immediate emergency assessment; do not wait for this tool. No automated prescribing.</p>
                  {(Object.entries(REVIEW_FIELDS) as [ReviewKey,string][]).map(([key,label])=><div key={key} className="space-y-1"><Label htmlFor={"review-"+key}>{label}</Label><select id={"review-"+key} className="block w-full rounded border bg-white p-2 text-sm" value={data.safetyReview?.[key]===true?"yes":data.safetyReview?.[key]===false?"no":"unknown"} onChange={e=>updateData({safetyReview:{...data.safetyReview,[key]:e.target.value==="unknown"?null:e.target.value==="yes"}})}><option value="unknown">Unknown / not reviewed</option><option value="yes">Yes</option><option value="no">No / not applicable, reviewed</option></select></div>)}
                  <div className="grid gap-3 sm:grid-cols-2">{([["systolicBP","Systolic BP (mmHg)"],["diastolicBP","Diastolic BP (mmHg)"],["ogtt2h","2-hour OGTT (mmol/L)"]] as const).map(([key,label])=><div key={key}><Label htmlFor={key}>{label}</Label><Input id={key} type="number" min="0" step="any" value={data[key]??""} onChange={e=>updateData({[key]:e.target.value===""?null:Number(e.target.value)})}/></div>)}</div>
                  <div className="flex items-center gap-2"><Checkbox id="lipidTreatment" checked={!!data.lipidTreatment} onCheckedChange={v=>updateData({lipidTreatment:v===true})}/><Label htmlFor="lipidTreatment">Specific lipid-lowering treatment documented</Label></div>
                  {invalidFields(data).length>0&&<p role="alert" className="text-red-800 text-sm">Check units / invalid input: {invalidFields(data).join(", ")}.</p>}
                </div>
                <div className="space-y-2"><Label>Acute illness or acute liver injury?</Label>''')
edit(W,'                    Please review the computed clinical findings before saving this patient record.','                    Review provisional synthetic findings before saving this temporary case. {computedResults.treatmentPlan.summary}')
edit(W,'≥0.67 — at-risk MASH likely','≥0.67 — rule-in range; not diagnostic')
edit(W,'if (step === 5) return data.acuteIllness != null && Object.values(data.labValues).every(v => v == null || (Number.isFinite(v) && v >= 0));','if (step === 5) return data.acuteIllness != null && invalidFields(data).length===0;')
# V3 uses only volatile memory; no reading or deleting earlier records.
L=A+'lib/local-assessments.ts'
p=root/L;s=p.read_text()
s=s.replace('  algorithmVersion: string;', '  algorithmVersion: string;\n  safetyReview?: ClinicalAssessmentInput["safetyReview"];')
start=s.index('const STORAGE_KEY')
end=s.index('function createAssessment',start)
s=s[:start]+'''const ASSESSMENTS_QUERY_KEY = ["local-assessments"] as const;
const STATS_QUERY_KEY = ["local-assessment-stats"] as const;
let sessionRecords: LocalAssessment[] = [];
function readAssessments(): LocalAssessment[] { return [...sessionRecords]; }
function writeAssessments(records: LocalAssessment[]): void { sessionRecords = [...records]; }

'''+s[end:]
s=s.replace('getStorage().removeItem(STORAGE_KEY);','writeAssessments([]);')
# Avoid retaining untrusted submitted results in the store.
s=s.replace('import { ALGORITHM_VERSION, type ClinicalAssessmentInput }','import { ALGORITHM_VERSION, calculateMasldResults, type ClinicalAssessmentInput }')
s=s.replace('    ...data,\n    patientName:', '    ...data,\n    results: calculateMasldResults(data),\n    patientName:')
p.write_text(s)
edit(A+'components/layout.tsx','Assessments stay in this browser and are not uploaded or synced to\n            other devices. This app is not secured for identifiable patient\n            records; use synthetic data only. This version does not display prior v1 assessments because their scores may be incorrect. Prior records remain in browser storage; clear site data to remove them.','V3 uses temporary in-memory synthetic cases; refresh or close the tab to discard them. No clinical use, no identifying information. Earlier versions and their storage are unchanged. Printed or downloaded copies remain on your device.')
edit(A+'pages/home.tsx','Delete all research preview records stored in this browser? This cannot be undone.','Clear all temporary V3 cases in this tab?')
edit(A+'pages/home.tsx','Clear local preview records','Clear temporary cases')
edit(A+'pages/home.tsx','No assessments are saved in this browser yet.','No temporary assessments in this tab yet.')
edit(A+'pages/assessment-results.tsx','  NoSLD: "No documented steatosis','  Unclassified: "Classification withheld: insufficient or invalid data, or outside adult pathway. Requires etiologic review.",\n  NoSLD: "No documented steatosis')
edit(A+'pages/assessment-results.tsx','        {/* Header */}','''        <section role="status" className="rounded-lg border border-amber-400 bg-amber-50 p-4 text-slate-950">
          <h2 className="font-semibold">V3 decision rationale — not a diagnosis</h2><p className="mt-2 text-sm break-words">{treatmentPlan.summary}</p>
          <p className="mt-2 text-xs">Evidence URLs and rule IDs appear in the care plan and PDF. No clinical treatment authorization.</p>
        </section>
        {/* Header */}''')
edit(A+'lib/assessment-report-pdf.ts','"Recommended care plan"','"V3 research decision rationale (not clinical advice)"')
edit(A+'pages/assessment-print.tsx','<p><strong>Urgency Level:</strong>','<p><strong>Research only — not validated for clinical use.</strong></p><p><strong>Urgency Level:</strong>')
edit(A+'App.tsx','import { Switch, Route, Router as WouterRouter } from "wouter";','import { Switch, Route, Router as WouterRouter } from "wouter";\nimport { useHashLocation } from "wouter/use-hash-location";')
edit(A+'App.tsx','<WouterRouter base={import.meta.env.BASE_URL.replace(/\\/$/, "")}>','<WouterRouter hook={useHashLocation}>')
# Use the actual V3 test suite, including regressions and explicit unsafe combinations.
p=root/'tests/clinical.test.cjs'
s=p.read_text()
s += '''
const { REVIEW_FIELDS } = require('../artifacts/masld-assessment/src/lib/clinical-safety.ts');
const reviewed=Object.fromEntries(Object.keys(REVIEW_FIELDS).map(k=>[k,false]));
const safeBase={safetyReview:reviewed,labValues:{bilirubin:12,inr:1,albumin:40,creatinine:85}};
const scenario=(patch={})=>input({...safeBase,...patch,labValues:{...safeBase.labValues,...patch.labValues},safetyReview:{...reviewed,...patch.safetyReview}});
const noRoutine=r=>{assert.notEqual(r.treatmentPlan.urgencyLevel,'routine');assert.ok(!r.treatmentPlan.monitoringPlan.some(x=>/once per year|routine follow-up recommended/i.test(x)));};
test('V3 established advanced disease without MELD never routine',()=>{const r=calculate(scenario({confirmedAdvancedLiverDisease:true}));assert.equal(r.treatmentPlan.urgencyLevel,'urgent');noRoutine(r);});
test('V3 severely abnormal bilirubin INR albumin never routine',()=>{const r=calculate(scenario({labValues:{bilirubin:250,inr:3,albumin:20}}));assert.equal(r.treatmentPlan.urgencyLevel,'urgent');noRoutine(r);});
test('V3 AH overrides low FIB4',()=>{const r=calculate(scenario({confirmedAlcoholHepatitis:true}));assert.equal(r.treatmentPlan.urgencyLevel,'urgent');noRoutine(r);});
test('V3 F2 overrides low FIB4',()=>noRoutine(calculate(scenario({imagingResults:{hasHistologyData:true,histologyFibrosisStage:2}}))));
test('V3 HDL zero cannot generate metabolic classification',()=>{const r=calculate(scenario({bmi:21,cardiometabolicFactors:{hasObesity:false},labValues:{hdlCholesterol:0}}));assert.equal(r.sldClassification,'Unclassified');noRoutine(r);});
test('V3 explicit negative history + complete core labs permits limited routine',()=>assert.equal(calculate(scenario()).treatmentPlan.urgencyLevel,'routine'));
test('V3 SBP and OGTT and TG and HDL separately recognized',()=>{for(const x of [{systolicBP:130},{ogtt2h:7.8},{labValues:{triglycerides:1.7}},{labValues:{hdlCholesterol:1.0}}])assert.equal(calculate(scenario({bmi:21,cardiometabolicFactors:{hasObesity:false},...x})).sldClassification,'MASLD');});
test('V3 unknown clinical screen prevents routine',()=>noRoutine(calculate(input())));
test('V3 no documented metabolic criterion is not definitive cryptogenic',()=>assert.equal(calculate(scenario({bmi:21,cardiometabolicFactors:{hasObesity:false}})).sldClassification,'Unclassified'));
test('V3 noncirrhotic F2 MASH gets separate US label discussion',()=>{const r=calculate(scenario({imagingResults:{hasHistologyData:true,histologyFibrosisStage:2,histologyBallooningPresent:true,histologyLobularInflammationPresent:true}}));assert.ok(r.treatmentPlan.pharmacologicalOptions.some(x=>x.includes('Resmetirom')));assert.ok(r.treatmentPlan.pharmacologicalOptions.some(x=>x.includes('semaglutide')));});
for(const key of Object.keys(REVIEW_FIELDS)){
  for(const age of [35,50,66]){
    for(const value of [true,null]){
      test('V3 reviewed safety matrix '+key+' '+age+' '+value,()=>{const r=calculate(scenario({age,safetyReview:{[key]:value}}));noRoutine(r);if(['bleeding','confusion'].includes(key)&&value===true){assert.equal(r.treatmentPlan.urgencyLevel,'urgent');assert.ok(r.treatmentPlan.summary.includes('Emergency'));assert.ok(!r.treatmentPlan.pharmacologicalOptions.some(x=>x.includes('[RX02]')));}});
    }
  }
}
for(const [key,values] of Object.entries({bilirubin:[85.5,100,250],inr:[1.5,2,3],albumin:[10,20,24.9],creatinine:[177,200,300],sodiumMmolL:[110,120,124.9],ast:[500,1000,2500],alt:[500,1000,2500],plateletCount:[10,20,49]})){
  for(const val of values)test('V3 lab escalation '+key+' '+val,()=>{const r=calculate(scenario({labValues:{[key]:val}}));assert.equal(r.treatmentPlan.urgencyLevel,'urgent');noRoutine(r);});
}
for(const key of ['bilirubin','inr','albumin','creatinine','ast','alt','plateletCount']){
  for(const val of [null,NaN,Infinity,-1])test('V3 missing invalid core lab '+key+' '+String(val),()=>noRoutine(calculate(scenario({labValues:{[key]:val}}))));
}
'''
# Old tests assert scores even for invalid ALT/platelets; preserve expected FAST independence only valid ALT; old histology invalid score tests still valid.
p.write_text(s)
# Documentation
write('V3-CLINICAL-SAFETY.md','''# MASLD V3 — Clinical Safety Research Preview
Status: unvalidated synthetic-data prototype. Intended use: supervised research and demonstration for adult nonpregnant cases, not patient care, diagnosis, prescribing or emergency triage. No device approval.

## Traceability
- DX01, DQ01–03, SCOPE01: etiologic differential, five metabolic domains and conservative handling of unknowns. AASLD nomenclature https://www.aasld.org/new-masld-nomenclature ; EASL 2024 https://pmc.ncbi.nlm.nih.gov/articles/PMC11299976/ . Broad validation bounds and requiring completed safety history are design choices, not validated clinical cutoffs.
- RF01–03, RF05–06: decompensation signs and conservative escalation. AASLD ascites guidance https://www.aasld.org/practice-guidelines/diagnosis-evaluation-and-management-ascites-spontaneous-bacterial-peritonitis . Numeric RF06–07 thresholds are prototype safety triggers, not a validated triage rule; obtain independent specialist approval. Stable advanced disease needs specialist assessment, not automatically emergency attendance.
- RF04: established AH, mDF https://www.aasld.org/liver-fellow-network/core-series/why-series/why-do-we-use-steroids-maddreys-discriminant-function ; RF09 MELD https://pmc.ncbi.nlm.nih.gov/articles/PMC8608337/ . Not transplant allocation or steroid eligibility.
- FIB01–02: AASLD 2023 https://pmc.ncbi.nlm.nih.gov/articles/PMC10735173/ ; FAST https://pmc.ncbi.nlm.nih.gov/articles/PMC7066580/ ; conflicting results require independent interpretation.
- NUT01: EASL 2024; no automatic calorie restriction.
- RX00–07: education only, not comprehensive medication reconciliation. US labels for resmetirom https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e67ea09f-a840-439c-86c8-f98585f978b2 and injectable Wegovy https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ee06186f-2aa3-4990-a760-757579d8f77b ; both accelerated MASH approval indications require adult noncirrhotic F2–F3 disease. No assertion of Iranian/EU approval. Other drug discussions are based on EASL/AASLD. No complete DDI database, drug dosing, contraindication adjudication or prescribing.
- Review date 2026-12-28; all rules pending independent specialist review, strength not invented. Versioned decision IDs and sources appear in plan/report. Numeric formula references retained in V2 documentation.

## Risk register and release limits
H1 false reassurance: centralized precedence urgent > review > limited routine; tests for advanced disease, severe labs, symptoms, F2, missing data. H2 inaccurate input: technical bounds and unavailable status, explicit unknown history. H3 inappropriate therapy: no dosing; high-risk withholding; educational label checks only. H4 privacy: no V3 localStorage, temporary tab memory; no real records. Same origin still shares prior storage and trust boundary; exported files persist. H5 misleading evidence: IDs, source URLs and clear unvalidated status; region-specific labels. H6 workflow failure: frozen dependencies, typecheck, automated tests, separate static subpath. No clinical validation, penetration test, accessibility certification or full interaction testing claimed. Earlier versions are retained. Clinical release blocked pending hazard review, independent case validation, UI/PDF usability, security review, ethics, regulatory assessment and surveillance plan.
''')
write('VALIDATION-PROTOCOL-DRAFT.md','''# Draft protocol: development and validation of MASLD CDSS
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
''')
write('V3-README.md','''# MASLD V3
Research preview, synthetic data only. V2 formula modules retained. New centralized safety and pharmacy modules, explicit review fields, traceable plan, volatile memory and tests. Run pnpm install --frozen-lockfile, pnpm run test:clinical, pnpm run typecheck:clinical, pnpm run typecheck:libs and pnpm --filter @workspace/masld-assessment run typecheck. Build PORT=5173 BASE_PATH=/clinical-v3/ pnpm --filter @workspace/masld-assessment run build. Hash routing for isolated static Pages subpath. See V3-CLINICAL-SAFETY.md and VALIDATION-PROTOCOL-DRAFT.md. No real patient records. No claims of clinical readiness or regulatory approval.
''')
print("V3 patch applied")
