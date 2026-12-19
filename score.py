"""Offline Vietnamese benchmark scoring. Requires Python 3.9+."""
import argparse
from collections import Counter, defaultdict
import json
from math import comb
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
FENCE = re.compile(r'```(?:json)?\s*(\[.*?\])\s*```', re.S | re.I)


def read(path):
    with path.open(encoding="utf-8") as source:
        for line in source:
            yield json.loads(line)


def match(text, target):
    try:
        result = json.loads(text)
    except ValueError:
        return False
    return result == target and all(type(x) is int for x in result)


def score(path):
    keys = {(r["suite"], r["id"]): r for r in read(ROOT / "key.jsonl")}
    groups = defaultdict(list)
    pairs = defaultdict(dict)
    seen = set()
    for row in read(path):
        suite, model, identifier, reply = (row[k] for k in ("suite", "model", "id", "reply"))
        item = suite, model, identifier
        if item in seen:
            raise ValueError(f"Duplicate result {item}")
        seen.add(item)
        key = keys[suite, identifier]
        fence = FENCE.fullmatch(reply.strip())
        strict = match(reply, key["answer"])
        content = strict or bool(fence and match(fence[1], key["answer"]))
        groups[suite, model, key["style"]].append(
            (strict, content, bool(reply.strip()), row["cap"])
        )
        if suite == "dialects50" and key["style"] == "local" and model in ("vai", "nemo"):
            pairs[key["pair"]][model] = content

    print("suite model style n strict content nonempty capped")
    for group, rows in sorted(groups.items()):
        print(*group, len(rows), *map(sum, zip(*rows)))
    if len(pairs) == 50 and all(len(r) == 2 for r in pairs.values()):
        for start in (0, 16):
            counts = Counter((r["vai"], r["nemo"]) for i, r in pairs.items() if i > start)
            a, b = counts[True, False], counts[False, True]
            tail = sum(comb(a+b, i) for i in range(min(a, b)+1))
            p = min(1, 2 * tail / 2**(a+b))
            print("Regional pairs", sum(counts.values()), "VAI only", a,
                  "Nemotron only", b, "exact two-sided McNemar p", p)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replies", nargs="?", type=Path, default=ROOT / "replies.jsonl")
    score(parser.parse_args().replies)
