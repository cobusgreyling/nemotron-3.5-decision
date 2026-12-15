#!/usr/bin/env python3
"""Call the hosted NVIDIA NIM for Nemotron 3.5 Decision.

The key is read from NVIDIA_API_KEY, or from NGC_API_KEY if that is unset.
This file does not contain a key. Do not commit one.
"""

import json
import os
import sys
import urllib.error
import urllib.request

URL = "https://integrate.api.nvidia.com/v1/systemone"
MODEL = "nvidia/nemotron-3.5-decision-8b"


def main() -> int:
    key = os.environ.get("NVIDIA_API_KEY") or os.environ.get("NGC_API_KEY")
    if not key:
        sys.stderr.write("Set NVIDIA_API_KEY or NGC_API_KEY. Do not commit the key.\n")
        return 2

    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(__file__), "request.json"
    )
    with open(path, "r", encoding="utf-8") as handle:
        body = json.load(handle)
    body["model"] = MODEL

    request = urllib.request.Request(
        URL,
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
