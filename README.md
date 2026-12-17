# Exact String Matching on Arabic Text: An Experimental Study in Python

## Project Overview

This project presents an experimental study of exact string-matching algorithms on Arabic and English text.

It investigates how different algorithms perform under different text characteristics and search conditions, with particular attention to Arabic text processing and representation.

The project implements and evaluates the following algorithms:

- **Naive String Matching** – a straightforward baseline.
- **Knuth–Morris–Pratt (KMP)** – uses a prefix table to avoid unnecessary comparisons.
- **Boyer–Moore–Horspool (BMH)** – uses character shifts to skip parts of the text.
- **Aho–Corasick** – supports searching for multiple patterns in a single pass.

The experiments also examine the effect of text representation, pattern length, pattern density, and input size on algorithm performance.

## Research Objectives

The main objectives are to:

1. Compare the performance of exact string-matching algorithms on Arabic and English text.
2. Study how text size and pattern characteristics affect matching performance.
3. Compare Unicode code-point matching with byte-based matching.
4. Analyze execution time, throughput, and other performance measurements.
5. Provide reproducible experiments and statistical analysis.

## Project Structure

```text
Arabic-String-Matching/
│
├── src/
│   ├── algorithms/
│   ├── benchmarks/
│   ├── matching/
│   └── utils/
│
├── tests/
│
├── scripts/
│   ├── download_data.py
│   ├── run_experiments.py
│   └── run_tests.py
│
├── analysis/
│   ├── analyze.py
│   ├── generate_figures.py
│   └── stats.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── sample/
│
├── experiments/
│   └── datasets.json
│
├── results/
│   ├── raw/
│   ├── tables/
│   └── figures/
│
├── docs/
│   ├── DATA.md
│   ├── METHODOLOGY.md
│   └── REPRODUCIBILITY.md
│
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.11 or later
- pip
- Git

The required Python packages are listed in `requirements.txt`.

## Installation

Clone the repository:

```bash
git clone https://github.com/samahelsaidy/Arabic-String-Matching.git
cd Arabic-String-Matching
```

Create and activate a virtual environment.

**Windows (PowerShell):**

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Project

### 1. Run Tests

```bash
python scripts/run_tests.py
```

### 2. Run a Demo

```bash
python scripts/run_experiments.py --mode demo
```

### 3. Download the Datasets

```bash
python scripts/download_data.py
```

### 4. Run Quick Experiments

```bash
python scripts/run_experiments.py --mode quick --fresh
```

### 5. Run Full Experiments

```bash
python scripts/run_experiments.py --mode full --fresh
```

### 6. Generate Analysis and Results

```bash
python analysis/analyze.py --mode full
```

**Note:** The `--fresh` option regenerates the results for the selected mode. Existing results may be replaced.

## Experimental Results

The full experimental evaluation contains **142 benchmark instances**, with **11 repetitions** for timing measurements.

The reported performance results in the project were collected using:

- **Operating System:** Linux
- **Python Version:** CPython 3.12.3

A separate execution check was also performed on Windows 10 using CPython 3.11.8. The Windows check was used to verify execution and correctness; its timings were not used in the reported experimental results.

Generated outputs include:

- Raw benchmark measurements.
- Summary and comparison tables.
- Statistical analysis.
- Performance figures.

All generated results are organized under the `results/` directory.

## Reproducibility

The repository includes scripts for downloading datasets, running experiments, testing implementations, and generating analysis outputs.

For additional details, see:

- `docs/DATA.md` – dataset information.
- `docs/METHODOLOGY.md` – experimental methodology.
- `docs/REPRODUCIBILITY.md` – reproducibility instructions.

## Team

**Team Phoenix**

Faculty of Artificial Intelligence  
Kafr El-Sheikh University

**Team Members:**

- Samah Ramadan Nagy
- Sara Mahmoud Mohmed
- Rana Tarek El Sayed
- Rana Ahmed Fathy Zaky
- Rajaa Sobhy Ahmed
- Doaa Ahmed Fouad

## License

This project is distributed under the license specified in the `LICENSE` file.
