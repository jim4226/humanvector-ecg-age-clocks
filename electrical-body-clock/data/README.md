# Data

The [data and license map](../../DATA_LICENSES.md) distinguishes aggregate
outputs, public-use derived tables and the three attributed PTB-XL ECGs in
the demo. AABC and EchoNext participant records are excluded. Run the
commands below from `electrical-body-clock/` after setting up the
[analysis environment](../environment.yml).

## Act I — PTB-XL

[PTB-XL v1.0.3 on PhysioNet](https://physionet.org/content/ptb-xl/1.0.3/)
provides the training waveforms. See the [training input requirements](../README.md#full-ecg-pipeline)
before downloading data. The historical [download script](../src/extraction/download_ptbxl.py)
uses a third-party mirror and a mounted `/data` directory for a separate
full-strip pipeline. It does not prepare median-beat training arrays.

- Citation: Wagner et al. (2020), *Sci Data* 7:154,
  <https://doi.org/10.1038/s41597-020-0495-6>
- Distributed via PhysioNet: Goldberger et al. (2000), *Circulation* 101(23):e215,
  <https://doi.org/10.1161/01.CIR.101.23.e215>

## Act II — NHANES 2005–2010 + linked mortality (CDC / NCHS)
```bash
python data/download_nhanes.py       # -> data/nhanes/
```
Downloads the NHANES continuous cycles 2005–2006, 2007–2008, 2009–2010
(public-use XPT modules) and the NCHS Public-Use Linked Mortality File
(2019 release, fixed-width `.dat`).

- NHANES: <https://wwwn.cdc.gov/nchs/nhanes/>
- Linked Mortality File: <https://www.cdc.gov/nchs/data-linkage/mortality-public.htm>

After downloading, build the merged analysis table:
```bash
python src/nhanes/build_master.py    # -> data/nhanes/master.parquet
```

## Data-use terms
PTB-XL v1.0.3 is released under CC BY 4.0. Follow the [source-specific
terms and attribution requirements](../../DATA_LICENSES.md) for PTB-XL,
NHANES and the linked mortality files. Do not attempt to re-identify
participants.
