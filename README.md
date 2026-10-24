# RFT-FaultBench

Training-process telemetry for anomaly detection and failure-type diagnosis in reinforcement fine-tuning (RFT).

This release contains the **2,630-run evaluation subset** used in *Towards Robust LLM Post-Training: Automatic Failure Diagnosis for Reinforcement Fine-Tuning*. It replaces the earlier 3,152-record collection inventory as the evaluation dataset. Membership, corrected labels, restored seeds and split assignments follow the frozen **2026-10-12** experiment snapshot. No new training runs were generated during release preparation.

## Dataset at a glance

| Framework | Normal | Injected | Runs | Train-step records | Training trajectories |
|---|---:|---:|---:|---:|---:|
| OpenRLHF | 244 | 735 | 979 | 32,280 | 1,343,360 |
| AgentEvolver | 45 | 707 | 752 | 18,440 | 590,080 |
| TRL | 50 | 849 | 899 | 21,380 | 684,160 |
| **Total** | **339** | **2,291** | **2,630** | **72,100** | **2,617,600** |

The five task categories are arithmetic reasoning, GSM8K-style mathematical reasoning, code generation, verifiable instruction following, and tool calling. The GSM8K-style cohorts include synthetic tasks; a folder name does not imply an official GSM8K split. The instruction-following task is not an official IFEval reproduction. Task versions and injection mechanisms differ across frameworks.

The benchmark includes **55 compound-failure runs** for detection; diagnosis uses the **2,236 single-failure runs**. The OpenRLHF labels cover the paper's 16-type taxonomy. AgentEvolver and TRL use four recorded intervention labels each: `reward_dropout`, `reward_bias`, `credit_sign_flip`, and `credit_shuffle`. Do not assume all frameworks cover the same 16 labels. Exact coverage is in [metadata/label_coverage.csv](metadata/label_coverage.csv).

See [metadata/statistics.csv](metadata/statistics.csv) for all 15 framework/task cells and [docs/DATASET.md](docs/DATASET.md) for counting and label definitions.

## Download and inspect

GitHub hosts documentation, metadata, examples and tools. **Zenodo hosts the complete dataset** as `RFT-FaultBench-full.tar.gz`, including the companion metadata and loaders. See [docs/DOWNLOAD.md](docs/DOWNLOAD.md) for installation. A Git clone alone does not install the telemetry.

The [previous Zenodo version](https://zenodo.org/records/20044882) contains the earlier 779-run dataset. The revised 2,630-run package is published as version **2.0.0**, DOI **10.5281/zenodo.23612747**: [Zenodo version page](https://zenodo.org/records/23612747). The [all-versions DOI](https://doi.org/10.5281/zenodo.20044881) tracks published versions. The old download must not be used with the revised registry.

```bash
# Metadata checks work without downloading the data.
python scripts/validate_release.py --metadata-only

# After extracting the archives at the repository root:
python scripts/load_dataset.py --framework trl --task arithmetic
python scripts/validate_release.py --full
```

The tools use the Python standard library (Python 3.9+). They do not require GPUs or access an LLM API.

## Layout

```text
metadata/
  registry.json, registry.csv       canonical membership and evaluation labels
  statistics.json, statistics.csv  framework/task counts
  label_coverage.csv               actual labels by framework/task
  files.csv                        per-file size, role, record count and SHA-256
  evaluation_protocol.json         calibration and operating-point selection
  splits/                          five folds and 25 one-shot support draws
  audit/                           exclusions, duplicates and rejection records
  provenance.json                  frozen input hashes and release transformations
data/corpora/<framework>/<task>/
  normal/<run>/
  fault/<type>/<run>/
scripts/                           streaming loader, validator and packager
docs/                              dataset, protocol, verification and download notes
```

Every run includes `dataset_record.json`. **Use `metadata/registry.json` as the authority for evaluation labels and seeds.** Source audit/configuration fields are retained for provenance and may reflect older labels. Publication directories follow the corrected labels; `source_release_path` maps them to the earlier working layout. Original step and selected trajectory files are copied byte for byte, with source and release hashes in `metadata/files.csv`.

## Evaluation protocol

- Five outer test folds use seed groups. Training, calibration and test seed groups are disjoint. Configuration and injection-template isolation is **not** enforced.
- One-shot fitting uses 15 normal examples (one per framework/task) and 24 labeled single-failure examples (one per framework/failure type), with five support draws per fold.
- Both fitting budgets additionally use healthy calibration data and labeled validation data. Calibration normals also serve as validation negatives. One-shot is a **fitting budget**, not the total supervision budget.
- Diagnosis is conditional classification on known anomalous single-failure runs, not detector-triggered end-to-end performance or open-set diagnosis.
- Metrics are computed within framework/task/original-run-length cells and then averaged. One-shot draws are averaged within each fold before cross-fold mean and standard deviation are computed.

The exact run-ID lists are committed in [metadata/splits](metadata/splits). See [docs/EVALUATION.md](docs/EVALUATION.md) for threshold selection, unused calibration-group runs and leakage boundaries.

## Verification and scope

The frozen registry contains 3,152 candidate records: 522 are excluded from this evaluation release, leaving 2,630. These evaluation exclusions differ from collection-stage rejection and archived retries. The release preserves separate ledgers and explains their overlap in [docs/VERIFICATION.md](docs/VERIFICATION.md).

Labels describe configured interventions after the frozen evidence corrections, not a guarantee of downstream model-quality degradation. Manifestation verification is `false` for 844 retained injected runs. Evidence ranges from runtime-verified to legacy/configuration-only records. Some source collection protocols applied manifestation-based acceptance; this release does not establish that all historical collection is free from selection effects.

Training telemetry can contain generated code and tool-call text. Loading it does not require executing those strings. Intervention events, audit outcomes and configuration labels are ground-truth/provenance artifacts and must not be used as detector features.

## Citation and licensing

Related manuscript: **Towards Robust LLM Post-Training: Automatic Failure Diagnosis for Reinforcement Fine-Tuning**. Bibliographic details should be updated when the revised version is published; no unverified DOI or acceptance claim is supplied here.
