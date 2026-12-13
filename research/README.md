# Building the temporal graph

[Study plan](study.md) · [Dataset provenance](recovery.md) · [Literature review](literature.md)

## CUDA training in WSL

The training entry points default to CUDA and fail clearly if the device is unavailable. This run used WSL 2, an NVIDIA GeForce RTX 5080 Laptop GPU, Windows driver 617.42 and PyTorch 2.15.0+cu132. The Windows driver exposes the device through `/dev/dxg`. Run GPU commands in a WSL session with access to it. A sandbox can hide the device even when the driver is working. See [NVIDIA’s WSL guide](https://docs.nvidia.com/cuda/wsl-user-guide/index.html) and the [official PyTorch installer](https://pytorch.org/get-started/locally/).

In a fresh Python 3.14 project environment, install the CUDA wheel first. This also replaces a CPU-only wheel of the same release. No separate Linux NVIDIA display driver is needed inside WSL.

```sh
/usr/lib/wsl/lib/nvidia-smi
.venv/bin/python -m pip install --index-url https://download.pytorch.org/whl/cu132 torch==2.15.0+cu132
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -c 'import torch; print(torch.cuda.get_device_name(), torch.version.cuda)'
```

Use the [architecture experiments](architectures.md#scope-and-reproduction) once the private graph and pilot screens are available. Training holds tensors on the GPU and uses fused AdamW. DuckDB preprocessing, NumPy graph construction and evaluation run on the CPU. To reproduce the historical CPU pilot, explicitly select `--device cpu --classic` in `pilot.py`. The optional `--classic` switch adds the original CPU-only scikit-learn estimators. The new experiments use PyTorch for all fitted models.

## Reproduce the build

The full pipeline was tested on Python 3.14. For CPU-only Linux installations, install `torch==2.15.0` from `https://download.pytorch.org/whl/cpu` before installing the pinned requirements. The default paths expect two **private sibling directories** alongside the checkout. The four official FakeNewsNet CSVs go in `../FakeNewsNet/dataset`. The indexed 2021 and 2022 scrapes and screened supplemental tables go in `../FakeNewsNet-recovery`. See [recovery steps](recovery.md#reproducibility-and-local-files) if starting from the archives.

```sh
python3 -m venv .venv
# Install the appropriate PyTorch wheel as described above.
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s research
.venv/bin/python research/build.py
.venv/bin/python research/compare.py
.venv/bin/python research/publish.py
```

The build fails if its output exists or points inside this checkout. Choose a fresh directory with `--out` and pass the corresponding `--graph` to the later commands when versioning a new build. The comparison prints only descriptive summary rates. The last command refreshes the fixed chart summaries in `web/summary.js`. It does not deploy. See the [site build](../README.md#explore).

## Graph v1

The private output lives in `../TwitterFakeNet-private/graph-v1`. Each table uses Zstandard-compressed Parquet. IDs remain integer or string keys. Time is Unix seconds in UTC. The manifest records summary counts.

| Table | Rows | Meaning |
|---|---:|---|
| articles | 21,251 | One observed story with its source, verdict, headline, original URL, host and candidate family |
| events | 3,525,594 | One timestamped account–article interaction per event ID with kind, root and selected source of the record |
| shares | 1,523,541 | Earliest original event for each distinct account–article pair, with 588,846 distinct accounts |
| outcomes | 55,074 | Three horizons for each of 18,358 stories reaching five accounts, with eligibility flags, prefix summaries and separate future outcomes |

The 2022 records take precedence over repeated 2021 records. Original tweets must link to exactly one unambiguous catalog ID. Each response must reference a retained original and occur at or after it. The build excludes 27,391 candidate responses failing that join or time condition. A reply root is an archived thread association. It may differ from a direct parent.

The stream contains 1,871,493 original posts, 1,262,067 retweets and 392,034 replies. Original posts run from June 2007 through December 2018. Retweets extend through April 2022. Use only events available before the prediction cutoff. Do not feed the verdict, source folder, eventual activity, eligibility or future outcomes into the model. The 2022 follow snapshot enters only the separate [retrospective analysis and neighborhood explorer](networks.md).

## Time-respecting paths

Suppose Alice shared A, Alice later shared B, and Ben followed by sharing B. Ben then appears among the first five accounts on C. A temporal model can pass a message from A through Alice and B to Ben. Reversing the two B events changes what can reach Ben at that time. This path describes the model’s inputs. The records cannot establish personal exposure or persuasion.

The audience screen freezes all histories just before C first appears. It uses both sources and rejects ties across the fifth and sixth accounts, insufficient history and inadequate end-of-archive follow-up. Only rows with `eligible = 1` have defined expansion outcomes. The resulting 16,840 stories are the denominator at all three horizons. See [definitions and design](study.md).

## Quality checks and prediction pilot

The [first pilot](pilot.md) removes exact and near duplicates, repeats the analysis with a lexical screen, and tests sensitivity to high-volume accounts.

Candidate families join normalized URLs and exact case-folded titles of at least 40 characters. There are 20,247 families and 104 contain more than one verdict. These flags preserve the article-level exploratory counts. Review conflicting families, near-duplicate claims and the relevance of headline-based tweet matches before creating evaluation splits. Keep each family in one chronological partition and exclude candidate-family history. Original post coverage and retweet coverage differ. Counts describe observed events only.

The public network uses up to 105 host–verdict groups with at least five stories each. Rank neighbors by Jaccard similarity of original sharers and keep the union of each group’s five strongest connections with at least five shared accounts. The explorer sends no account IDs, post IDs, individual article URLs, headlines or text to the browser.
