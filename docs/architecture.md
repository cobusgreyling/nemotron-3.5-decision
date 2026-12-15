# Architecture

Checked 15 December 2026 against `config.json` and `decision.json` on the BF16 commit `23d5cfcfa6df559b92b1d4be81c7d980055f829e`, and against the NVFP4 model card.

## The network

`config.json` names the architecture `NemotronForDecision` and the model type `ministral3`. Attention is not causal: `is_causal` is false. The NVFP4 card calls that a Ministral 3 dense Transformer with bidirectional attention.

| Field | Value in `config.json` |
| --- | --- |
| Layers | 34 |
| Hidden size | 4096 |
| Intermediate size | 14336 |
| Activation | SiLU |
| Attention heads | 32 |
| KV heads | 8 |
| Head dim | 128 |
| Vocabulary | 131,072 |
| Mask / readout token | 100 |
| State-end token | 101 |
| `tie_word_embeddings` | false |
| `torch_dtype` | bfloat16 |
| `use_cache` | false |
| Transformers version in the config | 5.23.0 |

The Safetensors header counts 8,489,553,920 parameters. The card rounds that to 8.49B. The NVFP4 repo has the same count. Its dtype split on 15 December 2026 was 1,074,024,448 BF16, 1,761,607,680 FP8 E4M3, and 5,653,921,792 8-bit unsigned values.

NVIDIA developed the BF16 decision model from [Nemotron-Labs-Diffusion-8B](https://huggingface.co/nvidia/Nemotron-Labs-Diffusion-8B). That checkpoint sits on [Ministral-3-8B-Instruct-2512-BF16](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512-BF16). The card says the decision post-training mix is more than 19 million rows, decontaminated against Decision Index v0.3, JevBench, and the Artificial Analysis Decision Index.

## How a read is scored

`decision.json` is the prompt contract:

| Field | Value |
| --- | --- |
| `decision_attention_layout` | `state_sees_own_question` |
| `max_input_tokens` | 131,072 |
| `max_questions` | 512 |
| `max_candidates_per_read` | 1,024 |
| `readout_token_id` | 100 |
| `state_end_token_id` | 101 |
| `noul_options` | `false`, then `true`, coded as `A` and `B` |
| Temperature | 1.0 for choice, score, and noul |

Choice and score questions draw option codes from the `labels` list in that file. The card caps a single choice or score question at 256 options. A shared-state read can hold 1,024 options across its questions. Inputs over the active limit are rejected, not truncated.

A serving stack can set a lower limit. The SGLang and vLLM examples on the card use 32,768 tokens. vLLM also reserves one token for the readout, so `--max-model-len 32768` accepts 32,767 input tokens.

## Two layouts

```text
state_sees_own_question (default)      state_sees_no_questions

     S1  Q1  S2  Q2                         S   Q1  Q2
S1   ■   ■   ·   ·                     S    ■   ·   ·
Q1   ■   ■   ·   ·                     Q1   ■   ■   ·
S2   ·   ·   ■   ■                     Q2   ■   ·   ■
Q2   ·   ·   ■   ■

S = state   Q = question   ■ = row attends to column   · = blocked
```

Accuracy mode pairs the state with one question. Throughput mode shares one copy of the state. The state attends only to itself. Each question attends to the state and to its own block. The card says the shared layout can change the prediction, and it tells you to compare both on your workload.

In vLLM the card's switch is `--hf-overrides.decision_attention_layout state_sees_no_questions`, or a per-request `read_kwargs.decision_attention_layout`.

## Context, in one distinction

`max_position_embeddings` is 262,144. RoPE is YaRN with factor 16 from an original 16,384. `model_max_length` is 131,073. `decision.json` sets `max_input_tokens` to 131,072.

Use 131,072 as the published read limit. The larger position table is the scaled rope, not a promise that a 256K read is accepted.

## What comes back

The card describes three result shapes, returned together, with no generated text and no streaming:

- **choice** returns the selected option, a probability for each option, and a confidence value.
- **noul** returns the probability of true. vLLM responses also include `probabilities` and `confidence`.
- **score** returns an expected level index, a probability per level, and a confidence value.

The card says confidence is not a calibrated probability of correctness.
