# Census: the three tests on published data

The median bootstrap, Mood's median test and MWW run on every two-group
comparison in seven datasets deposited with papers that cite Johnston &
Faulkner (2021). The data files are not copied here; each script takes the
paths of the downloaded files.

| script | data | where it is |
|---|---|---|
| `tee2023.py` | Tee et al. 2023, PNAS, Datasets S1-S4 | doi:10.1073/pnas.2216397120 |
| `tee2026_raven2025.py` | Tee et al. 2026, EMBO Reports, `Figure_1C.xlsx` | BioStudies S-SCDT-10_1038-S44319-026-00789-2 |
| | Raven et al. 2025, bioRxiv, Dataset S2 (`media-2.xlsx`) | doi:10.1101/2025.10.11.681807 |
| `cheval2020_ohtsu2021.py` | Cheval et al. 2020, PNAS, Dataset S1 (Figs S2, S7A, S7B) | doi:10.1073/pnas.1907799117 |
| | Ohtsu et al. 2021, bioRxiv v1, sixth supplementary table (`media-6.xlsx`) | doi:10.1101/2021.01.13.426415 |
| `more2023_jang2024.py` | More et al. 2023 | osf.io/z78hk |
| | Jang et al. 2024 | osf.io/uw6a7 |
| `combine.py` | pools the `census_*.csv` files into `census_summary.csv` | |

Each row of a `census_*.csv` is one comparison: group sizes, the two sample
medians, whether they are equal, and the three p-values. The bootstrap uses
5,000 resamples in `tee2023.py` and `more2023_jang2024.py` and 20,000 in the
other two.

Things to know before reading the numbers:

- Comparisons within a dataset share control groups or participants, so they
  are not independent.
- In Ohtsu Figs 2+S2 and 3a each effector is compared with free GFP, and in
  More and Jang every pair of groups is compared on every variable. Those
  choices are ours, not necessarily the papers'.
- Most of Tee 2023 and Ohtsu Fig 3b are stored as counts divided by the mock
  mean, not as raw counts.
- Raven's flg22 sheet has its labels merged (`Flg22`/`flg22`, `Mock` with a
  trailing space), and its sheets are matched to figures by name.
- More's participant ID and two free-text columns are dropped before anything
  is analysed.
