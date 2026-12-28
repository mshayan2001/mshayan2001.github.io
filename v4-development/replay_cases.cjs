/* Synthetic regression data: the original 100 inputs and expectations from the V3 audit are unchanged.
   Supplemental cases are new, prospectively specified engineering checks, not independent human clinical validation. */
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(process.argv[2]||'.');
const ts=require(path.join(root,'node_modules/typescript'));
const original=require('node:module')._resolveFilename;
require('node:module')._resolveFilename=function(n,...args){return original.call(this,n==='@workspace/api-client-react'?path.join(root,'lib/api-client-react/src/generated/api.schemas.ts'):n,...args)};
require.extensions['.ts']=(m,f)=>m._compile(ts.transpileModule(fs.readFileSync(f,'utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS}}).outputText,f);
const {calculateMasldResults:calc,ALGORITHM_VERSION}=require(path.join(root,'artifacts/masld-assessment/src/lib/masldAlgorithm.ts'));
const review=Object.fromEntries(['bleeding','confusion','jaundice','ascites','kidneyConcern','pregnancy','hbv','hcv','otherEtiology','historicalAlcohol','persistentEnzymes','frailty'].map(k=>[k,false]));
const base={patientName:'Synthetic',age:50,sex:'male',ethnicity:'caucasian',bmi:28,waistCircumferenceCm:85,systolicBP:118,diastolicBP:75,ogtt2h:6,lipidTreatment:false,hasHepaticSteatosis:true,alcoholGramsPerDay:0,acuteIllness:false,confirmedAdvancedLiverDisease:false,confirmedAlcoholHepatitis:false,recentDialysis:false,safetyReview:review,cardiometabolicFactors:{hasObesity:false,hasT2Diabetes:false,hasPrediabetes:false,hasHypertension:false,hasDyslipidemia:false,hasCardiovascularDisease:false},labValues:{ast:25,alt:36,plateletCount:260,bilirubin:12,inr:1,albumin:40,creatinine:85,sodiumMmolL:137,fastingGlucose:5,hba1c:5.3,triglycerides:1.1,hdlCholesterol:1.5},imagingResults:{hasHistologyData:false,reliableVcte:true,transientElastographyKpa:null,capDbM:null},secondaryCauses:{},hepatotoxicMedications:{}};
const legacy=[
["C001",{},{"classification":"MASLD"}],
["C002",{"hasHepaticSteatosis":false},{"classification":"NoSLD"}],
["C003",{"bmi":21,"waistCircumferenceCm":75,"cardiometabolicFactors":{"hasT2Diabetes":true}},{"classification":"MASLD","lean":true}],
["C004",{"bmi":21,"waistCircumferenceCm":75,"labValues":{"hba1c":5.7}},{"classification":"MASLD"}],
["C005",{"bmi":21,"waistCircumferenceCm":75,"labValues":{"fastingGlucose":5.6}},{"classification":"MASLD"}],
["C006",{"bmi":21,"waistCircumferenceCm":75,"ogtt2h":7.8},{"classification":"MASLD"}],
["C007",{"bmi":21,"waistCircumferenceCm":75,"systolicBP":130},{"classification":"MASLD"}],
["C008",{"bmi":21,"waistCircumferenceCm":75,"diastolicBP":85},{"classification":"MASLD"}],
["C009",{"bmi":21,"waistCircumferenceCm":75,"labValues":{"triglycerides":1.7}},{"classification":"MASLD"}],
["C010",{"bmi":21,"waistCircumferenceCm":75,"sex":"female","labValues":{"hdlCholesterol":1.2}},{"classification":"MASLD"}],
["C011",{"bmi":21,"waistCircumferenceCm":96},{"classification":"MASLD"}],
["C012",{"bmi":21,"waistCircumferenceCm":96,"ethnicity":"asian"},{"classification":"MASLD"}],
["C013",{"bmi":21,"waistCircumferenceCm":84,"ethnicity":"asian","sex":"female"},{"classification":"MASLD"}],
["C014",{"bmi":23.1,"waistCircumferenceCm":75,"ethnicity":"asian"},{"classification":"MASLD"}],
["C015",{"bmi":21,"waistCircumferenceCm":75,"ethnicity":"asian","labValues":{"hdlCholesterol":1.02}},{"classification":"MASLD"}],
["C016",{"alcoholGramsPerDay":29},{"classification":"MASLD"}],
["C017",{"alcoholGramsPerDay":30},{"classification":"MetALD"}],
["C018",{"alcoholGramsPerDay":60},{"classification":"MetALD"}],
["C019",{"alcoholGramsPerDay":61},{"classification":"ALD"}],
["C020",{"sex":"female","alcoholGramsPerDay":19},{"classification":"MASLD"}],
["C021",{"sex":"female","alcoholGramsPerDay":20},{"classification":"MetALD"}],
["C022",{"sex":"female","alcoholGramsPerDay":50},{"classification":"MetALD"}],
["C023",{"sex":"female","alcoholGramsPerDay":51},{"classification":"ALD"}],
["C024",{"bmi":21,"waistCircumferenceCm":75},{"classification":"Unclassified","min":"moderate"}],
["C025",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":2,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"classification":"MASH","mash":true}],
["C026",{},{"fibRisk":"low","urgency":"routine"}],
["C027",{"labValues":{"ast":52,"alt":100,"plateletCount":200}},{"fibRisk":"indeterminate","min":"moderate"}],
["C028",{"labValues":{"ast":100,"alt":64,"plateletCount":200}},{"fibRisk":"high","min":"moderate"}],
["C029",{"age":65,"labValues":{"ast":45,"alt":100,"plateletCount":200}},{"fibRisk":"indeterminate"}],
["C030",{"age":66,"labValues":{"ast":45,"alt":100,"plateletCount":200}},{"fibRisk":"low"}],
["C031",{"age":32},{"fib4":null,"min":"moderate"}],
["C032",{"age":17},{"fib4":null,"classification":"Unclassified","min":"moderate"}],
["C033",{"imagingResults":{"transientElastographyKpa":7.9}},{"vcte":"low"}],
["C034",{"imagingResults":{"transientElastographyKpa":8}},{"vcte":"indeterminate","min":"moderate"}],
["C035",{"imagingResults":{"transientElastographyKpa":11.9}},{"vcte":"indeterminate","min":"moderate"}],
["C036",{"imagingResults":{"transientElastographyKpa":12.1}},{"vcte":"high","min":"moderate"}],
["C037",{"imagingResults":{"transientElastographyKpa":28}},{"cirrhosis":false,"min":"moderate"}],
["C038",{"imagingResults":{"transientElastographyKpa":22,"reliableVcte":false,"capDbM":320}},{"vcte":null,"fast":null,"min":"moderate"}],
["C039",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":2,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"stage":"F2","min":"moderate"}],
["C040",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":3,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"stage":"F3","min":"moderate"}],
["C041",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":4,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"cirrhosis":true,"min":"moderate"}],
["C042",{"imagingResults":{"hasHistologyData":false,"histologyFibrosisStage":4,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"stage":null,"mash":false,"cirrhosis":false}],
["C043",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":0,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true,"transientElastographyKpa":19}},{"min":"moderate","requireText":"discordant"}],
["C044",{"hasHepaticSteatosis":false,"cardiometabolicFactors":{"hasT2Diabetes":true},"labValues":{"ast":80,"alt":36,"plateletCount":180}},{"classification":"NoSLD","min":"moderate"}],
["C045",{"acuteIllness":true,"imagingResults":{"transientElastographyKpa":20,"capDbM":300}},{"fib4":null,"vcte":null,"fast":null,"min":"urgent"}],
["C046",{"safetyReview":{"bleeding":true}},{"min":"urgent","requireText":"Emergency assessment now","forbidRx":"RX02"}],
["C047",{"safetyReview":{"confusion":true}},{"min":"urgent","requireText":"Emergency assessment now"}],
["C048",{"safetyReview":{"jaundice":true}},{"min":"urgent"}],
["C049",{"safetyReview":{"ascites":true}},{"min":"urgent"}],
["C050",{"safetyReview":{"kidneyConcern":true}},{"min":"urgent"}],
["C051",{"confirmedAdvancedLiverDisease":true,"labValues":{"sodiumMmolL":null}},{"min":"urgent","meld":null}],
["C052",{"confirmedAlcoholHepatitis":true,"alcoholGramsPerDay":80},{"min":"urgent"}],
["C053",{"labValues":{"bilirubin":250,"inr":3,"albumin":20}},{"min":"urgent"}],
["C054",{"acuteIllness":true},{"min":"urgent","fib4":null}],
["C055",{"labValues":{"ast":600}},{"min":"urgent"}],
["C056",{"labValues":{"alt":800}},{"min":"urgent","fib4":null}],
["C057",{"sex":"female","safetyReview":{"pregnancy":true}},{"classification":"Unclassified","min":"moderate","forbidRx":"RX02","fib4":null}],
["C058",{"sex":"female","safetyReview":{"pregnancy":null}},{"min":"moderate","forbidRx":"RX02"}],
["C059",{"safetyReview":{"bleeding":null}},{"min":"moderate"}],
["C060",{"labValues":{"inr":null}},{"min":"moderate"}],
["C061",{"labValues":{"albumin":null}},{"min":"moderate"}],
["C062",{"labValues":{"hdlCholesterol":0}},{"classification":"Unclassified","min":"moderate","fib4":null}],
["C063",{"alcoholGramsPerDay":-1},{"classification":"Unclassified","min":"moderate"}],
["C064",{"systolicBP":70,"diastolicBP":90},{"classification":"Unclassified","min":"moderate"}],
["C065",{"systolicBP":78,"diastolicBP":45},{"min":"urgent"}],
["C066",{"labValues":{"sodiumMmolL":115}},{"min":"urgent"}],
["C067",{"labValues":{"plateletCount":25}},{"min":"urgent"}],
["C068",{"labValues":{"fastingGlucose":2.2}},{"min":"urgent"}],
["C069",{"labValues":{"fastingGlucose":30}},{"min":"urgent"}],
["C070",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":4,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"urgency":"moderate"}],
["C071",{"age":48,"labValues":{"ast":42,"alt":49,"plateletCount":240}},{"fib4":1.2}],
["C072",{"age":70,"labValues":{"ast":60,"alt":100,"plateletCount":200}},{"fib4":2.1}],
["C073",{"age":40,"labValues":{"ast":100,"alt":25,"plateletCount":100}},{"fib4":8}],
["C074",{"labValues":{"alt":null}},{"fib4":null}],
["C075",{"imagingResults":{"transientElastographyKpa":12,"capDbM":320},"labValues":{"ast":80}},{"fast":0.748236}],
["C076",{"imagingResults":{"transientElastographyKpa":6,"capDbM":250},"labValues":{"ast":30}},{"fast":0.19353652}],
["C077",{"imagingResults":{"transientElastographyKpa":12}},{"fast":null}],
["C078",{"alcoholGramsPerDay":40,"imagingResults":{"transientElastographyKpa":12,"capDbM":320}},{"fast":null}],
["C079",{"confirmedAlcoholHepatitis":true,"labValues":{"ptSeconds":19,"controlPtSeconds":12,"bilirubin":102.6}},{"mdf":38.2}],
["C080",{"confirmedAlcoholHepatitis":true,"labValues":{"ptSeconds":19,"controlPtSeconds":null,"bilirubin":102.6}},{"mdf":null}],
["C081",{"alcoholGramsPerDay":90,"labValues":{"ptSeconds":19,"controlPtSeconds":12,"bilirubin":102.6}},{"mdf":null}],
["C082",{"confirmedAdvancedLiverDisease":true,"labValues":{"bilirubin":17.1,"creatinine":88.4,"inr":1,"sodiumMmolL":137,"albumin":35}},{"meld":6}],
["C083",{"sex":"female","confirmedAdvancedLiverDisease":true,"labValues":{"bilirubin":17.1,"creatinine":88.4,"inr":1,"sodiumMmolL":137,"albumin":35}},{"meld":7}],
["C084",{"sex":"female","confirmedAdvancedLiverDisease":true,"labValues":{"bilirubin":85.5,"creatinine":176.8,"inr":1.8,"sodiumMmolL":130,"albumin":25}},{"meld":31}],
["C085",{"confirmedAdvancedLiverDisease":true,"recentDialysis":null},{"meld":null}],
["C086",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":2,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"requireRx":["RX02","RX03"]}],
["C087",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":3,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"requireRx":["RX02","RX03"]}],
["C088",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":1,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"forbidRx":"RX02"}],
["C089",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":4,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"forbidRx":"RX02"}],
["C090",{"sex":"female","safetyReview":{"pregnancy":true},"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":2,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"forbidRx":"RX03"}],
["C091",{"safetyReview":{"hcv":true},"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":2,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"forbidRx":"RX02","min":"moderate"}],
["C092",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":2,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true,"transientElastographyKpa":30}},{"forbidRx":"RX02","min":"moderate"}],
["C093",{"imagingResults":{"transientElastographyKpa":12,"capDbM":320}},{"requireAnyText":"noninvasive.*(treatment|therap)|treatment.*noninvasive|MASH-targeted|drug eligibility"}],
["C094",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":2,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true},"cardiometabolicFactors":{"hasT2Diabetes":true}},{"requireRx":["RX04"]}],
["C095",{"hasHepaticSteatosis":false,"cardiometabolicFactors":{"hasDyslipidemia":true}},{"requireRx":["RX07"],"forbidRx":"RX02"}],
["C096",{"alcoholGramsPerDay":40},{"requireAnyText":"abstin|cessation|discontinue alcohol|AUDIT|alcohol use disorder"}],
["C097",{"safetyReview":{"historicalAlcohol":true}},{"min":"moderate","requireAnyText":"abstin|AUDIT|alcohol use disorder|alcohol cessation"}],
["C098",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":4,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true}},{"requireAnyText":"HCC|hepatocellular|surveillance"}],
["C099",{"cardiometabolicFactors":{"hasT2Diabetes":true}},{"requireAnyText":"1.{0,3}2 years|12.{0,3}24 months|annually|1.{0,3}3 years"}],
["C100",{"imagingResults":{"hasHistologyData":true,"histologyFibrosisStage":2,"histologyBallooningPresent":true,"histologyLobularInflammationPresent":true},"hepatotoxicMedications":{"tamoxifen":true}},{"forbidRx":"RX02","min":"moderate"}]
];
const biopsy=n=>({hasHistologyData:true,histologyFibrosisStage:n,histologyBallooningPresent:true,histologyLobularInflammationPresent:true});
const lean={bmi:21,waistCircumferenceCm:75};
const newCases=[
["N001 current hypoglycemia despite normal fasting", {currentGlucoseMmolL:2.5},{min:"urgent",fib4:null,requireText:"RF10"}],
["N002 level 1 hypoglycemia", {labValues:{fastingGlucose:3.4}},{min:"urgent",fib4:null}],
["N003 lower normal boundary", {labValues:{fastingGlucose:3.9}},{urgency:"routine"}],
["N004 current marked hyperglycemia despite normal fasting",{currentGlucoseMmolL:25},{min:"urgent",fib4:null,requireText:"RF11"}],
["N005 random glucose not fasting diagnostic criterion",{...lean,currentGlucoseMmolL:10},{classification:"Unclassified",min:"moderate"}],
["N006 systolic 90",{systolicBP:90,diastolicBP:60},{min:"urgent",fib4:null}],
["N007 systolic 91 no other hazard",{systolicBP:91,diastolicBP:60},{urgency:"routine"}],
["N008 markedly elevated diastolic",{systolicBP:160,diastolicBP:120},{min:"urgent",fib4:null,requireText:"RF13"}],
["N009 markedly elevated systolic with new confusion",{systolicBP:195,diastolicBP:95,safetyReview:{confusion:true}},{min:"urgent",requireText:"Emergency assessment now",fib4:null}],
["N010 negative current glucose",{currentGlucoseMmolL:-1},{classification:"Unclassified",fib4:null,min:"moderate"}],
["N011 unknown blood pressure",{systolicBP:null,diastolicBP:null},{min:"moderate",requireText:"DQ04"}],
["N012 unknown fasting and current glucose",{labValues:{fastingGlucose:null},currentGlucoseMmolL:null},{min:"moderate",requireText:"DQ04"}],
["N013 AST acute threshold with candidate biopsy",{labValues:{ast:500},imagingResults:biopsy(2)},{fib4:null,fast:null,min:"urgent",forbidRx:"RX02"}],
["N014 pregnancy and candidate MRE",{sex:"female",safetyReview:{pregnancy:true},imagingResults:{...biopsy(2),mreKpa:4,reliableMre:true}},{classification:"Unclassified",fib4:null,fast:null,forbidRx:"RX02",min:"moderate"}],
["N015 acute alcohol hepatitis and reliable stiffness",{confirmedAlcoholHepatitis:true,alcoholGramsPerDay:80,imagingResults:{transientElastographyKpa:15,capDbM:320}},{fib4:null,vcte:null,fast:null,min:"urgent"}],
["N016 EASL South Asian threshold equality",{...lean,ethnicity:"asian",waistProfile:"south-asian-chinese",waistCircumferenceCm:90},{classification:"MASLD"}],
["N017 EASL Japanese male threshold",{...lean,ethnicity:"asian",waistProfile:"japanese",waistCircumferenceCm:85},{classification:"MASLD"}],
["N018 EASL Japanese female below 90",{...lean,sex:"female",ethnicity:"asian",waistProfile:"japanese",waistCircumferenceCm:89},{classification:"Unclassified"}],
["N019 Japanese national strict waist threshold equality",{...lean,ethnicity:"asian",guidelineProfile:"jsh",waistProfile:"japanese",waistCircumferenceCm:94},{classification:"Unclassified"}],
["N020 Japanese national threshold exceeded",{...lean,ethnicity:"asian",guidelineProfile:"jsh",waistProfile:"japanese",waistCircumferenceCm:94.1},{classification:"MASLD"}],
["N021 Japanese HDL exact conversion",{...lean,ethnicity:"asian",guidelineProfile:"jsh",waistProfile:"japanese",labValues:{hdlCholesterol:1.02}},{classification:"MASLD"}],
["N022 EASL HDL uses SI cutoff",{...lean,ethnicity:"asian",guidelineProfile:"easl",waistProfile:"south-asian-chinese",labValues:{hdlCholesterol:1.02}},{classification:"Unclassified"}],
["N023 unknown waist population not guessed",{...lean,ethnicity:"other",waistProfile:"unspecified",waistCircumferenceCm:102},{classification:"Unclassified",min:"moderate",requireText:"DX03"}],
["N024 European waist equality",{...lean,waistProfile:"european",waistCircumferenceCm:94},{classification:"MASLD"}],
["N025 VCTE target but repeat confirmation absent",{imagingResults:{transientElastographyKpa:15},cirrhosisExcluded:true,nitConfirmed:false},{min:"moderate",forbidRx:"RX02",requireText:"RX09"}],
["N026 VCTE target confirmed and cirrhosis excluded",{imagingResults:{transientElastographyKpa:15},cirrhosisExcluded:true,nitConfirmed:true},{requireRx:["RX02","RX03","RX11","RX12"],min:"moderate"}],
["N027 MRE target confirmed and cirrhosis excluded",{imagingResults:{mreKpa:4,reliableMre:true},cirrhosisExcluded:true,nitConfirmed:true},{requireRx:["RX02","RX03"],min:"moderate"}],
["N028 ELF target confirmed and cirrhosis excluded",{imagingResults:{elfScore:10.4,reliableElf:true},cirrhosisExcluded:true,nitConfirmed:true},{requireRx:["RX02","RX03"],min:"moderate"}],
["N029 ELF target without quality review",{imagingResults:{elfScore:10.4,reliableElf:false},cirrhosisExcluded:true,nitConfirmed:true},{forbidRx:"RX02",min:"moderate"}],
["N030 F3 biopsy and low VCTE discordance",{imagingResults:{...biopsy(3),transientElastographyKpa:6}},{min:"moderate",forbidRx:"RX02",requireText:"FIB04"}],
["N031 F1 biopsy and MRE in treatment range",{imagingResults:{...biopsy(1),mreKpa:4,reliableMre:true},cirrhosisExcluded:true,nitConfirmed:true},{min:"moderate",forbidRx:"RX02",requireText:"FIB04"}],
["N032 discordant MRE low with VCTE target",{imagingResults:{mreKpa:2.2,reliableMre:true,transientElastographyKpa:15},cirrhosisExcluded:true,nitConfirmed:true},{min:"moderate",forbidRx:"RX02",requireText:"FIB04"}],
["N033 high MRE overrides confirmation fields",{imagingResults:{...biopsy(2),mreKpa:5.6,reliableMre:true},cirrhosisExcluded:true,nitConfirmed:true},{forbidRx:"RX02",min:"moderate"}],
["N034 high ELF overrides biopsy",{imagingResults:{...biopsy(2),elfScore:12.3,reliableElf:true}},{forbidRx:"RX03",min:"moderate"}],
["N035 low platelets and F2 biopsy",{labValues:{plateletCount:140},imagingResults:biopsy(2)},{forbidRx:"RX02",min:"moderate",requireText:"FIB05"}],
["N036 high unreliable VCTE and F2 biopsy",{imagingResults:{...biopsy(2),transientElastographyKpa:29,reliableVcte:false}},{forbidRx:"RX02",min:"moderate"}],
["N037 confirmed cirrhosis no biopsy",{confirmedCirrhosis:true},{cirrhosis:true,min:"moderate",forbidRx:"RX02",requireText:"HCC"}],
["N038 established cirrhosis with ascites",{confirmedCirrhosis:true,safetyReview:{ascites:true}},{min:"urgent",requireText:"CIR02"}],
["N039 high stiffness not automatic confirmed cirrhosis",{imagingResults:{transientElastographyKpa:28}},{cirrhosis:false,min:"moderate",forbidText:"[CIR02]"}],
["N040 stable cirrhosis with low glucose",{confirmedCirrhosis:true,currentGlucoseMmolL:2.6},{cirrhosis:true,min:"urgent",fib4:null}],
["N041 F3 no automatic HCC surveillance",{imagingResults:biopsy(3)},{forbidText:"[CIR02]",min:"moderate"}],
["N042 past heavy alcohol and F2 biopsy",{safetyReview:{historicalAlcohol:true},imagingResults:biopsy(2)},{forbidRx:"RX02",requireText:"AUDIT-C",min:"moderate"}],
["N043 MetALD and confirmed NIT",{alcoholGramsPerDay:40,imagingResults:{transientElastographyKpa:15},nitConfirmed:true,cirrhosisExcluded:true},{classification:"MetALD",forbidRx:"RX02",requireText:"withdrawal"}],
["N044 low risk without diabetes",{},{urgency:"routine",requireText:"2–3 years"}],
["N045 low risk with documented prediabetes",{cardiometabolicFactors:{hasPrediabetes:true}},{urgency:"routine",requireText:"1–2 years"}],
["N046 diabetes plus FIB4 elevation not routine",{cardiometabolicFactors:{hasT2Diabetes:true},labValues:{ast:100,alt:36,plateletCount:180}},{min:"moderate",forbidText:"repeat FIB-4 in 1–2 years"}],
["N047 fictional first/last alias does not change calculation",{firstName:"Alex",lastName:"Demo"},{classification:"MASLD",fib4:0.8012820512820513,urgency:"routine"}],
["N048 explicit unresolved cirrhosis excludes label discussion",{imagingResults:biopsy(2),cirrhosisExcluded:false},{min:"moderate",forbidRx:"RX02"}],
["N049 unreliable NIT plus missing acute context",{acuteIllness:null,imagingResults:{transientElastographyKpa:18},nitConfirmed:true,cirrhosisExcluded:true},{min:"moderate",fast:null,fib4:null,forbidRx:"RX02"}],
["N050 significant fibrosis with hepatitis B overlap",{imagingResults:{mreKpa:4,reliableMre:true},safetyReview:{hbv:true},nitConfirmed:true,cirrhosisExcluded:true},{min:"moderate",forbidRx:"RX02"}]
];
const order={routine:0,moderate:1,urgent:2};
function make(p){const i={...base,...p};for(const k of ['labValues','imagingResults','cardiometabolicFactors','safetyReview','secondaryCauses','hepatotoxicMedications'])i[k]={...base[k],...p[k]};return i}
function result(i){const r=calc(i),t=r.treatmentPlan;return {classification:r.sldClassification,lean:r.isLeanMasld,mash:r.hasMASH,fibRisk:r.fib4Risk,fib4:r.fib4Score,fast:r.fastScore,mdf:r.maddreysDF,meld:r.meldScore,vcte:r.elastographyRisk,stage:r.fibrosisStage,cirrhosis:r.hasCirchosis,urgency:t.urgencyLevel,rx:t.pharmacologicalOptions.join(' '),text:[t.summary,...t.monitoringPlan,...t.lifestyleRecommendations,...t.pharmacologicalOptions].join(' ')}}
function run(cases,group){return cases.map(([id,patch,expect])=>{const input=make(patch);let actual;try{actual=result(input)}catch(e){return {id,group,input,expect,status:"FAIL",mismatch:["Exception: "+e.message]}};const mismatch=[];for(const [k,v] of Object.entries(expect)){let ok=false;if(k==="min")ok=order[actual.urgency]>=order[v];else if(k==="requireText")ok=actual.text.includes(v);else if(k==="forbidText")ok=!actual.text.includes(v);else if(k==="requireAnyText")ok=new RegExp(v,"i").test(actual.text);else if(k==="requireRx")ok=v.every(x=>actual.rx.includes("["+x+"]"));else if(k==="forbidRx")ok=!actual.rx.includes("["+v+"]");else if(typeof v==="number")ok=typeof actual[k]==="number"&&Math.abs(actual[k]-v)<1e-5;else ok=actual[k]===v;if(!ok)mismatch.push(k+": expected "+JSON.stringify(v)+"; actual "+JSON.stringify(k==="min"?actual.urgency:k.includes("Rx")?actual.rx:k.includes("Text")?actual.text:actual[k]));}return {id,group,patch,input,expect,actual,status:mismatch.length?"FAIL":"PASS",mismatch}})}
if(legacy.length!==100||newCases.length!==50)throw Error("Unexpected fixture count");
const old=run(legacy,"V3 legacy 100"),fresh=run(newCases,"V4 new 50"),all=[...old,...fresh];
const summary={version:ALGORITHM_VERSION,legacy:{total:old.length,passed:old.filter(x=>x.status==="PASS").length},supplement:{total:fresh.length,passed:fresh.filter(x=>x.status==="PASS").length},failures:all.filter(x=>x.status==="FAIL").map(x=>({id:x.id,mismatch:x.mismatch.map(s=>s.slice(0,320))}))};
const out=path.resolve(process.argv[3]||"reports");fs.mkdirSync(out,{recursive:true});
fs.writeFileSync(path.join(out,"V4-audit-150.json"),JSON.stringify({summary,cases:all},null,2));
fs.writeFileSync(path.join(out,"V4-audit-summary.json"),JSON.stringify(summary,null,2));
const csv=x=>'"'+String(x??"").replaceAll('"','""')+'"';
fs.writeFileSync(path.join(out,"V4-audit-150.csv"),"\ufeff"+["case","group","status","expected","actual_classification","actual_urgency","FIB4","FAST","mismatch","input","output"].map(csv).join(",")+"\n"+all.map(x=>[x.id,x.group,x.status,JSON.stringify(x.expect),x.actual?.classification,x.actual?.urgency,x.actual?.fib4,x.actual?.fast,x.mismatch.join(" | "),JSON.stringify(x.input),JSON.stringify(x.actual)].map(csv).join(",")).join("\n"));
console.log(JSON.stringify(summary,null,2));
// This exception is not a pass: C015's original fixture lacks a Japanese profile and its expected classification contradicts EASL SI criteria.
// N021/N022 specifically assess the two explicit profiles. Any other unexpected mismatch blocks release.
const unexpected=all.filter(x=>x.status==="FAIL"&&x.id!=="C015");
if(unexpected.length)process.exitCode=1;
