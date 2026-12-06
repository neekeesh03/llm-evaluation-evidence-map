# Numerical Data Verification Report

**Report Date:** 6 December 2026\
**Reviewers:** R.K. and W.A.

## 1. Purpose

This report documents the verification of numerical entries across four
independent research groups: R20, T10, R24, and R25. The reported values
were compared against the corresponding published papers and research
materials to establish their accuracy and identify any necessary
corrections.

## 2. Verification Findings

### 2.1 R20 --- Numerical Values Verified; Metadata Corrections Required

All 16 numerical entries were verified against Tables 3 and 4 of the
cited paper.

**Accuracy results**

-   Baseline GPT-4o accuracy: 80.91%.
-   MIPROv2 accuracy: 85.87%.
-   RAGAS accuracy: 61.60%.
-   DeepEval accuracy: 61.60%.

**F1-score results**

  Method                               Micro-F1   Macro-F1   Weighted-F1
  ---------------------------------- ---------- ---------- -------------
  Baseline CoT                            0.792     0.2267        0.8008
  MIPROv2                                0.8187     0.4082        0.8248
  Bootstrap Few Shot Random Search        0.816     0.8115        0.8197
  Baseline GPT-4o                        0.8091     0.8019        0.8125

**Required metadata corrections**

-   The dataset should be identified as the **HaluBench 375-sample
    holdout test set**, rather than `faithfulness_test_split`.
-   The documentation should clearly distinguish GPT-4o as the base
    model from the DSPy optimizers used in the experiments.

**Verification outcome:** All numerical values are correct. Only
metadata clarification is required.

### 2.2 T10 --- Verified

All five numerical entries were confirmed against the HELM abstract.

The verified values are:

-   Previous coverage: 17.9%.
-   Standardized coverage: 96.0%.
-   Number of scenarios: 42.
-   Number of metrics: 7.
-   Number of models: 30.

**Verification outcome:** All five entries match the cited publication.
No corrections are required.

### 2.3 R24 --- Verified

Both numerical entries were confirmed against the paper's abstract and
Introduction.

The verified values are:

-   Total conversation turns: 36,951.
-   Number of state-of-the-art models: 9.

The study uses the MT-Consistency benchmark.

**Verification outcome:** Both entries match the cited publication. No
corrections are required.

### 2.4 R25 --- Verified

Both numerical entries were confirmed against the final published IEEE
paper, specifically Section IV, page 4.

The verified results are:

-   Hits@1 on WebQSP: 84%.
-   Hits@1 on MetaQA: 82%.

Both results are reported in the context of Mindful-RAG's
reasoning-error evaluation.

**Verification outcome:** Both entries match the published paper. No
corrections are required.

## 3. Overall Verification Summary

A total of **25 numerical entries** were reviewed across the four
independent research groups.

  Research Group     Entries Verified Result
  ---------------- ------------------ -----------------------------------------
  R20                              16 Verified; metadata corrections required
  T10                               5 Verified
  R24                               2 Verified
  R25                               2 Verified
  **Total**                    **25** **All numerical values verified**

The verification confirms that all 25 numerical entries are consistent
with their respective cited sources.

The only outstanding issue concerns R20, where the dataset
identification and the distinction between the base model and
optimization methods require clarification. No numerical corrections are
necessary.

## 4. Checker and Documentation Record

The verification report was attributed to R.K. and W.A. However, the
submitted written report did not contain initials or a date, and the
completed checking sheet was not returned.

For recordkeeping purposes, the report has been registered as a written
report dated **6 December 2026**.

The absence of the completed checking sheet is noted as an outstanding
documentation matter. If the original completed sheets become available,
they can be submitted and added to the verification record.

## 5. Conclusion

The review confirms the accuracy of all 25 numerical entries across R20,
T10, R24, and R25 based on the cited research publications.

T10, R24, and R25 are fully verified, with no corrections required. R20
is also numerically verified, although its dataset metadata and
methodological descriptions require minor clarification.

The verification is therefore considered complete with respect to
numerical accuracy, subject to the outstanding R20 metadata
clarification and the availability of the original checking
documentation.
