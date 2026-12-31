# HumanVector: From Clocks to Coordinates

[![CI](https://github.com/jim4226/humanvector-ecg-age-clocks/actions/workflows/ci.yml/badge.svg)](https://github.com/jim4226/humanvector-ecg-age-clocks/actions/workflows/ci.yml)
[![Paper: 54 pages](https://img.shields.io/badge/paper-54%20pages-8b1e3f)](electrical-body-clock/paper/from_clocks_to_coordinates_full.pdf)
[![License: MIT](https://img.shields.io/badge/code-MIT-2f6f66)](LICENSE)

Can disagreement among four ECG age estimates help predict mortality? HumanVector
uses PTB-XL to train a separate convolutional model for each phase of a heartbeat
(P, AV, QRS and ST-T), then tests disagreement in a separate cohort.

**[The prespecified mortality test was null.](electrical-body-clock/results/act1_ecg/reveal/CODE_CONFIRMATORY_RESULT.md)**
In 74,715 CODE-15% cases (2,583 deaths), disagreement added no
detectable information beyond age, sex, the shared signal and a whole-ECG clock
(HR 1.010 per SD, 95% CI 0.983–1.039, likelihood-ratio p = 0.478).

The drug analysis was exploratory. The Atlas draws on **independent cohorts**
for different modalities. Its views do not describe a single person. This work
is for research only.

[Explore the four ECG clocks](https://jim4226.github.io/jim4226/humanvector/) ·
[Submission paper (54 pages)](electrical-body-clock/paper/from_clocks_to_coordinates_full.pdf) ·
[Code](electrical-body-clock/src/) ·
[Claim-to-artifact ledger](electrical-body-clock/CLAIM_TO_ARTIFACT_LEDGER.md) ·
[Interactive Atlas](https://jim4226.github.io/) ·
[Guided presentation](https://jim4226.github.io/?present=1)

Jaron Mohammed designed the study, developed the software, analyzed the data
and wrote the [hackathon submission](SUBMISSION.md).
[Claude assisted](CLAUDE_SCIENCE_METHODS.md) with hypotheses, implementation,
analysis and review. Mohammed was responsible for data access and final claims.

## Check the mortality result in one command

From the repository root, use Python 3.11 or newer. No packages, model
weights or patient records are needed for this [arithmetic audit](scripts/audit_ecg.py).

```sh
python3 scripts/audit_ecg.py
```

The locked rule required both a hazard ratio above 1 and a likelihood-ratio
p-value below 0.05 in the primary cohort. The ratio was 1.0103 and the
recomputed p-value was 0.4780. Only 74,715 of 75,063 eligible cases entered
the fit. The robustness analysis cannot change that decision.

The command checks the [released aggregates](electrical-body-clock/results/act1_ecg/reveal/)
against the claims ledger and reveal log. It reports the change in
concordance separately for refitted (+0.00007808) and frozen (+0.00015879)
coefficients. Add `--json` for machine-readable values. These checks cannot
verify the original records or independently reproduce the fitted models.
OpenAI Codex assisted with this post-release audit and its tests.

## Quickstart

Use Python 3.11 (CI) or 3.12 and GNU Make on Linux or WSL. This checks the
frozen scorer, protocol, ledger files and release manifests on CPU. It needs
no restricted data and does not rerun the mortality analysis.

```bash
git clone -b feat/verify-ecg-inference https://github.com/jim4226/humanvector-ecg-age-clocks.git
cd humanvector-ecg-age-clocks
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "numpy>=1.26,<3" "scipy>=1.11"
make verify
```

Expect `VERIFY RESULT: ALL PASS`. To check the primary estimate directly, compare
`primary.D4` in the [released results](electrical-body-clock/results/act1_ecg/reveal/reveal_result.json)
with the first row of the [ledger](electrical-body-clock/CLAIM_TO_ARTIFACT_LEDGER.md).
See [REPRODUCE.md](REPRODUCE.md) for the full verification procedure.

## Run the ECG demo locally

In the same environment, score the [three licensed PTB-XL examples](electrical-body-clock/demo/hf_space/examples/ATTRIBUTION.md)
with the four phase clocks and whole-ECG model. All five checkpoints are frozen.

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r electrical-body-clock/demo/hf_space/requirements.txt
make demo-smoke
python electrical-body-clock/demo/hf_space/app.py
```

After the smoke test passes, the last command starts the local app at `http://127.0.0.1:7860`.
Choose a bundled example or the synthetic illustration. Keep private or restricted
records out of the demo.

## Tests

| Command | What it checks | Expected output or requirement |
|---|---|---|
| `make verify-ecg` | D4 arithmetic, study decision and aggregate consistency tests | `[PASS] D4 decision = null` |
| `make verify` | D4 audit, frozen IKr scorer against its fixture, protocol-lock hash, every file the ledger cites, both SHA-256 manifests | `VERIFY RESULT: ALL PASS` (29 files in the root manifest) |
| `make demo-smoke` | Scores the 3 bundled ECGs, synthetic path, upload validation, Gradio app build | `DEMO SMOKE: ALL PASS` (11 checks) |
| `cd skeletome/claude_science_package && python -m pytest -q tests` (after `pip install pandas pytest`) | Genomic-screen positive controls survive the mock pipeline, no downloads | 11 passed |
| `make paper` | Recompiles the three manuscripts with [Tectonic](https://tectonic-typesetting.github.io/) | Needs Tectonic installed |

[CI](.github/workflows/ci.yml) runs `make verify` and `make demo-smoke` on pushes to
`main`, pull requests into `main`, and manual dispatch.

## Data and reproducibility limits

The release includes aggregate results, selected public-use derived tables,
three attributed ECGs and frozen weights. Full retraining requires the
original PTB-XL data and separately prepared [training inputs](electrical-body-clock/README.md#full-ecg-pipeline).
The CODE-15% outcome rows and controlled AABC and EchoNext records are absent.
See the [dataset and license map](DATA_LICENSES.md) for access terms and provenance.

## The result in brief

The four phase clocks give a standardized vector `z = [P, AV, QRS, ST-T]`, read
three ways. **A** measures how much the clocks move together. **D** measures
how much they disagree, regardless of direction. **S** projects the signal
onto a direction estimated from a controlled drug experiment.

| Test | Result | Role |
|---|---|---|
| [CODE-15% mortality](electrical-body-clock/results/act1_ecg/reveal/reveal_result.json), n = 74,715, 2,583 deaths | Null for D (HR 1.010 per SD, 95% CI 0.983 to 1.039, LRT p = 0.478) | Single prespecified confirmatory test |
| [Dofetilide vs placebo](electrical-body-clock/results/act1_ecg/perturbation/PERTURBATION_TRANSPORT_LOCK.json), randomized crossover | Stable IKr-aligned direction in 22 participants. See [permutation results](electrical-body-clock/CLAIM_TO_ARTIFACT_LEDGER.md#dofetilide-permutation-results) for a reporting difference | Exploratory direction derivation |
| Quinidine | Positive projection on the frozen direction, mean +0.835 | Within-cohort support |
| [Chapman-Shaoxing/Ningbo QT extension](electrical-body-clock/results/act1_ecg/external_validation/chapman_phenotype_test.csv), n = 44,550 | Fully adjusted OR 1.225 per SD, 95% CI 1.10 to 1.364. Marginal OR 1.00 | External association appears only after adjustment |

The drug study asks whether the *direction* of a shift matters. The external
QT association depends on adjustment and may be model-specific. Neither
analysis changes the mortality result.

![Bootstrap spread of the IKr and ischemia directions, drug-arm projections and signed versus unsigned movement](electrical-body-clock/demo/hf_space/figures/fig_perturbation_compass.png)

*The IKr direction (blue) was stable across bootstrap samples. Acute ischemia
(orange) was diffuse and failed the stability criterion. The right panels show
drug projections and how an unsigned distance can hide the direction of a shift.*

### Supporting analyses

These studies ask related questions at other scales. They use independent
reference records across modalities and do not confirm the ECG result.

| Scale | Dataset | Finding | Status |
|---|---|---|---|
| Blood systems | NHANES, six organ-system clocks | Shared movement and disagreement were associated with mortality | Secondary |
| Brain, multimodal | AABC/HCP-Aging | Four age clocks evaluated on held-out data. Prespecified gait-change test null | Controlled-access boundary test |
| Brain, open T1 | MPI LEMON, 220 scans | Older group had greater cross-view dispersion in all 5,000 balanced resamples. Within-group scaling reversed the contrast | Open-data sensitivity |
| Anatomy | TotalSegmentator CT, n = 1,227 | Cross-validated MAE 8.56 years | Exploratory |
| Structure-function | NHANES DXA and accelerometry | Prespecified test not significant | Exploratory |
| Genomics | 1,955 substitutions in 312 human accelerated regions | No enrichment near skeletal GWAS loci, p = 0.24 | Hypothesis screen |

Trace the reported estimates to their source files in the
[claim-to-artifact ledger](electrical-body-clock/CLAIM_TO_ARTIFACT_LEDGER.md).

## Repository layout

```text
.
|-- README.md                    # this file
|-- REPRODUCE.md                 # verification details, Windows note, manifest rules
|-- DATA_LICENSES.md             # what each dataset allows and what is redistributed
|-- SUBMISSION.md                # hackathon submission links
|-- HACKATHON_PROVENANCE.md      # canonical artifacts and integrity mechanisms
|-- CLAUDE_SCIENCE_METHODS.md    # how Claude was used in the research workflow
|-- Makefile                     # verify, demo-smoke, paper, manifest
|-- scripts/                     # root SHA-256 manifest tools
|-- electrical-body-clock/       # the ECG study
|   |-- paper/                   # canonical PDF, TeX sources, figures
|   |-- src/                     # extraction, training, analysis code
|   |-- results/                 # released aggregate results
|   |-- scripts/                 # release verifier and manifest tools
|   `-- demo/hf_space/           # Gradio CPU demo, frozen checkpoints, 3 example ECGs
`-- skeletome/                   # exploratory genomic screen and its tests
```

## Status

- Hackathon submission, released 2026-07-13. The canonical paper is
  `electrical-body-clock/paper/from_clocks_to_coordinates_full.pdf`
  (SHA-256 `c1cb1807f852be288d89966abba1676179622403559cf094482206f1edc77bc0`).
  The other PDFs in `electrical-body-clock/paper/` are a condensed brief and an earlier manuscript.
- The [provenance record](HACKATHON_PROVENANCE.md) identifies the original
  manuscript, source and release checksums.
- After changing any released file, run `make manifest` then `make verify`.

## Citation and license

Use [CITATION.cff](CITATION.cff) to cite Jaron Mohammed’s 2026 submission
*From Clocks to Coordinates*. The [MIT License](LICENSE) covers the code.
Cite the original datasets separately under their [source terms](DATA_LICENSES.md)
and see the [third-party notice](NOTICE.md).
