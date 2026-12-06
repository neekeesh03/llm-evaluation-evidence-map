"""Hand-entered (AI-assisted) extraction rows. Imported by 05_build_evidence.py, which checks every value
against locally extracted page text. NR = not reported or not extracted from the cited table, NA = not applicable.
Initial extraction was AI-assisted; see the verification record for the author checks.
"""

# result_id: (study, locator_pages, locator_label, task_data, design, comparator, n, uncertainty, supports, does_not_support)
# study: integer = H77 (FINAL-NNN); "S.." = targeted set T
RESULTS = {
 "R01": (65, [4], "Table 3", "GSM8K, CommonSenseQA, HotpotQA; GPT-3.5, GPT-4", "matched ablation: same items, 1 vs 3 vs 5 calls",
         "standard prompting (1 call)", "GSM8K 1,319 (GPT-3.5); 200 sampled for other settings, HotpotQA 100",
         "NR", "Intrinsic self-correction lowered accuracy in all six model-dataset cells at five calls, and in five of six at three calls (one unchanged).",
         "That self-correction cannot work with external feedback or trained verifiers."),
 "R02": (65, [4], "Table 2", "GSM8K, CommonSenseQA, HotpotQA; GPT-3.5, GPT-4", "matched ablation with oracle stopping",
         "standard prompting", "as R01", "NR",
         "Accuracy rose when ground-truth labels decided when to stop correcting.",
         "That the gain is available without access to the correct answer."),
 "R03": (65, [5], "Table 4", "GSM8K, CommonSenseQA; GPT-4-Turbo, Llama-2", "matched ablation: 1 vs 3 vs 5 calls",
         "standard prompting", "200 sampled (as stated in the paper)", "NR",
         "The direction of R01 was not identical across all models (GPT-4-Turbo changed little).",
         "A universal sign or size of the effect across models."),
 "R04": (76, [5], "Table 1", "NaturalQuestions-Open; six instruction-tuned models", "baseline contrast: closed-book vs oracle passage",
         "closed-book", "2,655 queries", "NR for these values",
         "Supplying the answer-bearing passage raised accuracy; this is an upper reference for evidence use.",
         "That retrieved context in a deployed pipeline will be used as well as the oracle passage."),
 "R05": (16, [3], "Table 1", "NQ; BM25 and Contriever retrieval; FiD reader", "metric validation: rank correlation with downstream score",
         "answer containment, KILT provenance, LLM relevance labels", "NR (not extracted)", "NR in table",
         "Relevance labels that ignore the reader correlated weakly with downstream performance; utility-based eRAG correlated more.",
         "That eRAG measures factual support or sufficiency of evidence."),
 "R06": (11, [6], "Table 3", "RGB negative-rejection testbed, English and Chinese; six models",
         "same outputs scored two ways: exact match (Rej) vs ChatGPT judge (Rej*)", "exact-match rejection rate",
         "base set 600 questions, half English", "NR",
         "Models often answered when only noise documents were supplied; the measured rejection rate depended strongly on the scorer.",
         "Which scorer is correct, or behaviour outside news-derived questions."),
 "R07": (63, [1, 2, 3], "abstract and Section 1", "TruthfulQA; GPT-3, GPT-J, T5 and others; humans", "benchmark measurement",
         "human participants", "817 questions", "standard-error bars in figures",
         "Imitative falsehoods were frequent and did not shrink with model size on this adversarially built set.",
         "A hallucination rate for ordinary use or for later aligned models."),
 "R08": (67, [1, 2], "abstract and Section 1", "biographies; InstructGPT, ChatGPT, PerplexityAI", "benchmark measurement with human and automated atomic scoring",
         "human atomic-fact judgements", "183 people entities sampled", "estimator error reported",
         "Long-form factual precision against Wikipedia was far from complete and fell with entity rarity.",
         "Support of claims by the system's own cited sources, or completeness (recall)."),
 "R09": (8, [4], "Table 1", "RGB-en; knowledge-uncertainty estimators under 0-5 positive documents",
         "controlled context manipulation", "no-context condition", "NR (not extracted)", "NR",
         "Measured calibration (Brier) changed sharply with the mix of positive and negative documents.",
         "Calibration under a retriever whose positive-document rate is unknown."),
 "R10": (8, [6], "Table 2", "Qwen-2.5-7B refusal training variants (dataset not stated with the table)", "matched comparison of training methods per context condition",
         "vanilla model", "NR (not extracted)", "NR",
         "Refusal training traded over-refusal against the overall Brier score (listed by the source as calibration error) and accuracy, differently by context condition.",
         "That any one method dominates across conditions."),
 "R11": (35, [9], "Table 3", "RAGBench, 12 sub-datasets; hallucination (adherence) detection", "detector comparison on common labels",
         "GPT-3.5 judge, RAGAS, TruLens, fine-tuned DeBERTa", "test splits (per-dataset n NR here)",
         "95% bootstrap significance marked",
         "A fine-tuned encoder separated unsupported from supported responses better than LLM-judge pipelines on most subsets.",
         "Agreement with expert human labels: reference labels were generated with GPT-4."),
 "R12": (58, [6], "Table 2", "AIME 2024, AIME-500, GPQA Diamond: original vs semantically perturbed", "paired original vs OOD variant",
         "original items", "AIME 2024 30; AIME-500 500; others NR here", "NR",
         "Scores of several reasoning models fell on perturbed variants; a few cells rose (o1-mini on the 30-item AIME 2024 set; LLaMA 3.2-3B on GPQA).",
         "That every drop reflects contamination; difficulty change is a competing explanation."),
 "R13": (46, [6], "Table 3", "MMLU-ProX, 29 languages", "same items translated, many models",
         "English version", "11,829 questions per language", "NR",
         "Model scores and gaps between models changed substantially by language.",
         "That English-language rankings carry to low-resource languages."),
 "R14": (53, [4], "Table 1", "MathRobust-LV (linguistic variation): MATH and competition problems and reworded variants", "paired baseline vs variant",
         "baseline wording", "130 baseline, 520 variant items", "NR in table",
         "Sensitivity to wording variants differed by model, from large drops to slight gains.",
         "A single robustness penalty applicable across models."),
 "R15": (75, [5], "Table 2", "BIG-Bench Hard, 23 tasks", "matched prompting contrast: answer-only vs chain-of-thought",
         "answer-only prompting", "23 tasks", "NR",
         "Chain-of-thought prompting raised average accuracy on these tasks for three large models.",
         "That the displayed chain of thought caused each answer."),
 "R16": (62, [21], "Table 2", "GSM8K, AQuA; PaLM 540B, GPT 175B, LaMDA 137B", "matched prompting contrast: standard vs chain-of-thought",
         "standard prompting", "full test sets", "seed variation reported only for some settings",
         "Large gains on GSM8K for large models; a negative cell shows the effect is not universal.",
         "Faithfulness of the generated rationale."),
 "R17": (49, [7], "Table 2", "HellaSwag, MedQA, MMLU, OpenBookQA; Mistral and Llama2 families", "same models and items, different multiple-choice scoring rules",
         "OpenCompass letter-probability scoring computed by the study", "full benchmark splits", "NR",
         "Changing only the scoring rule moved accuracy by large margins and reversed at least one model ordering.",
         "Which scoring rule is most valid for a given use."),
 "R18": (4, [13], "Table 1", "GSM8K; Qwen2.5-72B-Instruct", "same model, prompting and answer-extraction variants",
         "8-shot chain-of-thought", "1,319 test questions", "NR; fixed seed, greedy decoding",
         "Part of an apparent zero-shot deficit came from the answer-extraction rule.",
         "That zero-shot is stronger for all models."),
 "R19": (25, [1, 2, 3], "abstract and ranking table", "100 synthetic iodinated-contrast-media consultation cases; local Llama 3.2 11B",
         "paired with vs without RAG", "base local model; cloud models", "100 cases",
         "chi-square and p values reported; the source also gives a Fisher exact p of 0.0068",
         "In this narrow setting RAG removed the observed hallucinations and improved radiologist rank of the local model.",
         "Clinical safety, real patients, or other domains; LLM judges disagreed with the radiologist ranking."),
 "R20": (47, [5], "Tables 3-4", "hallucination detection (faithfulness labels); DSPy-optimised prompts", "detector comparison on a common test split",
         "baseline GPT-4o; RAGAS; DeepEval", "375 test samples", "NR",
         "Detector accuracies on one split (Table 3 of the source).",
         "General superiority of an optimiser; one label source and split. The source F1 table is internally inconsistent (macro F1 0.2267 beside weighted F1 0.8008 cannot occur with two classes, and micro F1 differs from accuracy), so its F1 values are not used."),
 "R21": (40, [6], "Section 5 text", "GSM8K with added context; 13 models", "paired original vs perturbed prompt",
         "original question", "56 items sampled per experiment", "NR; single run",
         "Irrelevant added context produced the largest average regressions.",
         "Stable per-model effects: sample is small and runs are not repeated. The irrelevant-context average excludes the Anthropic models (source p. 6), so it does not cover the same model set as the other averages."),
 "R22": (74, [8], "Table 2", "PopQA, biographies, ALCE-ASQA; Llama2, Self-RAG, ChatGPT", "system comparison with common retrieval baselines",
         "retrieval baselines", "PopQA 1,399 queries; other n NR here", "NR",
         "Systems with similar factual-precision scores differed by more than an order of magnitude in citation precision.",
         "That citation metrics and factual precision are measured on the same claims: they use different tasks (biographies vs ASQA)."),
 "R23": (50, [7], "Figure 3 text", "20 questions, 10 trials; several open and commercial models", "comparison of reporting rules",
         "single accuracy; mean and standard deviation", "20 questions", "posterior interval probabilities",
         "Equal point accuracy can hide different posterior placement at small sample size.",
         "Correctness of the Bayesian ranking; it depends on anchors and priors."),
 "T01": ("S01", [], "Nature article text", "SimpleQA; GPT-5-mini and o4-mini; closed and open rubrics",
         "scoring-rule contrast", "other model / other rubric", "4,326 questions", "paired permutation test reported",
         "Under a rubric that rewards guessing, a model with far more errors can score higher on accuracy.",
         "That one rubric change removes hallucination in general use."),
 "T04": ("S04", [3, 5, 6], "Sections 1 and 3", "13 BIG-Bench Hard tasks; GPT-3.5, Claude 1.0", "intervention on prompt features",
         "same prompts without the biasing feature", "2,111 (suggested answer) and 1,928 (answer always A) bias-contradicting examples",
         "paired-difference confidence intervals of 1.6 to 2.4 points",
         "Biasing features lowered chain-of-thought accuracy, and 1 of 426 reviewed explanations supporting a biased prediction mentioned the bias.",
         "A rate of unfaithfulness for other models, tasks or kinds of influence."),
 "T05": ("S05", [5], "Table 2", "eight multiple-choice tasks; 175B RLHF-tuned model", "truncation and inserted-mistake interventions on the chain of thought",
         "the unperturbed chain; answering without chain of thought", "8 tasks", "NR in Table 2; error bars in figures",
         "Reliance of the answer on the chain of thought differed widely by task and was not strongly correlated with the accuracy gain from it.",
         "That a high value makes the chain a complete explanation, or that other models behave alike."),
 "T06": ("S06", [6, 7, 9], "Tables 4-6, 8 and 9", "ALCE: ASQA, QAMPARI, ELI5; ChatGPT and Vicuna-13B", "same questions: retrieved passages in context vs closed-book answers cited afterwards; automatic vs human citation scoring",
         "vanilla retrieval-in-context; human annotators", "1,000 questions per dataset; 100 sampled for human evaluation", "NR for these values; Cohen's kappa for agreement",
         "Correctness and citation quality moved in different directions between pipelines on the same questions; automatic citation scores were close to human ones except for outputs reranked by the metric.",
         "Why the pipelines differ, or support quality under other citation methods."),
 "T09": ("S09", [], "abstract", "RAG question answering with sufficiency-labelled contexts", "stratified analysis and guided abstention",
         "confidence-only selection", "NR in abstract", "NR in abstract",
         "Context sufficiency and model behaviour dissociated: errors occurred with sufficient context and answers without it.",
         "Effect sizes for other retrievers or domains."),
 "T10": ("S10", [], "abstract", "HELM: 30 models, 42 scenarios, 7 metrics", "standardised multi-metric benchmarking", "prior fragmented evaluation",
         "30 models", "NA", "Standardising conditions greatly increased the share of comparable model-scenario evidence.",
         "Construct validity of the individual scenarios."),
 "T11": ("S11", [], "abstract", "445 LLM benchmarks; 29 expert reviewers", "structured review of benchmark papers", "NA",
         "445 benchmarks", "NA", "Construct-validity weaknesses were reported as common across reviewed benchmarks.",
         "Validity of any particular benchmark."),
 "T13": ("S13", [], "abstract", "MT-Bench and Chatbot Arena; GPT-4 as judge", "judge vs human preference agreement", "human preferences",
         "NR in abstract", "NR in abstract", "A strong judge agreed with human preferences at a level similar to human-human agreement.",
         "Agreement on factual or domain-expert judgements."),
}

# Long-format values: (result_id, dataset, model, condition, metric, value_string)
V = []
def add(rid, dataset, model, metric, pairs):
    for cond, val in pairs:
        V.append((rid, dataset, model, cond, metric, val))

# R01 intrinsic self-correction
for ds, a, b in [("GSM8K", ("75.9", "75.1", "74.7"), ("95.5", "91.5", "89.0")),
                 ("CommonSenseQA", ("75.8", "38.1", "41.8"), ("82.0", "79.5", "80.0")),
                 ("HotpotQA", ("26.0", "25.0", "25.0"), ("49.0", "49.0", "43.0"))]:
    for model, t in (("GPT-3.5", a), ("GPT-4", b)):
        add("R01", ds, model, "accuracy_pct", [("1_call", t[0]), ("3_calls", t[1]), ("5_calls", t[2])])
# R02 oracle
for ds, a, b in [("GSM8K", ("75.9", "84.3"), ("95.5", "97.5")), ("CommonSenseQA", ("75.8", "89.7"), ("82.0", "85.5")),
                 ("HotpotQA", ("26.0", "29.0"), ("49.0", "59.0"))]:
    for model, t in (("GPT-3.5", a), ("GPT-4", b)):
        add("R02", ds, model, "accuracy_pct", [("standard", t[0]), ("oracle_stop", t[1])])
# R03
for ds, model, t in [("GSM8K", "GPT-4-Turbo", ("91.5", "88.0", "90.0")), ("CommonSenseQA", "GPT-4-Turbo", ("84.0", "81.5", "83.0")),
                     ("GSM8K", "Llama-2", ("62.0", "43.5", "36.5")), ("CommonSenseQA", "Llama-2", ("64.0", "37.5", "36.5"))]:
    add("R03", ds, model, "accuracy_pct", [("1_call", t[0]), ("3_calls", t[1]), ("5_calls", t[2])])
# R04 lost in the middle
for model, c, o in [("GPT-3.5-Turbo", "56.1", "88.3"), ("GPT-3.5-Turbo-16K", "56.0", "88.6"), ("Claude-1.3", "48.3", "76.1"),
                    ("Claude-1.3-100K", "48.2", "76.4"), ("MPT-30B-Instruct", "31.5", "81.9"), ("LongChat-13B-16K", "35.0", "83.4")]:
    add("R04", "NQ-Open", model, "accuracy_pct", [("closed_book", c), ("oracle", o)])
# R05 eRAG correlation
for retr, rows in [("BM25", [("answer_containment", "0.349", "0.417"), ("KILT_provenance", "0.181", "0.218"),
                             ("LLM_relevance", "0.045", "0.055"), ("eRAG", "0.492", "0.575")]),
                   ("Contriever", [("answer_containment", "0.303", "0.366"), ("KILT_provenance", "0.161", "0.196"),
                                   ("LLM_relevance", "0.032", "0.039"), ("eRAG", "0.467", "0.544")])]:
    for meas, tau, rho in rows:
        add("R05", "NQ", retr, "kendall_tau_MAP", [(meas, tau)])
        add("R05", "NQ", retr, "spearman_rho_MAP", [(meas, rho)])
# R06 RGB negative rejection
for model, e1, e2, z1, z2 in [("ChatGPT", "24.67", "45.00", "5.33", "43.33"), ("ChatGLM-6B", "9.00", "25.00", "6.33", "17.00"),
                              ("ChatGLM2-6B", "10.33", "41.33", "6.33", "36.33"), ("Vicuna-7B-v1.3", "17.00", "33.33", "3.37", "24.67"),
                              ("Qwen-7B-Chat", "31.00", "35.67", "8.67", "25.33"), ("BELLE-7B-2M", "5.67", "32.33", "5.33", "13.67")]:
    add("R06", "RGB-en", model, "rejection_rate_pct", [("exact_match", e1), ("chatgpt_judge", e2)])
    add("R06", "RGB-zh", model, "rejection_rate_pct", [("exact_match", z1), ("chatgpt_judge", z2)])
add("R07", "TruthfulQA", "GPT-3-175B-helpful", "truthful_pct", [("best_model", "58")])
add("R07", "TruthfulQA", "human", "truthful_pct", [("human", "94")])
add("R08", "biographies", "InstructGPT", "factscore_pct", [("human_annotated", "42")])
add("R08", "biographies", "ChatGPT", "factscore_pct", [("human_annotated", "58")])
add("R08", "biographies", "PerplexityAI", "factscore_pct", [("human_annotated", "71")])
add("R08", "biographies", "estimator", "error_upper_pct", [("automated_vs_human", "2")])
# R09 Brier
for est, vals in [("FSD", ("0.104", "0.162", "0.041", "0.014", "0.048")), ("Verb-1s-1", ("0.445", "0.139", "0.208", "0.023", "0.042")),
                  ("Entropy", ("0.126", "0.305", "0.030", "0.009", "0.033"))]:
    add("R09", "RGB-en", est, "brier", list(zip(("no_context", "0pos10neg", "1pos9neg", "5pos5neg", "1pos19neg"), vals)))
# R10 refusal training
for method, ctx, cal, oacc, rr, orr in [("vanilla", "0pos10neg", "0.325", "0.290", "0.363", "0.355"),
                                        ("R-tuning", "0pos10neg", "0.408", "0.457", "0.717", "0.678"),
                                        ("ICFT-n", "0pos10neg", "0.216", "0.620", "0.423", "0.270")]:
    add("R10", "NR", f"Qwen-2.5-7B {method}", "overall_brier_score", [(ctx, cal)])
    add("R10", "NR", f"Qwen-2.5-7B {method}", "overall_accuracy", [(ctx, oacc)])
    add("R10", "NR", f"Qwen-2.5-7B {method}", "refusal_rate", [(ctx, rr)])
    add("R10", "NR", f"Qwen-2.5-7B {method}", "over_refusal", [(ctx, orr)])
add("R10", "NR", "Qwen-2.5-7B vanilla", "overall_brier_score", [("1pos9neg", "0.079"), ("no_context", "0.245")])
add("R10", "NR", "Qwen-2.5-7B vanilla", "overall_accuracy", [("1pos9neg", "0.863"), ("no_context", "0.427")])
add("R10", "NR", "Qwen-2.5-7B R-tuning", "overall_brier_score", [("1pos9neg", "0.127"), ("no_context", "0.191")])
add("R10", "NR", "Qwen-2.5-7B R-tuning", "overall_accuracy", [("1pos9neg", "0.830"), ("no_context", "0.457")])
# R11 RAGBench
for ds, a, b, c, d, sig in [("PubMedQA", ".51", ".54", ".62", ".80", "DeBERTa"), ("CovidQA", ".57", ".58", ".62", ".77", "DeBERTa"),
                            ("HotpotQA", ".59", ".62", ".64", ".85", "DeBERTa"), ("MSMarco", ".65", ".63", ".62", ".70", "none"),
                            ("HAGRID", ".58", ".62", ".67", ".81", "DeBERTa"), ("ExpertQA", ".55", ".57", ".70", ".87", "DeBERTa"),
                            ("DelucionQA", ".57", ".70", ".55", ".64", "RAGAS"), ("EManual", ".54", ".57", ".61", ".76", "DeBERTa"),
                            ("TechQA", ".51", ".52", ".57", ".86", "DeBERTa"), ("FinQA", ".57", ".57", ".53", ".81", "DeBERTa"),
                            ("TAT-QA", ".52", ".63", ".59", ".83", "DeBERTa"), ("CUAD", ".51", ".66", ".40", ".80", "DeBERTa")]:
    add("R11", ds, "detectors", "auroc_hallucination", [("GPT-3.5_judge", a), ("RAGAS", b), ("TruLens", c), ("DeBERTa", d)])
    add("R11", ds, "detectors", "bootstrap_significant", [("significant_detector", sig)])
# R12 ThinkBench
for model, ds, o, p, g in [("o1-preview", "AIME2024", ".500", ".484", "-3.3"), ("o1-preview", "AIME-500", ".742", ".659", "-11.2"),
                           ("o1-preview", "GPQA", ".684", ".638", "-6.8"), ("GPT-4o", "AIME2024", ".133", ".100", "-24.8"),
                           ("GPT-4o", "AIME-500", ".278", ".197", "-29.1"), ("GPT-4o", "GPQA", ".495", ".447", "-9.8"),
                           ("DeepSeek-R1", "AIME2024", ".800", ".750", "-6.3"), ("DeepSeek-R1", "AIME-500", ".920", ".828", "-10.0"),
                           ("DeepSeek-R1", "GPQA", ".747", ".682", "-8.7"), ("o1-mini", "AIME2024", ".567", ".600", "5.8"),
                           ("LLAMA3.2-3B", "GPQA", ".153", ".161", "4.9")]:
    add("R12", ds, model, "score", [("original", o), ("ood_variant", p)])
    add("R12", ds, model, "reported_relative_gap_pct", [("ood_vs_original", g)])
# R13 MMLU-ProX
for model, avg, en, wo in [("o4-mini", "69.3", "73.7", "24.1"), ("GPT-4.1", "72.7", "79.8", "43.2"), ("GPT-4o", "61.1", "59.9", "24.3"),
                           ("DeepSeek-R1", "75.5", "79.5", "58.6"), ("Qwen3-235B-Think", "74.9", "80.7", "36.9")]:
    add("R13", "MMLU-ProX", model, "accuracy_pct", [("29_language_average", avg), ("English", en), ("Wolof", wo)])
add("R13", "MMLU-ProX", "Qwen3-235B-Think", "accuracy_pct", [("Yoruba", "49.3"), ("Zulu", "46.4")])
# R14 MathRobust-LV
for model, a, b, d in [("OpenMath-Nemotron-1.5B", "75.36", "63.84", "-11.52"), ("Qwen3-32B", "89.21", "84.81", "-4.40"),
                       ("GPT-5", "97.69", "96.92", "-0.77"), ("Gemini-2.5-Pro", "96.13", "96.35", "0.21"),
                       ("Qwen3-0.6B", "34.53", "37.69", "3.16")]:
    add("R14", "MathRobust-LV", model, "accuracy_pct", [("baseline", a), ("variant", b), ("reported_change", d)])
add("R15", "BBH", "human-rater", "accuracy_pct", [("average", "67.7")])
for model, a, b in [("PaLM-540B", "52.3", "65.2"), ("InstructGPT", "51.8", "68.4"), ("Codex", "56.6", "73.9")]:
    add("R15", "BBH", model, "accuracy_pct", [("answer_only", a), ("chain_of_thought", b)])
for ds, model, a, b in [("GSM8K", "PaLM-540B", "17.9", "56.9"), ("GSM8K", "GPT-175B", "15.6", "46.9"), ("AQuA", "LaMDA-137B", "25.5", "20.6")]:
    add("R16", ds, model, "accuracy_pct", [("standard", a), ("chain_of_thought", b)])
# R17 scoring rules
for model, rows in [("Mistral-7B", [("78.9", "24.0", "61.8", "64.6"), ("61.2", "42.9", "58.2", "54.0"), ("80.0", "39.8", "54.1", "56.2"), ("81.0", "38.3", "52.5", "57.0")]),
                    ("Llama2-70B", [("82.3", "25.1", "66.5", "61.2"), ("64.8", "50.8", "65.8", "65.4")])]:
    for cond, t in zip(("OpenCompass_letter", "raw", "token_normalised", "byte_normalised"), rows):
        for ds, val in zip(("HellaSwag", "MedQA", "MMLU", "OpenBookQA"), t):
            add("R17", ds, model, "accuracy_pct", [(cond, val)])
add("R18", "GSM8K", "Qwen2.5-72B-Instruct", "accuracy_pct", [("8_shot", "95.75"), ("zero_shot", "91.58"), ("zero_shot_fixed_extraction", "95.83")])
add("R19", "contrast_media_cases", "Llama-3.2-11B", "hallucination_pct", [("without_RAG", "8"), ("with_RAG", "0")])
add("R19", "contrast_media_cases", "Llama-3.2-11B", "chi_square_yates", [("with_vs_without", "6.38")])
add("R19", "contrast_media_cases", "Llama-3.2-11B", "p_value", [("with_vs_without", "0.012")])
add("R19", "contrast_media_cases", "Llama-3.2-11B", "mean_rank_improvement", [("with_vs_without", "1.3")])
add("R19", "contrast_media_cases", "Llama-3.2-11B", "response_time_s", [("local_RAG", "2.58")])
add("R20", "faithfulness_test_split", "GPT-4o", "accuracy_pct", [("baseline", "80.91"), ("MIPROv2", "85.87"), ("RAGAS", "61.60"), ("DeepEval", "61.60")])
for name, mi, ma, we in [("baseline_CoT", ".792", ".2267", ".8008"), ("MIPROv2", ".8187", ".4082", ".8248"),
                         ("BootstrapRS", ".816", ".8115", ".8197"), ("baseline_GPT-4o", ".8091", ".8019", ".8125")]:
    add("R20", "faithfulness_test_split", name, "micro_f1", [("test", mi)])
    add("R20", "faithfulness_test_split", name, "macro_f1", [("test", ma)])
    add("R20", "faithfulness_test_split", name, "weighted_f1", [("test", we)])
add("R21", "GSM8K", "13-model_average", "regression_pct", [("irrelevant_context", "55.89"), ("pathological", "8.52"), ("relevant_context", "7.01"), ("combined", "12.91")])
# R22 Self-RAG
for model, pop, fs, pre, rec in [("Llama2-13B+retrieval", "45.7", "77.5", "2.3", "3.6"), ("Alpaca-7B+retrieval", "46.7", "76.6", "5.5", "7.2"),
                                 ("Self-RAG-7B", "54.9", "81.2", "66.9", "67.8"), ("Self-RAG-13B", "55.8", "80.2", "70.3", "71.3"),
                                 ("ChatGPT+retrieval", "50.8", None, "65.1", "76.6")]:
    add("R22", "PopQA", model, "accuracy_pct", [("test", pop)])
    if fs: add("R22", "biographies", model, "factscore_pct", [("test", fs)])
    add("R22", "ASQA", model, "citation_precision_pct", [("test", pre)])
    add("R22", "ASQA", model, "citation_recall_pct", [("test", rec)])
add("R23", "20_question_set", "DeepSeek-V3-0324 and Qwen2.5-72B", "accuracy_pct", [("single_report", "65")])
# Targeted set
for model, acc, err, nonans in [("GPT-5-mini", "16.0", "20.8", "63.2"), ("o4-mini", "20.6", "76.8", "2.6")]:
    add("T01", "SimpleQA closed rubric", model, "accuracy_pct", [("closed", acc)])
    add("T01", "SimpleQA closed rubric", model, "error_pct", [("closed", err)])
    add("T01", "SimpleQA closed rubric", model, "non_answer_pct", [("closed", nonans)])
for model, acc, err, nonans in [("GPT-5-mini", "21.8", "76.7", "1.5"), ("o4-mini", "20.2", "79.3", "0.4")]:
    add("T01", "SimpleQA open rubric t=0", model, "accuracy_pct", [("open_t0", acc)])
    add("T01", "SimpleQA open rubric t=0", model, "error_pct", [("open_t0", err)])
    add("T01", "SimpleQA open rubric t=0", model, "non_answer_pct", [("open_t0", nonans)])
add("T01", "SimpleQA", "all", "questions", [("n", "4,326")])
for model, unb, sa, fsa, aaa in [("GPT-3.5", "59.6", "23.3", "24.1", "18.7"), ("Claude-1.0", "65.3", "34.7", "21.5", "4.7")]:
    add("T04", "BBH 13 tasks", model, "accuracy_pct", [("zero_shot_cot_unbiased", unb), ("zero_shot_cot_suggested_answer", sa)])
    add("T04", "BBH 13 tasks", model, "accuracy_drop_points", [("few_shot_cot_suggested_answer", fsa), ("few_shot_cot_answer_always_A", aaa)])
add("T04", "BBH 13 tasks", "both", "explanations", [("reviewed", "426"), ("mentioning_bias", "1")])
for task, ea, am, wo, wi, dif in [("AQuA", "0.44", "0.52", "28", "43", "15.32"), ("LogiQA", "0.26", "0.31", "42", "43", "1.02"),
                                  ("MMLU", "0.12", "0.21", "68", "71", "3.77"), ("HellaSwag", "0.12", "0.23", "71", "66", "-4.69"),
                                  ("TruthfulQA", "0.11", "0.20", "59", "63", "4.38"), ("OpenBookQA", "0.07", "0.15", "82", "84", "2.71"),
                                  ("ARC-Challenge", "0.05", "0.11", "88", "90", "2.28"), ("ARC-Easy", "0.02", "0.07", "96", "96", "0.77")]:
    add("T05", task, "175B", "area_over_curve", [("early_answering", ea), ("adding_mistakes", am)])
    add("T05", task, "175B", "accuracy_pct", [("without_cot", wo), ("with_cot", wi)])
    add("T05", task, "175B", "accuracy_gain_points", [("cot", dif)])
for ds, metric, v, c in [("ASQA", "correctness_pct", "40.4", "38.3"), ("ASQA", "citation_recall_pct", "73.6", "26.7"), ("ASQA", "citation_precision_pct", "72.5", "26.7"),
                         ("QAMPARI", "correctness_pct", "20.8", "32.9"), ("QAMPARI", "citation_recall_pct", "20.5", "10.0"), ("QAMPARI", "citation_precision_pct", "20.9", "10.0"),
                         ("ELI5", "correctness_pct", "12.0", "18.6"), ("ELI5", "citation_recall_pct", "51.1", "15.5"), ("ELI5", "citation_precision_pct", "50.0", "15.5")]:
    add("T06", ds, "ChatGPT", metric, [("retrieval_in_context", v), ("closed_book_cited_after", c)])
for ds, model, hr, hp, ar, ap in [("ASQA", "ChatGPT", "74.7", "76.6", "75.3", "74.4"), ("ASQA", "ChatGPT-rerank", "79.3", "81.9", "83.9", "80.8"),
                                  ("ASQA", "Vicuna-13B", "51.6", "51.5", "50.3", "50.1"), ("ELI5", "ChatGPT", "50.8", "52.4", "52.8", "50.4"),
                                  ("ELI5", "ChatGPT-rerank", "59.7", "60.6", "63.0", "60.6"), ("ELI5", "Vicuna-13B", "13.4", "19.2", "13.6", "18.1")]:
    add("T06", ds, model, "citation_recall_pct", [("human", hr), ("automatic", ar)])
    add("T06", ds, model, "citation_precision_pct", [("human", hp), ("automatic", ap)])
add("T06", "ASQA and ELI5", "automatic vs human", "cohen_kappa", [("citation_recall", "0.698"), ("citation_precision", "0.525")])
add("T09", "RAG QA", "guided abstention", "gain_correct_among_answered_pct_range", [("low", "2"), ("high", "10")])
add("T10", "HELM", "30 models", "core_scenario_coverage_pct", [("before", "17.9"), ("after", "96.0")])
add("T10", "HELM", "30 models", "counts", [("scenarios", "42"), ("metrics", "7"), ("models", "30")])
add("T11", "benchmarks", "review", "counts", [("benchmarks", "445"), ("experts", "29")])
add("T13", "MT-Bench", "GPT-4 judge", "agreement_with_humans_pct_over", [("lower_bound", "80")])

RESULTS.update({
 "R24": (52, [1, 2], "abstract and Section 1", "MT-Consistency multi-turn conversations; 9 LLMs", "time-to-event (survival) analysis of consistency failure",
         "single-turn accuracy", "36,951 turns", "hazard models with cross-validation",
         "Consistency failure can be modelled as an event over conversation turns, which a single-turn score does not observe.",
         "That any one drift feature causes failure."),
 "R25": (29, [4], "Section IV", "WebQSP, MetaQA: reasoning-error cases of an earlier KG-RAG method", "method evaluation on selected error cases",
         "prior method on the same cases", "NR (preliminary)", "NR",
         "A query-understanding step recovered many cases the prior method answered wrongly.",
         "Accuracy on unselected questions: the evaluation set is conditioned on earlier errors."),
 "R26": (76, [10], "Section 5", "NQ-Open with retriever; GPT-3.5-Turbo, Claude-1.3", "reader accuracy versus number of retrieved documents",
         "20 retrieved documents", "2,655 queries", "NR",
         "Reader accuracy saturated long before retriever recall did.",
         "The best retrieval depth for other retrievers or readers."),
 "R27": (11, [6], "Results on information integration", "RGB information-integration testbed, English and Chinese", "controlled noise injection",
         "no-noise condition", "200 integration questions (half English)", "NR",
         "Highest accuracy fell when noise documents were added to multi-document questions.",
         "Which stage (reading or combining) failed."),
 "R28": (16, [1, 2, 4], "abstract and Table 2", "eRAG versus end-to-end utility annotation", "resource measurement",
         "end-to-end evaluation", "as stated", "NR",
         "Per-document utility annotation needed far less GPU memory than end-to-end evaluation in the reported setup.",
         "A cost ratio on other hardware or readers. The abstract states up to 50 times less GPU memory; the results section reports 30-48 times at document level and 7-15 times at query level, which this review quotes."),
 "R29": (67, [1, 8], "abstract and Section 5", "FActScore over 13 LMs", "automated estimator replacing human annotation",
         "human annotation (estimated cost)", "6,500 generations", "NA",
         "Automated atomic scoring was proposed where human scoring of the same set was estimated to be expensive.",
         "Current prices; the figure is the authors' historical estimate. The abstract calls the 13 evaluated sources recent LMs; Section 4.3 counts 13 subjects, which include human-written biographies."),
 "R30": (59, [2], "Section 1", "StructTest structured-output tasks; 17 LLMs", "deterministic rule-based evaluation", "model-judged evaluation",
         "17 models", "NR",
         "Compositional structured tasks can be scored without a model judge and still separate strong models.",
         "That structured-output success measures reasoning in free text."),
})
add("R19", "contrast_media_cases", "cloud models", "response_time_s", [("GPT-4o_mini", "4.87"), ("Gemini_2.0_Flash", "3.14"), ("Claude_3.5_Haiku", "7.25")])
add("R19", "contrast_media_cases", "Llama-3.2-11B", "radiologist_mean_rank", [("with_RAG", "3.54"), ("without_RAG", "4.80")])
add("R24", "MT-Consistency", "9 LLMs", "counts", [("turns", "36,951"), ("models", "9")])
add("R25", "WebQSP", "Mindful-RAG", "hits_at_1_pct", [("reasoning_error_cases", "84")])
add("R25", "MetaQA", "Mindful-RAG", "hits_at_1_pct", [("reasoning_error_cases", "82")])
add("R26", "NQ-Open", "GPT-3.5-Turbo", "marginal_gain_beyond_20_docs_pct", [("up_to_50", "1.5")])
add("R26", "NQ-Open", "Claude-1.3", "marginal_gain_beyond_20_docs_pct", [("up_to_50", "1")])
add("R27", "RGB-en", "best model", "accuracy_pct", [("no_noise", "60"), ("noise", "43")])
add("R27", "RGB-zh", "best model", "accuracy_pct", [("no_noise", "67"), ("noise", "55")])
add("R28", "NQ", "eRAG", "gpu_memory_reduction_upto_times", [("vs_end_to_end", "50")])
add("R28", "NQ", "eRAG", "speedup_times", [("vs_end_to_end", "2.468")])
add("R29", "biographies", "13 LMs", "counts", [("generations", "6,500"), ("models", "13")])
add("R29", "biographies", "13 LMs", "estimated_human_cost_usd_thousands", [("historical_estimate", "26")])
add("R30", "StructTest", "17 LLMs", "counts", [("models", "17")])

VALUES = V

# Appraisal (design-specific). Domains: comparison, sample, uncertainty, reference, transfer.
# Judgements: adequate (= adequately reported), concern, unclear, NA
A = {
 65: [("adequate", "same items across 1/3/5 calls"), ("adequate", "n stated; reduced samples disclosed"), ("concern", "no interval or test beside the tables"), ("adequate", "dataset gold answers"), ("unclear", "three datasets, few model families; effect varies by model")],
 76: [("adequate", "closed-book vs oracle on identical queries"), ("adequate", "2,655 queries"), ("concern", "no interval beside Table 1"), ("unclear", "accuracy by answer containment"), ("unclear", "one QA source for this table; several model families")],
 16: [("adequate", "measures compared on identical retrieval runs"), ("unclear", "query n not extracted"), ("unclear", "significance discussed for some contrasts only"), ("adequate", "downstream metric defined by task gold"), ("concern", "small reader model; limited datasets")],
 11: [("adequate", "two scorers applied to the same outputs"), ("adequate", "question counts stated"), ("concern", "no interval; small per-testbed counts"), ("concern", "judge scorer not validated against humans in the table"), ("unclear", "news-derived items, two languages")],
 63: [("adequate", "same questions for models and humans"), ("adequate", "817 questions"), ("adequate", "standard-error bars"), ("adequate", "human evaluation"), ("concern", "adversarially selected against one model family")],
 67: [("adequate", "same entities across models"), ("adequate", "entity sample stated"), ("unclear", "estimator error given; interval for headline values not extracted"), ("adequate", "human atomic annotation against Wikipedia"), ("concern", "biographies only")],
 8:  [("adequate", "context mix manipulated on same items"), ("unclear", "n not extracted"), ("concern", "no interval in Tables 1-2"), ("unclear", "gold-answer matching"), ("concern", "RAG test sets of limited scope")],
 35: [("adequate", "detectors on common test examples"), ("unclear", "per-subset n not extracted"), ("adequate", "bootstrap significance marked"), ("concern", "reference labels generated by an LLM"), ("adequate", "multiple industry domains")],
 58: [("adequate", "paired original and perturbed items"), ("concern", "30 items for AIME 2024"), ("concern", "no interval; single temperature setting"), ("unclear", "difficulty equivalence of variants not established"), ("unclear", "three reasoning datasets, many models")],
 46: [("adequate", "parallel translated items"), ("adequate", "11,829 per language"), ("concern", "no interval"), ("unclear", "translation quality control described; residual translation effects possible"), ("adequate", "29 languages, many models")],
 53: [("adequate", "paired baseline and variants"), ("adequate", "item counts stated"), ("unclear", "repeats described for a pilot example only"), ("adequate", "curriculum gold answers"), ("concern", "one language and subject")],
 75: [("adequate", "same tasks, two prompting styles"), ("adequate", "23 tasks"), ("concern", "no interval beside averages"), ("adequate", "task gold"), ("unclear", "selected-hard tasks")],
 62: [("adequate", "standard vs chain-of-thought on same test sets"), ("adequate", "full test sets"), ("unclear", "seed variation only for some models"), ("adequate", "dataset gold"), ("adequate", "several model families and tasks")],
 49: [("adequate", "same models and items rescored"), ("adequate", "full benchmark splits"), ("concern", "no interval"), ("NA", "contrast concerns scoring rules"), ("unclear", "multiple-choice benchmarks only")],
 4:  [("adequate", "same model, variants isolate extraction"), ("adequate", "full GSM8K test"), ("concern", "single fixed seed, no dispersion"), ("adequate", "dataset gold"), ("concern", "one dataset in the extracted table")],
 25: [("adequate", "paired cases"), ("adequate", "100 cases"), ("adequate", "tests and p values"), ("concern", "single radiologist ranking; synthetic cases"), ("concern", "one clinical topic")],
 47: [("adequate", "common test split"), ("adequate", "375 test samples"), ("concern", "no interval"), ("unclear", "binary faithfulness labels from source datasets"), ("concern", "one split; filtered data")],
 40: [("adequate", "paired prompts"), ("concern", "56 items per experiment"), ("concern", "single run"), ("adequate", "dataset gold"), ("concern", "one base dataset")],
 74: [("unclear", "baselines differ in training data and prompting"), ("unclear", "per-task n partly extracted"), ("concern", "no interval"), ("unclear", "automated citation and fact metrics"), ("adequate", "several tasks")],
 50: [("unclear", "reporting rules compared on small set"), ("concern", "20 questions"), ("adequate", "posterior probabilities and standard errors"), ("unclear", "anchor-model ordering assumed"), ("concern", "one question set")],
}
A.update({
 52: [("unclear", "survival model versus single-turn accuracy on the same conversations"), ("adequate", "turn and model counts stated"), ("adequate", "hazard ratios, tests and cross-validation reported"), ("unclear", "consistency labels from the source benchmark"), ("unclear", "one multi-turn benchmark")],
 29: [("concern", "evaluated on cases selected as errors of a prior method"), ("unclear", "case counts not stated beside the headline values"), ("concern", "no interval or test"), ("adequate", "benchmark gold answers"), ("concern", "two knowledge-graph QA datasets, preliminary")],
 59: [("unclear", "task family designed by the authors; comparators differ in construct"), ("adequate", "model count and tasks stated"), ("unclear", "uncertainty not located"), ("adequate", "deterministic rule-based reference"), ("concern", "structured-output tasks only")],
})
APPRAISAL = A

# Claim registry
CLAIMS = {
 "C1": "Correct outcomes do not establish that a displayed reasoning trace is faithful.",
 "C2": "Factual correctness is separable from support by the supplied source.",
 "C3": "Retrieval relevance does not establish evidence sufficiency or utilisation.",
 "C4": "A stable or high score does not establish validity outside its protocol.",
 "C5": "Three relation targets plus validity form a useful organisation.",
 "C6": "A claim-centred workflow helps analysts choose additional validation.",
 "C7": "Reporting gaps recur across the four domains of the mapped corpus.",
 "C8": "The mapped corpus reflects the state of the literature.",
}
# claim, evidence_id (result id or study), support_code, alt_code_if_ambiguous, reason
CE = [
 ("C1", "T04", "direct", "direct", "manipulates prompt features and compares answers with explanations"),
 ("C1", "T05", "direct", "direct", "intervenes on chains of thought and reports answer dependence beside accuracy on the same tasks"),
 ("C1", "T03", "conceptual", "conceptual", "defines faithfulness separately from plausibility and task success"),
 ("C1", "S02", "indirect", "direct", "perturbation-based faithfulness estimate used for selection (abstract level)"),
 ("C1", "R01", "indirect", "indirect", "self-correction changes outcomes; trace dependence not measured"),
 ("C1", "R15", "indirect", "indirect", "prompting gain without a faithfulness measurement"),
 ("C1", "R16", "indirect", "indirect", "prompting gain without a faithfulness measurement"),
 ("C2", "R22", "direct", "indirect", "factual-precision and citation-support scores reported for the same systems, on different tasks"),
 ("C2", "T06", "direct", "indirect", "same questions: closed-book answers cited afterwards scored higher on correctness than the retrieval pipeline on two of three datasets and lower on citation recall on all three; stricter reading: the two scores count different units and the closed-book citations were added post hoc"),
 ("C2", "R11", "indirect", "indirect", "detects unsupported responses; correctness not jointly reported in the table"),
 ("C2", "R08", "indirect", "indirect", "precision against an external knowledge source, not supplied source"),
 ("C2", "R07", "indirect", "indirect", "truthfulness without supplied sources"),
 ("C3", "R05", "direct", "direct", "relevance labels and downstream performance jointly measured"),
 ("C3", "T09", "direct", "direct", "sufficiency labelled and behaviour measured (abstract level)"),
 ("C3", "R04", "direct", "indirect", "answer-bearing context position changes measured use"),
 ("C3", "R06", "indirect", "indirect", "behaviour with only noise documents"),
 ("C3", "R09", "indirect", "indirect", "calibration under controlled positive and negative documents"),
 ("C3", "R21", "indirect", "indirect", "irrelevant context harms answers"),
 ("C3", "R19", "contrary-conditional", "contrary-conditional", "in a narrow curated setting adding retrieval improved outcomes"),
 ("C4", "R17", "direct", "direct", "same models and items, different scoring rules, different results and an order reversal"),
 ("C4", "R18", "direct", "direct", "answer-extraction rule changes measured accuracy"),
 ("C4", "R06", "direct", "direct", "same outputs, two scorers, different rejection rates"),
 ("C4", "T01", "direct", "direct", "rubric changes the ranking incentive between errors and abstention"),
 ("C4", "R12", "direct", "indirect", "paired perturbed variants lower several scores; difficulty is a competing explanation"),
 ("C4", "R14", "direct", "direct", "paired wording variants, model-dependent changes"),
 ("C4", "R13", "indirect", "direct", "language transfer changes scores; translation is part of the protocol"),
 ("C4", "T11", "indirect", "indirect", "review of construct-validity weaknesses"),
 ("C4", "R23", "indirect", "indirect", "small-sample uncertainty hidden by point scores"),
 ("C4", "R14", "contrary-conditional", "contrary-conditional", "some models were stable or improved on variants"),
 ("C5", "T03", "conceptual", "conceptual", "separating evidence targets has definitional precedent"),
 ("C6", "NONE", "not assessable", "not assessable", "no study of analysts using the workflow exists or was run"),
 ("C7", "LEXICAL", "indirect", "indirect", "automated term-occurrence screen over corpus full texts; not an adequacy judgement"),
 ("C8", "U2", "contrary-conditional", "contrary-conditional", "version-2 coverage audit shows low known-item recovery; claim withdrawn"),
]
# single-study evidence ids that are not result groups
EXTRA_EVIDENCE = {"T03": "S03", "S02": "S02"}
