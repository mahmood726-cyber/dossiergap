# Pattern-based extraction of pivotal-trial results from FDA and EMA assessment documents in cardiology: a feasibility study with a negative result

**Article type:** Methods research

**Authors:** Mahmood Ahmad [OWNER TO CONFIRM: full author list, order and corresponding author. The earlier draft listed unnamed co-authors, including a first author other than the software developer.]

**Affiliations:** Royal Free Hospital, London, United Kingdom; Tahir Heart Institute, Rabwah, Pakistan [OWNER TO CONFIRM]

**ORCID:** [OWNER TO CONFIRM: the project records hold both 0000-0001-9107-3704 and 0009-0003-7781-4478]

**Keywords:** Information Storage and Retrieval; Drug Approval; United States Food and Drug Administration; European Medicines Agency; Cardiovascular Agents; Publication Bias; Clinical Trials as Topic; Software

## Abstract

**Background:** Assessment documents from the US Food and Drug Administration (FDA) and the European Medicines Agency (EMA) are a check on the published literature, but reading them is slow. We tested whether DossierGap, an open-source rule-based program, could extract the main trial result from them without manual reading.

**Methods:** From a list of 20 cardiovascular approvals (2015-2024), the program processed all 24 documents for which a link was recorded (12 FDA, 12 EMA). It seeks one trial per document: number randomised, primary endpoint text, and hazard ratio with confidence interval. We re-ran it on freshly downloaded documents and compared each emitted record with the principal trial publication. Post hoc, we searched the document text for the published estimate and separated documents used from the first development run from those added later. The program contains no machine-learning or language model.

**Results:** An efficacy section was located in 19 documents and a record emitted for 6. In 3 of the 6, the hazard ratio, interval and number randomised matched the published primary analysis; in the other 3 the program returned a different analysis or endpoint, and nothing in the record signalled this. Primary endpoint text was correct in 1 of 6 and trial phase in 3 of 6. Ten documents concerned approvals whose principal trial did not have a hazard ratio as primary endpoint, so the program could not have succeeded by design; of the 14 others, 3 (21%) gave matching numbers. Post hoc, the published estimate and limits were found in the text of only 8 of those 14; some linked files could not have held it. All three matching records came from documents used from the first development run; the two records from documents added later were both wrong.

**Conclusions:** This program, in its present form, is not suitable for extracting dossier results without checking every value against the source page. Stopping when a pattern is absent did not prevent extraction of wrong values. The study gives no evidence of accuracy on new documents and does not assess rule-based extraction in general.

## Introduction

Regulatory documents can differ from the published record. For antidepressants, trials with unfavourable results were often unpublished or presented as favourable, and published effects were larger than those in FDA data [1]. Comparisons of new drug applications with publications found unpublished trials and changes that favoured the new drug [2], and adding unpublished FDA data to meta-analyses moved estimates in both directions [3]. Discrepancies between prespecified and reported outcomes also persist in journals [4].

Such comparisons need data extracted from long documents. Automation of parts of evidence synthesis, including data extraction, is an active field [5,6], and language models have been tested for extraction from published reports [7]. Rule-based extraction is attractive because the numbers it matches are copied from the document rather than generated. It can, however, pick the wrong one. We asked how often a rule-based program returns a record, and how often that record is right, for cardiovascular drug approvals.

## Methods

### Design

Retrospective feasibility and accuracy study of an existing program, reported with reference to those items of STARD 2015 that apply to extraction software [8]. The program was developed on some of the same documents on which it is assessed, so performance here is likely to be better than on new documents. There was no registered protocol. Corpus and trial-definition notes were committed to the project's version control on 15 April 2026, the day development began; they are not a public pre-registration.

### Corpus

The list holds 20 approval events: new molecular entities and new cardiovascular indications of existing drugs, with FDA approval dates from January 2015 to November 2024. It was assembled by the developer and is not a complete census; for example, it lacks sotatercept and aprocitentan, both approved by the FDA in March 2024. A document link was recorded for 16 of the 20, giving 24 documents. The links were not verified to be the review of the relevant trial (see Results).

### Program

DossierGap (code at commit d833a16) downloads each PDF, locates an efficacy section by headings (or, for some FDA reviews, by the density of trial acronyms), and applies regular expressions to find a trial name, the number randomised, a hazard ratio with confidence limits, endpoint text, phase and registry number. A record is emitted only if the trial name, number randomised, hazard ratio and endpoint text are all found and the values pass type and ordering checks. Records from the two agencies are merged by registry number, or otherwise by drug and similar number randomised (within 5%).

Three behaviours matter for interpretation. Trial phase is set to 3 when no phase is found. The fields "reported in label" and "inclusive pivotal" are fixed to true for every record and carry no information. The confidence level of an interval is not stored, so 99% and 95% intervals look alike.

### Re-run and reference standard

All 24 documents were downloaded from the recorded links on 8 December 2026 and processed with the program's own functions, three documents at a time. File checksums are supplied. The reference standard for each emitted record was the primary analysis in the abstract of the principal trial publication [9-13]. We scored the effect estimate and both limits (two decimal places), the number randomised (exact), the phase, and whether the endpoint text named the primary endpoint. For each of the three disagreeing records we also read the source page to identify which analysis had been taken.

To describe what was possible by design, we classed each approval by whether the primary endpoint of its principal trial was analysed as a hazard ratio, judged from the publications [9-24]. Approvals based on several trials were classed by the one named in the supplied results file. Reference values and classifications were assembled with AI assistance by one pass and have not been checked by a second person.

### Post hoc checks

Two checks were added at the review stage, after the results were known. First, for the 14 documents whose principal trial had a hazard-ratio primary endpoint, we searched the text layer of each PDF for the published estimate and both limits in sequence (within 0.005). A miss does not prove absence, because results can sit in images or be reported differently, and a hit was not read in context except where stated. Second, we used the version history to identify the five approvals (ten documents) on which the program was first run and then revised: sacubitril/valsartan, selexipag, bempedoic acid, vericiguat and mavacamten.

### Software

Python 3.13.13, pdfplumber 0.11.9, PyMuPDF 1.27.2 (post hoc text search), pydantic 2.13.4, requests 2.34.2 and matplotlib 3.10.9. The program and analysis use no random numbers.

## Results

### Yield

Of 24 documents, 5 had no efficacy section that the program could locate, 9 had no matching effect estimate and 4 had no matching number randomised (Figure 1). Six produced records, which merged into five rows because both agencies' documents for sacubitril/valsartan gave the same trial. Outcomes by document are shown in Figure 2.

![Flow diagram. 24 documents processed; 19 with an efficacy section; 6 records emitted; 3 with effect, interval and number randomised matching the publication; 1 with all scored fields correct.](figures/figure1_flow.png)

**Figure 1. From documents to correct records.** Counts from the re-run of 8 December 2026.

![Grid of 16 approvals by FDA and EMA document. Matching values for both sacubitril-valsartan documents and the vericiguat EMA report; wrong values for selexipag EMA, edoxaban EMA and dapagliflozin FDA; all other processed documents gave no record.](figures/figure2_by_document.png)

**Figure 2. Result for each document.** Brand names as in the corpus file. "Not run" means that no link was recorded. "No effect": no hazard ratio pattern matched. "No N": no number randomised matched. "No section": no efficacy section located. An asterisk marks approvals outside the program's design.

### Accuracy of emitted records

Table 1 compares the six records with the publications.

**Table 1. Emitted records against the published primary analysis**

| Document | Trial | Extracted HR (limits); number | Published HR (CI); number | Endpoint text | Phase |
|---|---|---|---|---|---|
| Sacubitril/valsartan, FDA | PARADIGM-HF [9] | 0.80 (0.73-0.87); 8,442 | 0.80 (95% 0.73-0.87); 8,442 | correct | correct |
| Sacubitril/valsartan, EMA | PARADIGM-HF [9] | 0.80 (0.73-0.87); 8,442 | as above | wrong | wrong (2) |
| Vericiguat, EMA | VICTORIA [10] | 0.90 (0.82-0.98); 5,050 | 0.90 (95% 0.82-0.98); 5,050 | wrong | correct |
| Selexipag, EMA | GRIPHON [11] | 0.67 (0.46-0.98); 1,150 | 0.60 (99% 0.46-0.78); 1,156 | wrong | wrong (2) |
| Edoxaban, EMA | ENGAGE AF-TIMI 48 [12] | 0.87 (0.71-1.07); 1,146 | 0.79 (97.5% 0.63-0.99); 21,105 | wrong | wrong (2) |
| Dapagliflozin, FDA | DELIVER [13] | 0.88 (0.74-1.05); 6,263 | 0.82 (95% 0.73-0.92); 6,263 | wrong | correct |

HR, hazard ratio; CI, confidence interval. Phase 2 values are wrong because all five trials were phase 3.

Reading the source pages showed what had been taken. For selexipag it was hospitalisation for pulmonary arterial hypertension, one component outcome. For dapagliflozin it was cardiovascular death alone. For edoxaban it was an intention-to-treat superiority analysis over the whole study period, with a 99% interval; the published primary analysis was a non-inferiority analysis during treatment, with a 97.5% interval (the publication also reports an intention-to-treat hazard ratio of 0.87) [12]. The number 1,146 is not the trial's randomised population. All three records passed every automated check.

The endpoint text was usually a fragment of nearby prose, for example "found with HRs larger than the overall effect" for vericiguat. The flag meant to mark trials that the agency itself calls pivotal was false for both FDA records of clearly pivotal trials.

### What was possible by design

Fourteen documents concerned approvals whose principal trial had a hazard ratio as its primary endpoint [9-18]; the program emitted six records from these and three had matching numbers. The other ten concerned approvals resting on LDL cholesterol change, a hierarchical comparison or a responder endpoint [19-24], for which no record was emitted. Table 2 summarises.

**Table 2. Results by whether the principal primary endpoint was a hazard ratio**

| | Hazard ratio primary | Other primary | All |
|---|---|---|---|
| Documents | 14 | 10 | 24 |
| Record emitted | 6 | 0 | 6 |
| Matching effect, interval and number | 3 | 0 | 3 |
| All scored fields correct | 1 | 0 | 1 |

### Post hoc: what the linked documents contained

The published estimate was found in 8 of the 14 documents (Table 3). In those 8, the program gave 3 matching records, 2 wrong records and no record in 3. The other 6 included an EMA report for empagliflozin dated March 2014, which does not mention EMPEROR-Preserved; an EMA report for semaglutide that describes SELECT as a planned or ongoing outcome trial; and three FDA files labelled "other review(s)" (vericiguat, finerenone, sotagliflozin). The sixth was the selexipag EMA report, in which several result tables are images. Non-records in these files cannot be read as failures to recognise a result that was there. For edoxaban, the published primary estimate (0.79) was on the page before the one from which the program took 0.87.

**Table 3. Post hoc: the 14 documents with a hazard-ratio primary endpoint**

| Published estimate found in text | Documents | Matching record | Wrong record | No record |
|---|---|---|---|---|
| Yes | 8 | 3 | 2 | 3 |
| No | 6 | 0 | 1 | 5 |

By development use, the ten documents from the first development run gave 4 records, 3 with matching numbers; the 14 documents added later gave 2 records, neither matching. Later revisions may also have drawn on documents in the second group, and the groups are too small to compare.

### Run time

Processing the 24 documents took 57 minutes of summed process time on a shared computer under heavy load. Times on an idle machine were not measured.

## Discussion

The program returned a record for one document in four, and half of those records held the wrong numbers. The post hoc checks show two further weaknesses of the evaluation itself: the corpus linked some documents that could not contain the trial result, and every correct record came from a document used in early development. For a comparison of dossiers with publications, a wrong value is worse than a missing one: it would appear as a discrepancy between the agency and the journal when none exists.

The design rule of stopping when a required pattern is absent addressed only one kind of failure. It cannot tell a primary analysis from a secondary one, a component from a composite, or a randomised total from another count, because these are written in the same way. Defaults and fixed values in some fields also contradict the rule. Selecting the value by the surrounding words, which the program attempts for FDA documents, did not prevent the dapagliflozin error.

Practical changes suggested by these results are: give the program the trial and endpoint sought, from the registry, instead of letting it choose; store the confidence level and analysis population; remove defaulted and fixed fields; extract continuous and other effect measures; and treat every value as a candidate to be confirmed against the quoted page. Whether language models do better on these documents is a separate question that this study did not test; published tests concern journal reports [7].

### Limitations

The corpus is small, chosen by the developer and incomplete. All correct records came from documents used during development, so there is no evidence of accuracy on unseen documents. Several linked FDA and EMA files are not the review of the relevant trial; we did not check each link's content by hand or retrieve replacements. The reference standard is the publication abstract, which can itself differ from the dossier; for the three disagreements we confirmed on the dossier page that the program had taken a different analysis, but we did not search all documents for the correct values. Scoring was done once, with AI assistance, without a second assessor. With six records, proportions are too imprecise to generalise.

## Conclusions

One rule-based program extracted correct main-result numbers from 3 of 24 linked cardiovascular assessment documents, all used in its development, and wrong numbers from another 3. It should not be used to study differences between regulatory and published results without checking every value by hand.

## Abbreviations

CI, confidence interval; EMA, European Medicines Agency; FDA, US Food and Drug Administration; HFpEF, heart failure with preserved ejection fraction; HR, hazard ratio; LDL, low-density lipoprotein; STARD, Standards for Reporting of Diagnostic Accuracy Studies.

## Declarations

**Author contributions (CRediT):** Mahmood Ahmad: conceptualisation, software, investigation, writing - original draft, writing - review and editing. [OWNER TO CONFIRM; add co-authors and roles]

**Funding:** [OWNER TO CONFIRM: the earlier draft stated none]

**Competing interests:** The author is an editor of this journal and developed the software assessed here. The manuscript must be handled by an independent editor, and the author takes no part in decisions about it. [OWNER TO CONFIRM: exact role, handling editor and any other interests]

**Ethics:** The study used public regulatory documents and publications, with no individual participant data. [OWNER TO CONFIRM: that no ethics review was required]

**Data availability:** Per-document results, the extracted records, a scoring table, the run log, post hoc search results (reference_value_search.csv) and checksums of the 24 PDFs are supplied with the manuscript. The PDFs are public documents of the two agencies and are not redistributed. [OWNER TO CONFIRM: public archive and DOI]

**Code availability:** https://github.com/mahmood726-cyber/dossiergap (MIT licence), commit d833a16d4ba5c5818fd4b503ad1a7942906df748. The re-run and scoring scripts are supplied with the manuscript.

**Use of AI:** An AI system (Claude, Anthropic) assisted with the re-run, scoring, assembly of reference values and revision of the text. [OWNER TO CONFIRM: the author has reviewed the work and takes responsibility for it. State also whether an AI system assisted in writing the software.]

## References

1. Turner EH, Matthews AM, Linardatos E, Tell RA, Rosenthal R. Selective publication of antidepressant trials and its influence on apparent efficacy. N Engl J Med. 2008;358(3):252-260. doi:10.1056/NEJMsa065779. PMID: 18199864.
2. Rising K, Bacchetti P, Bero L. Reporting bias in drug trials submitted to the Food and Drug Administration: review of publication and presentation. PLoS Med. 2008;5(11):e217. doi:10.1371/journal.pmed.0050217. PMID: 19067477.
3. Hart B, Lundh A, Bero L. Effect of reporting bias on meta-analyses of drug trials: reanalysis of meta-analyses. BMJ. 2012;344:d7202. doi:10.1136/bmj.d7202. PMID: 22214754.
4. Goldacre B, Drysdale H, Dale A, Milosevic I, Slade E, Hartley P, et al. COMPare: a prospective cohort study correcting and monitoring 58 misreported trials in real time. Trials. 2019;20(1):118. doi:10.1186/s13063-019-3173-2. PMID: 30760329.
5. Marshall IJ, Wallace BC. Toward systematic review automation: a practical guide to using machine learning tools in research synthesis. Syst Rev. 2019;8(1):163. doi:10.1186/s13643-019-1074-9. PMID: 31296265.
6. Tsafnat G, Glasziou P, Choong MK, Dunn A, Galgani F, Coiera E. Systematic review automation technologies. Syst Rev. 2014;3:74. doi:10.1186/2046-4053-3-74. PMID: 25005128.
7. Gartlehner G, Kahwati L, Hilscher R, Thomas I, Kugley S, Crotty K, et al. Data extraction for evidence synthesis using a large language model: a proof-of-concept study. Res Synth Methods. 2024;15(4):576-589. doi:10.1002/jrsm.1710. PMID: 38432227.
8. Bossuyt PM, Reitsma JB, Bruns DE, Gatsonis CA, Glasziou PP, Irwig L, et al. STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies. BMJ. 2015;351:h5527. doi:10.1136/bmj.h5527. PMID: 26511519.
9. McMurray JJV, Packer M, Desai AS, et al. Angiotensin-neprilysin inhibition versus enalapril in heart failure. N Engl J Med. 2014;371(11):993-1004. doi:10.1056/NEJMoa1409077. PMID: 25176015.
10. Armstrong PW, Pieske B, Anstrom KJ, et al. Vericiguat in patients with heart failure and reduced ejection fraction. N Engl J Med. 2020;382(20):1883-1893. doi:10.1056/NEJMoa1915928. PMID: 32222134.
11. Sitbon O, Channick R, Chin KM, et al. Selexipag for the treatment of pulmonary arterial hypertension. N Engl J Med. 2015;373(26):2522-2533. doi:10.1056/NEJMoa1503184. PMID: 26699168.
12. Giugliano RP, Ruff CT, Braunwald E, et al. Edoxaban versus warfarin in patients with atrial fibrillation. N Engl J Med. 2013;369(22):2093-2104. doi:10.1056/NEJMoa1310907. PMID: 24251359.
13. Solomon SD, McMurray JJV, Claggett B, et al. Dapagliflozin in heart failure with mildly reduced or preserved ejection fraction. N Engl J Med. 2022;387(12):1089-1098. doi:10.1056/NEJMoa2206286. PMID: 36027570.
14. Swedberg K, Komajda M, Böhm M, et al. Ivabradine and outcomes in chronic heart failure (SHIFT): a randomised placebo-controlled study. Lancet. 2010;376(9744):875-885. doi:10.1016/S0140-6736(10)61198-1. PMID: 20801500.
15. Bakris GL, Agarwal R, Anker SD, et al. Effect of finerenone on chronic kidney disease outcomes in type 2 diabetes. N Engl J Med. 2020;383(23):2219-2229. doi:10.1056/NEJMoa2025845. PMID: 33264825.
16. Anker SD, Butler J, Filippatos G, et al. Empagliflozin in heart failure with a preserved ejection fraction. N Engl J Med. 2021;385(16):1451-1461. doi:10.1056/NEJMoa2107038. PMID: 34449189.
17. Bhatt DL, Szarek M, Steg PG, et al. Sotagliflozin in patients with diabetes and recent worsening heart failure. N Engl J Med. 2021;384(2):117-128. doi:10.1056/NEJMoa2030183. PMID: 33200892.
18. Lincoff AM, Brown-Frandsen K, Colhoun HM, et al. Semaglutide and cardiovascular outcomes in obesity without diabetes. N Engl J Med. 2023;389(24):2221-2232. doi:10.1056/NEJMoa2307563. PMID: 37952131.
19. Robinson JG, Farnier M, Krempf M, et al. Efficacy and safety of alirocumab in reducing lipids and cardiovascular events. N Engl J Med. 2015;372(16):1489-1499. doi:10.1056/NEJMoa1501031. PMID: 25773378.
20. Blom DJ, Hala T, Bolognese M, et al. A 52-week placebo-controlled trial of evolocumab in hyperlipidemia. N Engl J Med. 2014;370(19):1809-1819. doi:10.1056/NEJMoa1316222. PMID: 24678979.
21. Maurer MS, Schwartz JH, Gundapaneni B, et al. Tafamidis treatment for patients with transthyretin amyloid cardiomyopathy. N Engl J Med. 2018;379(11):1007-1016. doi:10.1056/NEJMoa1805689. PMID: 30145929.
22. Ray KK, Bays HE, Catapano AL, et al. Safety and efficacy of bempedoic acid to reduce LDL cholesterol. N Engl J Med. 2019;380(11):1022-1032. doi:10.1056/NEJMoa1803917. PMID: 30865796.
23. Ray KK, Wright RS, Kallend D, et al. Two phase 3 trials of inclisiran in patients with elevated LDL cholesterol. N Engl J Med. 2020;382(16):1507-1519. doi:10.1056/NEJMoa1912387. PMID: 32187462.
24. Olivotto I, Oreziak A, Barriales-Villa R, et al. Mavacamten for treatment of symptomatic obstructive hypertrophic cardiomyopathy (EXPLORER-HCM): a randomised, double-blind, placebo-controlled, phase 3 trial. Lancet. 2020;396(10253):759-769. doi:10.1016/S0140-6736(20)31792-X. PMID: 32871100.
