# Minimal candidate — structural and process validation

Inactive primary candidate, seed 20261109; exact specification K=6. No seed/parameter search or response repair.

## Mandatory checks

| Mandatory check | Result | Evidence |
| --- | --- | --- |
| Exact roster/counts | PASS | 1 organization; 11 original teams; 1,000 employees; five waves; 5,000 unique rows; 65,000 responses. |
| Schemas / keys | PASS | Four canonical CSVs; original metadata bytes, IDs, team assignments and column order preserved. |
| Integer 1–5 scores | PASS | All response cells integer and within 1–5. |
| All five categories | PASS | Every question has all categories across the full candidate. |
| Missing / duplicates | PASS | No missing fields or duplicate employee/year rows; one answer per Q00–Q12 column. |
| Same-seed reproduction | PASS | All four CSV byte strings and realized parameters reproduce; every saved latent array matches exactly. |
| Old-value independence | PASS | All-old-answers-1 versus all-5 temporary inputs produce identical new responses; answer columns rejected at generator boundary. |
| Positive residuals | PASS | Minimum realized residual variance .06474601079497083; no repairs. |
| Positive-definite covariance | PASS | 11 fixed team covariance matrices, valid in all 55 contexts; minimum eigenvalue .07557609398282396. |
| Factor normalization | PASS | Exact (.82 U+.38 V)/sqrt(.82²+.38²), unit theoretical variance; saved arrays reconstruct to 1e−14. |
| Longitudinal/residual equations | PASS | Stable identities reused; annual innovations fresh; exact residual mixture and every latent score reconstructed; MC behavior reported separately. |
| No benchmark in generation | PASS | Generator accepts only roster/metadata and approved fixed configuration; benchmark first loaded downstream after CSV freeze. |

## Test execution

69 tests passed in 11.93s. Command:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -p no:cacheprovider -o addopts='' --basetemp data_generation/willowmere/candidates/minimal_correlation_diversity/validation/pytest_scratch tests/test_minimal_candidate.py tests/test_statistics.py tests/test_v2_contracts.py tests/test_v2_progress.py tests/test_v2_presentation.py -q
```

The two pure-parameter/cutpoint preflight tests passed before primary generation; they are included in the 69. Regenerations in the focused tests use the same seed/configuration solely to establish byte-identical response/metadata outputs, model JSON and identical latent arrays. No alternative realization was selected. Temporary all-1/all-5 inputs test dependence on old answers, not plausible survey candidates.

## Numerical checks

11 distinct fixed team matrices serve all 55 contexts: minimum realized residual .06474601079497083; minimum eigenvalue .07557609398282396. Factor normalization, residual mixture and latent-score construction are checked exactly to 1e−14. Mandatory integer/category/roster checks pass the original structural validator. Sample process moments/correlations are reported in `../analysis/latent_process_moments.csv` and `latent_process_lags.csv`, with theoretical expectations separated from finite-sample values.

660 inventory mappings independently verified; all 495 old dataset/threshold/context counts reconcile. Candidate-focused tests independently verify all 165 threshold/context cases, actual Welch versus SciPy, Fisher p-values and exhaustive pair/trio gates. Raw Score/Unique are invariant across the three Connected cutoffs. No test mock substitutes for real candidate data.

## Limitations

Validation proves reproducible generation and correct analysis under approved rules, not healthcare psychometric realism, calibrated sampling uncertainty or manager usefulness. No browser, live AI or hosted test was needed/performed. Candidate remains isolated. Final file hashes, test totals and reproduction evidence are recorded in `FINAL_VERIFICATION.json`; the before-implementation ledger is `../PROTECTED_BEFORE.json`.
