"""Benchmark instances generated from a fixed seed."""
import collections
import random
import re

from src.utils import corpus

SEED = 2026

MODES = {
    "demo": dict(n=2**13, docs=2, sets=1, reps=5, ks=(10,), ms=(4, 8), pms=(4, 16), scale=(2**11, 2**13), sk=(1, 10)),
    "quick": dict(n=2**14, docs=2, sets=1, reps=5, ks=(10, 100), ms=(4, 8, 16), pms=(4, 16), scale=(2**12, 2**14), sk=(1, 100)),
    "full": dict(n=2**16, docs=4, sets=2, reps=11, ks=(10, 100, 1000), ms=(4, 8, 16), pms=(2, 4, 8, 16, 32),
                 scale=(2**13, 2**15, 2**17, 2**19), sk=(1, 100)),
}


def word_starts(text):
    return [0] + [x.end() for x in re.finditer(" ", text)]


def make_patterns(text, m, k, density, rng):
    """k distinct patterns of m code points.

    present: substrings starting at a word; absent: shuffled substrings verified not to occur;
    frequent: the most common word-initial substrings.
    """
    starts = word_starts(text)
    if density == "frequent":
        counts = collections.Counter(text[i:i + m] for i in starts if i + m <= len(text))
        found = [p for p, _ in sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:k]]
    else:
        found, seen = [], set()
        for _ in range(1_000_000):
            if len(found) == k:
                break
            i = rng.choice(starts)
            p = text[i:i + m]
            if len(p) != m:
                continue
            if density == "absent":
                q = list(p)
                rng.shuffle(q)
                p = "".join(q)
                if p in text:
                    continue
            if p not in seen:
                seen.add(p)
                found.append(p)
    if len(found) != k:
        raise ValueError(f"could not build {k} {density} patterns of length {m}")
    return found


def sample_documents(length):
    """Project-written sample text repeated to `length` (no download; smoke test only)."""
    docs = []
    for lang in ("ar", "en"):
        base = " ".join((corpus.SAMPLE / f"{lang}.txt").read_text(encoding="utf-8").split()) + " "
        for part in (0, 1):
            shifted = base[part * len(base) // 2:] + base
            docs.append((f"{lang}_sample{part}", lang, (shifted * (length // len(shifted) + 2))))
    return docs


def build(mode):
    """Return (instances, corpus statistics). Each instance carries its text and patterns."""
    cfg = MODES[mode]
    largest = max(cfg["scale"])
    if mode == "demo":
        documents = sample_documents(largest)
        statistics = []
    else:
        statistics = corpus.prepare()
        documents = []
        for lang in ("ar", "en"):
            chosen = [s for s in statistics if s["lang"] == lang and s["split"] == "test"][:cfg["docs"]]
            documents += [(s["id"], lang, corpus.read_clean(s["id"])) for s in chosen]
    instances = []

    def add(experiment, lang, doc, full, n, m, k, density, rep):
        if len(full) < n:
            raise ValueError(f"{doc} is shorter than {n}")
        iid = f"{experiment}-{doc}-n{n}-m{m}-k{k}-{density}-{rep}"
        text = full[:n]
        patterns = make_patterns(text, m, k, density, random.Random(f"{SEED}-{iid}"))
        instances.append(dict(id=iid, experiment=experiment, lang=lang, doc=doc, n=n, m=m, k=k,
                              density=density, text=text, patterns=patterns))

    for lang in ("ar", "en"):
        docs = [d for d in documents if d[1] == lang]
        for doc, _, full in docs:
            for r in range(cfg["sets"]):
                for m in cfg["ms"]:
                    add("main", lang, doc, full, cfg["n"], m, 1, "present", r)
                for k in cfg["ks"]:
                    add("main", lang, doc, full, cfg["n"], 8, k, "present", r)
        joined = " ".join(full for _, _, full in docs)
        for n in cfg["scale"]:
            for k in cfg["sk"]:
                add("scaling", lang, f"{lang}_all", joined, n, 8, k, "present", 0)
        for m in cfg["pms"]:
            for density in ("present", "absent", "frequent"):
                add("params", lang, f"{lang}_all", joined, cfg["n"], m, 1, density, 0)
    return instances, statistics
