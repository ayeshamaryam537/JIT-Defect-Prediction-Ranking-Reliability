
**Table 1. Dataset composition and chronological partitions**

Population | Period | Commits | Buggy | Projects/labels
--- | --- | --- | --- | ---
Original file | 2003–2019 | 106,674 | 28,239 | 15
Retained | 2003–2019 | 94,710 | 28,239 | 14
Train | ≤2015 | 61,026 | 19,380 | 14
Validation | 2016 | 9,116 | 3,087 | 14
Complete test | 2017–2019 | 24,568 | 5,772 | 14
Primary test | 2017–2019 | 24,016 | 5,710 | 11



**Table 2. Predictors and selected feature sets**

Category | Features | Interpretation
--- | --- | ---
Size | la, ld | Lines added and deleted
Diffusion | nf, nd, ns, ent | Modified files, directories, subsystems; change entropy
History | ndev, age, nuc | Previous developers, elapsed time, unique changes
Experience | aexp, arexp, asexp | Author, recent and subsystem experience



**Table 3. Validation search and selected seed-42 settings**

Model | Grid | Selected | Threshold
--- | --- | --- | ---
LR | C ∈ {0.01, 0.1, 1, 10, 100} | C=0.1 | 0.56
Size-LR | Same C grid | C=0.01 | 0.45
GB | Trees 100/200; rate 0.05/0.10; depth 3/5 | 100; 0.10; 5 | 0.61
RF | 100 trees; depth 8/16; leaf 2/5 | 100; 16; 5 | 0.54
ET | 100 trees; depth 8/16; leaf 2/5 | 100; 16; 2 | 0.62



**Table 4. Validation performance, with reference predictors**

Model | Threshold | AP | R@20 | MCC | Precision | Recall | F1
--- | --- | --- | --- | --- | --- | --- | ---
LR | 0.56 | 0.6287 | 0.3997 | 0.4308 | 0.6251 | 0.6207 | 0.6229
Size-LR | 0.45 | 0.6527 | 0.4153 | 0.4195 | 0.5783 | 0.6948 | 0.6313
GB | 0.61 | 0.7263 | 0.4516 | 0.5085 | 0.6440 | 0.7285 | 0.6837
RF | 0.54 | 0.7242 | 0.4503 | 0.5171 | 0.6472 | 0.7379 | 0.6896
ET | 0.62 | 0.6959 | 0.4438 | 0.4771 | 0.6725 | 0.6233 | 0.6469
Majority | — | 0.3386 | — | — | 0.0000 | 0.0000 | 0.0000
Random (mean) | 0.50 | 0.3424 | 0.2025 | 0.0073 | 0.3421 | 0.5052 | 0.4079



**Table 5. Pooled test performance and descriptive AP intervals**

Model | AP | 95% AP interval | R@20 | MCC | Precision | Recall | F1
--- | --- | --- | --- | --- | --- | --- | ---
LR | 0.5207 | [0.5095, 0.5322] | 0.4599 | 0.3777 | 0.4656 | 0.6511 | 0.5429
Size-LR | 0.5547 | [0.5431, 0.5673] | 0.4841 | 0.4052 | 0.4521 | 0.7475 | 0.5634
GB | 0.6142 | [0.6027, 0.6262] | 0.5245 | 0.4534 | 0.4889 | 0.7636 | 0.5961
RF | 0.6171 | [0.6056, 0.6300] | 0.5254 | 0.4554 | 0.4866 | 0.7732 | 0.5973
ET | 0.5879 | [0.5764, 0.6007] | 0.5058 | 0.4250 | 0.5070 | 0.6634 | 0.5747
Majority | 0.2378 | — | — | — | 0.0000 | 0.0000 | 0.0000
Random (mean) | 0.2373 | — | 0.1982 | -0.0012 | 0.2373 | 0.5001 | 0.3218



**Table 6. Pooled performance over five training seeds**

Model | AP mean ± SD | R@20 mean ± SD | MCC mean ± SD
--- | --- | --- | ---
LR | 0.520657 ± 0.000000 | 0.459895 ± 0.000000 | 0.377703 ± 0.000000
Size-LR | 0.554741 ± 0.000000 | 0.484063 ± 0.000000 | 0.405226 ± 0.000000
GB | 0.614259 ± 0.000104 | 0.524799 ± 0.000266 | 0.453663 ± 0.000215
RF | 0.617090 ± 0.001863 | 0.523608 ± 0.001151 | 0.459144 ± 0.002845
ET | 0.584000 ± 0.003735 | 0.505534 ± 0.000422 | 0.422775 ± 0.004014



**Table 7. Project AP, prevalence, and agreement with pooled AP ranking**

Project | N | Bug rate | LR | Size-LR | GB | RF | ET | tau-b
--- | --- | --- | --- | --- | --- | --- | --- | ---
camel | 6,429 | 5.34% | 0.1650 | 0.1934 | 0.1621 | 0.1677 | 0.1543 | 0.0
cassandra | 528 | 32.01% | 0.4258 | 0.6359 | 0.5914 | 0.6340 | 0.6221 | 0.2
flink | 5,408 | 23.61% | 0.5617 | 0.5931 | 0.5775 | 0.5609 | 0.5558 | -0.2
groovy | 1,343 | 8.04% | 0.1511 | 0.1948 | 0.2252 | 0.1996 | 0.1678 | 0.6
hadoop-hdfs | 341 | 73.61% | 0.9602 | 0.9563 | 0.9758 | 0.9717 | 0.9596 | 0.4
hbase | 2,138 | 27.13% | 0.4703 | 0.5008 | 0.5405 | 0.5310 | 0.5125 | 0.8
hive | 2,084 | 45.35% | 0.7117 | 0.7214 | 0.7358 | 0.7361 | 0.7233 | 1.0
ignite | 3,060 | 33.43% | 0.6877 | 0.7156 | 0.7445 | 0.7375 | 0.7237 | 0.8
kafka | 1,640 | 39.45% | 0.6862 | 0.7006 | 0.7287 | 0.7338 | 0.7331 | 0.8
spark | 539 | 29.68% | 0.5187 | 0.6152 | 0.5880 | 0.6448 | 0.6055 | 0.4
zeppelin | 506 | 40.91% | 0.6096 | 0.6118 | 0.6141 | 0.6307 | 0.6087 | 0.6
Macro | — | — | 0.5407 | 0.5854 | 0.5894 | 0.5952 | 0.5788 | —



**Table 8. Pooled–project ranking agreement (project-resampled intervals)**

Metric | Mean tau-b | 95% interval | Best-set match | 95% interval
--- | --- | --- | --- | ---
AP | 0.4909 | [0.1995, 0.7273] | 36.36% | [0.00%, 72.73%]
Recall20 | 0.4030 | [0.1015, 0.6559] | 27.27% | [0.00%, 63.64%]
MCC | 0.4000 | [0.0909, 0.7273] | 18.18% | [0.00%, 72.73%]



**Table 9. Test-size stability across cohorts and common-cohort AP spread**

N | Capped AP | Exact AP | Projects | Common AP | Common R@20 | Common MCC | AP tau | AP width
--- | --- | --- | --- | --- | --- | --- | --- | ---
100 | 44.77% | 44.77% | 11 | 39.1% | 21.4% | 31.6% | 0.3020 | 0.3292
200 | 53.00% | 53.00% | 11 | 43.6% | 27.8% | 36.1% | 0.3894 | 0.2271
500 | 70.68% | 67.75% | 10 | 57.9% | 47.1% | 48.3% | 0.5720 | 0.1391
1,000 | 79.82% | 68.29% | 7 | 67.1% | 63.6% | 62.1% | 0.6868 | 0.0898
2,000 | 92.50% | 83.50% | 5 | 83.5% | 87.4% | 72.5% | 0.8142 | 0.0433



**Table 10. Principal AP sensitivity results**

Condition | N | LR | Size-LR | GB | RF | ET
--- | --- | --- | --- | --- | --- | ---
Relaxed eligibility | 24,272 | 0.5184 | 0.5520 | 0.6117 | 0.6145 | 0.5857
Primary | 24,016 | 0.5207 | 0.5547 | 0.6142 | 0.6171 | 0.5879
Strict / no HDFS | 23,675 | 0.5154 | 0.5490 | 0.6055 | 0.6070 | 0.5794
Test-only repeated rows removed | 23,851 | 0.5219 | 0.5557 | 0.6156 | 0.6185 | 0.5892
Repeated rows removed + refit | 23,851 | 0.5217 | 0.5557 | 0.6222 | 0.6181 | 0.5837
2017 | 8,599 | 0.6258 | 0.6626 | 0.7196 | 0.7204 | 0.6887
2018 | 6,879 | 0.5621 | 0.6143 | 0.6632 | 0.6607 | 0.6361
2019 | 8,538 | 0.3601 | 0.3831 | 0.4089 | 0.4072 | 0.3991
Exclude 2019 | 15,478 | 0.5976 | 0.6410 | 0.6941 | 0.6936 | 0.6649



**Table S1. Twenty selected GB examples at threshold 0.61 (descriptive observations)**

Commit | Project | Type | True | Score | Size | Files | Recorded observation
--- | --- | --- | --- | --- | --- | --- | ---
00447524 | camel | FP | 0 | 0.6209 | 133 | 14 | Clean-labelled commit flagged; change size in middle half of primary test distribution; 14 files touched.
00fff3ee | cassandra | FP | 0 | 0.9164 | 228 | 5 | Clean-labelled commit flagged; change size in middle half of primary test distribution; 5 files touched.
001733b4 | flink | FP | 0 | 0.8505 | 215 | 9 | Clean-labelled commit flagged; change size in middle half of primary test distribution; 9 files touched.
0306bc51 | groovy | FP | 0 | 0.6160 | 59 | 1 | Clean-labelled commit flagged; change size in middle half of primary test distribution; 1 files touched.
1c1ce63c | hadoop-hdfs | FP | 0 | 0.8226 | 437 | 5 | Clean-labelled commit flagged; change size in upper quartile of primary test distribution; 5 files touched.
00ffe70a | camel | FN | 1 | 0.3270 | 231 | 7 | Buggy-labelled commit missed; change size in middle half of primary test distribution; 7 files touched.
0493545d | cassandra | FN | 1 | 0.6045 | 18 | 3 | Buggy-labelled commit missed; change size in middle half of primary test distribution; 3 files touched.
041b72c8 | flink | FN | 1 | 0.3733 | 20 | 3 | Buggy-labelled commit missed; change size in middle half of primary test distribution; 3 files touched.
01fdb705 | groovy | FN | 1 | 0.4423 | 15 | 1 | Buggy-labelled commit missed; change size in middle half of primary test distribution; 1 files touched.
0b796754 | hadoop-hdfs | FN | 1 | 0.4565 | 38 | 2 | Buggy-labelled commit missed; change size in middle half of primary test distribution; 2 files touched.
005b2c9a | camel | TP | 1 | 0.8080 | 1010 | 8 | Buggy-labelled commit correctly flagged; change size in upper quartile of primary test distribution; 8 files touched.
02aba734 | cassandra | TP | 1 | 0.9163 | 262 | 9 | Buggy-labelled commit correctly flagged; change size in middle half of primary test distribution; 9 files touched.
0093bcbe | flink | TP | 1 | 0.9428 | 2060 | 28 | Buggy-labelled commit correctly flagged; change size in upper quartile of primary test distribution; 28 files touched.
008269fb | groovy | TP | 1 | 0.6988 | 108 | 2 | Buggy-labelled commit correctly flagged; change size in middle half of primary test distribution; 2 files touched.
00eceed2 | hadoop-hdfs | TP | 1 | 0.9688 | 2043 | 37 | Buggy-labelled commit correctly flagged; change size in upper quartile of primary test distribution; 37 files touched.
000775ff | camel | TN | 0 | 0.5448 | 288 | 10 | Clean-labelled commit correctly rejected; change size in upper quartile of primary test distribution; 10 files touched.
00e5a3d5 | cassandra | TN | 0 | 0.0989 | 4 | 2 | Clean-labelled commit correctly rejected; change size in lower quartile of primary test distribution; 2 files touched.
0004056b | flink | TN | 0 | 0.6017 | 38 | 5 | Clean-labelled commit correctly rejected; change size in middle half of primary test distribution; 5 files touched.
001ffd13 | groovy | TN | 0 | 0.1538 | 2 | 1 | Clean-labelled commit correctly rejected; change size in lower quartile of primary test distribution; 1 files touched.
00dd843a | hadoop-hdfs | TN | 0 | 0.3045 | 14 | 1 | Clean-labelled commit correctly rejected; change size in lower quartile of primary test distribution; 1 files touched.
