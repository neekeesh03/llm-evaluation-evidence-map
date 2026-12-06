# Successor review protocol (version 2)

Date written: 2026-12-04 (before the version-2 search was executed).
Status: successor protocol. It is **not** a retrospective preregistration of the 26 May 2026 discovery,
which stays frozen as the historical version (`../screening_historical/`).

## 1. Review type

Critical integrative review with a structured evidence map. Not a systematic review, not a PRISMA-compliant
review, not a meta-analysis, not a validation study.

## 2. Evidence sets (kept separate in every table and count)

| Set | Definition | Role |
|---|---|---|
| H77 | The 77 full-text studies frozen after the 26 May 2026 OpenAlex discovery and backward tracing | Historical mapped corpus |
| T | Targeted additions: the known-item (sentinel) list in section 6 | Closest methods and precedents; reported separately |
| U2 | Records returned by the version-2 queries (section 4) | Coverage audit and candidate ledger only; not synthesized |

## 3. Eligibility (necessary conditions; no score)

- E1 English-language record.
- E2 Publication date 2017-01-01 to 2026-12-04.
- E3 Concerns a large language model or an LLM-based system (or is a named conceptual precedent for an evidence target).
- E4 Supplies an evaluation method, benchmark, measurement or empirical evaluation result relevant to at least one
  of: reasoning, factuality/grounding, benchmark or evaluator validity, retrieval-augmented evidence use.
- E5 The evaluation object is identifiable.
- E6 Full text recoverable (required for any extracted result).

The historical 0-10 prioritization score is **not** used as an inclusion mechanism in version 2.
Citation count and recency are descriptive covariates only.

Source roles: primary (method, benchmark/dataset, empirical evaluation); secondary (survey/review);
conceptual; background (architecture, capability or training study with no evaluation claim used here).
Surveys are never counted as independent replications of primary findings.

## 4. Version-2 sources and queries

Sources: OpenAlex Works API (title-and-abstract Boolean search) and the arXiv API (abstract search).
No other database is claimed. Cutoff: 2026-12-04. Every request URL, time, status and raw response is archived
under `../search_v2/raw/`. No result cap other than an API failure; any truncation is logged.

| ID | Domain | Boolean concept |
|---|---|---|
| R1 | reasoning | (chain-of-thought OR "reasoning trace") AND faithful(ness) AND "language model(s)" |
| R2 | reasoning | ("self-correction" OR "self-verification" OR "process reward model") AND reasoning AND "language models" |
| F1 | factuality | (factuality OR hallucination) AND ("atomic facts" OR "fact verification" OR "evaluation metric") AND "language models" |
| F2 | grounding | ("citation correctness" OR "attributable" OR "attribution evaluation") AND "language models" |
| E1 | evaluator | "LLM-as-a-judge" OR "LLM judge(s)" OR "LLM-based evaluator" |
| E2 | benchmark | ("construct validity" OR "benchmark contamination" OR "data contamination") AND "language models" |
| E3 | uncertainty | ("selective prediction" OR abstention OR "confidence calibration") AND "language models" |
| G1 | RAG | "retrieval-augmented generation" AND ("evaluation framework" OR "evaluation benchmark") |
| G2 | RAG | "retrieval-augmented" AND ("context utilization" OR "sufficient context" OR "context sufficiency" OR "context attribution") |

Citation routes: none newly executed in version 2 (the historical backward tracing is retained for H77).

## 5. Screening in version 2

U2 is deduplicated (DOI, arXiv ID, normalised title) and passed through a **rule screen** that records, for every
record, which of E1-E4 can be established from metadata. The rule screen produces *candidate* flags, not
inclusion decisions. No full-text human screening of U2 is claimed. U2 records are not synthesized.
Consequence (stated in the paper): the version-2 search diagnoses coverage; it does not repair the
selection of H77.

## 6. Known-item (sentinel) list = targeted set T

S01 Kalai et al. (accuracy incentivizes hallucination); S02 FACT-E; S03 Jacovi & Goldberg; S04 Turpin et al.;
S05 Lanham et al.; S06 ALCE; S07 RAGAS; S08 ARES; S09 Sufficient Context; S10 HELM; S11 Bean et al.
(construct validity); S12 SelfCheckGPT; S13 Zheng et al. (LLM-as-a-judge); S14 Kadavath et al.

Disclosure: title queries for S01-S14 against OpenAlex and the historical files were run on 2026-12-04 09:25 UTC,
before this document was finalised. The list was therefore fixed before the version-2 search but not before the
historical-recovery check. Two items (S01, S02) were named as misses in the submitted manuscript.

Known-item recovery diagnoses retrieval of those items. It is not a recall estimate.

## 7. Claim registry

C1 outcome accuracy does not establish reasoning-trace faithfulness. C2 factual correctness is separable from
supplied-source support. C3 retrieval relevance does not establish sufficiency or utilization. C4 stable scores
do not establish validity outside the protocol. C5 three relation targets plus validity form a useful organization.
C6 the claim-centred workflow helps choose additional validation. C7 gaps recur across domains and motivate
priorities. C8 the review reflects the state of the literature.

Support codes: direct (a study manipulates or jointly measures the two objects and reports a result);
indirect (the study bears on the distinction without testing it); conceptual (logical or definitional argument);
contrary/conditional (a result that limits the claim); not assessable.

## 8. Extraction

Relational tables in `../data/`: studies, reports, tools, datasets, results, claims, appraisal, study_theme_links,
selection_log. Every results row carries a source ID, PDF page or section locator, task, dataset, model, comparator,
metric, values, sample size and uncertainty (NR = not reported, NA = not applicable, unclear = ambiguous).
Numbers are checked by script against locally extracted page text.

Extraction in version 2 is AI-assisted (see section 10).

## 9. Appraisal

Design-specific domains with judgments adequately-reported / concern / unclear / not-applicable and a one-line
source-grounded reason. No composite score. Appraisal is applied to studies that contribute a results row.
For all H77 PDFs an automated lexical reporting screen records whether certain reporting terms occur;
term presence is not adequacy.

## 10. AI assistance and human roles

Historical screening: first author with AI-assisted provisional metadata screening (model version not preserved).
Version-2 extraction, appraisal drafting, scripted analyses and manuscript restructuring: AI assistant
(Anthropic Claude, model ID claude-sonnet-5-5), 4 December 2026. These are **not** independent human screening or
extraction. Author verification of every extracted row is required before submission and is recorded in
`../data/author_verification.csv` (empty until done).

Not available and not claimed: independent duplicate screening or extraction, inter-rater reliability,
external validation of the framework, a same-author blinded repeat review (future task).

## 11. Prespecified internal robustness analyses

A1 historical prioritization-score drop-one sensitivity (already computed on the frozen metadata).
A2 version-2 source overlap (OpenAlex vs arXiv) and per-query unique records.
A3 sentinel recovery in historical files and in U2.
A4 publication-form sensitivity of claim support (all vs non-preprint).
A5 evidence-type sensitivity (all vs direct empirical only).
A6 appraisal sensitivity (excluding results rows with any "concern" on comparison control).
A7 evidence-set sensitivity (H77 only vs H77+T).
A8 ambiguity bounds for claim support (unclear coded as minimum vs maximum).
A9 study-cluster counting (rows vs unique studies).
A10 alternative construct organizations applied to the same cases.
Each analysis reports changed support, not only changed counts. Fragile claims are reported as fragile.

## 12. Deviations log

(append only)

- D1 (2026-12-04 10:53 UTC). OpenAlex refused all version-2 queries (HTTP 429, daily free quota exhausted for this
  connection, Retry-After about 13 h). No page was obtained. A keyless Semantic Scholar bulk query tried as a
  substitute was also refused (HTTP 429). The limits were not circumvented. The arXiv queries ran to completion.
  Version-2 results reported in the paper are therefore arXiv only. OpenAlex can be run later with
  `python 02_Code/02_search_v2.py openalex`; its results must then be added as a new dated release.
- D2 (2026-12-04, after A1 was first computed). The A1 drop-one cut of 7 of the remaining 8 points is
  proportionally stricter than the historical cut of 8 of 10, so part of the reported loss comes from the cut
  itself. A second cut of 6 of 8 was added post hoc; both are reported side by side
  (`04_Outputs/results/A1_score_drop_one.csv`, `A1_score_drop_one_cut6.csv`).
- D3 (2026-12-04, after the coverage audit). Two arXiv API title look-ups diagnosed why S01 and S02 were not
  retrieved: S01's preprint (arXiv 2509.04664) contains none of F1's metric terms; S02's (arXiv 2604.10693)
  abstract writes "LLM", which the language-model clause of R1 does not match. Raw responses:
  `search_v2/raw/diag_S01_title.xml`, `diag_S02_title.xml`. No query, result or count was changed.
- D4 (2026-12-04, post hoc). Leave-one-study-out support for C1-C4, alone and within each variant
  (`02_Code/18_leave_one_out.py`). Added after all other results had been seen. Claim labels unchanged.
- D5 (2026-12-04, post hoc). Display of within-comparison differences from results_values.csv
  (`02_Code/19_nm_figures.py`, two-column version only). Selected comparisons; no pooling.

## Deviation D6 (post hoc, 2026-12-04): source re-reading of quoted values

The AI assistant re-read source passages for values quoted in the compact article. Not independent verification; not every extracted value was covered.
- R17 (FINAL-049, p. 7): the baseline recorded as 'published (OpenCompass) values' is OpenCompass letter-probability scoring computed by the study. Labels and wording corrected; no number changed.
- R20 (FINAL-047, p. 5): macro F1 0.2267 beside weighted F1 0.8008 cannot occur with two classes, and micro F1 differs from accuracy. F1 values removed from the text; they remain in the value log with this note. The accuracy values and the relation coding are unchanged.

## Deviation D7 (post hoc, 2026-12-04): full texts for four targeted studies

With the user's approval the arXiv PDFs 2004.03685, 2305.04388, 2307.13702 and 2305.14627 (S03-S06) were downloaded and read by the AI assistant; not independently verified.
Result groups T04 and T06 were re-extracted from the full texts and T05 added. Access level changed from abstract to full text. Claim codes unchanged.
The earlier article sentence attached the 36% accuracy drop to the option-reordering bias; in the full text it belongs to the suggested-answer bias (GPT-3.5, zero-shot). Corrected.

## Deviation D8 (post hoc, 2026-12-05): check of main-text numbers

A reviewed copy of the 31-row main-text check list was returned (kept in 03_Evidence/verification). 27 rows yes, 4 no. Who performed the check is to be confirmed by the authors before the manuscript attributes it to them.
Corrected after re-reading the sources: R14 'Latvian' is not in the source (LV = linguistic variation); cloud latency range is 3.14-7.25 s (three models), not 4.9-7.3 s;
ThinkBench perturbed values are a composite score; utility labels named eRAG; GPU-memory saving given as the detailed 30-48 and 7-15 times; estimator and data subset named for the Brier values;
the dataset of the refusal-training table (R10) is not stated with the table, so 'RGB-en' was removed. Not independent verification.

D8 update (2026-12-05): the user states that they performed the returned 31-row check themselves. Their name or initials are still to be inserted in the manuscript. Not independent validation.

D8 final (2026-12-05): the final check list (Lagun_maintext_check_v3_final_2026-12-05.xlsx) records 27 yes and 4 no, as before; its corrections are in the manuscript. Initials not yet entered.

## Deviation D9 (post hoc, 2026-12-06): attribution of the 31-entry check
The authors reported on 6 December 2026 that R.K. performed the check of the 31 quoted entries and that W.A. checked it independently, and that there were no disagreements. This resolves the D8 records in which the checker's initials had not been entered.

## Deviation D10 (post hoc, 2026-12-06): author verification of every extracted row
Section 10 required author verification of every extracted row before submission. This was not completed. The author checks cover the 31 quoted entries, the 29 C1-C4 claim links and the 115 appraisal judgements. Four result groups without a checked entry (R20, T10, R24, R25; no number from them is quoted in the manuscript and none is linked to a claim) carry the mark `not author-checked` in the column `author_check` of `results.csv` and `results_values.csv`. Script location of 484 values and the AI re-reading establish occurrence on cited pages only.

## Deviation D11 (post hoc, 2026-12-06): wording of claim C4
Claim C4 is displayed as "a score obtained under a specified protocol does not, by itself, justify interpretation beyond that protocol". The coding, counts and status are unchanged. The historical score cut of 8/10 is 80%; the first drop-one cut 7/8 is 87.5% and the second 6/8 is 75%. Both are reported and the changes are attributed to the threshold as well as the component.

## Deviation D12 (post hoc, 2026-12-06): reconstructed search
A new OpenAlex search was run within the six historical clusters (12 query strings, English, from 2017-01-01, up to 600 relevance-ranked records each). It returned 6,308 unique records, of which 26 of the 77 H77 studies and 216 of the 2,096 historical raw records were recovered by title. It does not reproduce the historical selection and changes no count, label or claim. Files: `03_Evidence/search_reconstruction/`.

## Update to D10 (2026-12-06): four result groups checked
R.K. and W.A. reported in writing that all 25 values of R20 (16), T10 (5), R24 (2) and R25 (2) match their cited sources (R20: Tables 3-4; T10: abstract; R24: abstract and Section 1; R25: Section IV, p. 4). One metadata clarification: the R20 dataset is HaluBench (375-sample holdout test set), not `faithfulness_test_split`, and `GPT-4o` is the base model while the other rows are DSPy optimizers; values unchanged. The completed sheet with initials and dates was not returned, only the written report. Record: `data/author_group_check.csv`. Other values in groups with a quoted entry remain script-located and not individually author-checked.

## Correction to D10 (2026-12-06): remaining 459 values
A written report dated 6 December 2026 had stated that the other 459 values were checked by R.K. and W.A. The allocation workbook later supplied (R.K., 230 of the 459 rows) has all verification fields (match, dataset/model/condition, correction, initials, date) blank and states that blank fields are not a completed verification. The earlier statement is therefore withdrawn. Accurate record: 25 values from R20, T10, R24 and R25 were checked against the original sources; the other 459 values were located by script but not individually checked by the authors. The report is kept in `03_Evidence/verification/remaining_values_check_report_2026-12-06.md` as superseded.

## Update to D10 (2026-12-06): remaining 459 values checked
R.K. and W.A. returned two completed workbooks (`03_Evidence/verification/check_remaining_values_RK.xlsx`, `..._WA.xlsx`; copied to `data/author_row_check.csv`). Each covers the same 459 rows (the 484 extracted values less the 25 checked earlier) and records, for every row, yes for value match and yes for dataset, model and condition, no correction, initials and the date 2026-12-06. The authors attest that the two checks were made separately. The workbooks show no disagreement and no correction; the earlier 31-entry check had corrected 4 entries and the 25-value check clarified one dataset label, so the absence of any correction here rests on the authors' records. The withdrawn written report of the same date is kept as superseded.
