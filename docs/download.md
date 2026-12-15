# Download

Nothing in this repository is a model weight. The bytes live on Hugging Face and, for the packaged server, on NGC.

Checked 15 December 2026.

## Weights

| Checkpoint | Commit checked | Hugging Face `usedStorage` | Shards | Role |
| --- | --- | --- | --- | --- |
| [NVFP4](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4) | `ef1a265d1bb1cf78685ef48cf249a9e3e0b28535` | 7,107,167,324 bytes | `model.safetensors` | Serving on Blackwell. Recommended by the card. |
| [BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16) | `23d5cfcfa6df559b92b1d4be81c7d980055f829e` | 16,996,221,276 bytes | `model-00001-of-00004` through `model-00004-of-00004` | Fine-tuning and full-precision inference. |

Both commits were last modified at 13:10 UTC on 15 December 2026. Both cards name that day as the release date. The parameter count on the Safetensors header is 8,489,553,920 in both repos. Quantization does not change the parameter count. It changes the byte width.

The NVFP4 card describes the export as mixed precision: NVFP4 weights and activations for 139 decoder projections, FP8 for 99, and BF16 for the embeddings, the output head, and the normalization weights. It puts the weight footprint at about 7.09 GB (6.60 GiB), plus inference overhead. The 7,107,167,324 byte figure above is Hugging Face repo storage, which also holds the tokenizer and the card.

```bash
hf download nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4
hf download nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16
```

Start from BF16 if you are going to fine-tune. The NeMo AutoModel recipe tells you to pass a local directory, not a Hugging Face id, so the export can fingerprint the base it was trained on. The recipe is [Nemotron 3.5 Decision](https://docs.nvidia.com/nemo/automodel/recipes-e2e-examples/nemotron-3-5-decision).

## NIM container

| | |
| --- | --- |
| Image | `nvcr.io/nim/nvidia/nemotron-3.5-decision-8b:2.1.8` |
| `latest` | Same digest as `2.1.8` |
| Index digest | `sha256:4e7a07ef4be0800bb032fc6d8066afd0fbeafa9583631144146a6f6cc054aabd` |
| linux/amd64 | `sha256:6bfac2b9e507721ed89da7c6baef81ed51c2fe9a1c169f41b28a46e152b1d532` |
| linux/arm64 | `sha256:1e13525ce846e32e52cfe8a63378d4fd27177322b656c6292396ffab6a2deee6` |
| Catalog | [NGC container page](https://catalog.ngc.nvidia.com/orgs/nim/nvidia/containers/nemotron-3.5-decision-8b). Compressed size 11.75 GB. Updated 14 December 2026 UTC. |

The NGC API record for `nim/nvidia/nemotron-3.5-decision-8b` says the repo is public, multi-architecture, and guest-pullable. A guest registry token was enough to read the index above.

```bash
docker pull nvcr.io/nim/nvidia/nemotron-3.5-decision-8b:2.1.8
```

Login, when you want it, uses the API key as the registry password. The username is the literal `$oauthtoken`. Quote it so the shell does not expand it:

```bash
echo "$NGC_API_KEY" | docker login nvcr.io --username '$oauthtoken' --password-stdin
```

The container's license is the [NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/) and the [Product-Specific Terms for NVIDIA AI Products](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/). The weights inside it stay under OpenMDW 1.1. See [License](license.md).
