"""Turn results/raw/<mode> into tables (CSV), figures (PNG) and summary.json."""
import argparse
import json
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from generate_figures import make_all  # noqa: E402
from stats import gmean, holm, paired, permutation  # noqa: E402


def load(mode):
    raw = ROOT / "results" / "raw" / mode
    times = pd.read_csv(raw / "timings.csv")
    meta = pd.read_csv(raw / "meta.csv")
    keys = ["instance", "algo", "repr"]
    g = times.groupby(keys).time_ns
    med = g.median().rename("ns").reset_index()
    med["rel_iqr"] = ((g.quantile(.75) - g.quantile(.25)) / g.median()).values
    d = med.merge(meta, on=keys, validate="one_to_one")
    d["mcps"] = d.text_cp / d.ns * 1000   # million code points per second
    d["mbps"] = d.text_bytes / d.ns * 1000
    return raw, d


def add_holm(rows):
    for row, p in zip(rows, holm([r["p"] for r in rows])):
        row["p_holm"] = float(p)
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["demo", "quick", "full"])
    mode = parser.parse_args().mode
    if mode is None:
        found = [m for m in ("full", "quick", "demo") if (ROOT / "results/raw" / m / "timings.csv").exists()]
        if not found:
            raise SystemExit("no results yet: run python scripts/run_experiments.py first")
        mode = found[0]
    raw, d = load(mode)
    rng = np.random.default_rng(2026)
    tables = ROOT / "results" / "tables" / mode
    tables.mkdir(parents=True, exist_ok=True)

    def save(name, frame):
        frame.to_csv(tables / f"{name}.csv", index=False, float_format="%.5g")

    corp = json.loads((raw / "corpus_stats.json").read_text(encoding="utf-8"))
    if corp:
        save("corpus", pd.DataFrame(corp))
    main_set = d[d.experiment == "main"]
    group = ["algo", "repr", "lang", "k"]
    save("throughput", main_set.groupby(group).agg(
        mcps=("mcps", gmean), mbps=("mbps", gmean), ms=("ns", lambda x: gmean(x) / 1e6),
        ms_median=("ns", lambda x: x.median() / 1e6), instances=("instance", "size"),
        rel_iqr=("rel_iqr", "median"), matches=("matches", "median")).reset_index())

    def series(lang, k, algo, rep):
        f = main_set[(main_set.lang == lang) & (main_set.algo == algo) & (main_set.repr == rep)]
        return (f if k is None else f[f.k == k]).set_index("instance").mcps

    pairs = []
    for lang in ("ar", "en"):
        for k in sorted(main_set.k.unique()):
            for a, b in (("bmh", "kmp"), ("bmh", "ac"), ("ac", "kmp")):
                for rep in ("bytes", "codepoints"):
                    j = pd.concat([series(lang, k, a, rep), series(lang, k, b, rep)], axis=1, join="inner")
                    if len(j):
                        pairs.append(dict(lang=lang, k=k, repr=rep, a=a, b=b,
                                          **paired(j.iloc[:, 0], j.iloc[:, 1], rng)))
    save("algorithm_pairs", add_holm(pairs))

    reps, control = [], []
    for lang in ("ar", "en"):
        for algo in ("naive", "kmp", "bmh", "ac", "builtin", "pyac"):
            for other, target in (("codepoints", reps), ("int_codepoints", control)):
                j = pd.concat([series(lang, 1, algo, other), series(lang, 1, algo, "bytes")], axis=1, join="inner")
                if len(j):
                    target.append(dict(lang=lang, algo=algo, **paired(j.iloc[:, 0], j.iloc[:, 1], rng)))
    save("representation", add_holm(reps))
    save("representation_int_control", add_holm(control))

    language = []
    one = main_set[main_set.k == 1]
    for (algo, rep), f in one.groupby(["algo", "repr"]):
        per_doc = f.groupby(["lang", "doc"]).mcps.apply(gmean)
        language.append(dict(algo=algo, repr=rep, **permutation(per_doc["ar"].values, per_doc["en"].values)))
    save("language", add_holm(language))

    at_one = d[(d.experiment == "main") & (d.m == 8)]
    save("memory_preprocessing", at_one.groupby(["algo", "repr", "lang", "k"]).agg(
        kib=("mem_bytes", lambda x: x.median() / 1024), build_ms=("build_ns", lambda x: x.median() / 1e6),
        convert_ms=("convert_ns", lambda x: x.median() / 1e6)).reset_index())
    ops = main_set[(main_set.k == 1) & main_set.comparisons.notna()].copy()
    symbols = np.where(ops.repr == "bytes", ops.text_bytes, ops.text_cp)
    ops["comparisons_per_cp"] = ops.comparisons / ops.text_cp
    ops["mean_shift_symbols"] = np.where(ops.shifts > 0, symbols / ops.shifts.replace(0, np.nan), np.nan)
    save("operations", ops.groupby(["algo", "repr", "lang", "m"])[["comparisons_per_cp", "mean_shift_symbols"]]
         .mean().reset_index())
    params = d[d.experiment == "params"]
    save("density", params[["lang", "m", "density", "algo", "repr", "matches", "ns", "mcps"]])
    save("scaling", d[d.experiment == "scaling"][["lang", "n", "k", "algo", "repr", "matches", "ns", "mcps"]])

    make_all(d, ROOT / "results" / "figures" / mode)
    scaling = d[(d.experiment == "scaling") & (d.k == 1) & (d.repr == "bytes")]
    slopes = {f"{a}/{l}": float(np.polyfit(np.log(f.n), np.log(f.ns), 1)[0])
              for (a, l), f in scaling.groupby(["algo", "lang"])}
    summary = dict(mode=mode, environment=json.loads((raw / "environment.json").read_text()),
                   instances=int(d.instance.nunique()), measurements=int(len(d)),
                   median_relative_iqr=float(d.rel_iqr.median()), scaling_slopes_k1=slopes)
    (tables / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"mode={mode}: tables in results/tables/{mode}, figures in results/figures/{mode}")


if __name__ == "__main__":
    main()
