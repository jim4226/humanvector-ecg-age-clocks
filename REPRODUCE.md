# Reproduce and verify HumanVector

The release separates fast, public verification from full retraining. The
verification path needs no controlled-access data and does not retrain any
model.

## Fast fresh-clone check

Recommended environment:

- Ubuntu 22.04 or newer
- Python 3.11
- GNU Make
- internet access only for installing Python dependencies

```bash
git clone -b feat/verify-ecg-inference https://github.com/jim4226/humanvector-ecg-age-clocks.git
cd humanvector-ecg-age-clocks

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install "numpy>=1.26,<3" "scipy>=1.11"

make verify
```

A successful run ends with `VERIFY RESULT: ALL PASS` and covers five checks.

1. The frozen IKr scorer and deterministic fixture
2. The protocol lock hash and stored geometry identities
3. Every released result file referenced by the claim-to-artifact ledger
4. The arm-level and repository-level SHA-256 manifests
5. The arithmetic and decision rule for the prespecified D4 mortality analysis

### Check D4 with only Python

Run `python3 scripts/audit_ecg.py --json` or `make verify-ecg` from the repository
root. Both use only the standard library. The Make target also runs mutation
tests. To check copies of the three JSON files, pass `--reveal <directory>` to
the script. The script reads the public release and never edits it.

The [audit](scripts/audit_ecg.py) reimplements the complete-fit decision from
[RC2.3](electrical-body-clock/results/act1_ecg/reveal/reveal_final_cox_RC2_3.py).
It recovers the likelihood-ratio p-value from the reported one-degree-of-freedom
chi-square statistic. Separately it reconstructs the Wald standard error from
the 95% interval on the log scale and checks its two-sided p-value. Only the
primary likelihood-ratio test and hazard ratio determine association success.
If that test succeeds, a refitted concordance-change interval reaching zero
or below selects the mixed branch. Any incomplete fit requires manual review.

The script checks the denominators, rounded claims and concordance changes
against the three aggregate files. A failed check exits nonzero. Passing
shows internal consistency. Repeating the original model fits would still
require controlled access to participant records.

## Demo smoke test

The CPU smoke test uses committed frozen weights and explicitly licensed example
records. It does not launch a public server.

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r electrical-body-clock/demo/hf_space/requirements.txt
make demo-smoke
```

The hosted Space keeps compatible lower bounds in `requirements.txt`. The exact
versions used by the judged CPU smoke test are recorded separately in
`electrical-body-clock/demo/hf_space/requirements-lock.txt`.

## Compile the manuscripts

Use a separate checkout for this step because it overwrites the sealed
PDFs. Install [Tectonic](https://tectonic-typesetting.github.io/) and run the
build from the repository root.

```bash
make paper
```

The canonical output is:

```text
electrical-body-clock/paper/from_clocks_to_coordinates_full.pdf
```

The released canonical PDF is 54 pages and has SHA-256:

```text
c1cb1807f852be288d89966abba1676179622403559cf094482206f1edc77bc0
```

Tectonic may produce a byte-different PDF when its engine or dependency bundle
changes. Verify scientific content and page rendering as well as source
compilation; the release manifest seals the submitted bytes.

## Regenerate release manifests

After intentionally changing a released artifact:

```bash
make manifest
make verify
```

Never hand-edit a recorded digest.

## Full retraining

The [training code](electrical-body-clock/README.md#full-ecg-pipeline) requires
the original PTB-XL waveforms plus a separately prepared cohort manifest and
median-beat arrays. The public verification steps above do not recreate those
inputs or rerun the single locked mortality analysis. The [data map](DATA_LICENSES.md)
lists access terms, redistributed public-use tables and excluded records.

## Windows

Use WSL Ubuntu for parity with CI. The repository includes `.gitattributes` so
the manifest text files retain LF line endings across platforms.
