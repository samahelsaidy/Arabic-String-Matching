"""Corpus download, checksum verification and cleaning."""
import hashlib
import json
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
SAMPLE = ROOT / "data" / "sample"


def datasets():
    return json.loads((ROOT / "experiments" / "datasets.json").read_text(encoding="utf-8"))


def clean_openiti(text):
    """Remove OpenITI mARkdown markup only; letters, diacritics and punctuation stay."""
    text = text.split("#META#Header#End#", 1)[-1]
    text = re.sub(r"PageV[0-9A-Z]+P\d+|\bms[A-Z]?\d+\b|@[A-Z]{3}\S*", " ", text)
    text = re.sub(r"(?m)^\s*(~~|###\s*[|$]*|#\s*(\$\w+\$)?)", " ", text)
    for mark in ("~~", "%", "#", "|"):
        text = text.replace(mark, " ")
    return " ".join(text.split())


def clean_gutenberg(text):
    """Keep the text between the Project Gutenberg START and END markers."""
    start = re.search(r"\*\*\*\s*START OF.*?\*\*\*", text, re.S)
    if start:
        text = text[start.end():]
    end = re.search(r"\*\*\*\s*END OF|End of (the )?Project Gutenberg", text)
    if end:
        text = text[:end.start()]
    return " ".join(text.split())


def stats(entry, text):
    size = len(text.encode("utf-8"))
    return dict(id=entry["id"], lang=entry["lang"], split=entry["split"], title=entry["title"],
                code_points=len(text), bytes=size, bytes_per_cp=round(size / len(text), 3),
                alphabet=len(set(text)), diacritics=sum("\u064b" <= c <= "\u0652" for c in text))


def prepare(only=None, log=print):
    """Download (if needed), verify SHA-256 and clean. `only` limits the document ids."""
    RAW.mkdir(parents=True, exist_ok=True)
    (PROCESSED / "corpus").mkdir(parents=True, exist_ok=True)
    result = []
    for entry in datasets():
        if only and entry["id"] not in only:
            continue
        path = RAW / f"{entry['id']}.txt"
        if not path.exists():
            log(f"downloading {entry['id']} ...")
            with urllib.request.urlopen(entry["url"], timeout=120) as response:
                data = response.read()
            path.write_bytes(data)
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise SystemExit(f"checksum mismatch for {path}; delete the file and run again")
        text = path.read_bytes().decode("utf-8-sig")
        text = (clean_openiti if entry["lang"] == "ar" else clean_gutenberg)(text)
        (PROCESSED / "corpus" / f"{entry['id']}.txt").write_bytes(text.encode("utf-8"))
        result.append(stats(entry, text))
    (PROCESSED / "corpus_stats.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    return result


def read_clean(doc_id):
    return (PROCESSED / "corpus" / f"{doc_id}.txt").read_bytes().decode("utf-8")
