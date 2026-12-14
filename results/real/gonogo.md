| Check | Status | Detail |
|---|---|---|
| 1_integrity | PASS | MD5 a3e86aeca611f77c9331a535eae00bf7 |
| 2_license | PASS | documentation files in archive: none; licence stated on the Zenodo record and in the paper: CC BY 4.0 |
| 3_schema | PASS | problems: none; same wellness player sets: True; same date index: True; dates unique: True |
| 4_ranges | UNCLEAR | fatigue: n=16992, min=1, max=5, decimals=0, out_of_scale=0; mood: n=16999, min=1, max=5, decimals=0, out_of_scale=0; readiness: n=16997, min=1, max=10, decimals=0, out_of_scale=0; sleep_quality: n=16994, min=1, max=5, decimals=0, out_of_scale=0; soreness: n=16999, min=1, max=5, decimals=0, out_of_scale=0; stress: n=16997, min=1, max=5, decimals=0, out_of_scale=0; sleep_duration: n=16981, min=1, max=12, decimals=5437 (stress upper bound is inconsistent in the documentation; assess manually) |
| 5_counts | PASS | players=50 (paper: 50), teams={'TeamA': 27, 'TeamB': 23}, wellness report days=17008 (paper: 17,002) |
| 6_scale_direction | UNCLEAR | readiness: direction documented (PMData paper, same PmSys app: low = not ready, high = ready for anything). 1-5 items (fatigue, mood, sleep_quality, soreness, stress): only '3 normal, 1–2 below, 4–5 above' documented; direction unclear. Not inferred from the data (analysis_plan.md D2; see also D8, D9). |

**Decision:** GO (criterion: checks 1, 3 and 5 must pass)
