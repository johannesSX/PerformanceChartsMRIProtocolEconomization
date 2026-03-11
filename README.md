# Performance Charts for MRI Protocol Economization

Cascaded threshold optimization and performance chart generation for evaluating early termination strategies in multi-sequence MRI protocols.

This repository accompanies the paper:

> **A normality detection approach to economizing MRI protocols through AI-based intermittent reporting**
> Johannes Schwarz, Lena Will, Jörg Wellmer, Axel Mosig

## Overview

When acquiring multi-sequence MRI protocols (e.g., T1, T2, FLAIR, SWI for epilepsy imaging), not all sequences may be necessary for every patient. This framework evaluates whether an AI-based anomaly detector can identify non-lesional (normal) MRI studies early in the acquisition process, enabling protocol termination before all sequences are completed.

The key idea is **normality detection**: instead of detecting lesions, we detect the *absence* of lesions. If a study is classified as non-lesional after the first two sequences, the remaining sequences can be skipped.

### What this code does

1. **Cascaded threshold optimization** (Algorithm 1 from the paper): Given anomaly scores from any detector, find optimal thresholds for a sequence of binary classification steps.
2. **Performance chart generation**: Visualize how F₁ score, false negatives, and false positives evolve as the cascade progresses through the MRI sequences.
3. **Permutation ranking**: Evaluate all possible orderings of MRI sequences to find the one that achieves the best trade-off between diagnostic safety and scan-time savings.

### What this code does NOT do

- It does **not** include any anomaly detection model (no neural network code, no training code).
- It does **not** include any patient data.
- It is **agnostic** to the anomaly detector: any method that produces a scalar anomaly score per MRI sequence can be used as input.

## Installation

```bash
pip install numpy matplotlib
```

## Quick Start

### 1. Prepare your data

Create a JSON file with anomaly scores for each study:

```json
{
  "studies": [
    {
      "study_id": "patient_001",
      "is_lesional": false,
      "scores": {
        "T1": 0.23,
        "T2": 0.18,
        "FLAIR": 0.31,
        "SWI": 0.12
      }
    },
    {
      "study_id": "patient_002",
      "is_lesional": true,
      "scores": {
        "T1": 0.78,
        "T2": 0.45,
        "FLAIR": 0.82,
        "SWI": 0.67
      }
    }
  ]
}
```

Each study needs:
- `study_id`: unique identifier
- `is_lesional`: ground truth label (`true`/`false`)
- `scores`: dictionary mapping each sequence modality to its anomaly score (higher = more anomalous)

### 2. Generate example data and run

```bash
# Generate random test data
python generate_test_data.py

# Run the full example pipeline
python run_example.py
```

### 3. Use in your own code

```python
from performance_charts import (
    CascadedThresholdOptimizer,
    load_scores_from_json,
    save_results_to_json,
    plot_performance_chart,
)

# Load your anomaly scores
val_data = load_scores_from_json("path/to/val_scores.json")
test_data = load_scores_from_json("path/to/test_scores.json")

# Initialize optimizer (beta=1.0 for F1 score)
optimizer = CascadedThresholdOptimizer(beta=1.0)

# Run for a specific sequence order
result = optimizer.run(
    val_studies=val_data["studies"],
    test_studies=test_data["studies"],
    permutation=["T1", "SWI", "FLAIR", "T2"],
)

# Inspect results
for step in result["steps"]:
    print(f"After {step['sequence']}: F1={step['f_beta']:.2f}, "
          f"FN={step['fn_remaining']}, FP={step['fp_cumulative']}")

# Plot
plot_performance_chart(result, save_path="my_chart.png")

# Save results as JSON
save_results_to_json(result, "my_results.json")

# Or run all 24 permutations and rank them
all_results = optimizer.run_all_permutations(
    val_data["studies"], test_data["studies"]
)
print(f"Best permutation: {all_results[0]['permutation']}")
```

## How to integrate your own anomaly detector

The framework expects a simple interface: **one scalar anomaly score per MRI sequence per study**. To use your own detector:

1. Run your anomaly detector on each MRI sequence independently.
2. Reduce the output to a single scalar per sequence (e.g., `max(anomaly_map)`).
3. Store the scores in the JSON format described above.
4. Split your data into validation (for threshold optimization) and test (for evaluation) sets.

## Output Format

Results are saved as JSON with the following structure:

```json
{
  "permutation": ["T1", "SWI", "FLAIR", "T2"],
  "thresholds": {"T1": 0.45, "SWI": 0.32, "FLAIR": 0.57, "T2": 0.49},
  "beta": 1.0,
  "total_lesional": 38,
  "total_non_lesional": 72,
  "steps": [
    {
      "step": 1,
      "sequence": "T1",
      "threshold": 0.45,
      "f_beta": 0.82,
      "tp_cumulative": 22,
      "fp_cumulative": 17,
      "fn_remaining": 16,
      "tn_remaining": 55
    },
    ...
  ]
}
```

## Citation

If you use this code, please cite:


## AI Disclosure

All source code in this repository was written by the authors.
AI tools were used exclusively for code annotation and formatting assistance.

## License

MIT License.
