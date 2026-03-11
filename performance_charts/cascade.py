"""Cascaded threshold optimization for MRI sequence permutations.

This module implements Algorithm 1 from the paper:
'A normality detection approach to economizing MRI protocols
through AI-based intermittent reporting.'

The cascade works in two phases:
  Phase 1: Optimize thresholds on validation data.
  Phase 2: Evaluate performance charts on test data.
"""

import copy
import itertools
from typing import Dict, List, Optional, Tuple


def _compute_fbeta(tp, fn, fp, beta=1.0):
    beta_sq = beta ** 2
    denom = (1 + beta_sq) * tp + fp + beta_sq * fn
    if denom == 0:
        return 0.0
    return ((1 + beta_sq) * tp) / denom


def _classify_at_threshold(studies, seq_name, threshold):
    remaining, flagged = [], []
    tp, tn, fp, fn = 0, 0, 0, 0
    for study in studies:
        score = study["scores"][seq_name]
        if score >= threshold:
            flagged.append(study)
            if study["is_lesional"]:
                tp += 1
            else:
                fp += 1
        else:
            remaining.append(study)
            if study["is_lesional"]:
                fn += 1
            else:
                tn += 1
    return remaining, flagged, tp, tn, fp, fn


class CascadedThresholdOptimizer:

    def __init__(self, beta=1.0):
        self.beta = beta

    def _get_critical_thresholds(self, studies, seq_name):
        thresholds = set()
        for study in studies:
            thresholds.add(float(study["scores"][seq_name]))
        return sorted(thresholds)

    def optimize_thresholds(self, val_studies, permutation):
        thresholds = []
        remaining = copy.deepcopy(val_studies)
        for seq_name in permutation:
            candidates = self._get_critical_thresholds(val_studies, seq_name)
            best_f, best_thr, best_remaining = -1.0, candidates[0] if candidates else 0.0, remaining
            for thr in candidates:
                rem, flagged, tp, tn, fp, fn = _classify_at_threshold(remaining, seq_name, thr)
                f_score = _compute_fbeta(tp, fn, fp, self.beta)
                if f_score > best_f:
                    best_f, best_thr, best_remaining = f_score, thr, rem
            thresholds.append(best_thr)
            remaining = best_remaining
        return thresholds

    def evaluate(self, test_studies, permutation, thresholds):
        remaining = copy.deepcopy(test_studies)
        tp_cum, fp_cum = 0, 0
        steps = []
        total_lesional = sum(1 for s in test_studies if s["is_lesional"])
        total_non_lesional = sum(1 for s in test_studies if not s["is_lesional"])

        for i, (seq_name, thr) in enumerate(zip(permutation, thresholds)):
            rem, flagged, tp_i, tn_i, fp_i, fn_i = _classify_at_threshold(remaining, seq_name, thr)
            tp_cum += tp_i
            fp_cum += fp_i
            f_score = _compute_fbeta(tp_cum, fn_i, fp_cum, self.beta)
            steps.append({
                "step": i + 1,
                "sequence": seq_name,
                "threshold": float(thr),
                "f_beta": round(f_score, 4),
                "tp_cumulative": tp_cum,
                "fp_cumulative": fp_cum,
                "fn_remaining": fn_i,
                "tn_remaining": tn_i,
            })
            remaining = rem

        return {
            "permutation": permutation,
            "thresholds": {seq: float(thr) for seq, thr in zip(permutation, thresholds)},
            "beta": self.beta,
            "total_lesional": total_lesional,
            "total_non_lesional": total_non_lesional,
            "steps": steps,
        }

    def run(self, val_studies, test_studies, permutation):
        thresholds = self.optimize_thresholds(val_studies, permutation)
        return self.evaluate(test_studies, permutation, thresholds)

    def run_all_permutations(self, val_studies, test_studies, sequence_names=None):
        if sequence_names is None:
            sequence_names = list(val_studies[0]["scores"].keys())
        results = []
        for perm in itertools.permutations(sequence_names):
            results.append(self.run(val_studies, test_studies, list(perm)))
        results.sort(key=lambda r: (-r["steps"][-1]["f_beta"], r["steps"][-1]["fn_remaining"]))
        return results