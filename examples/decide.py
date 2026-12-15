#!/usr/bin/env python3
"""Call a Nemotron 3.5 Decision System One endpoint.

The key is read from NVIDIA_API_KEY, or from NGC_API_KEY if that is unset.
This file does not contain a key. Do not commit one.

NVIDIA_DECISION_URL overrides the endpoint. The default is the hosted NIM.
On that default URL the script sets model to the catalog id. On any other
URL it keeps the model field from the JSON file, which is what vLLM and
SGLang expect.
"""

import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_URL = "https://integrate.api.nvidia.com/v1/systemone"
MODEL = "nvidia/nemotron-3.5-decision-8b"
QUESTION_TYPES = ("choice", "noul", "score")


def load_body(path):
    with open(path, "r", encoding="utf-8") as handle:
        body = json.load(handle)
    if not isinstance(body, dict):
        raise ValueError("The request JSON must be an object.")
    questions = body.get("questions")
    if not isinstance(questions, dict) or not questions:
        raise ValueError("The request needs a non-empty questions object.")
    for name, question in questions.items():
        if not isinstance(question, dict):
            raise ValueError("Question %s must be an object." % name)
        kind = question.get("type")
        if kind not in QUESTION_TYPES:
            raise ValueError(
                "Question %s needs type choice, noul, or score." % name
            )
        if kind in ("choice", "score") and "criteria" not in question:
            raise ValueError("Question %s needs criteria." % name)
        if "instructions" not in question:
            raise ValueError("Question %s needs instructions." % name)
    return body


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "request.json"
    )
    try:
        body = load_body(path)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        sys.stderr.write("%s\n" % exc)
        return 2

    url = os.environ.get("NVIDIA_DECISION_URL") or DEFAULT_URL
    if url == DEFAULT_URL:
        body["model"] = MODEL

    key = os.environ.get("NVIDIA_API_KEY") or os.environ.get("NGC_API_KEY")
    if not key:
        sys.stderr.write("Set NVIDIA_API_KEY or NGC_API_KEY. Do not commit the key.\n")
        return 2

    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            text = response.read().decode("utf-8")
            if text and not text.endswith("\n"):
                text += "\n"
            sys.stdout.write(text)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        sys.stderr.write("HTTP %s\n%s\n" % (exc.code, detail))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
