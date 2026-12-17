"""Timing harness. Results are appended per instance, so an interrupted run resumes."""
import csv
import gc
import json
import os
import platform
import random
import statistics as stats_lib
import sys
import time
import tracemalloc

from src.benchmarks import instances as inst
from src.matching import ALGORITHMS
from src.utils.corpus import ROOT
from src.utils.oracle import oracle

OWN = ("naive", "kmp", "bmh", "ac")
# Largest number of patterns each method is run with (repeated passes get too slow in Python).
MAX_K = {"naive": 10, "kmp": 10, "bmh": 100, "builtin": 100}
TIMING_FIELDS = ["instance", "algo", "repr", "rep", "time_ns"]
META_FIELDS = ["instance", "experiment", "lang", "doc", "n", "m", "k", "density", "algo", "repr",
               "text_cp", "text_bytes", "matches", "build_ns", "mem_bytes", "comparisons", "shifts",
               "convert_ns"]
MIN_SAMPLE_NS = 2_000_000


def environment(mode):
    cpu = platform.processor()
    if os.path.exists("/proc/cpuinfo"):
        with open("/proc/cpuinfo", encoding="utf-8") as fh:
            cpu = next((line.split(":", 1)[1].strip() for line in fh if line.startswith("model name")), cpu)
    return dict(mode=mode, os=platform.platform(), cpu=cpu, logical_cpus=os.cpu_count(),
                python=sys.version.split()[0], implementation=platform.python_implementation(),
                date=time.strftime("%Y-%m-%d"), seed=inst.SEED, repetitions=inst.MODES[mode]["reps"])


def timed(function, argument, loops):
    start = time.perf_counter_ns()
    for _ in range(loops):
        function(argument)
    return (time.perf_counter_ns() - start) / loops


def representations(instance):
    """(text, patterns, conversion time) for bytes, str code points and integer code points."""
    text, patterns = instance["text"], instance["patterns"]
    data = text.encode("utf-8")
    decode = stats_lib.median(timed(lambda d: d.decode("utf-8"), data, 5) for _ in range(5))
    reps = {"bytes": (data, [p.encode("utf-8") for p in patterns], 0.0),
            "codepoints": (text, patterns, decode)}
    if instance["k"] == 1 and instance["experiment"] != "scaling":
        to_ints = lambda d: list(map(ord, d.decode("utf-8")))
        convert = stats_lib.median(timed(to_ints, data, 1) for _ in range(3))
        reps["int_codepoints"] = (to_ints(data), [list(map(ord, p)) for p in patterns], convert)
    return reps


def cases(instance, reps):
    for algo in ALGORITHMS:
        if instance["k"] > MAX_K.get(algo, 10**9):
            continue
        for name in reps:
            if name == "int_codepoints" and algo not in ("kmp", "bmh", "ac"):
                continue
            yield algo, name


def run_instance(instance, repetitions, rng):
    reps = representations(instance)
    expected = {name: oracle(instance["text"], instance["patterns"]) for name in ("codepoints",)}
    expected["bytes"] = oracle(reps["bytes"][0], reps["bytes"][1])
    expected["int_codepoints"] = expected["codepoints"]
    if len(expected["bytes"]) != len(expected["codepoints"]):
        raise AssertionError("byte and code-point oracles disagree: " + instance["id"])
    prepared, meta = [], []
    for algo, name in cases(instance, reps):
        text, patterns, convert = reps[name]
        factory = ALGORITHMS[algo]
        build_ns = stats_lib.median(timed(factory, patterns, 1) for _ in range(3))
        tracemalloc.start()
        matcher = factory(patterns)
        memory = tracemalloc.get_traced_memory()[0]
        tracemalloc.stop()
        if sorted(matcher.search(text)) != expected[name]:
            raise AssertionError(f"WRONG RESULT: {algo}/{name} on {instance['id']}")
        ops = {"comparisons": "", "shifts": ""}
        if instance["k"] == 1 and hasattr(matcher, "count_operations"):
            ops = matcher.count_operations(text)
        loops = max(1, int(MIN_SAMPLE_NS / max(timed(matcher.search, text, 1), 1)))
        prepared.append((algo, name, matcher.search, text, loops))
        meta.append({**{f: instance[f] for f in META_FIELDS[1:8]}, "instance": instance["id"],
                     "algo": algo, "repr": name, "text_cp": instance["n"],
                     "text_bytes": len(reps["bytes"][0]), "matches": len(expected[name]),
                     "build_ns": int(build_ns), "mem_bytes": memory, "convert_ns": int(convert), **ops})
    timings = []
    gc.disable()
    try:
        for rep in range(-2, repetitions):  # two warm-up rounds, then measured rounds
            order = list(prepared)
            rng.shuffle(order)
            for algo, name, search, text, loops in order:
                elapsed = timed(search, text, loops)
                if rep >= 0:
                    timings.append(dict(instance=instance["id"], algo=algo, repr=name, rep=rep,
                                        time_ns=round(elapsed, 1)))
    finally:
        gc.enable()
        gc.collect()
    return timings, meta


def append(path, fields, rows):
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fields)
        if new:
            writer.writeheader()
        writer.writerows(rows)


def run(mode, fresh=False, time_limit=None, log=print):
    out = ROOT / "results" / "raw" / mode
    out.mkdir(parents=True, exist_ok=True)
    files = {k: out / k for k in ("timings.csv", "meta.csv", "done.txt", "environment.json", "corpus_stats.json")}
    if fresh:
        for path in files.values():
            path.unlink(missing_ok=True)
    todo, corpus_stats = inst.build(mode)
    done = set(files["done.txt"].read_text().split()) if files["done.txt"].exists() else set()
    files["environment.json"].write_text(json.dumps(environment(mode), indent=1), encoding="utf-8")
    files["corpus_stats.json"].write_text(json.dumps(corpus_stats, indent=1), encoding="utf-8")
    start = time.monotonic()
    for number, instance in enumerate(todo, 1):
        if instance["id"] in done:
            continue
        if time_limit and time.monotonic() - start > time_limit:
            log(f"time limit reached; run again to continue ({len(done)}/{len(todo)} done)")
            return False
        rng = random.Random(f"{inst.SEED}-order-{instance['id']}")
        timings, meta = run_instance(instance, inst.MODES[mode]["reps"], rng)
        append(files["timings.csv"], TIMING_FIELDS, timings)
        append(files["meta.csv"], META_FIELDS, meta)
        with open(files["done.txt"], "a", encoding="utf-8") as fh:
            fh.write(instance["id"] + "\n")
        done.add(instance["id"])
        log(f"[{number}/{len(todo)}] {instance['id']}  ({time.monotonic() - start:.0f}s)")
    log(f"complete: {len(done)} instances, results in {out}")
    return True
