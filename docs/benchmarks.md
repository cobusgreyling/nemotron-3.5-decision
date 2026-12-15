# Benchmarks

Numbers in this file are copied from the NVFP4 model card at commit `ef1a265d1bb1cf78685ef48cf249a9e3e0b28535`, and from NVIDIA's technical blog of 15 December 2026. They are not measurements from this repository. The leaderboard runs used throughput mode (`state_sees_no_questions`), also called packed mode. Accuracy mode can score differently. The card says so.

Two boards share the words "Decision Index". They do not share a scale.

## Headline

| Board | Score | Setup named by the source |
| --- | --- | --- |
| [Artificial Analysis Decision Index v2.1](https://artificialanalysis.ai/evaluations/artificial-analysis-decision-index) | 66 | NVFP4, throughput mode, DeepInfra-hosted endpoint |
| [Decision Index 0.4.1](https://multimodalart-jev-decision-index.static.hf.space/index.html), Full | 56.53 | NVFP4, throughput mode, one NVIDIA RTX PRO 6000 |

Artificial Analysis described the 66 as tied for first among open-weight decision models under 10B parameters on that date, level with Base Labs Elephant 9B and ahead of Perplexity Decider Flash v1.3 at 64. The same note puts the model next to TypeSafe Jev 1.14 and Google Gemini Decision 1, both 66, and ahead of OpenAI GPT-6 Luna (Decisions) at 60. Treat that as Artificial Analysis's ranking on 15 December 2026.

Latency is two different clocks:

- Artificial Analysis: about 98 ms average time per task on the pre-release DeepInfra NVFP4 endpoint.
- NVIDIA's blog, citing the Decision Index: median latency about 18 ms per decision on one RTX PRO 6000, the lowest of the models on that board with 5B to 10B parameters.

## Artificial Analysis components

The score column is index points. Lower Brier scores are better probability estimates.

| Evaluation | Score | Accuracy or pass rate | Non-hallucination rate | Brier |
| --- | --- | --- | --- | --- |
| AA-Paperclip | 58 | 40% all-pass rate | — | 0.23 |
| EvalSafe-O\*NET-AA | 83 | 76% accuracy | — | 0.14 |
| When2Call | 95 | 95% accuracy | — | 0.04 |
| AA-Omniscience-Decision v1.1 | 57 | 11% accuracy | 95% | 0.27 |
| HLE-MultiChoice v1.1 | 48 | 0% accuracy | 90% | 0.18 |
| AA-Symmetry v1.1 | 75 | 48% all-pass permutation rate | — | — |

Artificial Analysis, on 15 December 2026, wrote that the AA-Paperclip score sits in line with Jev 1.14 (58), Gemini Decision 1 (57), and Mercury Decide (57), and ahead of GPT-6 Luna (Decisions) (53). That comparison is theirs, not a row on the model card.

## Decision Index 0.4.1

The Hugging Face leaderboard maintainers ran the NVFP4 checkpoint in throughput mode on one RTX PRO 6000. They excluded one private new-domain test because of evidence of training-data overlap, then rescaled the remaining tests with the same reference models. The card says the leaderboard rounds each displayed value on its own.

| Component | Reported score before rescaling | Score on the public scale | Weight in the Full score |
| --- | --- | --- | --- |
| Private tests of the same skills | 62.44 | 62.11 | 60% |
| Private tasks from new domains | 36.85 | 48.15 | 40% |
| Public index | — | 70.61 | 0% |

The Full score is 56.53. The public index is reported beside it and is not a term in that Full score.

### Public index

The card lists 37 benchmarks in the public index. The metric shown is the original metric times 100. Methodology: [Decision Index methodology](https://multimodalart-jev-decision-index.static.hf.space/methodology.html).

| Category | Benchmark | Metric | Result (×100) |
| --- | --- | --- | --- |
| Knowledge & Reasoning | MMLU-Pro | accuracy | 66.80 |
| Knowledge & Reasoning | GPQA Diamond | accuracy | 46.43 |
| Knowledge & Reasoning | GSM8K | accuracy (4- and 10-choice) | 79.68 |
| Knowledge & Reasoning | MuSR | accuracy | 90.29 |
| Knowledge & Reasoning | SATA-Bench | case exact accuracy | 40.12 |
| Knowledge & Reasoning | CRUXEval | accuracy | 88.25 |
| Knowledge & Reasoning | CLadder | accuracy | 96.56 |
| Knowledge & Reasoning | HLE | accuracy | 13.17 |
| Knowledge & Reasoning | BBH | accuracy | 94.50 |
| Knowledge & Reasoning | ChessBench | accuracy | 29.78 |
| Knowledge & Reasoning | WinoGrande | accuracy | 91.87 |
| Language Understanding | ContractNLI | macro-F1 | 82.44 |
| Language Understanding | ANLI | macro-F1 | 75.59 |
| Language Understanding | ACOS | per-review F1 | 57.65 |
| Language Understanding | FinEntity | macro-F1 | 91.69 |
| Language Understanding | iSarcasmEval | Sarcasm F1, track A, English | 70.05 |
| Language Understanding | VAST | macro-F1 | 79.82 |
| Language Understanding | NLI4CT | macro-F1 | 83.13 |
| Language Understanding | HellaSwag | accuracy | 94.51 |
| Language Understanding | RAGTruth | F1 on hallucinated class | 80.31 |
| Retrieval & Classification | BRIGHT | nDCG@10 | 41.56 |
| Retrieval & Classification | Amazon ESCI | macro-F1 | 62.12 |
| Retrieval & Classification | BANKING77 | macro-F1 | 91.53 |
| Retrieval & Classification | CLINC150+OOS | macro-F1 | 96.68 |
| Retrieval & Classification | PhishNChips phishing decisions | accuracy | 98.80 |
| Retrieval & Classification | HoVer | accuracy | 85.22 |
| Tools & Automation | BFCL | case exact accuracy | 98.05 |
| Tools & Automation | ToolRet | nDCG@10 | 69.75 |
| Tools & Automation | API-Bank | accuracy | 92.32 |
| Tools & Automation | Home appliance simulator | case exact accuracy | 100.00 |
| Tools & Automation | When2Call | accuracy | 91.48 |
| Arts & Human Taste | BPoMP | accuracy | 96.72 |
| Arts & Human Taste | Humicroedit | accuracy | 63.28 |
| Arts & Human Taste | POP909-CL | accuracy | 81.15 |
| Arts & Human Taste | cfcolor | accuracy | 67.30 |
| Arts & Human Taste | Habermas Machine | accuracy | 62.17 |
| Arts & Human Taste | New Yorker | accuracy | 74.81 |

Five further results sit outside that public index. The card flags two of them. SGD/SGD-X includes later dialogue turns in the input. The RouterBench prompt reveals the preferred route.

| Category | Benchmark | Metric | Result (×100) |
| --- | --- | --- | --- |
| Knowledge & Reasoning | ARC-Easy | accuracy | 98.61 |
| Knowledge & Reasoning | ARC-Challenge | accuracy | 96.16 |
| Knowledge & Reasoning | MMLU | accuracy | 81.14 |
| Retrieval & Classification | SGD/SGD-X | macro-F1 | 69.81 |
| Tools & Automation | RouterBench | selected quality (quality objective) | 79.73 |

## What NVIDIA reported from early users

These figures are from NVIDIA's blog on 15 December 2026. Each one is a partner's own task. They are not comparable with each other, and they were not rerun for this guide.

- CrowdStrike fine-tuned the model to triage cybersecurity detections. NVIDIA reports a 15% relative improvement in accuracy at about one-fifth of the compute, on an evaluation dataset.
- Thoughtworks, on a banking-assistant benchmark, reports 59 of 66 hidden prompt injections caught and 72 of 72 cases of a customer typing sensitive data. NVIDIA says the checks took 0.48 seconds per message, against 14.2 seconds for Nemotron 3.5 Lightning reasoning through the same checks.
- SAP, with the business rule stated in the prompt, reports 98.7% of 4,062 held-out invoice-to-pay decisions correct, and duplicate invoices caught in nearly 100% of cases.
- Docusign, after a short LoRA run, reports document-classification F1 moving from about 66% to 82%. On a separate legal-benchmark task, NVIDIA reports agreement with reference judgments moving from about 93% to 94% after about three hours on one GPU.
- Plurai reports its own decision-benchmark score moving from 37.6% to 52.3% after post-training.
- WRITER reports Palmyra Signal, a post-trained decision model for lead scoring, with a 17-point accuracy gain. The blog's chart labels the same task 55.0 before and 72.0 after.

The open post-training path NVIDIA points to is the [NeMo AutoModel recipe](https://docs.nvidia.com/nemo/automodel/recipes-e2e-examples/nemotron-3-5-decision) and the [PyTorch decision-model recipe](https://github.com/NVIDIA/model-distillation-finetuning-recipes/blob/main/docs/decision_model_finetuning.md).
