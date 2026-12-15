# License

This page is not legal advice. It records the licenses named on the files that were checked on 15 December 2026.

## This guide

The text, the header, and `examples/decide.py` are MIT. See the [LICENSE](../LICENSE) file. That grant covers this repository. It does not cover the model.

## The weights

Both Hugging Face cards set `license: openmdw-1.1` and point at the [OpenMDW License Agreement, version 1.1](https://github.com/OpenMDW/OpenMDW/blob/main/1.1/LICENSE.OpenMDW-1.1).

The cards also name two upstream licenses:

- [Nemotron-Labs-Diffusion-8B](https://huggingface.co/nvidia/Nemotron-Labs-Diffusion-8B), the checkpoint the BF16 decision model was developed from, under the [NVIDIA Nemotron Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-nemotron-open-model-license/).
- [Ministral-3-8B-Instruct-2512-BF16](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512-BF16), under the [Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0.txt).

Keep the copyright and model-origin notice from the checkpoint `NOTICE` file when you redistribute the weights. That file is in the Hugging Face repo, not in this one.

The cards say the model is ready for commercial or non-commercial use. Read OpenMDW 1.1 before you rely on that sentence.

## The NIM container

The NGC page for `nvcr.io/nim/nvidia/nemotron-3.5-decision-8b` says use of the container is governed by the [NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/) and the [Product-Specific Terms for NVIDIA AI Products](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/). Use of the model inside it stays under OpenMDW 1.1.

Pulling the image, or calling `integrate.api.nvidia.com`, is use of NVIDIA's service under NVIDIA's terms. The MIT license on this guide does not change those terms.

## What you can do with an output

OpenMDW 1.1 is the license to read for output rights. This guide does not restate it. NVIDIA's 15 December 2026 posts describe the license as the one used for the other Nemotron 3.5 models, covering the weights and the associated data, documentation, and code.
