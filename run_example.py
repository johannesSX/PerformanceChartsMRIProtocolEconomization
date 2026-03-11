"""Example: Run cascaded threshold optimization and generate performance charts.

This script demonstrates the full pipeline:
1. Load anomaly scores from JSON files
2. Optimize thresholds on validation data
3. Generate performance charts on test data
4. Save results and plots
"""

from performance_charts import (
    CascadedThresholdOptimizer,
    load_scores_from_json,
    save_results_to_json,
    plot_performance_chart,
    plot_all_permutations,
)


def main():
    # --- 1. Load data ---
    val_data = load_scores_from_json("examples/val_scores.json")
    test_data = load_scores_from_json("examples/test_scores.json")

    val_studies = val_data["studies"]
    test_studies = test_data["studies"]

    print(f"Loaded {len(val_studies)} validation studies")
    print(f"Loaded {len(test_studies)} test studies")

    # --- 2. Run single permutation ---
    optimizer = CascadedThresholdOptimizer(beta=1.0)

    permutation = ["T1", "SWI", "FLAIR", "T2"]
    result = optimizer.run(val_studies, test_studies, permutation)

    print(f"\nPermutation: {' -> '.join(result['permutation'])}")
    print(f"Thresholds: {result['thresholds']}")
    for step in result["steps"]:
        print(
            f"  Step {step['step']} ({step['sequence']}): "
            f"F1={step['f_beta']:.2f}, "
            f"FN={step['fn_remaining']}, "
            f"FP={step['fp_cumulative']}"
        )

    # Save result
    save_results_to_json(result, "output/t1_swi_flair_t2.json")

    # Plot
    fig = plot_performance_chart(result, save_path="output/t1_swi_flair_t2.png")
    print("\nSaved: output/t1_swi_flair_t2.png")

    # --- 3. Run all 24 permutations ---
    all_results = optimizer.run_all_permutations(val_studies, test_studies)

    print(f"\n--- Top 5 permutations (of {len(all_results)}) ---")
    for r in all_results[:5]:
        final = r["steps"][-1]
        print(
            f"  {'->'.join(r['permutation']):>25s}  "
            f"F1={final['f_beta']:.2f}  "
            f"FN={final['fn_remaining']}  "
            f"FP={final['fp_cumulative']}"
        )

    # Save top-5 summary
    top5 = [
        {
            "permutation": r["permutation"],
            "thresholds": r["thresholds"],
            "steps": r["steps"],
        }
        for r in all_results[:5]
    ]
    save_results_to_json(top5, "output/top5_summary.json")

    # Plot all permutations grid
    fig_all = plot_all_permutations(
        all_results,
        save_path="output/all_permutations.png",
    )
    print("Saved: output/all_permutations.png")

    import matplotlib.pyplot as plt
    plt.close("all")


if __name__ == "__main__":
    main()