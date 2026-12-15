#!/usr/bin/env python3
"""Print decision fields from a System One JSON body.

Stdout is one tab-separated row per field: question, field, value.
This script does not call the model. examples/response-shape.json is a
field shape with placeholder zeros, not a live score.
"""

import json
import sys

FIELDS = ("noul", "choice", "score", "probabilities", "confidence")


def rows(payload):
    answers = payload.get("answers")
    if not isinstance(answers, dict) or not answers:
        raise ValueError("The body needs an answers object.")
    lines = []
    for name in sorted(answers):
        answer = answers[name]
        if not isinstance(answer, dict):
            raise ValueError("Answer %s must be an object." % name)
        for field in FIELDS:
            if field not in answer:
                continue
            value = answer[field]
            if isinstance(value, (dict, list)):
                rendered = json.dumps(value, sort_keys=True, separators=(",", ":"))
            else:
                rendered = json.dumps(value)
            lines.append("%s\t%s\t%s" % (name, field, rendered))
    if not lines:
        raise ValueError("No noul, choice, score, probabilities, or confidence fields.")
    return lines


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else None
    if path is None:
        sys.stderr.write("Usage: python3 examples/summarize.py response.json\n")
        return 2
    try:
        with open(path, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
        lines = rows(payload)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        sys.stderr.write("%s\n" % exc)
        return 2
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
