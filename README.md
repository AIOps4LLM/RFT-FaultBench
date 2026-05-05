# RFT-FaultBench

**RFT-FaultBench** is a benchmark for fine-grained failures in reinforcement fine-tuning (RFT). It supports research on anomaly detection, failure diagnosis, and automatic remediation for post-training LLM systems.

## Overview

Reinforcement fine-tuning failures emerge in the training process itself rather than as conventional runtime incidents in deployed software systems. RFT-FaultBench organizes these failures as a structured anomaly space with explicit fault taxonomy, controllable difficulty settings, and benchmark tasks for failure management.

RFT-FaultBench contains:

- **5 fault families**: RF, PG, OD, CA, and TE
- **16 fine-grained fault types**
- **Easy and Hard settings**
- **779 training runs** in total
- **22,549 train-step records**
- **1,457,288 trajectory-level records**

## Tasks

1. **Anomaly Detection**: determine whether an RFT run is normal or faulty.
2. **Failure Diagnosis**: attribute a faulty run to its fault family or fine-grained fault type.
3. **Automatic Remediation**: evaluate whether diagnosis-conditioned intervention can mitigate anomaly severity.

## Fault Taxonomy

RFT-FaultBench covers five fault families:

- **RF (Reward Faults)**: failures caused by distorted reward signals or exploitable reward behaviors.
- **PG (Policy-Generation Faults)**: failures reflected in abnormal response generation, such as empty, repetitive, overly short, or overly long outputs.
- **OD (Optimization-Dynamics Faults)**: failures related to unstable or degenerate optimization dynamics, such as KL explosion, update freeze, or entropy collapse.
- **CA (Credit-Assignment Faults)**: failures where the optimization signal becomes misaligned with the true source of improvement or degradation.
- **TE (Tool/Environment Faults)**: failures caused by tool invocation errors, corrupted observations, or abnormal termination behavior.

The benchmark contains 16 fine-grained fault types distributed across these five families.

## Difficulty Settings

- **Easy** runs contain more visibly separable failures.
- **Hard** runs contain subtler failures with weaker or more entangled anomaly signatures.

## Repository Structure

```text
RFT-FaultBench/
├── README.md
├── metadata/
│   ├── registries/
│   ├── splits/
│   └── statistics/
├── examples/
└── experiment_registry_template.csv
```

## Data and Format

The full benchmark artifacts are distributed through Zenodo rather than stored directly in this GitHub repository.

The released benchmark package contains run-level exported artifacts at two levels:

- **Train-step records**: step-level telemetry such as reward, return, KL, entropy, response length, policy loss, and learning-rate signals.
- **Trajectory-level records**: rollout- or sample-level traces for fine-grained training-dynamics analysis.

Each exported run typically includes:

- step-level JSONL records,
- trajectory-level JSONL records, and
- verification metadata for benchmark organization.

## Metadata

This repository keeps lightweight benchmark metadata for browsing and reproduction:

- `metadata/registries/`: fault-type-level run registries
- `metadata/splits/`: split-related metadata
- `metadata/statistics/`: benchmark statistics summary
- `experiment_registry_template.csv`: a template for organizing experiment registries

## Examples

The `examples/` directory contains minimal loaders for reading benchmark JSONL artifacts.

## Notes

This GitHub repository is a lightweight benchmark companion. It contains documentation, metadata, and example loaders. The full exported run artifacts are distributed separately through Zenodo.

## Download

A Zenodo snapshot of the full benchmark package is available at:

- https://zenodo.org/records/20044882/files/RFT-FaultBench-full.tar.gz?download=1
