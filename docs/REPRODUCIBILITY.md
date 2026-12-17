# Reproducibility
- Pinned: corpus commits and SHA-256, random seed 2026. Patterns are regenerated identically.
- Packages have minimum versions only, so that they install on Python 3.11 and newer.
- Shipped full run: CPython 3.12.3, numpy 2.5.4, pandas 3.0.6, scipy 1.18.1, matplotlib 3.11.2, Linux VM
  (see `results/raw/full/environment.json`).
- Also checked: tests and a quick run on CPython 3.11.15, Linux.
- Not checked: Windows, Visual Studio, Google Colab.
- Timings change between machines; match counts should not.
- The earlier C++ version and its preliminary Linux timings are not part of this project or its analysis.
