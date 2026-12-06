# About
This repository contains the data and code associated with our critical integrative review and evidence map of
large language model evaluation methods.

`screening.ipynb` summarizes the archived search records, the rule screen and the selection log.

Version 1.0.0, 6 December 2026, matching the submitted manuscript. Authoritative files: the archived stage record
files and the relational tables in `data/` (`selection_log.csv`, `studies.csv`, `results.csv`, `claim_evidence.csv`,
`appraisal.csv`) and the verification files in `Author Verification Data/`. Superseded where they disagree with these: the
narrative flow sheet (`PRISMA_numbers.md`) and the name of `FINAL_CORPUS_82papers.csv` (74 rows); the known
inconsistencies are listed in the supplement. The column `author_check` of `results.csv` and `results_values.csv` marks
the extent of author checking per result group. All 484 extracted values have a recorded author check (deviation D10: 25
values from R20, T10, R24 and R25 by group check, the other 459 by R.K. and W.A. in separate workbooks; an
earlier written report on those 459 values is superseded;
`Author Verification Data/author_group_check.csv` records the full check of R20, T10, R24 and R25; `author_row_check.csv` and the two workbooks `check_remaining_values_RK.xlsx` and `check_remaining_values_WA.xlsx` record the check of the other 459 values by R.K. and W.A. in separate workbooks, with no corrections recorded).

`analysis-and-figures.ipynb` recomputes the corpus profile, appraisal, relation and claim-support tallies.

`data/` holds the relational tables; `final_processed_studies.jsonl` is the same material nested by study;
`compiled_deduped_with_abstracts.csv` holds the unique arXiv records with titles and abstracts.

`Search Responses/` holds the raw search replies and request log. `Search Responses/reconstruction/` holds the search reconstructed on 6 December 2026 (query strings, filters, dates, pages, returned records and the comparison with H77); it does not reproduce the historical selection. `Data Extraction Helpers/` holds the coding
categories. `Protocol/` holds the review protocol.

`Author Verification Data/` holds: `Lagun_author_verification_record_v25.xlsx`, the verification record;
`author_maintext_check.csv`, the check of 31 entries quoted in the manuscript by R.K., independently checked by W.A.
(27 confirmed, 4 corrected or clarified, with the original discrepancy kept); `claim_coding_verification.csv`
(29 C1-C4 links) and `appraisal_verification.csv` (115 judgements), checked independently by R.K. and W.A.;
`author_verification.csv`, the same checks in the import format; `ai_recheck_results.csv`, an AI re-reading of the
cited passages of every result group, which is not author verification; `appraisal_uncertainty_pointers.csv`,
and keyword counts only. The records are dated 6 December 2026; R.K. and W.A. reported no disagreements.

`code/` holds the scripts that produced the tables and figures of the manuscript. They expect the working project
layout and, for some steps, source full texts that are not redistributed here; the notebooks run on this folder.

`Search Responses/contrary_evidence/` holds the post-review contrary-evidence screen (8 arXiv queries, returned records, and the 14 abstract-level decisions) and `data/second_round_audit.json` the rule-based eligibility and role check and the census of within-group comparisons behind Fig. 6.

`standalone-web/` lets you browse the studies and results: double-click `click_me.html`.

Extraction and coding were AI-assisted, and extraction was not independently duplicated. Every extracted value was then checked by an author
(see the verification files and deviation D10). Script location of 484 values confirms occurrence in the cited text only.

GitHub repository: https://github.com/neekeesh03/llm-evaluation-evidence-map. Zenodo (version 1.0.0): https://doi.org/10.5281/zenodo.24896327 (new version of the earlier record 10.5281/zenodo.22023920).

Authors: Nikesh Lagun and Rajesh Kumar (equal contribution), Kushal Budha and Waqar Ali (corresponding author,
waali@kean.edu). `CITATION.cff` says how to cite this package; `.zenodo.json` holds the Zenodo record metadata.
Licences: code (`code/`, notebooks) under the MIT licence (`LICENSE`); data tables and verification records under
CC BY 4.0 (`LICENSE-DATA.md`). Third-party material keeps its own terms, as listed in `LICENSE-DATA.md`.
