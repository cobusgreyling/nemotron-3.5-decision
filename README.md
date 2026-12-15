<p align="center">
  <img src="https://cdn.jsdelivr.net/gh/cobusgreyling/nemotron-3.5-decision@main/assets/header.png" alt="Nemotron 3.5 Decision. NVIDIA green on black." width="1600">
</p>

**NVIDIA Nemotron 3.5 Decision is an open 8B model that returns a probability for every option you supply.** NVIDIA released the weights, the API catalog entry, and a NIM container on 15 December 2026. You download the checkpoint from Hugging Face under OpenMDW 1.1, call the hosted NIM, or run the container on your own GPU.

This is an unofficial community guide. It is not affiliated with NVIDIA, and it does not host the weights.

[Download](docs/download.md) · [Call the NIM](docs/nim.md) · [Architecture](docs/architecture.md) · [Benchmarks](docs/benchmarks.md) · [License](docs/license.md)

Facts below were checked on 15 December 2026 against the [NVFP4 model card](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4) (commit `ef1a265d1bb1cf78685ef48cf249a9e3e0b28535`), the [BF16 model card](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16) (commit `23d5cfcfa6df559b92b1d4be81c7d980055f829e`), `config.json` and `decision.json` on that BF16 commit, the [NGC NIM container](https://catalog.ngc.nvidia.com/orgs/nim/nvidia/containers/nemotron-3.5-decision-8b) tag `2.1.8`, `GET /v1/models` on `integrate.api.nvidia.com`, and the [NVIDIA technical blog](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/) of the same day. Rankings move. Use the official pages linked at the bottom when you deploy.

## What it does

A chat model answers by writing. Ask it whether a ticket is urgent and it often writes a paragraph. Your application then has to parse a yes or a no out of that paragraph, with no probability attached.

Nemotron 3.5 Decision does not write the answer. You send three things:

1. **A state.** The evidence. Plain text or JSON. A ticket, a document, a proposed tool call, a passage.
2. **A question.** What you want decided, with instructions.
3. **The options.** A named choice, a yes or no (`noul`), or an ordered score.

The model reads that request and returns a probability for every option. One forward pass per read. No generated text.

NVIDIA describes two attention layouts. Accuracy mode is the default (`state_sees_own_question`): each question is read with its own copy of the state. Throughput mode (`state_sees_no_questions`) reads the state once and answers several questions in that same pass. The state then cannot attend to the questions, so the probabilities can change. Compare both on your own workload.

## Download Nemotron 3.5 Decision

NVIDIA publishes two checkpoints. NVFP4 is the one the model card recommends for NVIDIA Blackwell. BF16 is the one you fine-tune. This repository does not mirror either of them.

| What | Where | Hugging Face storage on 15 Dec 2026 | Use it when |
| --- | --- | --- | --- |
| NVFP4 weights | [nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4) | 7,107,167,324 bytes | Serving on Blackwell. The card quotes about 7.09 GB (6.60 GiB) of weights. |
| BF16 weights | [nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16) | 16,996,221,276 bytes | Fine-tuning, Transformers, and Hopper. Four Safetensors shards. |
| NIM container | `nvcr.io/nim/nvidia/nemotron-3.5-decision-8b:2.1.8` | 11.75 GB compressed, as listed on NGC | A packaged inference service. `latest` is the same digest as `2.1.8`. |

```bash
hf download nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4
```

Disk math, the container digest, and what not to download: [Download](docs/download.md).

## Specifications

| | Nemotron 3.5 Decision |
| --- | --- |
| Developer | NVIDIA |
| Released | 15 December 2026 |
| Parameters | 8,489,553,920 (8.49B) before quantization |
| Architecture | `NemotronForDecision`. Ministral 3 dense Transformer, bidirectional attention |
| Layers | 34, hidden size 4096, intermediate 14336, 32 heads, 8 KV heads, head dim 128 |
| Vocabulary | 131,072. Readout token id 100. State-end token id 101 |
| Position encoding | YaRN. `max_position_embeddings` is 262,144. The published read limit is 131,072 tokens |
| Precision | BF16 reference, or mixed NVFP4 / FP8 with BF16 embeddings, head, and norms |
| Inputs | Text or JSON state, plus named questions |
| Outputs | JSON probabilities. Choice, yes/no (`noul`), or ordered score. No generated text |
| Questions per request | Up to 512, from `decision.json` |
| Options | Up to 256 per choice or score question. Up to 1,024 options in one shared-state read |
| Default layout | `state_sees_own_question` |
| Hosted NIM id | `nvidia/nemotron-3.5-decision-8b` |
| Hosted routes | `POST /v1/systemone` and `POST /v1/decisions` on `https://integrate.api.nvidia.com` |
| Self-hosted NIM | `nvcr.io/nim/nvidia/nemotron-3.5-decision-8b:2.1.8` (linux/amd64 and linux/arm64) |
| Also served with | vLLM, SGLang, llama.cpp |
| License | [OpenMDW 1.1](https://github.com/OpenMDW/OpenMDW/blob/main/1.1/LICENSE.OpenMDW-1.1) for the weights |

The config still lists 262,144 positions because YaRN scales a 16,384-token base by 16. `decision.json` rejects a read above 131,072 tokens. Treat 128K as the limit NVIDIA published. Details: [Architecture](docs/architecture.md).

## Call the hosted NIM

The API catalog model id is `nvidia/nemotron-3.5-decision-8b`. On 15 December 2026, `GET https://integrate.api.nvidia.com/v1/models` listed that id with `supported_endpoints` of `/v1/decisions` and `/v1/systemone`.

The same day, `POST /v1/systemone` and `POST /v1/decisions` with a catalog key returned HTTP 403, body `{"status":403,"title":"Forbidden","detail":"Authorization failed"}`. Listing the model and invoking it are different grants. The request below is the System One contract from the model card and from that catalog record. This guide does not invent a score.

Set the key in the environment. The same NVIDIA API key is the NGC password (`NGC_API_KEY`). Do not commit it.

```bash
export NVIDIA_API_KEY="your-key"
python3 examples/decide.py
```

`examples/decide.py` posts [examples/request.json](examples/request.json) to `https://integrate.api.nvidia.com/v1/systemone` and prints the JSON the server returns. It checks that every question has `type` and `instructions`, and that `choice` and `score` questions include `criteria`, before it uses the network. A yes/no answer is `answers.urgent.noul`. A team choice is `answers.team.choice`. A rubric is `answers.severity.score`.

An agent-shaped request, a proposed refund tool call, is [examples/tool-call.json](examples/tool-call.json):

```bash
python3 examples/decide.py examples/tool-call.json
```

To point the same script at SGLang or vLLM on your own machine, set `NVIDIA_DECISION_URL`. The script then keeps the `model` value from the file. [examples/request-vllm.json](examples/request-vllm.json) uses the Hugging Face id the vLLM card sends:

```bash
export NVIDIA_DECISION_URL="http://127.0.0.1:8000/v1/systemone"
python3 examples/decide.py examples/request-vllm.json
```

Read a saved body with [examples/summarize.py](examples/summarize.py). It prints one tab-separated row per field. [examples/response-shape.json](examples/response-shape.json) shows the fields the model card names. Every number in that file is `0`. It is a shape, not a live score.

```bash
python3 examples/summarize.py examples/response-shape.json
```

The curl form, the self-hosted container, and the 403 note: [Call the NIM](docs/nim.md).

## Serve it yourself

The model card's NVFP4 path is SGLang or vLLM on an NVIDIA Blackwell GPU. Both speak `/v1/systemone`.

```bash
docker run --rm --gpus all --shm-size=1g -p 127.0.0.1:30000:30000 \
  lmsysorg/sglang:nightly-dev-cu13-20261215-2e64d25d \
  sglang serve \
  --model-path nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4 \
  --host 0.0.0.0 --port 30000 \
  --context-length 32768 --max-prefill-tokens 32768
```

That command is the one printed on the NVFP4 card. It sets a 32,768-token budget, which is below the 131,072-token checkpoint limit. Raise both flags together if the GPU has room.

The card's vLLM command, for a Docker host with an NVIDIA Blackwell GPU:

```bash
docker run --rm --gpus all --shm-size=1g -p 127.0.0.1:8000:8000 \
  vllm/vllm-openai:nemotron-3.5-decision-8b \
  nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4 \
  --host 0.0.0.0 --port 8000 \
  --max-model-len 32768 --max-num-batched-tokens 32768
```

vLLM reserves one token for the readout, so `--max-model-len 32768` accepts 32,767 input tokens. The card says to raise both token flags together, up to `131073`, when the GPU has room for a full 131,072-token read. Add `--hf-overrides.decision_attention_layout state_sees_no_questions` for the throughput layout, or send `"read_kwargs": {"decision_attention_layout": "state_sees_no_questions"}` on one request. Pass `-e VLLM_BATCH_INVARIANT=1` on `docker run` when you need the same scores across batch sizes. The card says that flag can cost throughput.

For the packaged NIM, the public image checked on 15 December 2026 is:

```text
nvcr.io/nim/nvidia/nemotron-3.5-decision-8b:2.1.8
```

`latest` has the same index digest, `sha256:4e7a07ef4be0800bb032fc6d8066afd0fbeafa9583631144146a6f6cc054aabd`. NGC lists the image as public and guest-pullable, linux/amd64 and linux/arm64. Pull and login steps: [Download](docs/download.md) and [NIM](docs/nim.md).

## What the benchmarks say

Two indexes both use the words "Decision Index", and the numbers are far apart. They are different boards. Read them as the NVFP4 card wrote them, throughput mode, as of 15 December 2026. Full tables: [Benchmarks](docs/benchmarks.md).

| Evaluation | Score | How it was run |
| --- | --- | --- |
| Artificial Analysis Decision Index v2.1 | 66 | NVFP4, throughput mode, DeepInfra |
| Decision Index 0.4.1, Full | 56.53 | NVFP4, throughput mode, one RTX PRO 6000 |

Artificial Analysis also reported about 98 ms average time per task on that DeepInfra endpoint. NVIDIA's blog, the same day, says the Decision Index median latency is about 18 ms per decision on one RTX PRO 6000, the lowest of the models on that board with 5B to 10B parameters. Those are different clocks.

The Artificial Analysis components behind the 66:

| Component | Index points | Accuracy or pass rate | Non-hallucination | Brier |
| --- | --- | --- | --- | --- |
| AA-Paperclip | 58 | 40% all-pass | — | 0.23 |
| EvalSafe-O\*NET-AA | 83 | 76% accuracy | — | 0.14 |
| When2Call | 95 | 95% accuracy | — | 0.04 |
| AA-Omniscience-Decision v1.1 | 57 | 11% accuracy | 95% | 0.27 |
| HLE-MultiChoice v1.1 | 48 | 0% accuracy | 90% | 0.18 |
| AA-Symmetry v1.1 | 75 | 48% all-pass permutation | — | — |

Lower Brier scores are better probability estimates. Confidence on a choice or score is not a calibrated probability of being correct. The card says so.

## License, in one paragraph

The weights are under the **OpenMDW License Agreement, version 1.1**, as stated on both model cards. The BF16 checkpoint was developed from [Nemotron-Labs-Diffusion-8B](https://huggingface.co/nvidia/Nemotron-Labs-Diffusion-8B), which NVIDIA licenses under the NVIDIA Nemotron Open Model License. The underlying [Ministral-3-8B-Instruct-2512-BF16](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512-BF16) model is Apache 2.0. The NIM container is NVIDIA software, under the NVIDIA Software License Agreement and the Product-Specific Terms for NVIDIA AI Products. This guide is MIT and is not legal advice. Read [License](docs/license.md) before you ship a product.

## FAQ

**Can I download Nemotron 3.5 Decision today?**
Yes. [NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4) and [BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16). Neither file is in this repository.

**What is the NIM model id?**
`nvidia/nemotron-3.5-decision-8b` at `https://integrate.api.nvidia.com`. The routes the catalog listed on 15 December 2026 are `POST /v1/systemone` and `POST /v1/decisions`.

**Does it write an answer?**
No. It returns probabilities over the options you supplied. Your application applies the threshold.

**Is the hosted call the same thing as `docker pull`?**
No. The hosted API is `integrate.api.nvidia.com`. The container is `nvcr.io/nim/nvidia/nemotron-3.5-decision-8b`. The NVIDIA API key is the usual secret for both. On 15 December 2026 a key that could list models still received HTTP 403 on the hosted decision routes.

**What hardware does the NVFP4 card name?**
NVIDIA Blackwell, for native FP4. The card puts the quantized weights at about 7.09 GB before inference overhead. BF16 is the checkpoint for Hopper and for fine-tuning.

**How many questions can one request hold?**
`decision.json` allows 512 questions, 256 options on a choice or score question, and 1,024 options in one shared-state read. A read over 131,072 tokens is rejected, not truncated.

**Is Nemotron 3.5 Decision on Amazon Bedrock?**
Amazon Bedrock is absent from NVIDIA's availability list for 15 December 2026. That list names the Hugging Face weights, the NVIDIA API catalog, OpenRouter, BLACKBOX.AI, Amazon SageMaker JumpStart, Google Cloud, Microsoft Foundry, and the GPU hosts Baseten, Crusoe, DeepInfra, and Lambda. The sentence is the [NVIDIA technical blog](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/) of that day.

**How do I read the JSON?**
`answers.<name>.noul` is the probability of true. `answers.<name>.choice` is the selected option. `answers.<name>.score` is the expected level index. `probabilities` and `confidence` sit beside those fields when the server sends them. Confidence is not a calibrated probability of being correct. `python3 examples/summarize.py response.json` prints the fields. The sample shape uses zeros on purpose.

## Official sources

- NVFP4 weights and card: [nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4)
- BF16 weights and card: [nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16)
- API catalog: [build.nvidia.com/nvidia/nemotron-3.5-decision-8b](https://build.nvidia.com/nvidia/nemotron-3.5-decision-8b)
- NIM container: [catalog.ngc.nvidia.com, nemotron-3.5-decision-8b](https://catalog.ngc.nvidia.com/orgs/nim/nvidia/containers/nemotron-3.5-decision-8b)
- NVIDIA technical blog, 15 December 2026: [Nemotron 3.5 Decision brings fast, accurate decisions to AI agents](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/)
- Fine-tuning recipe: [NeMo AutoModel, Nemotron 3.5 Decision](https://docs.nvidia.com/nemo/automodel/recipes-e2e-examples/nemotron-3-5-decision)
- SGLang decision API: [SGLang decision models](https://docs.sglang.io/docs/supported-models/decision_models)
- OpenMDW 1.1: [LICENSE.OpenMDW-1.1](https://github.com/OpenMDW/OpenMDW/blob/main/1.1/LICENSE.OpenMDW-1.1)
- NVIDIA post on X, 15 December 2026: [NVIDIAAI status 2132869189526512018](https://x.com/NVIDIAAI/status/2132869189526512018)

The guide text in this repository is [MIT](LICENSE). The model weights are OpenMDW 1.1, and they are not included here.
