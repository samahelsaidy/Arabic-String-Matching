# Exact String Matching on Arabic Text (Team Phoenix, Topic 15)

Do KMP, Boyer–Moore–Horspool and Aho–Corasick perform differently on Arabic UTF-8 text than on English?
Does matching bytes or Unicode code points affect performance? Everything here is Python. No compiler is needed.

## Requirements
- Windows 10 (64-bit) and **Python 3.11 or newer** from python.org. Tick **Add python.exe to PATH**.
- Visual Studio does not include Python support by default. In **Visual Studio Installer → Modify**, add the
  **Python development** workload. (VS Code with the Python extension also works.)
- Internet access once, to install packages and download the corpora (about 25 MB).

## 1. Open the project in Visual Studio
Extract the ZIP, start Visual Studio, choose **File → Open → Folder** and select `Arabic-String-Matching`.

## 2. Create the environment
Open **View → Terminal** (PowerShell):

```powershell
cd path\to\Arabic-String-Matching
py -3 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```
If activation says scripts are disabled, run `Set-ExecutionPolicy -Scope Process Bypass` and activate again.
If `py` is not found, use `python -m venv .venv`.

## 3. Select the interpreter
In Visual Studio open the **Python Environments** window (**View → Other Windows**) and choose
`.venv\Scripts\python.exe` (add it as an existing environment if it is not listed). In VS Code:
`Ctrl+Shift+P` → **Python: Select Interpreter**.

## 4. Run
```powershell
python scripts/run_tests.py
python scripts/run_experiments.py --mode demo                 # no download, a few seconds
python scripts/download_data.py                               # downloads and checks SHA-256
python scripts/run_experiments.py --mode quick --fresh        # small run on real data
python scripts/run_experiments.py --mode full --fresh         # the real run (about 5 minutes on our test machine)
python analysis/analyze.py --mode full
```
`--fresh` deletes earlier results of that mode. Without it, an interrupted run resumes; after a finished run it
does nothing new. **The ZIP ships with our full results**, so use `--fresh` to measure your own computer.
`python analysis/analyze.py` alone picks the full results if they exist, otherwise quick, otherwise demo.

## 5. Outputs
| Path | Content |
|---|---|
| `results/raw/<mode>/timings.csv` | every repetition |
| `results/raw/<mode>/meta.csv` | matches, build time, memory, operation counts |
| `results/raw/<mode>/environment.json` | machine and Python version |
| `results/tables/<mode>/*.csv`, `summary.json` | statistics |
| `results/figures/<mode>/*.png` | figures |

## Google Colab (optional)
Upload the ZIP in the Files panel, then run:
```
!unzip -q Arabic-String-Matching.zip
%cd Arabic-String-Matching
!pip install -q -r requirements.txt
!python scripts/run_tests.py
!python scripts/run_experiments.py --mode full --fresh
!python analysis/analyze.py --mode full
```
Colab machines are shared, so do not mix their timings with timings from your computer.

## Layout
`src/algorithms` (KMP, BMH, Aho–Corasick, naive, baselines) · `src/matching` (byte and code-point front ends) ·
`src/benchmarks` · `src/utils` (oracle, corpus) · `tests` · `scripts` · `analysis` · `experiments/datasets.json` ·
`data` · `results` · `docs`

## Important
These are **CPython** timings. They describe interpreted implementations, not compiled C++. Built-in search and
pyahocorasick run compiled code, so compare them with our algorithms only as reference points.
The shipped results were measured on a Linux virtual machine with Python 3.12, **not** on Windows.
The paper quotes those results; if you rerun, update the paper and slides or say which run they describe.
