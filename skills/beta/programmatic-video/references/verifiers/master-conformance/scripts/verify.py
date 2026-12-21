"""Read only the observations supplied by the trusted media collector."""

import json
import re
import sys
from fractions import Fraction


def compare(request):
    subject = request["subject"]
    expected = subject["expected"]
    measured = request["context"]["observed"]
    evidence = {item["ref"]: item["content_hash"] for item in request["evidence"]}
    refs = ["master", "project"]
    if len(request["evidence"]) != len(refs):
        raise ValueError
    bad = []
    for k in refs:
        if not re.fullmatch("[0-9a-f]{64}", subject[k]):
            raise ValueError
        if subject[k] != measured[k] or subject[k] != evidence[k]:
            bad.append(k)
    for k, t in dict(
        frames=int, width=int, height=int, audio=bool, codec=str, fps=str
    ).items():
        if type(expected[k]) is not t or type(measured[k]) is not t:
            raise ValueError
        if t is int and expected[k] <= 0 or t is str and not expected[k]:
            raise ValueError
        if expected[k] != measured[k]:
            bad.append(k)
    if Fraction(expected["fps"]) <= 0 or not isinstance(measured["alerts"], list):
        raise ValueError
    for k in ("decoded", "timing_ok"):
        if measured[k] is not True:
            bad.append(k)
    verdict = "fail" if bad else "uncertain" if measured["alerts"] else "pass"
    return {
        "execution_status": "completed",
        "verdict": verdict,
        "summary": "master conformance: " + verdict,
        "facts": {k: subject[k] for k in refs},
        "evidence_refs": refs,
        "findings": [{"kind": "mismatch", "field": k} for k in bad],
        "uncertainty_reason": "inspect detected media anomalies"
        if verdict == "uncertain"
        else None,
    }


if __name__ == "__main__":
    try:
        result = compare(json.load(sys.stdin))
    except (KeyError, TypeError, ValueError, ArithmeticError):
        result = {
            "execution_status": "error",
            "verdict": "error",
            "summary": "invalid or missing evidence",
        }
    json.dump(result, sys.stdout)
