# Data
Exact files, commit-pinned URLs and SHA-256 values are in `experiments/datasets.json`.
`python scripts/download_data.py` fetches them into `data/raw`. They are **not** redistributed.

| Source | Content | Licence |
|---|---|---|
| OpenITI (GitHub repositories 0275AH, 0600AH) | 6 classical Arabic books | CC BY-NC-SA 4.0 (licence shown on the Zenodo corpus record, doi:10.5281/zenodo.3082463). Non-commercial use; cite OpenITI. |
| GITenberg (Project Gutenberg texts) | 6 English novels | Public domain in the USA. Check the status in your country; Project Gutenberg trademark terms apply. |
| `data/sample/` | two short paragraphs written for this project | MIT, with the code; smoke tests only |

## Preprocessing (`src/utils/corpus.py`)
- Arabic: drop the metadata header and mARkdown markers; collapse white space.
- English: keep the text between the START and END markers; collapse white space.
- **No normalisation.** Diacritics, hamza forms, punctuation and letter case are unchanged.
  So مدرسة does not match مَدْرَسَة, and أ, إ, آ, ا are different symbols.

Statistics are computed into `data/processed/corpus_stats.json`. The benchmark uses the four *test* books per
language; the two *train* books are downloaded and described but not timed.
