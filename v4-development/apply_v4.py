from pathlib import Path
import sys
root=Path(sys.argv[1])
A='artifacts/masld-assessment/src/'
def edit(path, old, new):
    p=root/path
    s=p.read_text()
    assert old in s, (str(path),old[:110])
    p.write_text(s.replace(old,new,1))
def write(path,s):
    p=root/path
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s)
# The old release archive is immutable; only generate V4 source.
write(A+'lib/v4-context.ts', '''import type { ClinicalAssessmentInput } from "./masldAlgorithm";
import type { AssessmentResults } from "@workspace/api-client-react";
type Input=Omit<ClinicalAssessmentInput,"results">;
export const V4_REFS={
  EASL26:"https://doi.org/10.1016/j.jhep.2026.08.028",
  EASL24:"https://pmc.ncbi.nlm.nih.gov/articles/PMC11299976/",
  JSH:"https://www.jsh.or.jp/medical/news/archive.php?id=1253&type=news-info",
  AGA:"https://pubmed.ncbi.nlm.nih.gov/41812830/",
  METALD:"https://pubmed.ncbi.nlm.nih.gov/42776095/",
  ADA:"https://doi.org/10.2337/dc27-S006",
  BP:"https://www.nice.org.uk/guidance/ng253",
  HCC:"https://pmc.ncbi.nlm.nih.gov/articles/PMC10663390/",
  CIRR:"https://www.aasld.org/liver-fellow-network/core-series/back-basics/back-basics-outpatient-management-cirrhosis",
  AASLD:"https://pmc.ncbi.nlm.nih.gov/articles/PMC10735173/"
} as const;
export type GuidelineProfile="easl"|"jsh";
export type WaistProfile="european"|"south-asian-chinese"|"japanese"|"unspecified";
export const positive=(x:unknown,max=Infinity): x is number=>typeof x==="number"&&Number.isFinite(x)&&x>0&&x<=max;
export function thresholds(i:Input){
  const male=i.sex==="male", j=i.guidelineProfile==="jsh";
  // A legacy generic Asian field is retained as a provisional screen, not proof of ancestry.
  // V4 UI explicitly defaults waist population to unspecified, and never assigns a Japanese profile by ethnicity.
  const population=i.waistProfile??(i.ethnicity==="caucasian"?"european":i.ethnicity==="asian"?"south-asian-chinese":"unspecified");
  const w=j?(male?94:80):population==="european"?(male?94:80):population==="south-asian-chinese"?(male?90:80):population==="japanese"?(male?85:90):null;
  const asian=i.ethnicity==="asian"||population==="south-asian-chinese"||population==="japanese"||j;
  return {profile:j?"JSGE/JSH 2026":"EASL 2024 / EASL MASH therapy 2026",reference:j?V4_REFS.JSH:V4_REFS.EASL24,bmi:asian?23:25,waist:w,waistPositive:w!=null&&positive(i.waistCircumferenceCm,300)&&(j?i.waistCircumferenceCm>w:i.waistCircumferenceCm>=w),hdl:j?(male?40:50)/38.67:(male?1.0:1.3),tg:j?150/88.57:1.7,glucose:j?100/18.018:5.6,ogtt:j?140/18.018:7.8,legacyPopulation:i.waistProfile==null&&i.ethnicity==="asian",population};
}
// A conservative synthetic triage policy, not validated general emergency criteria.
export function acuteVitals(i:Input):{id:string;message:string;ref:string}[]{
  const out:{id:string;message:string;ref:string}[]=[];
  const gl=[i.labValues.fastingGlucose,i.currentGlucoseMmolL].filter((x):x is number=>positive(x,100));
  if(gl.some(x=>x<3.9)) out.push({id:"RF10",message:gl.some(x=>x<3)?"Marked hypoglycemia (<3.0 mmol/L): immediate assessment and treatment under an acute-care protocol.":"Hypoglycemia (<3.9 mmol/L): immediate action and review; no routine liver pathway.",ref:V4_REFS.ADA});
  if(gl.some(x=>x>=16.7)) out.push({id:"RF11",message:"Marked hyperglycemia (prototype escalation at 16.7 mmol/L): prompt assessment for dehydration, ketones and possible metabolic crisis; emergency assessment if symptomatic/unwell. Glucose alone does not diagnose DKA or HHS.",ref:V4_REFS.ADA});
  if(positive(i.systolicBP,300)&&i.systolicBP<=90) out.push({id:"RF12",message:"Marked hypotension: prompt assessment of symptoms, perfusion, repeat BP and acute causes; emergency assessment if shock or acutely unwell. Prototype safety trigger.",ref:V4_REFS.BP});
  if((positive(i.systolicBP,300)&&i.systolicBP>=180)||(positive(i.diastolicBP,200)&&i.diastolicBP>=120)) out.push({id:"RF13",message:"Markedly elevated BP: repeat measurement and prompt assessment for acute organ injury; emergency assessment if symptomatic. Prototype trigger, not a diagnosis of hypertensive emergency.",ref:V4_REFS.BP});
  return out;
}
export function chronicScoresAllowed(i:Input):boolean{
  const q=i.safetyReview??{},l=i.labValues;
  return i.age>=18&&i.acuteIllness===false&&q.pregnancy!==true&&!i.confirmedAlcoholHepatitis&&![q.bleeding,q.confusion,q.jaundice,q.ascites,q.kidneyConcern].includes(true)&&!(positive(l.ast)&&l.ast>=500)&&!(positive(l.alt)&&l.alt>=500)&&acuteVitals(i).length===0;
}
export function nitReview(i:Input,r:AssessmentResults){
  const im=i.imagingResults, k=im.transientElastographyKpa, m=im.mreKpa, e=im.elfScore;
  const vk=im.reliableVcte===true&&positive(k,75)&&chronicScoresAllowed(i)?k:null;
  const mk=im.reliableMre===true&&positive(m,30)&&chronicScoresAllowed(i)?m:null;
  const ek=im.reliableElf===true&&positive(e,30)&&chronicScoresAllowed(i)?e:null;
  const high=(vk!=null&&vk>20)||(mk!=null&&mk>5)||(ek!=null&&ek>11.3);
  const target=(vk!=null&&vk>=10&&vk<=20)||(mk!=null&&mk>=3.1&&mk<=5)||(ek!=null&&ek>=9.8&&ek<=11.3);
  const highUnreviewed=(positive(k,75)&&k>=12&&vk==null)||(positive(m,30)&&m>=3.1&&mk==null)||(positive(e,30)&&e>=9.8&&ek==null);
  const lowTest=(vk!=null&&vk<8)||(mk!=null&&mk<2.5)||(ek!=null&&ek<7.7);
  const biopsyLow=r.fibrosisStage==="F0"||r.fibrosisStage==="F1";
  const biopsySignificant=r.fibrosisStage==="F2"||r.fibrosisStage==="F3";
  const discordant=(biopsyLow&&(target||high||highUnreviewed))||(biopsySignificant&&(lowTest||high||highUnreviewed))||((target||high)&&lowTest);
  const suspectedCirrhosis=!!(high||highUnreviewed||i.confirmedCirrhosis||i.confirmedAdvancedLiverDisease||r.hasCirchosis||(positive(i.labValues.plateletCount)&&i.labValues.plateletCount<150)||i.cirrhosisExcluded===false);
  return {target,high,highUnreviewed,discordant,suspectedCirrhosis,hasReviewedNIT:vk!=null||mk!=null||ek!=null};
}
''')
p=root/(A+'lib/masldAlgorithm.ts')
s=p.read_text()
s='import { thresholds, chronicScoresAllowed, nitReview, type GuidelineProfile, type WaistProfile } from "./v4-context";\n'+s
s=s.replace('  safetyReview?: Review;', '''  safetyReview?: Review;
  firstName?: string;
  lastName?: string;
  guidelineProfile?: GuidelineProfile;
  waistProfile?: WaistProfile;
  currentGlucoseMmolL?: number | null;
  confirmedCirrhosis?: boolean;
  cirrhosisExcluded?: boolean | null;
  nitConfirmed?: boolean;
''')
s=s.replace('capDbM?: number | null; reliableVcte?: boolean','capDbM?: number | null; reliableVcte?: boolean; mreKpa?: number | null; elfScore?: number | null; reliableMre?: boolean; reliableElf?: boolean')
s=s.replace('3.0.0-research-preview','4.0.0-research-preview')
start=s.index('  const isAsian =')
end=s.index('  const activeDrugs',start)
s=s[:start]+'''  const criteria=thresholds(input);
  const overweightBMI=criteria.bmi;
  const chronicAllowed=chronicScoresAllowed(input);

'''+s[end:]
s=s.replace('  const waistCutoff = ethnicity === "caucasian" ? (isMale ? 94 : 80) : null;\n','')
s=s.replace('(waistCutoff != null && validPositive(waistCircumferenceCm,300) && waistCircumferenceCm >= waistCutoff)','criteria.waistPositive')
s=s.replace('labValues.fastingGlucose>=5.6','labValues.fastingGlucose>=criteria.glucose').replace('input.ogtt2h>=7.8','input.ogtt2h>=criteria.ogtt').replace('labValues.triglycerides>=1.7','labValues.triglycerides>=criteria.tg').replace('labValues.hdlCholesterol<=(isMale?1.0:1.3)','labValues.hdlCholesterol<=criteria.hdl')
s=s.replace('if (age >= 35 && input.acuteIllness === false &&','if (age >= 35 && chronicAllowed &&')
s=s.replace('const kpa = !isPediatric && input.acuteIllness === false &&','const kpa = chronicAllowed &&')
s=s.replace('if (!isPediatric && isMetabolicSLD && input.acuteIllness === false &&','if (chronicAllowed && isMetabolicSLD &&')
s=s.replace('let hasCirchosis = false;','let hasCirchosis = input.confirmedCirrhosis === true;')
s=s.replace('if (histologyStage === 4) hasCirchosis = true;','if (histologyStage === 4) hasCirchosis = true;')
s=s.replace('const isAldSpectrum = sldClassification === AssessmentResultsSldClassification.ALD || sldClassification === AssessmentResultsSldClassification.MetALD;','')
s=s.replace('!isPediatric && input.confirmedAlcoholHepatitis === true','!isPediatric && input.safetyReview?.pregnancy!==true && input.confirmedAlcoholHepatitis === true').replace('!isPediatric && (input.confirmedAdvancedLiverDisease','!isPediatric && input.safetyReview?.pregnancy!==true && (input.confirmedAdvancedLiverDisease')
s=s.replace('  if (invalidFields(input).length) {\n    result.fib4Score','  const nit=nitReview(input,result);\n  if(nit.target||nit.high||hasCirchosis) result.hasSignificantFibrosis=true;\n  if (invalidFields(input).length) {\n    result.fib4Score')
p.write_text(s)
p=root/(A+'lib/clinical-safety.ts')
s=p.read_text()
s='import { V4_REFS, acuteVitals, chronicScoresAllowed, nitReview, thresholds } from "./v4-context";\n'+s
s=s.replace('["OGTT",i.ogtt2h,100]]','["OGTT",i.ogtt2h,100],["current glucose",i.currentGlucoseMmolL,100],["MRE",i.imagingResults.mreKpa,30],["ELF",i.imagingResults.elfScore,30]]')
s=s.replace('  const q=i.safetyReview ?? {}, l=i.labValues;','  const q=i.safetyReview ?? {}, l=i.labValues, nit=nitReview(i,r), criteria=thresholds(i);')
s=s.replace('  if(i.confirmedAdvancedLiverDisease===true || r.hasCirchosis) add(urgent,"RF05","Established advanced liver disease or F4: prioritize specialist review even without MELD.",REFS.EASL);','''  if(i.confirmedAdvancedLiverDisease===true && !r.hasCirchosis && [l.bilirubin,l.inr,l.albumin,l.creatinine,l.sodiumMmolL].some(x=>!validPositive(x))) add(urgent,"RF05","Established advanced liver disease with incomplete severity assessment: prioritize prompt specialist review.",REFS.EASL);
  else if(i.confirmedAdvancedLiverDisease===true || r.hasCirchosis) add(review,"CIR01","Established advanced disease: timely planned hepatology review if stable; assess prior decompensation. Not an emergency solely because of F4.",V4_REFS.CIRR);
  for(const item of acuteVitals(i)) add(urgent,item.id,item.message,item.ref);
  if(!chronicScoresAllowed(i)) add(review,"FIB03","Chronic fibrosis indices withheld outside their research scope or when an acute abnormality could confound them.",REFS.AASLD);
  if(nit.discordant) add(review,"FIB04","Discordant biopsy/noninvasive results: check timing, quality, inflammation, congestion and alternate tests with specialist before any MASH-directed drug decision.",V4_REFS.EASL26);
  if(nit.suspectedCirrhosis) add(review,"FIB05","Possible or established cirrhosis/portal hypertension: resolve staging before MASH-directed treatment; stiffness alone is not a diagnosis.",V4_REFS.EASL26);
  if(nit.target&&!nit.suspectedCirrhosis&&!nit.discordant&&!r.hasMASH) add(review,"FIB06","Noninvasive treatment assessment: confirm reliable fibrosis evidence with repeat or independent NIT and exclude cirrhosis and other etiologies; specialist review, not drug eligibility.",V4_REFS.EASL26);
  if(criteria.legacyPopulation) add(review,"DX02","Legacy generic Asian waist screening assumption (90/80 cm). Select verified population; Japanese and other populations differ.",criteria.reference);
  if(criteria.waist==null&&i.waistCircumferenceCm!=null&&metabolicCount===0) add(review,"DX03","Population-specific waist threshold not established; verify appropriate local criteria rather than assuming a negative metabolic domain.",criteria.reference);
  if(i.guidelineProfile==="jsh"&&i.waistProfile&&i.waistProfile!=="japanese"&&i.waistProfile!=="unspecified") add(review,"DX04","Japanese national criteria selected for a different population; verify applicability.",criteria.reference);''')
s=s.replace('  const invalid=invalidFields(i);','''  const invalid=invalidFields(i);
  if(i.systolicBP==null||i.diastolicBP==null||(!validPositive(l.fastingGlucose)&&!validPositive(i.currentGlucoseMmolL))) add(review,"DQ04","Current BP or glucose data unavailable; cannot exclude acute vital/metabolic abnormalities in this limited screen.",V4_REFS.ADA);''')
# keep low FIB4 classification but not routine when missing essential vitals. A prior test fixture lacks them; update fixture, not the assertion.
s=s.replace('  const reasons=[...emergency,...urgent,...review];','''  const reasons=[...emergency,...urgent,...review];
  const followup:string[]=[];
  if(i.age>=18&&q.pregnancy!==true&&(r.sldClassification==="MetALD"||r.sldClassification==="ALD"||q.historicalAlcohol===true||i.alcoholGramsPerDay>0)){
    followup.push("[ALC01] Review current and past alcohol in g/week and over at least 3 months, binge patterns and AUDIT-C/AUD. Counsel alcohol cessation/abstinence; in advanced fibrosis/cirrhosis abstinence is particularly important. If dependence or withdrawal risk, arrange medically supervised cessation and addiction/hepatology support; do not advise abrupt unsupervised withdrawal. "+V4_REFS.METALD);
    followup.push("[ALC02] Assess withdrawal risk, behavioral support and appropriate AUD pharmacotherapy with qualified clinician; check hepatic/renal function and interactions. "+V4_REFS.METALD);
  }
  if(r.hasCirchosis&&i.age>=18&&q.pregnancy!==true){
    followup.push("[CIR02] After acute issues are addressed, assess HCC surveillance eligibility: ultrasound plus AFP every 6 months per AASLD for eligible cirrhosis; no routine surveillance when Child-Pugh C unless transplant candidate, or when life-limiting illness precludes benefit. If ultrasound inadequate, specialist selects alternative imaging. "+V4_REFS.HCC);
    followup.push("[CIR03] Evaluate compensated vs prior/current decompensation, portal hypertension and varices, vaccination, nutrition/sarcopenia, bone health and transplant referral when indicated. No automated NSBB/diuretic prescribing. "+V4_REFS.CIRR);
  }
  if(urgencyLevel==="routine"){
    const metabolic=r.sldClassification==="MASLD"||r.sldClassification==="MASH";
    if(metabolic) followup.push("[FU01] After clinician confirmation of low fibrosis risk: "+(i.cardiometabolicFactors.hasT2Diabetes||i.cardiometabolicFactors.hasPrediabetes||metabolicCount>=2?"repeat FIB-4 in 1–2 years":"repeat FIB-4 in 2–3 years")+" (AASLD risk-based interval; EASL 1–3 years). Earlier if clinical change. "+REFS.AASLD);
    else followup.push("[FU02] Follow underlying metabolic/other clinical indications; no automatic MASLD-specific surveillance without documented disease. "+V4_REFS.AGA);
  } else if(urgencyLevel==="moderate"&&!r.hasCirchosis) followup.push("[FU03] Resolve indeterminate or discordant findings and complete secondary testing promptly through clinician; do not defer to a routine interval. "+V4_REFS.AGA);
''')
s=s.replace('summary:"V3 research preview — provisional classification "+r.sldClassification+"; "+metabolicCount+"/5 documented metabolic domains. "','summary:"V4 research preview — provisional classification "+r.sldClassification+"; "+metabolicCount+"/5 documented metabolic domains. Profile: "+criteria.profile+"; "+criteria.reference+". "')
s=s.replace('monitoringPlan:[action,...reasons,...(urgencyLevel==="routine"?["Clinician to set reassessment interval based on metabolic risk, history and local guidance. "+REFS.AASLD]:[])]','monitoringPlan:[action,...reasons,...followup]')
p.write_text(s)
p=root/(A+'lib/pharmacotherapy.ts')
s=p.read_text()
s='import { V4_REFS, nitReview, chronicScoresAllowed } from "./v4-context";\n'+s
s=s.replace('  const out=["[RX00]','  const nit=nitReview(i,r);\n  const out=["[RX00]')
s=s.replace('if(plan.urgencyLevel==="urgent"||','if(plan.urgencyLevel==="urgent"||!chronicScoresAllowed(i)||')
s=s.replace('  if(r.hasMASH && (r.fibrosisStage==="F2"||r.fibrosisStage==="F3")){','''  const metabolic=r.sldClassification==="MASLD"||r.sldClassification==="MASH";
  const biopsyPath=r.hasMASH&&(r.fibrosisStage==="F2"||r.fibrosisStage==="F3");
  const nitPath=metabolic&&nit.target&&!nit.discordant&&!nit.suspectedCirrhosis&&i.nitConfirmed===true&&i.cirrhosisExcluded===true;
  const safeMASH=!nit.suspectedCirrhosis&&!nit.discordant;
  if(metabolic&&!safeMASH) out.push("[RX08] MASH-targeted drug discussion withheld pending exclusion of cirrhosis and resolution of discordant tests. "+V4_REFS.EASL26);
  else if(metabolic&&nit.target&&!biopsyPath) out.push("[RX09] Noninvasive treatment assessment (EASL 2026): reliable VCTE 10–20 kPa, MRE 3.1–5.0 kPa or ELF 9.8–11.3 may support specialist candidate evaluation; confirm repeat/independent evidence and exclude cirrhosis, other causes and contraindications. "+(nitPath?"Confirmation fields documented; independent specialist assessment still required.":"Confirmation and cirrhosis-exclusion fields incomplete; no candidate determination.")+" "+V4_REFS.EASL26);
  if(safeMASH&&(biopsyPath||nitPath)){''')
s=s.replace('  }\n  if(r.sldClassification==="MASLD"||r.sldClassification==="MASH"){','''    out.push("[RX10] Before either MASH therapy: independent staging and cirrhosis exclusion; confirm local approval, complete comorbidities, alcohol history, drug reconciliation, hepatic/renal tests and patient preference. EASL 2026: metabolic/CV profile, obesity/T2D, tolerability and current GLP-1 use inform choice; no automatic selection or combination. "+V4_REFS.EASL26);
    out.push("[RX11] Resmetirom monitoring discussion: baseline thyroid function, lipids, liver tests and interacting medications; clinician review adverse events and liver tests at months 3, 6, 12, then typically every 6 months as appropriate. Thyroid history or replacement: every 3 months in year one, then annually if stable. "+V4_REFS.EASL26);
    out.push("[RX12] Semaglutide monitoring discussion: tolerability at each titration, GI/gallbladder/pancreatic symptoms, renal status with volume depletion, glycemia/retinopathy risk; assess nutrition, activity and muscle strength/mass at baseline and approximately every 6 months. "+V4_REFS.EASL26);
    out.push("[RX13] Reassess liver fibrosis NIT trends and metabolic outcomes longitudinally (e.g. at 12 months), adverse events and adherence; no validated standalone response biomarker or automated stop/continue decision. "+V4_REFS.EASL26);
  }
  if(metabolic){''')
p.write_text(s)
# UI: optional synthetic names, profile, additional NITs and current glucose, and explicit clinical review fields.
W=A+'pages/assessment-wizard.tsx'
edit(W,'  patientName: "",','  patientName: "",\n  firstName: "",\n  lastName: "",\n  guidelineProfile: "easl",\n  waistProfile: "unspecified",\n  currentGlucoseMmolL: null,\n  confirmedCirrhosis: false,\n  cirrhosisExcluded: null,\n  nitConfirmed: false,')
edit(W,'    capDbM: null,','    capDbM: null,\n    mreKpa: null,\n    elfScore: null,\n    reliableMre: false,\n    reliableElf: false,')
edit(W,'<p className="text-sm sm:col-span-2 text-muted-foreground">A synthetic record ID is assigned automatically. Adult research preview only; do not enter identifiable patient data.</p>','''<p className="text-sm sm:col-span-2 text-muted-foreground">Synthetic research chart only. Optional fictional first and last names are held in memory; do not enter real names or identifiers. A separate random case ID is assigned. PDF uses a Latin-script alias or the case ID.</p>
                <div className="space-y-2"><Label htmlFor="firstName">First name (fictional)</Label><Input id="firstName" autoComplete="off" maxLength={40} placeholder="e.g. Alex" value={data.firstName??""} onChange={e=>updateData({firstName:e.target.value})}/></div>
                <div className="space-y-2"><Label htmlFor="lastName">Last name (fictional)</Label><Input id="lastName" autoComplete="off" maxLength={40} placeholder="e.g. Demo" value={data.lastName??""} onChange={e=>updateData({lastName:e.target.value})}/></div>
                <div className="space-y-2"><Label htmlFor="guidelineProfile">Regional criteria profile</Label><select id="guidelineProfile" className="block w-full rounded border bg-background p-2 text-sm" value={data.guidelineProfile??"easl"} onChange={e=>updateData({guidelineProfile:e.target.value==="jsh"?"jsh":"easl"})}><option value="easl">EASL 2024 / 2026 therapy guidance (default)</option><option value="jsh">JSGE/JSH 2026 (Japan)</option></select></div>
                <div className="space-y-2"><Label htmlFor="waistProfile">Waist population (EASL criteria)</Label><select id="waistProfile" className="block w-full rounded border bg-background p-2 text-sm" value={data.waistProfile??"unspecified"} onChange={e=>updateData({waistProfile:e.target.value as WizardData["waistProfile"]})}><option value="unspecified">Unknown / other — local threshold not established</option><option value="european">European: 94 / 80 cm</option><option value="south-asian-chinese">South Asian / Chinese: 90 / 80 cm</option><option value="japanese">Japanese (EASL table): 85 / 90 cm</option></select><p className="text-xs text-muted-foreground">Japanese national profile instead uses &gt;94 / &gt;80 cm. Do not equate ethnicity with country or assume Iranian thresholds. This does not select a drug regulatory jurisdiction.</p></div>''')
edit(W,'Asian BMI screening defaults — overweight ≥23 kg/m², obesity ≥27.5 kg/m²; waist defaults ≥90 cm (men), ≥80 cm (women). Country-specific cutoffs may differ; verify clinically.','Asian BMI screening: ≥23 kg/m². Choose the appropriate waist population above; no universal Asian waist threshold.')
edit(W,'BMI ≥23 kg/m² (Asian) or ≥25 (non-Asian); waist ≥90 cm Asian men / ≥94 cm non-Asian men / ≥80 cm women','BMI and waist thresholds depend on selected profile and verified population; use clinician-documented criteria.')
edit(W,'The source guideline is Japanese; thresholds and approvals can vary by country.','Selected regional diagnostic profile is shown in Patient Info. Therapy guidance and local drug approvals are separate.')
edit(W,'["ogtt2h","2-hour OGTT (mmol/L)"]]','["ogtt2h","2-hour OGTT (mmol/L)"],["currentGlucoseMmolL","Current measured glucose (mmol/L)"]]')
edit(W,'<p className="text-sm">Unknown is not negative. Active bleeding or new altered consciousness would require immediate emergency assessment; do not wait for this tool. No automated prescribing.</p>','<p className="text-sm">Unknown is not negative. Active bleeding, new altered consciousness, marked glucose or BP abnormalities may require immediate assessment; do not wait for this tool. No automated prescribing.</p>')
edit(W,'<Label>Dialysis ≥2 times','<div className="flex items-start gap-2"><Checkbox id="confirmedCirrhosis" checked={!!data.confirmedCirrhosis} onCheckedChange={v=>updateData({confirmedCirrhosis:v===true})}/><Label htmlFor="confirmedCirrhosis">Cirrhosis independently established (not simply elevated stiffness)</Label></div><Label>Dialysis ≥2 times')
edit(W,'<p className="text-xs text-muted-foreground">2026 thresholds: ≥8 kPa suggests ≥F2; for ≥F3, 8 kPa is a proposed rule-out and 12 kPa a proposed rule-in. Stiffness alone does not diagnose cirrhosis.</p>','<p className="text-xs text-muted-foreground">8 and 12 kPa are risk-stratification thresholds, not exact fibrosis stages. EASL 2026 treatment assessment uses different NIT ranges, confirmation and exclusion of cirrhosis.</p>')
edit(W,'<div className="space-y-2">\n                    <Label htmlFor="steatosisGrade">','''<div className="space-y-2"><Label htmlFor="mreKpa">MRE liver stiffness (kPa)</Label><Input id="mreKpa" type="number" step="0.1" value={data.imagingResults.mreKpa??""} onChange={e=>updateImg("mreKpa",e.target.value?Number(e.target.value):null)}/><div className="flex gap-2"><Checkbox id="mreQuality" checked={!!data.imagingResults.reliableMre} onCheckedChange={v=>updateImg("reliableMre",v===true)}/><Label htmlFor="mreQuality">MRE quality/context verified</Label></div></div>
                  <div className="space-y-2"><Label htmlFor="elfScore">ELF score</Label><Input id="elfScore" type="number" step="0.1" value={data.imagingResults.elfScore??""} onChange={e=>updateImg("elfScore",e.target.value?Number(e.target.value):null)}/><div className="flex gap-2"><Checkbox id="elfQuality" checked={!!data.imagingResults.reliableElf} onCheckedChange={v=>updateImg("reliableElf",v===true)}/><Label htmlFor="elfQuality">ELF assay/context verified</Label></div></div>
                  <div className="sm:col-span-2 space-y-3 rounded border p-3"><h3 className="font-medium">EASL 2026 specialist treatment workup</h3><div className="flex gap-2 items-start"><Checkbox id="nitConfirmed" checked={!!data.nitConfirmed} onCheckedChange={v=>updateData({nitConfirmed:v===true})}/><Label htmlFor="nitConfirmed">Repeat or independent NIT confirmation reviewed by clinician</Label></div><Label htmlFor="cirrhosisExcluded">Cirrhosis independently excluded?</Label><select id="cirrhosisExcluded" className="block w-full rounded border bg-background p-2 text-sm" value={data.cirrhosisExcluded==null?"unknown":data.cirrhosisExcluded?"yes":"no"} onChange={e=>updateData({cirrhosisExcluded:e.target.value==="unknown"?null:e.target.value==="yes"})}><option value="unknown">Unknown / not reviewed</option><option value="yes">Yes, clinician reviewed clinical/lab/imaging evidence</option><option value="no">No / possible cirrhosis</option></select><p className="text-xs text-muted-foreground">No automatic treatment eligibility, medication initiation or dosing.</p></div>
                  <div className="space-y-2">
                    <Label htmlFor="steatosisGrade">''')
# names displayed using patientName as synthetic alias, unique caseCode separately, no names in filenames
L=A+'lib/local-assessments.ts'
edit(L,'  algorithmVersion: string;','  algorithmVersion: string;\n  caseCode?: string;\n  firstName?: string;\n  lastName?: string;\n  guidelineProfile?: ClinicalAssessmentInput["guidelineProfile"];\n  waistProfile?: ClinicalAssessmentInput["waistProfile"];')
edit(L,'  const assessment: LocalAssessment = {','''  const caseCode = "Case-"+crypto.randomUUID().slice(0,8);
  const cleanAlias=(value:string|undefined)=>(value??"").replace(/[\\u0000-\\u001f\\u007f]/g,"").trim().slice(0,40);
  const firstName=cleanAlias(data.firstName),lastName=cleanAlias(data.lastName);
  const alias=[firstName,lastName].filter(Boolean).join(" ");
  const assessment: LocalAssessment = {''')
edit(L,'    patientName: \x60Case-\x24{crypto.randomUUID().slice(0, 8)}\x60,','    caseCode,\n    firstName,lastName,\n    patientName: alias ? alias+" ("+caseCode+")" : caseCode,')
P=A+'lib/assessment-report-pdf.ts'
edit(P,'function drawHeader(','function printableCase(assessment: Assessment): string {\n  const a=assessment as LocalAssessment;\n  return /^[\\x20-\\x7e]+$/.test(a.patientName)&&a.patientName.length<=65?a.patientName:(a.caseCode??"Case-"+a.id);\n}\n\nfunction drawHeader(')
p=root/P;s=p.read_text().replace('\x24{assessment.patientName}','\x24{printableCase(assessment)}')
start=s.index('  const safeName = assessment.patientName')
end=s.index('  createAssessmentPdf',start)
s=s[:start]+'  const safeName = assessment.caseCode ?? String(assessment.id);\n'+s[end:]
s=s.replace('V3 research decision rationale','V4 research decision rationale').replace('Source: JSGE/JSH MASLD guideline, J Gastroenterol. 2026;61:693-710. doi:10.1007/s00535-026-02408-2.','V4 | See rule-linked sources, profile and safety rationale in care plan.')
p.write_text(s)
edit(A+'components/layout.tsx','V3 uses temporary in-memory synthetic cases; refresh or close the tab to discard them. No clinical use, no identifying information.','V4 uses temporary in-memory synthetic cases; refresh or close the tab to discard them. Fictional first/last names only; never enter real identifiers. No clinical use.')
edit(A+'components/layout.tsx','MASLD Clinical Assessment</span>','MASLD V4 Research Preview</span>')
edit(A+'components/layout.tsx',' · <a className="underline" href="https://pmc.ncbi.nlm.nih.gov/articles/PMC7066580/"',' · <a className="underline" href="https://doi.org/10.1016/j.jhep.2026.08.028" target="_blank" rel="noreferrer">EASL 2026 therapy</a> · <a className="underline" href="https://pubmed.ncbi.nlm.nih.gov/41812830/" target="_blank" rel="noreferrer">AGA 2026 pathway</a> · <a className="underline" href="https://pmc.ncbi.nlm.nih.gov/articles/PMC7066580/"')
edit(A+'pages/home.tsx','Clear all temporary V3 cases','Clear all temporary V4 cases')
edit(A+'pages/assessment-results.tsx','V3 decision rationale','V4 decision rationale')
# Restore old tests' intended complete data fixture (only a test fixture change, not expected outcomes).
edit('tests/clinical.test.cjs','const safeBase={safetyReview:reviewed,labValues:{bilirubin:12,inr:1,albumin:40,creatinine:85}};','const safeBase={safetyReview:reviewed,systolicBP:118,diastolicBP:75,labValues:{bilirubin:12,inr:1,albumin:40,creatinine:85,fastingGlucose:5}};')
# Ensure V3 source metadata and reports are not confused with V4.
p=root/'artifacts/masld-assessment/index.html'
s=p.read_text().replace('<title>MASLD Clinical Assessment</title>','<title>MASLD V4 Research Preview</title>')
p.write_text(s)
write('V4-CLINICAL-SAFETY.md','''# MASLD V4 — Guideline & Safety Research Preview
**Synthetic cases only. Not clinically validated, not a diagnostic or prescribing device.** Optional first/last names are fictional aliases only, held in tab memory; no patient identifiers, no new localStorage, no upload. Printed/downloaded files persist; PDF falls back to case ID for non-Latin or long names. Same origin does not isolate old versions' browser storage. No security certification or penetration test.

## Traceability and design choices
- RF10–11: ADA Standards of Care 2027, chapter 6, https://doi.org/10.2337/dc27-S006 (published Dec 2026). Low glucose <3.9 mmol/L warrants action; <3.0 is level 2. Hyperglycemia at >=16.7 is deliberately conservative prototype escalation, not a DKA/HHS diagnostic threshold; evaluate context, ketones, dehydration, acute symptoms. RF12/13: markedly low/high BP triggers clinician assessment; not validated general-purpose triage. NICE NG253 https://www.nice.org.uk/guidance/ng253 uses SBP <=90 in suspected sepsis, not as a universal diagnosis.
- FIB03: withhold chronic FIB-4/FAST/VCTE interpretation in acute/scope concerns per AASLD 2023 https://pmc.ncbi.nlm.nih.gov/articles/PMC10735173/ and conservative prototype policy; MELD/mDF remain separately indicated severity calculations. Pregnancy restricted. 
- DX02–04: EASL 2024 Table 3 https://pmc.ncbi.nlm.nih.gov/articles/PMC11299976/ vs Japanese 2026 national notice https://www.jsh.or.jp/medical/news/archive.php?id=1253&type=news-info. Japan >94/>80 waist and 40/50 mg/dL HDL using exact 38.67 conversion; EASL uses 1.0/1.3 mmol/L and population-specific waist. Generic Asian legacy records are provisional 90/80, explicitly flagged, not assumed Japanese. Unknown population on new form: no invented Iranian threshold. Profile is not drug jurisdiction. 
- FIB04–06, RX08–13: EASL-EASD-EASO 2026 https://doi.org/10.1016/j.jhep.2026.08.028. Reliable VCTE 10–20 kPa, MRE 3.1–5 kPa or ELF 9.8–11.3 support *assessment*, not diagnosis or drug authorization. Repeat/independent NIT and clinician exclusion of cirrhosis required before NIT-based drug-specific discussion. Conservative discordance triggers, platelet <150 and upper-range values are safety flags not definitive cirrhosis criteria. Histology F2–3 label education retained, independent staging and exclusion still required; no MASH-directed drug discussion with suspected cirrhosis. No dosing, initiation, switching, discontinuation, comprehensive drug-interaction engine or local approval assumption. Review baseline and ongoing liver tests, thyroid/lipids for resmetirom, nutrition/strength and metabolic/GI risks for semaglutide; response markers are not validated standalone stop rules.
- ALC01–02: AGA MetALD 2026 https://pubmed.ncbi.nlm.nih.gov/42776095/ ; quantify g/week, historical patterns and AUD; supervised withdrawal if risk; combined behavioral/pharmacologic specialist treatment, no automated medication.
- CIR01–03: stable cirrhosis requires planned hepatology review, acute decompensation has precedence. HCC surveillance ultrasound + AFP every 6 months for eligible cirrhosis; Child-Pugh C exception transplant candidate, life-limiting illness exception. AASLD https://pmc.ncbi.nlm.nih.gov/articles/PMC10663390/ ; outpatient care https://www.aasld.org/liver-fellow-network/core-series/back-basics/back-basics-outpatient-management-cirrhosis .
- FU01–03: AASLD 2023 risk-based repeat FIB-4 1–2 years for prediabetes/T2D or >=2 metabolic domains; 2–3 years lower risk, after clinician confirmation. EASL 2024 1–3 years, AGA pathway 2026 https://pubmed.ncbi.nlm.nih.gov/41812830/. No routine follow-up with unresolved risk or missing BP/glucose.
- All numeric escalation rules and test oracles require independent clinical review. V3 161 tests plus original 100-case regression (C015 explicitly uses unspecified Asian data with a Japanese-only expectation, preserved rather than silently relabeling), and new challenge set. These are synthetic software tests, not clinical sensitivity/specificity, not independent human expert validation. No real data. Validation protocol remains draft.
''')
write('V4-README.md','''# MASLD V4
Build isolated at /clinical-v4/ with hash routing. Clinical safety and guideline update, optional fictional first/last name in temporary chart, population profiles, MRE/ELF and confirmation, cirrhosis, alcohol and follow-up modules. Run pnpm install --frozen-lockfile, pnpm run test:clinical, pnpm run typecheck:clinical, pnpm run typecheck:libs and pnpm --filter @workspace/masld-assessment run typecheck. Build PORT=5173 BASE_PATH=/clinical-v4/ pnpm --filter @workspace/masld-assessment run build. See V4-CLINICAL-SAFETY.md and VALIDATION-PROTOCOL-DRAFT.md. Not for patient care.
''')
print("V4 patch applied")
