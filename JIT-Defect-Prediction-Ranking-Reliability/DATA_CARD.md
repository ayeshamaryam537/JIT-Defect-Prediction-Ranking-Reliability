# ApacheJIT data card — study-specific

**Source:** Hossein Keshavarz and Meiyappan Nagappan, ApacheJIT: A Large Dataset for Just-In-Time Defect Prediction, Zenodo v1, 26 January 2022. DOI https://doi.org/10.5281/zenodo.5907002. Original publication https://doi.org/10.1145/3524842.3527996. Exact download: https://zenodo.org/records/5907002/files/apachejit_total.csv?download=1 .

**Source rights:** Obtain the CSV directly from the original Zenodo record. The dataset is not included in the distribution; its original authors and source are credited above. Consult the record's licence before redistribution. The research code is separate from the source dataset.

**File:** `frozen/apachejit_total.csv`, 16,467,692 bytes. MD5 `98e102741020b3b13798d1e10a350689` (matches repository and local bytes). SHA-256 `5097cbbbab8c4611a709b3cf95ac5c9fe5f62e619bab081911a2a247ddbed4e0`. Use v1, not the newer version or supplied train/test subsets.

## Population and partitions
| Population | Commits | Buggy | Clean | Project labels |
|---|---:|---:|---:|---:|
| Original | 106,674 | 28,239 | 78,435 | 15 |
| Retained | 94,710 | 28,239 | 66,471 | 14 |
| Training | 61,026 | 19,380 | 41,646 | 14 |
| Validation | 9,116 | 3,087 | 6,029 | 14 |
| Complete test | 24,568 | 5,772 | 18,796 | 14 |
| Primary test | 24,016 | 5,710 | 18,306 | 11 |

UTC `author_date`: train through 2015, validation 2016, test 2017–2019. Original timestamps 2003-09-11 14:54:46+00:00 to 2019-12-26 17:39:53+00:00. Excluded 11,964 all-clean `apache/hadoop` rows because their correct project assignment cannot be established. The publication reports 14 projects; the CSV has 15 labels. 14 retained; training/validation use all; primary testing requires ≥300 test commits and ≥30 buggy. Eleven eligible; activemq, zookeeper, hadoop-mapreduce excluded only from primary test. Alternative eligibility: 200/20, 500/50, explicit HDFS removal. Strict and HDFS-free conditions coincide. Per-project exact counts in `manifests/project_split_counts.csv`; archived membership and eligibility in A.

## Fields and transformations
`buggy`: binary retrospective SZZ-derived label (1 buggy, 0 clean-labelled; not independently established truth). Full predictors: la, ld (lines added/deleted), nf, nd, ns, ent (diffusion/entropy), ndev, age, nuc (history), aexp, arexp, asexp (experience). Size-only LR uses la, ld. Exclude commit_id, project, buggy, fix, year, author_date from predictors. `age` units not independently established. Raw shape (106674, 18); missing cells 0; duplicate rows 0; duplicate commit IDs 0. UTC-year discrepancies: 1314 raw rows; A2 records 226 retained partition differences if year used. Sort by UTC timestamp and commit ID. Cast selected features to float64; LR scaling fitted on training only; balanced training weights; no imputation, outlier removal, log transform or class resampling. Original retained duplicate feature+label group members 842 in 411 groups; distinct commits kept in primary, investigated by test-only removal and retrospective refit. Do not infer duplicate IDs or causal leakage from identical features.

## Intended use and limits
Retrospective comparison of frozen model rankings, not deployment or assessment of developer competence. SZZ noise, future availability of labels, 2019 label lag and Hadoop/HDFS anomalies remain unresolved. Public commit identifiers can be linked back to repos; review privacy before sharing. Do not re-identify contributors. Use the original data source and report modifications to evaluation populations.
