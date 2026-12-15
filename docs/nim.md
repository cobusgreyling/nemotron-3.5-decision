# Call the NIM

Nemotron 3.5 Decision is on the NVIDIA API catalog and in a public NIM container. The hosted route and the container are different services. The usual secret for both is an NVIDIA API key. This guide calls that value `NVIDIA_API_KEY` or `NGC_API_KEY`. Keep it in the environment. Do not commit it.

Checked 15 December 2026.

## Hosted model id

`GET https://integrate.api.nvidia.com/v1/models` returned:

```json
{
  "supported_endpoints": ["/v1/decisions", "/v1/systemone"],
  "id": "nvidia/nemotron-3.5-decision-8b",
  "object": "model",
  "owned_by": "nvidia"
}
```

The id to send is `nvidia/nemotron-3.5-decision-8b`. It is not the Hugging Face repo name. The Hugging Face ids are `nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4` and `nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16`.

## System One request

The model card's published contract is `POST /v1/systemone`. A request has `model`, `state`, and named `questions`. Question types are `choice`, `noul` (yes/no), and `score`.

```bash
curl --fail-with-body https://integrate.api.nvidia.com/v1/systemone \
  -H "Authorization: Bearer $NVIDIA_API_KEY" \
  -H "Content-Type: application/json" \
  -d @examples/request.json
```

Or, from this repository:

Run the curl from the repository root so `@examples/request.json` resolves.

```bash
export NVIDIA_API_KEY="your-key"
python3 examples/decide.py
python3 examples/decide.py examples/tool-call.json
```

`examples/decide.py` uses the Python standard library. It reads `NVIDIA_API_KEY`, then `NGC_API_KEY`. It checks the questions locally, posts the file, and prints the response body. [examples/request.json](../examples/request.json) is the ticket. [examples/tool-call.json](../examples/tool-call.json) is a proposed refund tool call.

For a server you started yourself, set the URL and pass the file whose `model` matches that server. The hosted catalog id and the Hugging Face id are different. [examples/request-vllm.json](../examples/request-vllm.json) carries the NVFP4 id from the vLLM example on the model card.

```bash
export NVIDIA_DECISION_URL="http://127.0.0.1:8000/v1/systemone"
python3 examples/decide.py examples/request-vllm.json
```

Save the body and print the fields. [examples/response-shape.json](../examples/response-shape.json) is the card's field shape with every number set to `0`, so you can try the reader without a live call.

```bash
python3 examples/summarize.py examples/response-shape.json
```

Read the fields the model card names:

| Question type | Where the answer sits |
| --- | --- |
| `noul` | `answers.<name>.noul`, the probability of true |
| `choice` | `answers.<name>.choice`, plus `probabilities` |
| `score` | `answers.<name>.score`, an expected level index, plus `probabilities` |

The catalog also lists `POST /v1/decisions`. That is the other route on the same model record. The curl on the NVIDIA model card, and the script in this repo, use `/v1/systemone`.

## What a catalog key did on 15 December 2026

A key that received HTTP 200 from `GET /v1/models` received HTTP 403 from both decision routes:

```json
{"status":403,"title":"Forbidden","detail":"Authorization failed"}
```

The same 403 came back from `POST /v1/chat/completions` for other models on that catalog. Listing and invoking are different checks. NVIDIA's developer forum has a run of reports with this exact body, including accounts that already show a Public API Endpoints role. This guide records the response. It does not invent a probability to stand in for a call that did not succeed.

If your key is allowed to invoke the route, the script prints the live JSON. If it is not, you get the 403 on stderr and the process exits 1.

## Self-hosted NIM container

The public container checked the same day:

| | |
| --- | --- |
| Image | `nvcr.io/nim/nvidia/nemotron-3.5-decision-8b:2.1.8` |
| `latest` | Same OCI index digest as `2.1.8` |
| Digest | `sha256:4e7a07ef4be0800bb032fc6d8066afd0fbeafa9583631144146a6f6cc054aabd` |
| Platforms | linux/amd64, linux/arm64 |
| NGC page | Updated 14 December 2026 UTC. Compressed size listed as 11.75 GB. Tag 2.1.8. Signed. |
| Pull | NGC reports `canGuestPull: true` and `isPublic: true` |

```bash
docker pull nvcr.io/nim/nvidia/nemotron-3.5-decision-8b:2.1.8
```

To log in first, NVIDIA's registry username is the literal `$oauthtoken` and the password is the API key:

```bash
echo "$NGC_API_KEY" | docker login nvcr.io --username '$oauthtoken' --password-stdin
```

The NGC page says the container downloads the model when it starts, and it points at the [NIM for Large Language Models](https://docs.nvidia.com/nim/large-language-models/latest/introduction.html) docs for the run steps. The usual launch shape in those docs is a GPU container with `NGC_API_KEY` set and port 8000 published. Confirm the flags on the container page for the tag you pull. This guide did not start that container. The machine used for the check has no NVIDIA GPU.

Once a server is up, the model card's client path is still `POST /v1/systemone` on that host, with the Hugging Face id or the served model id that `/v1/models` reports.

## Weights without the NIM

SGLang and vLLM commands from the NVFP4 card are in the [README](../README.md#serve-it-yourself). Those images are not the NGC NIM. They load `nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4` themselves.

The vLLM image on the card is `vllm/vllm-openai:nemotron-3.5-decision-8b`, published on port 8000, with `--max-model-len 32768` and `--max-num-batched-tokens 32768`. That length accepts 32,767 input tokens because one token is reserved for the readout.
