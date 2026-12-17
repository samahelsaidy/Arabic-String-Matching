"""Figures drawn only from the measured data frame."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from stats import gmean  # noqa: E402

LABEL = {"naive": "Naive", "kmp": "KMP", "bmh": "Horspool", "ac": "Aho-Corasick",
         "builtin": "built-in find", "pyac": "pyahocorasick"}
MARK = {"naive": "x", "kmp": "o", "bmh": "s", "ac": "^", "builtin": "v", "pyac": "D"}
LANG = {"ar": "Arabic", "en": "English"}


def lines(frame, x, value, path, xlabel, ylabel, logx=True):
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1), sharey=True)
    for ax, lang in zip(axes, ("ar", "en")):
        for algo in LABEL:
            s = frame[(frame.lang == lang) & (frame.algo == algo) & (frame.repr == "bytes")]
            if len(s):
                s = s.groupby(x)[value].apply(gmean)
                ax.plot(s.index, s.values, marker=MARK[algo], label=LABEL[algo], lw=1.2, ms=4)
        ax.set_yscale("log")
        if logx:
            ax.set_xscale("log", base=2)
        ax.set_title(f"{LANG[lang]} (bytes)")
        ax.set_xlabel(xlabel)
    axes[0].set_ylabel(ylabel)
    axes[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def make_all(d, out):
    out.mkdir(parents=True, exist_ok=True)
    main = d[d.experiment == "main"]
    lines(main[main.m == 8], "k", "mcps", out / "patterns.png", "number of patterns k", "million code points / s")
    lines(d[(d.experiment == "params") & (d.density == "present")], "m", "mcps", out / "length.png",
          "pattern length m", "million code points / s")
    scaling = d[(d.experiment == "scaling") & (d.k == 1)].assign(ms=lambda f: f.ns / 1e6)
    lines(scaling, "n", "ms", out / "scaling.png", "text size n (code points)", "search time (ms), k=1")
    one = main[main.k == 1]
    algos = ["naive", "kmp", "bmh", "ac", "builtin", "pyac"]
    fig, ax = plt.subplots(figsize=(7.2, 3.1))
    for offset, lang in ((-0.2, "ar"), (0.2, "en")):
        ratios = []
        for a in algos:
            s = one[(one.lang == lang) & (one.algo == a)].groupby("repr").mcps.apply(gmean)
            ratios.append(s["codepoints"] / s["bytes"] if len(s) else 0)
        ax.bar([i + offset for i in range(len(algos))], ratios, 0.4, label=LANG[lang])
    ax.axhline(1, color="black", lw=0.8)
    ax.set_xticks(range(len(algos)), [LABEL[a] for a in algos], fontsize=8)
    ax.set_ylabel("code-point / byte throughput")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "representation.png", dpi=200)
    plt.close(fig)
